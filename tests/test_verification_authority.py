"""All consumers reject malformed evidence before normalization can hide it."""

from types import SimpleNamespace

import pytest

from harness import deps
from harness.agent_kernel import RunSpec
from harness.agent_kernel.completion import CompletionPolicy
from harness.agent_kernel.verified import VerifiedFixStrategy
from harness.agent_loop import run_agent_stepped
from shared.verification import (
    completion_from_verification,
    normalize_verification,
    verification_is_clean,
)


@pytest.mark.parametrize("field", ["target_passed", "regression_passed", "flaky"])
@pytest.mark.parametrize("value", ["false", "true", 1, 0, None, [], {}])
def test_truthy_or_falsy_non_booleans_never_prove_verification(field, value, tmp_path):
    evidence = {
        "target_passed": True,
        "regression_passed": True,
        "flaky": False,
        field: value,
    }
    assert not verification_is_clean(evidence)
    normalized = normalize_verification(evidence)
    assert normalized["error"]
    assert completion_from_verification(normalized) == "failed"
    assert (
        CompletionPolicy()
        .finish(RunSpec("s", "r", "work"), verification=evidence)
        .status
        == "failed"
    )
    result = VerifiedFixStrategy(
        runner=lambda *a, **k: {"status": "success", "verification": evidence}
    ).run(RunSpec("s", "r", "work", str(tmp_path)))
    assert result.status == "failed"


@pytest.mark.parametrize("value", [True, False, None, {}, {"target_passed": True}])
def test_single_or_missing_measurement_is_not_verified(value):
    assert completion_from_verification(value) == "failed"


def test_alias_conflicts_cannot_hide_failed_target():
    value = {
        "target_passed": True,
        "target_test_passed": False,
        "regression_passed": True,
    }
    assert not verification_is_clean(value)
    assert "conflicting" in normalize_verification(value)["error"]


def test_result_object_and_mapping_use_the_same_authority():
    value = {"target_test_passed": True, "regression_passed": True, "flaky": False}
    assert verification_is_clean(value)
    assert verification_is_clean(SimpleNamespace(**value))
    assert completion_from_verification(None, declared=False) == "completed_unverified"


def test_real_step_adapter_cannot_coerce_string_evidence_to_success(
    tmp_path, monkeypatch
):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "app.py").write_text("value = 1\n", encoding="utf-8")
    deps.set_call_model(lambda *a, **k: "DONE finished")
    monkeypatch.setattr(
        deps,
        "get_verify",
        lambda: (
            lambda *a, **k: SimpleNamespace(
                target_test_passed="false",
                regression_passed=True,
                flaky=False,
                raw_output="broken runner",
            )
        ),
    )
    try:
        result = run_agent_stepped(
            "inspect",
            str(repo),
            {"steering_enabled": False, "test_command": "pytest"},
            log_root=tmp_path / "logs",
            task_id="malformed",
        )
    finally:
        deps.reset_overrides()
    assert result["status"] == "failed"
    assert result["verification"]["error"]
