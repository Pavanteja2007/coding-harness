"""Read-only source inventory; missing references are findings, not phase verdicts.

Run with ``python -m scripts.checkout_audit --out logs/<task>/inventory.json``.
This deliberately does not import product code or infer runtime correctness.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path
from typing import Any

PACKAGES = (
    "harness",
    "execution",
    "runtime",
    "cli",
    "shared",
    "memory",
    "mcp_server",
    "evals",
    "extensions",
    "integrations",
    "agent_sdk",
    "acp",
    "dashboard",
    "recipes",
)


def inventory(root: Path) -> dict[str, Any]:
    """Inventory existing Python packages and unresolved local import modules.

    Assumes root is a readable checkout. Conditional/optional imports are
    included as candidates, not reported as proven runtime failures. Contract
    references can be historical; absence alone does not prove a regression.
    """
    counts = {}
    missing: dict[str, list[str]] = {}
    syntax_errors = []
    bom_files = []
    for package in PACKAGES:
        files = sorted((root / package).rglob("*.py"))
        counts[package] = {"python_files": len(files), "lines": 0}
        for path in files:
            if path.read_bytes().startswith(b"\xef\xbb\xbf"):
                bom_files.append(path.relative_to(root).as_posix())
            text = path.read_text(encoding="utf-8-sig")
            counts[package]["lines"] += len(text.splitlines())
            try:
                tree = ast.parse(text, filename=str(path))
            except SyntaxError as exc:
                syntax_errors.append(
                    {
                        "path": path.relative_to(root).as_posix(),
                        "line": exc.lineno,
                        "reason": exc.msg,
                    }
                )
                continue
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif (
                    isinstance(node, ast.ImportFrom) and not node.level and node.module
                ):
                    names = [node.module]
                for name in names:
                    if name.split(".")[0] not in PACKAGES:
                        continue
                    target = root.joinpath(*name.split("."))
                    if (
                        target.with_suffix(".py").is_file()
                        or (target / "__init__.py").is_file()
                    ):
                        continue
                    missing.setdefault(name, []).append(
                        f"{path.relative_to(root).as_posix()}:{node.lineno}"
                    )
    contract = (root / "INTERFACES.md").read_text(encoding="utf-8-sig")
    refs = set(
        re.findall(
            r"\b(?:" + "|".join(PACKAGES) + r"|tests|docs)/[\w/.-]+\.(?:py|md)\b",
            contract,
        )
    )
    return {
        "scope": "static source inventory; not a functional or phase-completion gate",
        "packages": counts,
        "syntax_errors": syntax_errors,
        "utf8_bom_files": bom_files,
        "unresolved_absolute_local_import_modules": dict(sorted(missing.items())),
        "missing_contract_file_references": sorted(
            ref for ref in refs if not (root / ref).is_file()
        ),
    }


def main() -> int:
    """Print the inventory and optionally save it; accepts normal CLI arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    report = inventory(args.root.resolve())
    encoded = json.dumps(report, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
