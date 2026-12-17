"""Real-repository shadow failures stay fixed without removing secret guards."""

import shutil

import pytest

from execution.workspace import Workspace, WorkspaceSecurityError
from harness.retrieval import search_repo


def test_computed_auth_reference_does_not_block_unrelated_source_edit(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    source = (
        "# unicode: café\nuser, password = request.auth or (None, None)\nvalue = 1\n"
    )
    (repo / "app.py").write_text(source, encoding="utf-8")
    workspace = Workspace(repo, tmp_path / "state")
    try:
        workspace.apply_exact_edit("app.py", "value = 1", "value = 2")
        assert (repo / "app.py").read_text(encoding="utf-8") == source.replace("1", "2")
        workspace.write_file("new.py", "password = request.auth\n")
        assert (repo / "new.py").read_text(
            encoding="utf-8"
        ) == "password = request.auth\n"
    finally:
        workspace.close()


@pytest.mark.parametrize(
    "path,source",
    [
        ("app.py", 'password = "a-long-credential-value"\nvalue = 1\n'),
        ("app.py", 'config = "password=averylongpassword"\nvalue = 1\n'),
        ("app.py", "# password=averylongpassword\nvalue = 1\n"),
        ("app.py", 'key = "sk-0123456789abcdef0123456789"\nvalue = 1\n'),
        ("app.py", 'uri = "https://user:pass@example.invalid"\nvalue = 1\n'),
        ("app.py", "password = request.auth\ninvalid Python !\nvalue = 1\n"),
        ("app.txt", "password = request.auth\nvalue = 1\n"),
    ],
)
def test_literal_comment_invalid_source_and_config_guards_remain(
    tmp_path, path, source
):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / path).write_text(source, encoding="utf-8")
    workspace = Workspace(repo, tmp_path / "state")
    try:
        with pytest.raises(WorkspaceSecurityError, match="secret-like"):
            workspace.apply_exact_edit(path, "value = 1", "value = 2")
        assert (repo / path).read_text(encoding="utf-8") == source
        with pytest.raises(WorkspaceSecurityError, match="secret-like"):
            workspace.write_file(
                "copy" + (".py" if path.endswith(".py") else ".txt"), source
            )
    finally:
        workspace.close()


def test_real_ripgrep_match_is_decoded_and_rendered(tmp_path):
    if not shutil.which("rg"):
        pytest.skip("real ripgrep is unavailable")
    (tmp_path / "app.py").write_text("needle = 42\n", encoding="utf-8")
    outcome = search_repo(str(tmp_path), "NEEDLE", path="app.py", glob="*.py")
    assert outcome.ok
    assert outcome.engine == "ripgrep"
    assert outcome.files_scanned == 1
    assert "app.py:1:" in outcome.render()
    assert "needle = 42" in outcome.render()
