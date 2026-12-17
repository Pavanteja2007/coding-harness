"""Read-time exclusion of stale evidence and historical completion claims."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping

from shared.security import safe_path, safe_relative_path

MAX_SOURCE_BYTES = 1_000_000
MAX_SOURCE_PATHS = 32
_COMPLETION_CLAIM = re.compile(
    r"file[-_]already[-_]fixed|\b(?:already|now)\s+(?:fixed|implemented|complete|working)\b|"
    r"\b(?:all\s+)?tests?\s+(?:(?:are|is|now)\s+)?(?:pass(?:ed|ing)?|green)\b",
    re.IGNORECASE,
)


def _field(row: Any, name: str, default: Any = None) -> Any:
    return (
        row.get(name, default)
        if isinstance(row, Mapping)
        else getattr(row, name, default)
    )


@dataclass(frozen=True)
class MemoryEligibility:
    """An eligibility decision with a payload-free audit reason."""

    eligible: bool
    reason: str = ""


def capture_source_hashes(
    repo_path: str, paths: Iterable[str], *, max_file_bytes: int = MAX_SOURCE_BYTES
) -> dict[str, str]:
    """Hash contained regular source files; reject incomplete/unsafe anchor sets.

    Paths must be repository-relative and non-secret. No file bytes are returned.
    """
    requested = tuple(dict.fromkeys(str(path) for path in paths))
    if len(requested) > MAX_SOURCE_PATHS:
        raise ValueError("too many memory source anchors")
    result: dict[str, str] = {}
    for item in requested:
        relative = safe_relative_path(item)
        path = safe_path(repo_path, relative, must_exist=True)
        parts = Path(relative).parts
        if (
            path is None
            or not path.is_file()
            or any(part.lower().startswith((".env", ".git", ".ssh")) for part in parts)
            or path.suffix.lower() in {".pem", ".key", ".p12"}
        ):
            raise ValueError("unsafe or missing memory source anchor")
        with path.open("rb") as stream:
            data = stream.read(max(0, int(max_file_bytes)) + 1)
        if len(data) > max(0, int(max_file_bytes)):
            raise ValueError("memory source anchor exceeds byte bound")
        result[relative] = hashlib.sha256(data).hexdigest()
    return result


def assess_memory(
    row: Any, repo_path: str | None = None, *, max_file_bytes: int = MAX_SOURCE_BYTES
) -> MemoryEligibility:
    """Decide whether a stored row may inform a new model request.

    Exclusion is reversible and leaves the stored row available to human audit.
    Ordinary preferences/conventions remain usable without code anchors.
    """
    metadata = _field(row, "metadata", {}) or {}
    provenance = _field(row, "provenance", {}) or {}
    for values in (metadata, provenance):
        if not isinstance(values, Mapping):
            return MemoryEligibility(False, "malformed memory metadata")
        if any(
            values.get(key)
            for key in ("stale", "retracted", "invalidated", "superseded")
        ):
            return MemoryEligibility(False, "memory marked stale or retracted")
        if values.get("claim"):
            return MemoryEligibility(
                False, "outcome claims require fresh task verification"
            )
    if _COMPLETION_CLAIM.search(str(_field(row, "text", ""))):
        return MemoryEligibility(
            False, "completion claims require fresh task verification"
        )
    anchors = metadata.get("source_hashes", provenance.get("source_hashes", {}))
    if not isinstance(anchors, Mapping):
        return MemoryEligibility(False, "malformed memory source anchors")
    if anchors:
        repo = repo_path or _field(row, "repo_path", "")
        if not repo:
            return MemoryEligibility(False, "memory source repository unavailable")
        try:
            current = capture_source_hashes(
                str(repo), anchors, max_file_bytes=max_file_bytes
            )
        except (OSError, ValueError, RuntimeError):
            return MemoryEligibility(False, "memory source anchor unavailable")
        if current != dict(anchors):
            return MemoryEligibility(False, "memory source bytes changed")
    return MemoryEligibility(True)
