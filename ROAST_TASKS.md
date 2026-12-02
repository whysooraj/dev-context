# ROAST_TASKS.md — dev-context audit (roast-ultra)

Overall: 5.5/10. Failing tests for every BUG live in `tests/test_roast_findings.py`
(copied from /tmp/opencode/test_roast_bugs.py). Repro scripts in /tmp/opencode/
(`repro_lock_bypass.py`, `repro_mcp_server_death.py`, `repro_mcp_crash.py`).
All 4 bug tests currently FAIL. Run: `python3 -m pytest tests/test_roast_findings.py -v`

## P0 — data loss / broken installs

- [ ] T1 [BUG] `update_session` ignores `save_sessions()` return -> reports success while
      nothing was persisted. bin/dev-context:1147 (save_sessions returns False at 813-824).
      MCP layer then answers `"success": true`. Agent handoff data silently lost.
      Fix: `if not save_sessions(...): return None` (or raise) and have MCP dispatch map it
      to isError result. Test: `test_update_session_reports_failure_when_save_fails`.

- [ ] T2 [BUG] `session_file_lock` yields UNLOCKED on timeout (bin/dev-context:321-322) and
      on `os.open` failure (308-309). Proven: contender entered critical section while lock
      was held (repro_lock_bypass.py). The 10-thread test passes only because contention
      never reaches the 5s timeout. Fix: raise `TimeoutError` (callers already except around
      save/load), never yield without ownership. Test: `test_session_lock_blocks_on_timeout`.

- [ ] T3 [BUG] pip install is broken. pyproject.toml:32 ships only `dev_context` +
      `dev_context_mcp`, but `dev_context.py:9-13` requires `bin/dev-context` at import.
      Verified in clean venv: `import dev_context` -> FileNotFoundError;
      `dev-context-mcp` answers ping but every `tools/call` crashes.
      Fix: ship `bin/dev-context` as a script (`[project.scripts] dev-context =
      "dev_context:main"` with the shim owning the code) or embed the engine in the
      package; add a smoke test that installs the wheel and runs ping + tools/call.

- [ ] T4 [BUG] Unhandled exception in tool dispatch kills the MCP server mid-session;
      in-flight request never answered, subsequent requests unprocessed.
      dev_context_mcp.py:376-394 (no try/except around `handle_mcp_message`),
      bin/dev-context:1914-2395 (2 try blocks in 480 lines).
      Repro: PermissionError on read-only roadmap dir -> server dies (repro_mcp_server_death.py).
      Fix: wrap dispatch in try/except -> `_rpc_error(req_id, -32603, str(e))`.
      Test: `test_mcp_server_survives_tool_exception`.

- [ ] T5 [BUG] `save_sessions._do_save` leaks `.tmp.*` files when `os.replace` fails
      (bin/dev-context:800-812, no finally). Observed 1209-byte leftover tmp file.
      Fix: reuse `atomic_write_text` (which has cleanup) — see T8.
      Test: `test_save_sessions_leaves_no_tmp_files_on_failure`.

## P1 — robustness / supply chain

- [ ] T6 [SECURITY] install.sh:144-146 downloads executable code from `main` with no
      checksum or tag pin; `|| true` on module downloads -> silent partial install
      (binary without dev_context_mcp.py). Fix: pin to release tag, verify sha256,
      `set -e` hard-fail on every download.

- [ ] T7 [SECURITY] install.sh sed -i rewrites ~/.bashrc / ~/.zshrc with no backup
      (~line 224). Fix: `cp rc rc.bak-dev-context` before sed.

- [ ] T8 [DESIGN] Three divergent atomic-write implementations:
      `atomic_write_text` (357, correct), `save_sessions._do_save` (800, leaks tmp),
      `find_roadmap_file` create path (392-394, non-atomic + unlocked).
      Consolidate on `atomic_write_text`.

- [ ] T9 [LOGIC] `scan_repositories` total_timeout doesn't bound wall time:
      `with ThreadPoolExecutor` exit waits for stragglers (up to per_repo_timeout extra),
      and completed-but-unconsumed futures at TimeoutError are silently dropped.
      bin/dev-context:196-212. Fix: `shutdown(wait=False, cancel_futures=True)` or drain.

- [ ] T10 [LOGIC] `get_git_info` outer `except Exception: return None` (157-176) makes a
      repo with a slow git vanish from the dashboard with no marker. Fix: return
      `{"timed_out": True, ...}` placeholder instead of None.

- [ ] T11 [DESIGN] `save_sessions` silently migrates failed default-path writes to
      `~/.dev-context-sessions.json` (815-821). User inspects session_file, sees stale data.
      Fix: print/log the fallback once, or fail loudly.

## P2 — cleanup

- [ ] T12 [DESIGN] Split 480-line `handle_mcp_tool_call` if/elif into table-driven
      dispatch keyed by tool name (arg validation + handler). 12/12 schemas currently
      match impls — keep it that way with a schema-vs-dispatch parity test.
- [ ] T13 [NIT] `.lock` files never cleaned up (sessions.json.lock etc. accumulate).
- [ ] T14 [NIT] `atomic_write_text` resets target file mode to umask default on replace.
- [ ] T15 [NIT] msvcrt branch locks 1 byte only (bin/dev-context:317) — document or lock
      full length for parity with flock.
- [ ] T16 [NIT] cmd_list project filter uses substring heuristics `(p)` / `[p]` / `#p`
      — false positives on task text containing those tokens.

## Coverage ledger

Audited line-by-line: fs scan + git info (54-235), task id/parsing (223-411),
task cmds + locks + atomic write (278-830), footprint/rel_time (827-938),
update_session (938-1151), export/rpc helpers (1773-1812), MCP dispatch
get_project_context/update_session/mark_task_status + tails (1914-2395 partial),
MCP bridge (2395-2415), main() (2590-2722), dev_context_mcp.py loop + schemas (259-478),
dev_context.py shim (all), install.sh (partial), pyproject/server.json.
Signature-level only: resume/inspect/goal/session paths (1151-1558), 1558-1673,
format_context_markdown, get_active_context_data, print_dashboard, cmd_setup_agent,
remaining 9 MCP tool bodies, wrappers/, docs site, DESIGN.md.
Ran: full pytest (152 passed in 10.75s), concurrency subset, clean-venv pip install test.
Not run: benchmarks/, coverage % (pytest-cov not installed).
