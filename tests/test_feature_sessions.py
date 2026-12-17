"""Exercise a sealed feature ledger across independently verified daily sessions."""

import json
import os
import subprocess

import pytest

from cli.main import main
from execution.independent_evidence import build_held_out_suite
from execution.verification_gate import GATE_INDEPENDENT
from harness import deps
from harness.agent_kernel.feature_session import run_feature_session
from harness.long_horizon import (
    VerificationMethod,
    new_feature,
    new_feature_ledger,
    write_feature_ledger,
)
from memory.feature_ledger_store import LedgerStore


def _docker_ready():
    if os.environ.get("HARNESS_EXEC_SKIP_DOCKER") == "1":
        return False
    try:
        return (
            subprocess.run(
                ["docker", "info", "--format", "{{.ServerVersion}}"],
                capture_output=True,
                timeout=10,
                check=False,
            ).returncode
            == 0
        )
    except (OSError, subprocess.TimeoutExpired):
        return False


@pytest.mark.parametrize("docker", [False, True], ids=["boundary", "docker"])
def test_multiple_daily_sessions_write_separate_verified_transitions(
    tmp_path, monkeypatch, capsys, docker
):
    if docker and not _docker_ready():
        pytest.skip("Docker daemon unavailable for the independent verification check")
    repo = tmp_path / "repo"
    repo.mkdir()
    monkeypatch.setenv("NEO_HOME", str(tmp_path / "neo-home"))
    monkeypatch.setenv("NEO_CONFIG", str(tmp_path / "neo.toml"))
    (repo / "app.py").write_bytes(
        b"def one():\r\n    return 0\r\n\r\ndef two():\r\n    return 0\r\n\r\ndef three():\r\n    return 0\r\n",
    )
    (repo / "test_smoke.py").write_text(
        "def test_smoke():\n    assert True\n", encoding="utf-8"
    )
    names = ("one", "two", "three")
    store = LedgerStore(tmp_path / "ledger")
    ledger = new_feature_ledger(
        "project",
        "Keep all three number functions independently callable.",
        [
            new_feature(
                name,
                f"Implement {name}",
                VerificationMethod(command="python -m pytest -q"),
            )
            for name in names
        ],
    )
    write_feature_ledger(store.ledger_path, ledger)
    assert store.exists()
    seal, _ = store.ensure_sealed()
    by_name = {}
    for value, name in enumerate(names, 1):
        by_name[name] = build_held_out_suite(
            str(tmp_path / f"suite-{name}"),
            [{"id": name, "call": f"{name}()", "expect": value}],
            repo_path=str(repo),
            module="app",
        )

    def verify(path, target, *, reports, intelligence_config, **kwargs):
        assert target is None and kwargs["test_command"] == "python -m pytest -q"
        suite = next(
            suite
            for suite in by_name.values()
            if suite.root == intelligence_config["verification_held_out_root"]
        )
        assert (
            intelligence_config["verification_held_out_fingerprint"]
            == suite.sealed_fingerprint
        )
        if suite.root.endswith("three"):
            return {"target_passed": True, "regression_passed": True}
        reports.append({"gate": GATE_INDEPENDENT, "passed": True})
        return {"target_passed": True, "regression_passed": True, "flaky": False}

    if not docker:
        monkeypatch.setattr(
            "harness.agent_kernel.feature_session.get_verify", lambda: verify
        )

    def run(name, session, *, oracle_fingerprint=None):
        suite = by_name[name]
        return run_feature_session(
            str(repo),
            ledger_root=str(store.root),
            ledger_fingerprint=seal.fingerprint,
            held_out_root=suite.root,
            held_out_fingerprint=oracle_fingerprint or suite.sealed_fingerprint,
            feature_id=name,
            session_id=session,
            log_root=tmp_path / "logs",
            config={
                "read_before_edit": True,
                "knowledge_enabled": False,
                "steering_enabled": False,
            },
        )

    def cli_run(name, session):
        suite = by_name[name]
        code = main(
            [
                "feature",
                "run",
                "--repo",
                str(repo),
                "--ledger",
                str(store.root),
                "--ledger-fingerprint",
                seal.fingerprint,
                "--held-out",
                suite.root,
                "--held-out-fingerprint",
                suite.sealed_fingerprint,
                "--session-id",
                session,
                "--feature-id",
                name,
                "--log-root",
                str(tmp_path / "logs"),
            ]
        )
        packet = json.loads(capsys.readouterr().out)
        assert code == 0, packet
        return packet

    initial_history = store.history()
    refused = run("one", "session-one", oracle_fingerprint="wrong")
    assert refused["status"] == "blocked"
    assert not refused["oracle_integrity"]["ok"]
    assert store.history() == initial_history

    def install_model(actions, prior, *, recovered=False):
        replies = iter(actions)

        def model(messages, **kwargs):
            first = messages[1]["content"]
            assert "Keep all three number functions independently callable" in first
            if prior:
                assert f"Previously verified features: {', '.join(prior)}" in first
            tools = {item["function"]["name"] for item in kwargs["tools"]}
            assert {"read", "edit", "finish"} <= tools
            assert not {"shell", "mcp", "verify", "task"}.intersection(tools)
            reply = next(replies)
            if reply is None:
                raise KeyboardInterrupt
            if recovered and reply["tool"] == "finish":
                assert "return 1" in json.dumps(messages)
            return json.dumps(reply)

        deps.set_call_model(model)

    try:
        for value, name in enumerate(names, 1):
            read = {"tool": "read", "path": "app.py"}
            edit = {
                "tool": "edit",
                "path": "app.py",
                "old_string": f"def {name}():\n    return 0",
                "new_string": f"def {name}():\n    return {value}",
            }
            finish = {"tool": "finish", "answer": "implemented"}
            actor = f"session-{name}"
            prior = names[: value - 1]
            if docker and name == "one":
                install_model([read, edit, None], prior)
                with pytest.raises(KeyboardInterrupt):
                    run(name, actor)
                assert b"def one():\r\n    return 1" in (repo / "app.py").read_bytes()
                assert store.document()["features"][0]["status"] == "failing"
                assert [
                    row["feature_id"] for row in store.history()
                    if row.get("actor") == actor
                ] == [name]
                assert list((tmp_path / "logs").glob("*/checkpoint.json"))
                install_model([read, finish], prior, recovered=True)
            else:
                install_model([read, edit, finish], prior)
            execute = cli_run if not docker and name == "two" else run
            result = execute(name, actor)
            assert (
                f"def {name}():\r\n    return {value}".encode()
                in (repo / "app.py").read_bytes()
            )
            if docker or name != "three":
                assert result["status"] == "completed_verified", result
                assert result["transition"]["actor"] == actor
            else:
                assert result["status"] == "failed"
                assert not result["independent"]
        refused = run("two", "session-one")
        assert refused["status"] == "blocked"
        assert "different feature" in refused["error"]
    finally:
        deps.reset_overrides()

    assert store.guard(expected_fingerprint=seal.fingerprint).ok
    assert [item["status"] for item in store.document()["features"]] == [
        "passing",
        "passing",
        "passing" if docker else "failing",
    ]
    assert (
        main(
            [
                "feature",
                "status",
                "--ledger",
                str(store.root),
                "--ledger-fingerprint",
                seal.fingerprint,
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["features"][0] == {
        "id": "one",
        "status": "passing",
    }
