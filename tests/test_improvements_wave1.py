import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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


class TestImprovementsWave1(unittest.TestCase):
    def test_scan_repositories_caches_clean_repos(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            with patch.dict(os.environ, {"HOME": str(tmp_path)}):
                projects_dir = tmp_path / "Projects"
                repo_dir = projects_dir / "alpha"
                _init_git_repo(str(repo_dir))

                results1 = dc.scan_repositories(str(projects_dir))
                self.assertEqual(len(results1), 1)
                self.assertEqual(results1[0][0], "alpha")

                cache_file = tmp_path / ".cache" / "dev-context" / "repo_cache.json"
                self.assertTrue(cache_file.exists())
                cache_data = json.loads(cache_file.read_text(encoding="utf-8"))
                self.assertIn(str(repo_dir), cache_data)

                with patch.object(dc, "get_git_info", side_effect=AssertionError("should not call get_git_info")) as mock_git:
                    results2 = dc.scan_repositories(str(projects_dir))
                    self.assertEqual(len(results2), 1)
                    self.assertEqual(results2[0][0], "alpha")
                    mock_git.assert_not_called()

    def test_find_repo_root_guards_home_git(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            home_dir = tmp_path / "home"
            _init_git_repo(str(home_dir))
            with patch.dict(os.environ, {"HOME": str(home_dir)}):
                self.assertIsNone(dc.find_repo_root(str(home_dir)))
                sub_dir = home_dir / "notes"
                sub_dir.mkdir()
                self.assertIsNone(dc.find_repo_root(str(sub_dir)))

    def test_auto_link_commits_to_focus_queue(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            with patch.dict(os.environ, {"HOME": str(tmp_path)}):
                repo_dir = tmp_path / "repo"
                _init_git_repo(str(repo_dir))

                roadmap = repo_dir / "ROADMAP.md"
                roadmap.write_text("# Roadmap\n\n## Active Sprint\n- [ ] Implement feature X <!-- id:a1b2 -->\n- [ ] Unlinked task <!-- id:c3d4 -->\n", encoding="utf-8")
                subprocess.run(["git", "add", "ROADMAP.md"], cwd=str(repo_dir), check=True)
                subprocess.run(["git", "commit", "-m", "feat: [a1b2] Implement feature X"], cwd=str(repo_dir), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

                links = dc.get_recent_commit_task_links(str(repo_dir))
                self.assertIn("a1b2", links)
                self.assertNotIn("c3d4", links)

                data = dc.get_active_context_data(
                    cwd=str(repo_dir),
                    local_only=True,
                    projects_dir=str(tmp_path / "empty_projects"),
                    roadmap_file=str(roadmap),
                )
                tasks_by_id = {t["id"]: t for t in data["priority_tasks"]}
                self.assertIn("linked_commit", tasks_by_id["a1b2"])
                self.assertEqual(tasks_by_id["a1b2"]["linked_commit"]["hash"], links["a1b2"]["hash"])
                self.assertNotIn("linked_commit", tasks_by_id["c3d4"])

    def test_dirty_counts_breakdown_and_ignore_untracked(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            with patch.dict(os.environ, {"HOME": str(tmp_path)}):
                projects_dir = tmp_path / "Projects"

                mod_repo = projects_dir / "mod_repo"
                _init_git_repo(str(mod_repo))
                (mod_repo / "README.md").write_text("modified\n", encoding="utf-8")
                (mod_repo / "untracked.txt").write_text("new\n", encoding="utf-8")

                untracked_repo = projects_dir / "untracked_only"
                _init_git_repo(str(untracked_repo))
                (untracked_repo / "temp.txt").write_text("untracked\n", encoding="utf-8")

                info = dc.get_git_info(str(mod_repo))
                self.assertEqual(info["modified_count"], 1)
                self.assertEqual(info["untracked_count"], 1)
                self.assertEqual(info["dirty_count"], 2)
                self.assertEqual(dc.format_dirty_counts(info), "1M 1?")

                prev_cwd = os.getcwd()
                try:
                    os.chdir(tmp_path)
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        dc.print_dashboard(projects_dir_override=str(projects_dir), ignore_untracked=False)
                    out_all = buf.getvalue()
                    self.assertIn("mod_repo", out_all)
                    self.assertIn("untracked_only", out_all)
                    self.assertIn("1M 1?", out_all)

                    buf2 = io.StringIO()
                    with contextlib.redirect_stdout(buf2):
                        dc.print_dashboard(projects_dir_override=str(projects_dir), ignore_untracked=True)
                    out_filtered = buf2.getvalue()
                    self.assertIn("mod_repo", out_filtered)
                    self.assertNotIn("untracked_only", out_filtered)
                finally:
                    os.chdir(prev_cwd)


if __name__ == "__main__":
    unittest.main()
