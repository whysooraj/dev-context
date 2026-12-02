import importlib.machinery
import importlib.util
import json
import os
import subprocess
from unittest.mock import patch

import pytest

BIN_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "bin", "dev-context"))
loader = importlib.machinery.SourceFileLoader("dev_context", BIN_PATH)
spec = importlib.util.spec_from_loader("dev_context", loader)
dc = importlib.util.module_from_spec(spec)
loader.exec_module(dc)


def _init_git_repo(path):
    os.makedirs(path, exist_ok=True)
    subprocess.run(["git", "init"], cwd=path, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=path, check=True)
    subprocess.run(["git", "config", "user.name", "Test User"], cwd=path, check=True)
    readme = os.path.join(path, "README.md")
    with open(readme, "w", encoding="utf-8") as f:
        f.write("init\n")
    subprocess.run(["git", "add", "README.md"], cwd=path, check=True)
    subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=path, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def test_scan_repositories_caches_clean_repos(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    projects_dir = tmp_path / "Projects"
    repo_dir = projects_dir / "alpha"
    _init_git_repo(str(repo_dir))

    # First scan populates cache
    results1 = dc.scan_repositories(str(projects_dir))
    assert len(results1) == 1
    assert results1[0][0] == "alpha"

    cache_file = tmp_path / ".cache" / "dev-context" / "repo_cache.json"
    assert cache_file.exists()
    cache_data = json.loads(cache_file.read_text(encoding="utf-8"))
    assert str(repo_dir) in cache_data

    # Second scan should use cache without calling get_git_info
    with patch.object(dc, "get_git_info", side_effect=AssertionError("should not call get_git_info")) as mock_git:
        results2 = dc.scan_repositories(str(projects_dir))
        assert len(results2) == 1
        assert results2[0][0] == "alpha"
        mock_git.assert_not_called()


def test_find_repo_root_guards_home_git(tmp_path, monkeypatch):
    home_dir = tmp_path / "home"
    _init_git_repo(str(home_dir))
    monkeypatch.setenv("HOME", str(home_dir))

    assert dc.find_repo_root(str(home_dir)) is None

    sub_dir = home_dir / "notes"
    sub_dir.mkdir()
    assert dc.find_repo_root(str(sub_dir)) is None


def test_auto_link_commits_to_focus_queue(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    repo_dir = tmp_path / "repo"
    _init_git_repo(str(repo_dir))

    roadmap = repo_dir / "ROADMAP.md"
    roadmap.write_text("# Roadmap\n\n## Active Sprint\n- [ ] Implement feature X <!-- id:a1b2 -->\n- [ ] Unlinked task <!-- id:c3d4 -->\n", encoding="utf-8")
    subprocess.run(["git", "add", "ROADMAP.md"], cwd=str(repo_dir), check=True)
    subprocess.run(["git", "commit", "-m", "feat: [a1b2] Implement feature X"], cwd=str(repo_dir), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    links = dc.get_recent_commit_task_links(str(repo_dir))
    assert "a1b2" in links
    assert "c3d4" not in links

    data = dc.get_active_context_data(
        cwd=str(repo_dir),
        local_only=True,
        projects_dir=str(tmp_path / "empty_projects"),
        roadmap_file=str(roadmap),
    )
    tasks_by_id = {t["id"]: t for t in data["priority_tasks"]}
    assert "linked_commit" in tasks_by_id["a1b2"]
    assert tasks_by_id["a1b2"]["linked_commit"]["hash"] == links["a1b2"]["hash"]
    assert "linked_commit" not in tasks_by_id["c3d4"]


def test_dirty_counts_breakdown_and_ignore_untracked(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("HOME", str(tmp_path))
    projects_dir = tmp_path / "Projects"

    mod_repo = projects_dir / "mod_repo"
    _init_git_repo(str(mod_repo))
    (mod_repo / "README.md").write_text("modified\n", encoding="utf-8")
    (mod_repo / "untracked.txt").write_text("new\n", encoding="utf-8")

    untracked_repo = projects_dir / "untracked_only"
    _init_git_repo(str(untracked_repo))
    (untracked_repo / "temp.txt").write_text("untracked\n", encoding="utf-8")

    info = dc.get_git_info(str(mod_repo))
    assert info["modified_count"] == 1
    assert info["untracked_count"] == 1
    assert info["dirty_count"] == 2
    assert dc.format_dirty_counts(info) == "1M 1?"

    monkeypatch.chdir(tmp_path)
    dc.print_dashboard(projects_dir_override=str(projects_dir), ignore_untracked=False)
    out_all = capsys.readouterr().out
    assert "mod_repo" in out_all
    assert "untracked_only" in out_all
    assert "1M 1?" in out_all

    dc.print_dashboard(projects_dir_override=str(projects_dir), ignore_untracked=True)
    out_filtered = capsys.readouterr().out
    assert "mod_repo" in out_filtered
    assert "untracked_only" not in out_filtered
