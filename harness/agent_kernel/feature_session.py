"""Run one sealed feature through daily editing and independent verification."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Mapping

from execution.independent_evidence import detect_tampering, load_held_out_suite
from execution.verification_gate import GATE_INDEPENDENT
from execution.workspace import canonical_repo_root
from harness.deps import get_verify
from memory.feature_ledger_store import EvidenceRecord, LedgerStore
from shared.instance_guard import ConcurrentInstanceError, repository_instance_lock
from shared.verification import completion_from_verification, normalize_verification

from .events import RunEventJournal
from .kernel import SessionController, capability_receipt


def run_feature_session(
    repo_path: str,
    *,
    ledger_root: str,
    ledger_fingerprint: str,
    held_out_root: str,
    held_out_fingerprint: str,
    feature_id: str,
    session_id: str,
    log_root: Path | str,
    config: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Run an operator-selected feature with a sealed ledger and external oracle.

    The operator supplies the fingerprints recorded before editing. The daily
    engine receives the sealed feature description and tool restrictions. The
    host runs Docker verification and records the transition after that engine
    ends. An interrupted session can re-enter its existing claim.
    """
    if not all(
        (
            repo_path,
            ledger_root,
            held_out_root,
            ledger_fingerprint,
            held_out_fingerprint,
            feature_id,
            session_id,
        )
    ):
        return _blocked(
            "Feature, session, and both pre-recorded fingerprints are required."
        )
    repo = canonical_repo_root(repo_path).resolve()
    ledger_path = Path(ledger_root).expanduser().resolve()
    oracle_path = Path(held_out_root).expanduser().resolve()
    if not oracle_path.is_dir():
        return _blocked("The held-out suite directory does not exist.")
    if any(
        path == repo or path.is_relative_to(repo) for path in (ledger_path, oracle_path)
    ):
        return _blocked(
            "The ledger and held-out suite must be outside the editing workspace."
        )
    store = LedgerStore(ledger_path)
    try:
        with (
            repository_instance_lock(
                repo, owner="feature-session", session_id=session_id
            ),
            repository_instance_lock(
                ledger_path, owner="feature-session-ledger", session_id=session_id
            ),
        ):
            packet = _run_locked(
                repo,
                store,
                ledger_fingerprint,
                oracle_path,
                held_out_fingerprint,
                feature_id,
                session_id,
                log_root,
                dict(config or {}),
            )
            run = packet.get("run") or {}
            if run.get("trace_path"):
                journal = RunEventJournal(
                    run["trace_path"], run_id=run["run_id"], session_id=session_id
                )
                journal.append(
                    "feature_session_finished",
                    {
                        "feature_id": feature_id,
                        **{key: value for key, value in packet.items() if key != "run"},
                    },
                )
            return packet
    except ConcurrentInstanceError as exc:
        return _blocked(str(exc))


