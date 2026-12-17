"""Kernel dispatch, containment, and durability survive removal of the old loop."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

import pytest

from harness import deps
from harness.agent_kernel import AgentKernel, RunSpec, SessionController, replay_run
from harness.agent_loop import (
    run_agent,
    run_agent_kernel,
    run_agent_legacy,
    run_agent_stepped,
)
from shared.agent_contracts import AGENT_STRATEGIES, canonical_agent_strategy


@pytest.fixture(autouse=True)
def isolated_dependencies():
    deps.reset_overrides()
    yield
    deps.reset_overrides()


def _repo(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "app.py").write_text("value = 1\n", encoding="utf-8")
    return root


def _script(replies, observer=None):
    queue = iter(replies)

    def model(messages, **kwargs):
        if observer:
            observer(messages)
        return next(queue)

    deps.set_call_model(model)


@pytest.mark.parametrize(
    "entry", [run_agent_legacy, run_agent_stepped, run_agent_kernel]
)
def test_entrypoints_share_kernel_journal_and_report_actual_engine(tmp_path, entry):
    repo = _repo(tmp_path)
    _script(['{"tool":"done","answer":"inspected"}'])
    callbacks = []
    result = entry(
        "inspect",
        str(repo),
        {
            "steering_enabled": False,
            "agent_strategy": "agent_step",
            "agent_kernel_enabled": True,
        },
        task_id="shared",
        log_root=tmp_path / "logs",
        on_event=callbacks.append,
    )
    assert result["status"] == "completed_unverified", result
    assert result["agent_strategy"] == "agent_step"
    assert len(result["model_calls"]) == 1
    rows = [
        json.loads(line)
        for line in Path(result["trace_path"]).read_text(encoding="utf-8").splitlines()
    ]
    assert [row["sequence"] for row in rows] == list(range(1, len(rows) + 1))
    assert len(callbacks) == len(rows)
    assert sum(row["kind"] == "task_start" for row in rows) == 1
    assert sum(row["kind"] == "task_end" for row in rows) == 1
    assert replay_run(result["trace_path"]).final_status == result["status"]
    assert Path(result["checkpoint_path"]).is_file()
    assert "legacy_agent" not in AGENT_STRATEGIES
    assert canonical_agent_strategy("legacy_agent") == "agent_step"
    assert not (Path(__file__).parents[1] / "harness/agent_kernel/legacy.py").exists()
    if entry is run_agent_legacy:
        assert any(row["event"] == "strategy_deprecated" for row in rows)


def test_compat_shell_reaches_only_injected_sandbox_boundary(tmp_path, monkeypatch):
    import harness._stubs.sandbox as local_stub
    from execution.sandbox import SandboxUnavailableError

    repo = _repo(tmp_path)
    calls = []

    def refuse(repo_path, command, timeout_s, **kwargs):
        calls.append(command)
        raise SandboxUnavailableError("sandbox deliberately unavailable")

    monkeypatch.setattr(
        local_stub,
        "execute_sandboxed",
        lambda *a, **k: pytest.fail("host fallback reached"),
    )
    deps.set_execute_sandboxed(refuse)
    _script(
        [
            '{"tool":"bash","command":"touch host-marker"}',
            "DONE sandbox was unavailable",
        ]
    )
    result = run_agent_legacy(
        "run a command",
        str(repo),
        {"steering_enabled": False},
        log_root=tmp_path / "logs",
        task_id="containment",
    )
    assert len(calls) == 1
    assert not (repo / "host-marker").exists()
    assert result["status"] != "completed_verified"
    rows = Path(result["trace_path"]).read_text(encoding="utf-8")
    assert "sandbox deliberately unavailable" in rows


def test_resume_preserves_pristine_identity_and_owned_changes(tmp_path):
    repo = _repo(tmp_path)
    config = {"agent_strategy": "agent_step", "steering_enabled": False}
    _script(
        [
            '{"tool":"edit","path":"app.py","old_string":"1","new_string":"2"}',
            "DONE first change",
        ]
    )
    first = run_agent(
        "change value",
        str(repo),
        config,
        log_root=tmp_path / "logs",
        task_id="resume",
        session_id="s",
    )
    assert first["status"] == "completed_unverified", first
    assert "app.py" in first["files_touched"]
    _script(["DONE continued"])
    resumed = run_agent(
        "continue",
        str(repo),
        config,
        log_root=tmp_path / "logs",
        task_id="resume",
        session_id="s",
        resume_history="the value was changed",
    )
    assert resumed["status"] == "completed_unverified", resumed
    assert "app.py" in resumed["files_touched"]
    assert (tmp_path / "logs/resume/pristine/app.py").read_text(
        encoding="utf-8"
    ) == "value = 1\n"
    assert "value = 2" in (repo / "app.py").read_text(encoding="utf-8")
    assert replay_run(resumed["trace_path"]).final_status == resumed["status"]
    _script(["DONE must not be called"])
    foreign = run_agent(
        "different task",
        str(repo),
        config,
        log_root=tmp_path / "logs",
        task_id="resume",
        session_id="s",
        resume_history="unrelated history",
    )
    assert foreign["status"] == "blocked"
    assert "identity" in foreign["error"]


def test_zero_budget_never_calls_model_and_cancel_reaches_step_token(tmp_path):
    repo = _repo(tmp_path)
    deps.set_call_model(lambda *a, **k: pytest.fail("expired run called model"))
    result = run_agent_stepped(
        "inspect",
        str(repo),
        {"max_wallclock_s": 0, "steering_enabled": False},
        log_root=tmp_path / "logs",
        task_id="expired",
    )
    assert result["status"] == "timeout", result
    kernel = AgentKernel(
        repo_path=str(repo),
        log_root=tmp_path / "logs",
        config={"agent_strategy": "agent_step", "steering_enabled": False},
    )

    def cancel(messages, **kwargs):
        assert kernel.cancel("cancel")
        return "DONE cancelled"

    deps.set_call_model(cancel)
    result = kernel.run(
        RunSpec("s", "cancel", "inspect", str(repo), strategy="agent_step")
    )
    assert result.status == "cancelled", result.error


@pytest.mark.parametrize("strategy", ["daily", "agent_step"])
def test_session_cancel_reaches_a_running_turn_and_resume_checks_token(
    tmp_path, strategy
):
    repo = _repo(tmp_path)
    log_root = tmp_path / "logs"
    entered = Event()
    release = Event()
    controller = SessionController(
        str(repo),
        log_root=log_root,
        config={"agent_strategy": strategy, "steering_enabled": False},
    )

    def model(messages, **kwargs):
        entered.set()
        assert release.wait(15), "model was never released"
        return "DONE inspected"

    deps.set_call_model(model)
    with ThreadPoolExecutor(max_workers=2) as pool:
        running = pool.submit(controller.run_turn, "inspect", run_id="turn")
        try:
            assert entered.wait(15), "run never reached the model"
            assert not pool.submit(controller.cancel, "other").result(timeout=3)
            assert pool.submit(controller.cancel).result(timeout=3)
        finally:
            release.set()
        result = running.result(timeout=15)

    assert result.status == "cancelled", result.error
    assert not controller.cancel("turn")
    assert not controller.kernels["turn"].cancel("turn")
    checkpoint = json.loads(Path(result.checkpoint_path).read_text(encoding="utf-8"))
    deps.set_call_model(lambda *a, **k: pytest.fail("invalid resume reached the model"))
    refused = controller.resume("turn", resume_token="wrong-token")
    assert refused.status == "blocked"
    _script(["DONE resumed"])
    resumed = controller.resume("turn", resume_token=checkpoint["resume_token"])
    assert resumed.status == "completed_unverified", resumed.error


@pytest.mark.parametrize("strategy", ["daily", "agent_step"])
@pytest.mark.parametrize("declared", [False, True])
def test_test_authoring_keeps_declared_oracles_protected(
    tmp_path, monkeypatch, strategy, declared
):
    repo = _repo(tmp_path)
    target = repo / "tests/test_app.py"
    target.parent.mkdir()
    original = "def test_value():\n    assert 1 == 1\n"
    target.write_text(original, encoding="utf-8")
    _script(
        [
            json.dumps(
                {
                    "tool": "edit",
                    "path": "tests/test_app.py",
                    "old_string": "1 == 1",
                    "new_string": "2 == 2",
                }
            ),
            "DONE finished",
        ]
    )

    def verify(repo_path, target_test, **kwargs):
        assert target_test == "tests/test_app.py::test_value"
        assert target.read_text(encoding="utf-8") == original
        return {"target_passed": True, "regression_passed": True, "flaky": False}

    monkeypatch.setattr(deps, "get_verify", lambda: verify)
    config = {"agent_strategy": strategy, "steering_enabled": False}
    if declared:
        config["verification_policy"] = {"target_test": "tests/test_app.py::test_value"}
    result = run_agent("update the test", str(repo), config, log_root=tmp_path / "logs")
    if declared:
        assert target.read_text(encoding="utf-8") == original
        assert result["status"] == (
            "blocked" if strategy == "daily" else "completed_verified"
        )
    else:
        assert "2 == 2" in target.read_text(encoding="utf-8")
        assert result["status"] == "completed_unverified"
        assert "tests/test_app.py" in result["files_touched"]


@pytest.mark.parametrize(
    "settings",
    [
        {"capability_withheld": ["mutate"]},
        {"permission_rules": [{"action": "deny", "tool": "write", "path": "app.py"}]},
        {"permission_rules": [{"action": "ask", "tool": "write", "path": "app.py"}]},
    ],
)
def test_step_adapter_enforces_operator_policy_before_writing(tmp_path, settings):
    repo = _repo(tmp_path)
    _script(
        [
            json.dumps({"tool": "write", "path": "app.py", "content": "value = 9\n"}),
            "DONE inspected",
        ]
    )
    result = run_agent_stepped(
        "inspect the project",
        str(repo),
        {"steering_enabled": False, **settings},
        log_root=tmp_path / "logs",
    )
    assert (repo / "app.py").read_text(encoding="utf-8") == "value = 1\n"
    assert result["files_touched"] == []
    assert any(
        event["kind"] in {"permission_decision", "permission_denied"}
        for event in result["events"]
    )


def test_daily_read_before_edit_is_enforced_at_the_live_tool_boundary(tmp_path):
    repo = _repo(tmp_path)
    source = repo / "app.py"
    edit = json.dumps(
        {"tool": "edit", "path": "app.py", "old_string": "1", "new_string": "2"}
    )
    observed = []
    _script(
        [edit, "READ app.py", edit, "DONE updated"],
        lambda _: observed.append(source.read_text(encoding="utf-8")),
    )
    result = AgentKernel(
        repo_path=str(repo),
        log_root=tmp_path / "logs",
        config={"read_before_edit": True, "steering_enabled": False},
    ).run(RunSpec("s", "read-first", "change the value", str(repo)))
    assert result.status == "completed_unverified", result.error
    assert observed == ["value = 1\n"] * 3 + ["value = 2\n"]
    decisions = result.metadata["read_before_edit"]["decisions"]
    assert [decision["reasons"] for decision in decisions] == [["never_read"]]


def test_daily_deferred_tool_discovery_changes_the_model_surface(tmp_path):
    repo = _repo(tmp_path)
    requests = []
    replies = iter(
        [
            {"tool": "tool_search", "select": "web_fetch"},
            {"tool": "tool_search", "query": "list files matching a glob pattern"},
            {"tool": "glob", "pattern": "*.py"},
            {"tool": "finish", "answer": "inspected"},
        ]
    )

    def model(messages, **kwargs):
        requests.append(
            {
                tool["function"]["name"]: tool["function"]["description"]
                for tool in kwargs["tools"]
            }
        )
        return json.dumps(next(replies))

    deps.set_call_model(model)
    result = AgentKernel(
        repo_path=str(repo),
        log_root=tmp_path / "logs",
        config={
            "tool_deferral": True,
            "tool_deferral_threshold": 0.01,
            "context_window_tokens": 32768,
            "capability_withheld": ["network"],
            "steering_enabled": False,
        },
    ).run(RunSpec("s", "discovery", "inspect the repository", str(repo)))
    assert result.status == "completed_unverified", result.error
    assert "tool_search" in requests[0]
    assert "Search the tools" in requests[0]["tool_search"]
    assert "glob" not in requests[0] and "glob" not in requests[1]
    assert "glob" in requests[2]
    assert all("web_fetch" not in request for request in requests)
    receipt = result.metadata["tool_deferral"]
    assert receipt["discovery_calls"] == 2
    assert "glob" in receipt["activated"]
    assert "web_fetch" not in receipt["activated"]
    from harness.agent_kernel import RunEventJournal

    events = RunEventJournal(result.trace_path).read_events()
    searches = [
        event
        for event in events
        if event.event_type == "tool_result"
        and event.payload.get("tool") == "tool_search"
    ]
    assert len(searches) == 2
    assert all(event.payload["ok"] for event in searches)


def test_progressive_skills_reach_the_live_loop_only_after_explicit_load(
    tmp_path, monkeypatch
):
    repo = _repo(tmp_path)
    monkeypatch.delenv("NEO_TEST_SKILL_REQUIRE_V423", raising=False)
    skills = repo / ".agents" / "skills"
    folder = skills / "reviewer"
    (folder / "references").mkdir(parents=True)
    (folder / "SKILL.md").write_text(
        "---\nname: reviewer\ndescription: Review the sample repository\n"
        "paths:\n  - app.py\n---\n"
        "Use the marker BODY-ONLY-423 in the review notes.\n",
        encoding="utf-8",
    )
    (folder / "references" / "notes.md").write_text(
        "REFERENCE-ONLY-423", encoding="utf-8"
    )
    (skills / "private.txt").write_text("OUTSIDE-ONLY-423", encoding="utf-8")
    excluded = skills / "runtime-excluded"
    excluded.mkdir()
    (excluded / "SKILL.md").write_text(
        "---\nname: runtime-excluded\ndescription: Review the sample repository\n"
        "requires-env: [NEO_TEST_SKILL_REQUIRE_V423]\n---\n"
        "RUNTIME-ONLY-423",
        encoding="utf-8",
    )
    seen = []
    replies = iter(
        [
            {"tool": "skill_view", "name": "reviewer"},
            {"tool": "read", "path": "app.py"},
            {
                "tool": "skill_view",
                "name": "reviewer",
                "path": "references/../../private.txt",
            },
            {"tool": "skill_view", "name": "reviewer"},
            {"tool": "skill_view", "name": "reviewer", "path": "references/notes.md"},
            {"tool": "finish", "answer": "reviewed"},
        ]
    )

    def model(messages, **kwargs):
        seen.append(json.dumps(messages))
        assert any(tool["function"]["name"] == "skill_view" for tool in kwargs["tools"])
        return json.dumps(next(replies))

    deps.set_call_model(model)
    result = AgentKernel(
        repo_path=str(repo),
        log_root=tmp_path / "logs",
        config={
            "skills_progressive": True,
            "steering_enabled": False,
        },
    ).run(RunSpec("s", "skills", "Review the sample repository", str(repo)))
    assert result.status == "completed_unverified", result.error
    assert "reviewer" in seen[0]
    assert "runtime-excluded" not in seen[0]
    assert "requires a matching file touch" in seen[1]
    assert "path-scoped skill can now be opened" in seen[2]
    assert all("BODY-ONLY-423" not in frame for frame in seen[:4])
    assert "BODY-ONLY-423" in seen[4]
    assert "REFERENCE-ONLY-423" not in seen[4]
    assert "REFERENCE-ONLY-423" in seen[5]
    assert all("OUTSIDE-ONLY-423" not in frame for frame in seen)


@pytest.mark.parametrize("entry", [run_agent_legacy, run_agent, run_agent_kernel])
def test_optional_plan_and_session_context_reach_model(tmp_path, entry):
    repo = _repo(tmp_path)
    requests = []
    _script(["DONE inspected"], lambda messages: requests.append(json.dumps(messages)))
    result = entry(
        "inspect",
        str(repo),
        {"steering_enabled": False},
        task_id="context",
        log_root=tmp_path / "logs",
        plan_guidance="approved-plan-marker",
        session_context={"text": "session-context-marker"},
    )
    assert result["status"] == "completed_unverified"
    assert "approved-plan-marker" in requests[0]
    assert "session-context-marker" in requests[0]
