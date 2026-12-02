"""
dev_context module: Exposes functions from bin/dev-context for programmatic and test usage.
"""

import sys
import importlib.util
from importlib.machinery import SourceFileLoader
from pathlib import Path

_bin_path = Path(__file__).resolve().parent / "bin" / "dev-context"
if not _bin_path.is_file():
    _bin_path = Path(__file__).resolve().parent / "dev-context"
if not _bin_path.is_file():
    _bin_path = Path(sys.executable).resolve().parent / "dev-context"
if not _bin_path.is_file():
    import shutil
    _which = shutil.which("dev-context")
    if _which:
        _bin_path = Path(_which)
_loader = SourceFileLoader("dev_context_bin", str(_bin_path))
_spec = importlib.util.spec_from_loader("dev_context_bin", _loader)
_mod = importlib.util.module_from_spec(_spec)
sys.modules["dev_context_bin"] = _mod
_loader.exec_module(_mod)

# Expose symbols
for _k, _v in _mod.__dict__.items():
    if not _k.startswith("_"):
        globals()[_k] = _v

# Re-export canonical MCP definitions from dev_context_mcp.py
from dev_context_mcp import MCP_TOOLS, handle_mcp_message, run_mcp_server  # noqa: E402,F401