def _run_locked(
    repo: Path,
    store: LedgerStore,
    fingerprint: str,
    oracle: Path,
    oracle_fingerprint: str,
    feature_id: str,
    session_id: str,
    log_root: Path | str,
    config: dict[str, Any],
) -> dict[str, Any]:
    guard = store.guard(expected_fingerprint=fingerprint)
    if not guard.ok:
        return _blocked(
            "The feature ledger failed its integrity check.", integrity=guard.to_dict()
        )
    try:
        suite = load_held_out_suite(str(oracle))
        oracle_integrity = detect_tampering(
            suite, expected_fingerprint=oracle_fingerprint
        )
    except (OSError, ValueError) as exc:
        return _blocked(f"The held-out suite could not be read: {exc}")
    if not oracle_integrity.ok:
        return _blocked(
            "The held-out suite failed its integrity check.",
            oracle_integrity=oracle_integrity.to_dict(),
        )
    document = store.document() or {}
    feature = next(
        (item for item in document.get("features", ()) if item["id"] == feature_id),
        None,
    )
    if feature is None:
        return _blocked("The requested feature is absent from the sealed ledger.")
    verification = feature.get("verification") or {}
    command = str(verification.get("command") or "")
    if verification.get("method") != "command" or not command:
        return _blocked("This feature requires a sealed command verification method.")
    claims = {
        row.get("feature_id")
        for row in store.history()
        if row.get("actor") == session_id
    }
    if claims and claims != {feature_id}:
        return _blocked("This session already claimed a different feature.")
    if not claims:
        claim = store.apply_status(
            feature_id,
            feature["status"],
            actor=session_id,
            reason="Operator selected this feature for the coding session.",
        )
        if not claim.ok:
            return _blocked(
                "The feature could not be claimed.", transition=claim.to_dict()
            )

    withheld = capability_receipt("daily", config)["withheld"]
    isolation = "External evidence is sealed for this feature session."
    for capability in (
        "shell",
        "verify",
        "network",
        "mcp",
        "memory",
        "subagent",
        "unclassified",
    ):
        withheld[capability] = isolation
    config.update(
        capability_withheld=withheld,
        target_test=None,
        test_command=None,
        verification_policy={},
        agent_strategy="daily",
        skills_enabled=False,
    )
    controller = SessionController(
        str(repo), config=config, log_root=log_root, session_id=session_id
    )
    completed = [
        item["id"] for item in document["features"] if item["status"] == "passing"
    ]
    request = f"Project requirements: {document['request']}\nAssigned feature: {feature['description']}"
    if completed:
        request += "\nPreviously verified features: " + ", ".join(completed)
    result = controller.run_turn(request)
    packet: dict[str, Any] = {"status": result.status, "run": result.to_dict()}
    if result.status != "completed_unverified":
        return packet

    reports: list[dict[str, Any]] = []
    try:
        result_evidence = get_verify()(
            str(repo),
            None,
            test_command=command,
            verify_timeout_s=int(verification.get("timeout_s") or 300),
            reports=reports,
            intelligence_config={
                "verification_held_out_root": str(oracle),
                "verification_held_out_fingerprint": oracle_fingerprint,
                "verification_run_id": result.run_id,
            },
        )
        evidence = normalize_verification(result_evidence)
    except Exception as exc:
        evidence = {"error": f"Feature verifier failed: {exc}"}
    independent = next(
        (row for row in reports if row.get("gate") == GATE_INDEPENDENT), {}
    )
    if independent.get("passed") is not True:
        evidence["error"] = str(
            evidence.get("error") or "Independent verification did not pass."
        )
    packet["verification"] = evidence
    packet["independent"] = independent
    packet["status"] = completion_from_verification(evidence)
    if packet["status"] == "failed":
        return packet
    guard = store.guard(expected_fingerprint=fingerprint)
    if not guard.ok:
        return {**packet, "status": "failed", "integrity": guard.to_dict()}
    output = str(evidence.get("raw") or "")
    digest, refusal = store.record_evidence(
        EvidenceRecord(
            feature_id=feature_id,
            outcome="pass",
            command=command,
            exit_code=0,
            output_digest=hashlib.sha256(output.encode("utf-8")).hexdigest(),
            output_chars=len(output),
            session=session_id,
            accept_suite_root=str(oracle),
            accept_suite_fingerprint=oracle_fingerprint,
            notes=f"Daily run {result.run_id}",
        )
    )
    if refusal is not None:
        return {**packet, "status": "failed", "error": refusal.render()}
    transition = store.apply_status(
        feature_id,
        "passing",
        actor=session_id,
        reason="Docker and the held-out acceptance checks passed.",
        evidence_digest=digest,
    )
    packet["transition"] = transition.to_dict()
    if not transition.ok:
        packet["status"] = "failed"
    return packet


def _blocked(reason: str, **evidence: Any) -> dict[str, Any]:
    return {"status": "blocked", "error": reason, **evidence}
