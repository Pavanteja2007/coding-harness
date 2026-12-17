"""The status inventory must inspect code without executing it or guessing."""

from scripts.checkout_audit import inventory


def test_inventory_reports_missing_modules_without_executing_source(tmp_path):
    package = tmp_path / "harness"
    package.mkdir()
    (package / "__init__.py").write_text(
        "raise RuntimeError('never import')\n", encoding="utf-8"
    )
    (package / "existing.py").write_text("value = 1\n", encoding="utf-8")
    (package / "consumer.py").write_text(
        "from harness.existing import value\n"
        "try:\n    import memory.absent\nexcept ImportError:\n    pass\n",
        encoding="utf-8",
    )
    (tmp_path / "INTERFACES.md").write_text(
        "Historical `harness/old.py`; current `harness/existing.py`.", encoding="utf-8"
    )
    report = inventory(tmp_path)
    assert report["unresolved_absolute_local_import_modules"] == {
        "memory.absent": ["harness/consumer.py:3"]
    }
    assert report["missing_contract_file_references"] == ["harness/old.py"]
    assert report["packages"]["harness"]["python_files"] == 3


def test_inventory_reports_parse_failures_and_bom_separately(tmp_path):
    package = tmp_path / "runtime"
    package.mkdir()
    (package / "broken.py").write_text("def broken(:\n", encoding="utf-8")
    (package / "bom.py").write_text("value = 1\n", encoding="utf-8-sig")
    (tmp_path / "INTERFACES.md").write_text("", encoding="utf-8")
    report = inventory(tmp_path)
    assert len(report["syntax_errors"]) == 1
    assert report["syntax_errors"][0]["path"] == "runtime/broken.py"
    assert report["utf8_bom_files"] == ["runtime/bom.py"]
