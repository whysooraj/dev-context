#!/usr/bin/env python3
"""Failing tests for roast-ultra findings. Run: python3 -m pytest test_roast_bugs.py -v"""
import io, json, os, sys, tempfile
sys.path.insert(0, "/home/whysooraj/Projects/dev-context")
sys.path.insert(0, "/home/whysooraj/Projects/dev-context/bin")
import dev_context as dc


def test_update_session_reports_failure_when_save_fails():
    """BUG: update_session ignores save_sessions() return -> reports success despite write failure."""
    tmp = tempfile.mkdtemp()
    session_file = os.path.join(tmp, "sessions.json")
    os.makedirs(session_file)  # dir -> os.replace() will fail

    entry = dc.update_session(tmp, objective="x", file_path=session_file)
    assert entry is None or not os.path.isdir(session_file), (
        "update_session returned a session entry even though nothing was persisted "
        "(MCP layer reports success:true)"
    )


def test_save_sessions_leaves_no_tmp_files_on_failure():
    """BUG: save_sessions._do_save has no finally cleanup -> leftover .tmp.* files."""
    tmp = tempfile.mkdtemp()
    target = os.path.join(tmp, "s.json")
    os.makedirs(target)  # force os.replace failure
    ok = dc.save_sessions({"projects": {}}, file_path=target)
    leftovers = [f for f in os.listdir(tmp) if ".tmp." in f]
    assert ok is False
    assert leftovers == [], f"leftover tmp files: {leftovers}"


def test_session_lock_blocks_on_timeout():
    """BUG: session_file_lock yields UNLOCKED after timeout -> mutual exclusion bypass."""
    import threading
    lock = os.path.join(tempfile.mkdtemp(), "x.lock")
    acquired, release, entered = threading.Event(), threading.Event(), []

    def holder():
        with dc.session_file_lock(lock, timeout=5.0):
            acquired.set()
            release.wait(3)

    t = threading.Thread(target=holder); t.start()
    assert acquired.wait(2)

    def contender():
        with dc.session_file_lock(lock, timeout=0.1):
            entered.append(True)

    c = threading.Thread(target=contender); c.start(); c.join(2)
    release.set(); t.join(2)
    assert not entered, "lock contender entered critical section while lock was held"


def test_mcp_server_survives_tool_exception():
    """BUG: exception in dispatch escapes run_mcp_server -> server dies, request unanswered."""
    import stat
    tmp = tempfile.mkdtemp()
    ro = os.path.join(tmp, "ro"); os.makedirs(ro)
    roadmap = os.path.join(ro, "ROADMAP.md")
    with open(roadmap, "w") as f:
        f.write("# R\n\n## Active Sprint\n\n- [ ] t <!-- id:aaaa -->\n")
    os.chmod(ro, stat.S_IRUSR | stat.S_IXUSR)

    inp = io.StringIO("\n".join([
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
            "name": "mark_task_status", "arguments": {"id": "aaaa", "status": "done"}}}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "ping"}),
    ]) + "\n")
    out = io.StringIO()
    try:
        dc.run_mcp_server(input_stream=inp, output_stream=out, roadmap_file=roadmap, cwd=tmp)
        ids = [json.loads(l)["id"] for l in out.getvalue().strip().splitlines()]
        assert 2 in ids, f"server stopped early; answered only {ids}"
    finally:
        os.chmod(ro, stat.S_IRWXU)

def test_mcp_schema_dispatch_parity():
    """T12: MCP_TOOLS schema names must match MCP_TOOL_HANDLERS dispatch keys."""
    import sys
    bin_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin")
    if bin_dir not in sys.path:
        sys.path.insert(0, bin_dir)
    import dev_context_mcp as mcp
    schema_names = {t["name"] for t in mcp.MCP_TOOLS}
    dispatch_names = set(dc.MCP_TOOL_HANDLERS.keys())
    assert schema_names == dispatch_names


def test_atomic_write_preserves_existing_mode(tmp_path):
    """T14: atomic_write_text preserves existing file permissions."""
    target = str(tmp_path / "script.sh")
    with open(target, "w", encoding="utf-8") as f:
        f.write("old")
    os.chmod(target, 0o750)
    dc.atomic_write_text(target, "new")
    assert (os.stat(target).st_mode & 0o7777) == 0o750


def test_cmd_list_project_filter_avoids_substring_false_positives(tmp_path):
    """T16: cmd_list project filter matches exact tag boundaries, not substrings."""
    roadmap = tmp_path / "ROADMAP.md"
    roadmap.write_text(
        "- [ ] [e101] (app) Exact paren match\n"
        "- [ ] [e102] #app-v2 Substring hash should not match\n"
        "- [ ] [e103] foo(app)bar Substring paren should not match\n"
        "- [ ] [e104] [app] Exact bracket match\n",
        encoding="utf-8",
    )
    tasks = dc.cmd_list(project="app", file_path=str(roadmap))
    texts = [t["text"] for t in tasks]
    assert len(texts) == 2
    assert any("Exact paren match" in t for t in texts)
    assert any("Exact bracket match" in t for t in texts)
