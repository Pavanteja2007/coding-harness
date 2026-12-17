"""Limits and cancellation stop before spending; aliases use the live registry."""

import pytest

from runtime.schedules import execution_policy
from runtime.turn_middleware import Turn, TurnRun
from runtime.turn_policies import build_pipeline
from shared.agent_contracts import AGENT_STRATEGIES, canonical_agent_strategy


@pytest.mark.parametrize(
    "policy,field,measurement,status",
    [
        ("wall_clock", "max_wallclock_s", "elapsed_s", "timeout"),
        ("budget_cap", "budget_cap_usd", "spent_usd", "failed"),
    ],
)
@pytest.mark.parametrize(
    "limit,value,stops", [(None, 100, False), (0, 0, True), (2, 1, False), (2, 2, True)]
)
def test_explicit_zero_expires_but_unset_is_unbounded(
    policy, field, measurement, status, limit, value, stops
):
    pipeline = build_pipeline((policy,))
    turn = Turn(1, 10, **{field: limit, measurement: value})
    result = pipeline.check(turn, TurnRun("limits"))
    assert result.continues is not stops
    if stops:
        assert result.decision.status == status
        assert result.stopped_at == policy


def test_guard_order_is_observable_and_cancel_does_not_dial():
    pipeline = build_pipeline(
        ("wall_clock", "budget_cap", "cancellation", "model_dial")
    )
    calls = []
    result = pipeline.check(
        Turn(
            1, 10, cancelled=True, scratch={"model_dial": lambda: calls.append("dial")}
        ),
        TurnRun("cancelled"),
    )
    assert result.decision.status == "cancelled"
    assert result.considered == ("wall_clock", "budget_cap", "cancellation")
    assert calls == []


@pytest.mark.parametrize(
    "strategy", (*AGENT_STRATEGIES, "legacy_agent", "build", "ask")
)
def test_schedule_strategy_uses_same_registry(strategy):
    config, receipts = execution_policy({"config": {"agent_strategy": strategy}})
    expected = canonical_agent_strategy(strategy)
    assert config["agent_strategy"] == expected
    if strategy != expected:
        assert any(item.get("resolved") == expected for item in receipts)


def test_schedule_unknown_strategy_keeps_configured_choice_with_receipt():
    config, receipts = execution_policy(
        {"config": {"agent_strategy": "typo"}}, inherited={"agent_strategy": "question"}
    )
    assert config["agent_strategy"] == "question"
    assert any("unknown kernel strategy" in item["reason"] for item in receipts)


@pytest.mark.parametrize("key", ["max_wallclock_s", "budget_cap_usd"])
def test_schedule_cannot_turn_zero_limit_into_unbounded(key):
    config, _ = execution_policy({"config": {key: 5}}, inherited={key: 0})
    assert config[key] == 0
    config, _ = execution_policy({"config": {key: 0}}, inherited={key: 5})
    assert config[key] == 0
