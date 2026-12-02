#!/usr/bin/env python3
"""Unit tests for Wave 2 improvements (#6, #7, #8, #9)."""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, "/home/whysooraj/Projects/dev-context")
sys.path.insert(0, "/home/whysooraj/Projects/dev-context/bin")
import dev_context as dc


# ---------------------------------------------------------------------------
# #6 Interactive TUI (dc ui)
# ---------------------------------------------------------------------------

def test_cmd_ui_non_tty_graceful_error(monkeypatch, capsys):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    rc = dc.cmd_ui()
    assert rc == 1
    captured = capsys.readouterr()
    assert "TTY" in captured.err


# ---------------------------------------------------------------------------
# #7 Stale-session auto-expiry & dc prune
# ---------------------------------------------------------------------------

def test_is_session_stale_respects_env(monkeypatch):
    monkeypatch.setenv("DEV_CONTEXT_STALE_DAYS", "3")
    now = time.time()
    old_session = {"last_active_timestamp": now - (4 * 86400)}
    fresh_session = {"last_active_timestamp": now - (1 * 86400)}
    assert dc.is_session_stale(old_session, now=now) is True
    assert dc.is_session_stale(fresh_session, now=now) is False


def test_get_active_context_data_flags_stale(tmp_path, monkeypatch):
    monkeypatch.setenv("DEV_CONTEXT_STALE_DAYS", "5")
    repo = tmp_path / "myrepo"
    repo.mkdir()
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "t@e.com"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "T"], cwd=repo, check=True, capture_output=True)
    (repo / "a.txt").write_text("hi")
    subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "init"], cwd=repo, check=True, capture_output=True)

    session_file = tmp_path / "sessions.json"
    old_ts = time.time() - (10 * 86400)
    dc.save_sessions({
        "projects": {
            str(repo): {
                "project_name": "myrepo",
                "project_path": str(repo),
                "branch": "main",
                "goal": "old goal",
                "last_active_timestamp": old_ts,
            }
        },
        "last_project": str(repo),
    }, file_path=str(session_file))

    ctx = dc.get_active_context_data(
        cwd=str(repo),
        projects_dir=str(tmp_path),
        session_file=str(session_file),
    )
    assert ctx["stale"] is True


def test_print_dashboard_shows_stale_badge(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DEV_CONTEXT_STALE_DAYS", "5")
    repo = tmp_path / "myrepo"
    repo.mkdir()
    session_file = tmp_path / "sessions.json"
    old_ts = time.time() - (10 * 86400)
    dc.save_sessions({
        "projects": {
            str(repo): {
                "project_name": "myrepo",
                "project_path": str(repo),
                "branch": "main",
                "goal": "old goal",
                "last_active_timestamp": old_ts,
            }
        },
        "last_project": str(repo),
    }, file_path=str(session_file))

    monkeypatch.chdir(tmp_path)
    dc.print_dashboard(projects_dir_override=str(tmp_path), session_file=str(session_file))
    out = capsys.readouterr().out
    assert "[STALE]" in out


def test_cmd_prune_removes_only_stale_sessions(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DEV_CONTEXT_STALE_DAYS", "7")
    session_file = tmp_path / "sessions.json"
    now = time.time()
    dc.save_sessions({
        "sessions": [
            {"project_name": "old", "project_path": "/tmp/old", "last_active_timestamp": now - 10 * 86400},
            {"project_name": "fresh", "project_path": "/tmp/fresh", "last_active_timestamp": now - 1 * 86400},
        ]
    }, file_path=str(session_file))

    removed = dc.cmd_prune(file_path=str(session_file))
    assert removed == 1
    data = dc.load_sessions(file_path=str(session_file))
    assert len(data["sessions"]) == 1
    assert data["sessions"][0]["project_name"] == "fresh"


# ---------------------------------------------------------------------------
# #8 Per-project ROADMAP.md discovery + global merge
# ---------------------------------------------------------------------------

def test_merged_local_and_global_roadmap_tasks(tmp_path, monkeypatch):
    projects_dir = tmp_path / "projects"
    projects_dir.mkdir()
    monkeypatch.setenv("DEV_CONTEXT_DIR", str(projects_dir))
    monkeypatch.delenv("DEV_CONTEXT_ROADMAP_FILE", raising=False)

    global_roadmap = projects_dir / "ROADMAP.md"
    global_roadmap.write_text("# Global\n\n## Active Sprint\n- [ ] Global task one\n")

    repo = projects_dir / "app"
    repo.mkdir()
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    local_roadmap = repo / "ROADMAP.md"
    local_roadmap.write_text("# Local\n\n## Active Sprint\n- [ ] Local task one\n")

    ctx = dc.get_active_context_data(cwd=str(repo), projects_dir=str(projects_dir))
    sources = {t["text"]: t["source"] for t in ctx["priority_tasks"]}
    assert sources["Local task one"] == "local"
    assert sources["Global task one"] == "global"


def test_cmd_add_global_vs_local(tmp_path, monkeypatch):
    projects_dir = tmp_path / "projects"
    projects_dir.mkdir()
    monkeypatch.setenv("DEV_CONTEXT_DIR", str(projects_dir))
    monkeypatch.delenv("DEV_CONTEXT_ROADMAP_FILE", raising=False)

    repo = projects_dir / "app"
    repo.mkdir()
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    monkeypatch.chdir(repo)

    dc.cmd_add("Local item", local=True, quiet=True)
    dc.cmd_add("Global item", global_only=True, quiet=True)

    assert "Local item" in (repo / "ROADMAP.md").read_text()
    assert "Global item" in (projects_dir / "ROADMAP.md").read_text()


# ---------------------------------------------------------------------------
# #9 Structured JSON output (--json)
# ---------------------------------------------------------------------------

def test_json_output_commands(tmp_path, monkeypatch, capsys):
    projects_dir = tmp_path / "projects"
    projects_dir.mkdir()
    monkeypatch.setenv("DEV_CONTEXT_DIR", str(projects_dir))
    monkeypatch.delenv("DEV_CONTEXT_ROADMAP_FILE", raising=False)
    roadmap = projects_dir / "ROADMAP.md"
    roadmap.write_text("# Global\n\n## Active Sprint\n- [ ] Sample task\n")

    # list --json
    dc.cmd_list(file_path=str(roadmap), as_json=True)
    list_data = json.loads(capsys.readouterr().out)
    assert len(list_data["tasks"]) == 1
    assert list_data["tasks"][0]["display_text"] == "Sample task"

    # goal --json
    session_file = tmp_path / "sessions.json"
    monkeypatch.chdir(projects_dir)
    dc.cmd_goal(text="Ship Wave 2", file_path=str(session_file), as_json=True)
    goal_data = json.loads(capsys.readouterr().out)
    assert goal_data["goal"] == "Ship Wave 2"

    # dc --json (print_dashboard)
    dc.print_dashboard(projects_dir_override=str(projects_dir), session_file=str(session_file), as_json=True)
    dash_data = json.loads(capsys.readouterr().out)
    assert "priority_tasks" in dash_data
    assert "stale" in dash_data
