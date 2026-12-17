"""Ineligible memories remain auditable but never become model instructions."""

import json

import pytest

from harness import deps
from harness.agent_kernel.conversation import ConversationMemory
from harness.agent_kernel.gateway import ModelGateway
from harness.agent_kernel.kernel import AgentKernel
from memory.decision_store import DecisionStore
from memory.eligibility import assess_memory, capture_source_hashes
from memory.governance import export_memories
from memory.snapshot import capture_snapshot
from runtime.checkpoint import ConversationJournal
from shared.agent_contracts import RunSpec


@pytest.mark.parametrize(
    "metadata",
    [{"stale": True}, {"retracted": True}, {"claim": True, "verified": True}],
)
def test_marked_rows_are_excluded_before_limits_but_remain_auditable(
    tmp_path, metadata
):
    repo = tmp_path / "repo"
    repo.mkdir()
    store = DecisionStore(str(tmp_path / "memory.db"))
    try:
        good = store.record(
            "Use python -m pytest for this repository", repo_path=str(repo)
        )
        bad = store.record(
            "Do not change the source", repo_path=str(repo), metadata=metadata
        )
        assert [r.id for r in store.search("", limit=1, repo_path=str(repo))] == [good]
        assert store.read_receipt()["excluded"][0]["id"] == bad
        assert store.get(bad) is None
        assert (
            store.get(bad, include_ineligible=True).text == "Do not change the source"
        )
        assert len(store.list_for_repo(str(repo), include_ineligible=True)) == 2
        exported = export_memories(store, str(repo))
        assert "Do not change the source" in str(exported)
    finally:
        store.close()


@pytest.mark.parametrize(
    "claim",
    [
        "FILE-ALREADY-FIXED: app.py",
        "This feature is already implemented",
        "All tests are passing",
    ],
)
def test_past_completion_claim_never_proves_current_work(tmp_path, claim):
    store = DecisionStore(str(tmp_path / "memory.db"))
    try:
        row = store.record(
            claim, repo_path=str(tmp_path), provenance={"verified": True}
        )
        assert row
        assert store.search("", repo_path=str(tmp_path)) == []
        snapshot = capture_snapshot(store, repo_path=str(tmp_path))
        assert claim not in snapshot.text
        assert store.get(row, include_ineligible=True) is not None
    finally:
        store.close()


def test_source_hash_change_and_missing_file_disable_recall_without_mutating_store(
    tmp_path,
):
    repo = tmp_path / "repo"
    repo.mkdir()
    source = repo / "app.py"
    source.write_text("value = 1\n", encoding="utf-8")
    anchors = capture_source_hashes(str(repo), ["app.py"])
    store = DecisionStore(str(tmp_path / "memory.db"))
    try:
        row = store.record(
            "app.py defines the main value",
            repo_path=str(repo),
            metadata={"source_hashes": anchors},
        )
        assert store.get(row) is not None
        source.write_text("value = 2\n", encoding="utf-8")
        assert store.get(row) is None
        assert store.search("", repo_path=str(repo)) == []
        assert store.count(repo_path=str(repo)) == 1
        source.unlink()
        assert (
            "unavailable"
            in assess_memory(store.get(row, include_ineligible=True)).reason
        )
    finally:
        store.close()


def test_anchor_paths_and_sizes_are_bounded(tmp_path):
    (tmp_path / "app.py").write_text("value = 1\n", encoding="utf-8")
    with pytest.raises(ValueError):
        capture_source_hashes(str(tmp_path), ["../outside.py"])
    with pytest.raises(ValueError):
        capture_source_hashes(str(tmp_path), ["app.py"], max_file_bytes=1)
    (tmp_path / ".env").write_text("DO_NOT_READ", encoding="utf-8")
    with pytest.raises(ValueError):
        capture_source_hashes(str(tmp_path), [".env"])


def test_snapshot_never_falls_back_to_an_unscoped_store_read(tmp_path):
    calls = []

    class UnscopedStore:
        def search(self, query, limit):
            calls.append(query)
            return [{"text": "foreign repository private fact"}]

    snapshot = capture_snapshot(UnscopedStore(), repo_path=str(tmp_path))
    assert calls == []
    assert snapshot.text == ""
    assert snapshot.receipt()["query_error"]


def test_revocation_reaches_next_real_kernel_request_and_preserves_task_plan(
    tmp_path, monkeypatch
):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "app.py").write_text("value = 1\n", encoding="utf-8")
    db = tmp_path / "memory.db"
    store = DecisionStore(str(db))
    row = store.record(
        "inspect app.py with RECALL_SENTINEL convention", repo_path=str(repo)
    )
    monkeypatch.setattr(
        deps, "get_decision_store_factory", lambda: lambda: DecisionStore(str(db))
    )
    calls = []

    def model(messages, **kwargs):
        calls.append(json.dumps(messages))
        if len(calls) == 1:
            assert "RECALL_SENTINEL" in calls[-1]
            assert store.revoke(row, actor="operator", reason="withdraw test memory")[
                "ok"
            ]
            return '{"tool":"read","path":"app.py"}'
        assert "RECALL_SENTINEL" not in calls[-1]
        assert "inspect app.py" in calls[-1]
        assert "APPROVED_PLAN_SENTINEL" in calls[-1]
        return '{"tool":"finish","answer":"inspected"}'

    kernel = AgentKernel(
        repo_path=str(repo),
        log_root=tmp_path / "logs",
        model_gateway=ModelGateway(call_fn=model),
        config={
            "knowledge_enabled": True,
            "decision_memory_enabled": True,
            "steering_enabled": False,
            "agent_approval": "auto",
        },
    )
    try:
        result = kernel.run(
            RunSpec(
                "s",
                "recall",
                "inspect app.py",
                str(repo),
                metadata={"plan_guidance": "APPROVED_PLAN_SENTINEL"},
            )
        )
        assert result.status == "completed_unverified", result.error
        assert len(calls) == 2
        journal = ConversationJournal(tmp_path / "logs/recall")
        assert "RECALL_SENTINEL" not in json.dumps(journal.live_snapshot())
    finally:
        store.close()


def test_context_invalidation_survives_replay_and_cannot_restore_old_compaction(
    tmp_path,
):
    journal = ConversationJournal(tmp_path / "run")
    memory = ConversationMemory(journal=journal.append)
    memory.seed(
        [
            {"role": "system", "content": "RETIRED_MEMORY"},
            {"role": "user", "content": "task constraints"},
        ]
    )
    memory.record_note("trusted steering", kind="steering", turn=1)
    memory.record_assistant("RETIRED_MEMORY informed this answer", turn=1)
    memory.invalidate_context(
        [
            {"role": "system", "content": "safe context"},
            {"role": "user", "content": "task constraints"},
        ],
        "withdrawn",
    )
    live = journal.live_snapshot()
    assert "RETIRED_MEMORY" not in json.dumps(live)
    assert "trusted steering" in json.dumps(live)
    restored = ConversationMemory()
    restored.restore(live)
    assert "RETIRED_MEMORY" not in json.dumps(restored.render())
    assert "task constraints" in json.dumps(restored.render())
