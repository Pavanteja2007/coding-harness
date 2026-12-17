"""Pure verifier evidence and the single verified-completion decision."""

from __future__ import annotations

from typing import Any, Mapping


def normalize_verification(value: Any) -> dict[str, Any]:
    """Normalize a verifier mapping/result object without coercing evidence.

    Target and regression must be explicit booleans. Documented field aliases
    are accepted only when they agree. Bare booleans are not two test results.
    """
    if isinstance(value, Mapping):
        data = dict(value)
    elif value is not None and not isinstance(
        value, (bool, str, int, float, list, tuple)
    ):
        data = {
            key: getattr(value, key)
            for key in (
                "target_passed",
                "target_test_passed",
                "regression_passed",
                "full_suite_passed",
                "flaky",
                "error",
                "raw_output",
            )
            if hasattr(value, key)
        }
    else:
        data = {}
    errors: list[str] = []

    def flag(name: str, alias: str = "", *, default: bool = False) -> bool:
        keys = [key for key in (name, alias) if key and key in data]
        if not keys:
            return default
        values = [data[key] for key in keys]
        if any(type(item) is not bool for item in values):
            errors.append(f"{name} must be Boolean")
            return False
        if len(set(values)) != 1:
            errors.append(f"conflicting {name} evidence")
            return False
        return values[0]

    target = flag("target_passed", "target_test_passed")
    regression = flag("regression_passed", "full_suite_passed")
    flaky = flag("flaky")
    if not data:
        errors.append("verifier returned no structured evidence")
    result = {
        **data,
        "target_passed": target,
        "regression_passed": regression,
        "flaky": flaky,
        "raw": str(data.get("raw", data.get("raw_output", "")) or ""),
    }
    if errors:
        result["error"] = "; ".join(
            filter(None, (str(data.get("error") or ""), *errors))
        )
    return result


def verification_is_clean(value: Any) -> bool:
    """Return whether structured evidence proves both tests without flake/error."""
    evidence = normalize_verification(value)
    return (
        evidence["target_passed"] is True
        and evidence["regression_passed"] is True
        and evidence["flaky"] is False
        and not evidence.get("error")
    )


def completion_from_verification(value: Any, *, declared: bool = True) -> str:
    """Decide completion from verifier evidence, never from a model's claim.

    ``declared=False`` means no independent verifier was requested. A declared
    verifier that returns absent/malformed evidence fails. This is the only
    authority allowed to mint verified completion.
    """
    if not declared:
        return "completed_unverified"
    return "completed_verified" if verification_is_clean(value) else "failed"
