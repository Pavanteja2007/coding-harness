"""Protected verification files must be observable without becoming editable."""

import json

import pytest

from execution.workspace import (
    PolicyContext,
    SafeToolBackend,
    ToolPolicyEngine,
    Workspace,
    WorkspaceSecurityError,
)
from harness.agent_kernel import PolicyEngine, PolicyRule, ToolCall
from harness.agent_kernel.events import RunEventJournal
from tests.test_agent_kernel import ScriptedModel, _kernel, _repo, _spec


@pytest.mark.parametrize("tool", ["read", "grep", "glob"])
def test_configured_mutation_protection_allows_catalogued_reads(tool):
    args = {"path": "tests/test_app.py", "pattern": "assert"}
    decision = PolicyEngine(protected_paths=["tests/*"]).evaluate(
        ToolCall(tool=tool, arguments=args)
    )
    assert decision.action == "allow"


@pytest.mark.parametrize("tool", ["write", "edit", "delete", "unknown_tool", "shell"])
def test_claiming_read_only_cannot_bypass_protected_writes(tool):
    decision = PolicyEngine(
        default_action="allow", protected_paths=["tests/*"]
    ).evaluate(
        ToolCall(
            tool=tool,
            arguments={"path": "tests/test_app.py"},
            side_effect_class="read_only",
        )
    )
    assert decision.action == "deny"


def test_secret_access_and_explicit_read_denials_stay_denied():
    policy = PolicyEngine(protected_paths=["*"])
    for path in (".env", "secrets/key.txt", ".git/config", "id_rsa"):
        assert (
            policy.evaluate(ToolCall(tool="read", arguments={"path": path})).action
            == "deny"
        )
    explicit = PolicyEngine([PolicyRule("deny", tool="read", path="private/*")])
    assert (
        explicit.evaluate(
            ToolCall(tool="read", arguments={"path": "private/a.txt"})
        ).action
        == "deny"
    )


def test_workspace_can_read_protected_test_but_cannot_write_it(tmp_path):
    repo = tmp_path / "repo"
    (repo / "tests").mkdir(parents=True)
    target = repo / "tests/test_app.py"
    target.write_bytes(b"assert value == 2\n")
    workspace = Workspace(repo, tmp_path / "state", protected_paths=["tests/*"])
    assert workspace.read_text("tests/test_app.py") == "assert value == 2\n"
    with pytest.raises(WorkspaceSecurityError):
        workspace.write_file("tests/test_app.py", "assert True\n", overwrite=True)
    assert target.read_text(encoding="utf-8") == "assert value == 2\n"
    (repo / ".env").write_text("PRIVATE", encoding="utf-8")
    with pytest.raises(WorkspaceSecurityError):
        workspace.read_text(".env")
    with pytest.raises(WorkspaceSecurityError):
        workspace.read_text("../outside.txt")
    workspace.close()


@pytest.mark.parametrize(
    "tool, args",
    [
        ("read", {"path": "tests/test_visible_marker.py"}),
        ("glob", {"pattern": "tests/*"}),
        ("grep", {"path": "tests", "pattern": "visible_marker"}),
        ("list", {"path": "tests"}),
    ],
)
def test_execution_backend_searches_protected_tests_without_exposing_secrets(
    tmp_path, tool, args
):
    repo = tmp_path / "repo"
    (repo / "tests").mkdir(parents=True)
    (repo / "tests/test_visible_marker.py").write_text(
        "# visible_marker", encoding="utf-8"
    )
    (repo / "tests/.env").write_text("DO_NOT_EXPOSE", encoding="utf-8")
    context = PolicyContext(protected_paths=("tests", "tests/*"))
    workspace = Workspace(
        repo, tmp_path / "state", protected_paths=context.protected_paths
    )
    backend = SafeToolBackend(
        workspace, policy_engine=ToolPolicyEngine(context=context)
    )
    try:
        result = backend.execute(tool, args)
        assert result.ok, result.error
        rendered = json.dumps(result.value)
        assert "visible_marker" in rendered
        assert "DO_NOT_EXPOSE" not in rendered
        assert ".env" not in rendered
        mutation = backend.execute(
            "write", {"path": "tests/test_visible_marker.py", "content": "changed"}
        )
        assert not mutation.ok
        assert mutation.policy["action"] == "deny"
        spoofed = backend.policy_engine.evaluate(
            "write",
            {"path": "tests/test_visible_marker.py"},
            side_effect_class="read_only",
        )
        assert spoofed.action == "deny"
        assert (repo / "tests/test_visible_marker.py").read_text(
            encoding="utf-8"
        ) == "# visible_marker"
    finally:
        workspace.close()


def test_daily_kernel_reads_target_through_real_backend_and_still_blocks_edit(tmp_path):
    repo = _repo(tmp_path)
    (repo / "tests").mkdir()
    target = repo / "tests/test_app.py"
    original = "# target-test-visible-marker\nassert value == 2\n"
    target.write_text(original, encoding="utf-8")
    model = ScriptedModel(
        [
            json.dumps({"tool": "read", "path": "tests/test_app.py"}),
            json.dumps(
                {
                    "tool": "edit",
                    "path": "tests/test_app.py",
                    "old_string": "2",
                    "new_string": "1",
                }
            ),
        ]
    )
    result = _kernel(repo, tmp_path, model, protected_paths=["tests/*"]).run(
        _spec(repo)
    )
    assert "target-test-visible-marker" in json.dumps(model.messages[1])
    assert result.status == "blocked"
    assert target.read_text(encoding="utf-8") == original
    events = RunEventJournal(tmp_path / "logs/run-1/trace.jsonl").read_events()
    assert any(event.event_type == "execution_backend_ready" for event in events)
