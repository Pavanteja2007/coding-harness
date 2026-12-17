"""A positive target result cannot conceal missing or erroneous verification."""

from types import SimpleNamespace

import pytest

from harness.agent_kernel.completion import CompletionPolicy
from harness.agent_kernel.verified import VerifiedFixStrategy
from shared.agent_contracts import RunSpec


@pytest.mark.parametrize(
    "evidence, expected",
    [
        ({"target_passed": True}, "failed"),
        ({"target_passed": True, "regression_passed": False}, "failed"),
        ({"target_passed": True, "regression_passed": True}, "completed_verified"),
        (
            {"target_passed": True, "regression_passed": True, "error": "interrupted"},
            "failed",
        ),
    ],
)
def test_completion_requires_regression_evidence_and_no_error(evidence, expected):
    result = CompletionPolicy().finish(
        RunSpec("s", "r", "implement"), verification=evidence
    )
    assert result.status == expected


@pytest.mark.parametrize("error", ["", "verifier interrupted"])
@pytest.mark.parametrize("as_mapping", [True, False])
def test_verified_fix_adapter_preserves_error_and_refuses_false_success(
    tmp_path, error, as_mapping
):
    evidence = {
        "target_test_passed": True,
        "regression_passed": True,
        "flaky": False,
        "error": error,
    }
    result = VerifiedFixStrategy(
        runner=lambda *args, **kwargs: {
            "status": "success",
            "verification": evidence if as_mapping else SimpleNamespace(**evidence),
        }
    ).run(RunSpec("s", "r", "implement", str(tmp_path)))
    assert result.status == ("failed" if error else "completed_verified")
    assert result.verification_evidence[0]["error"] == error
    if error:
        assert error in result.error


def test_object_verifier_error_survives_normalization_and_finish(tmp_path):
    policy = CompletionPolicy(
        verifier=lambda *args, **kwargs: SimpleNamespace(
            target_test_passed=True,
            regression_passed=True,
            flaky=False,
            error="transport failed after partial results",
            raw_output="partial",
        )
    )
    spec = RunSpec(
        "s",
        "r",
        "implement",
        str(tmp_path),
        verification_policy={"target_test": "tests/test_app.py"},
    )
    evidence = policy.verify(str(tmp_path), spec)
    assert evidence["error"] == "transport failed after partial results"
    assert policy.finish(spec, verification=evidence).status == "failed"
