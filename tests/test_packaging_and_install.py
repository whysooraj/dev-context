import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_pip_install_smoke():
    """Verify pip install . in a clean venv supports import dev_context, dev-context --help, and dev-context-mcp ping."""
    with tempfile.TemporaryDirectory() as tmp:
        venv_dir = Path(tmp) / "venv"
        subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
        bin_dir = venv_dir / "bin"
        pip_bin = bin_dir / "pip"
        py_bin = bin_dir / "python"

        subprocess.run(
            [str(pip_bin), "install", "-q", str(ROOT)],
            check=True,
        )

        # 1. import dev_context
        imp = subprocess.run(
            [str(py_bin), "-c", "import dev_context; assert hasattr(dev_context, 'run_mcp_server')"],
            capture_output=True,
            text=True,
            check=True,
        )
        assert imp.returncode == 0

        # 2. dev-context --help
        cli = subprocess.run(
            [str(bin_dir / "dev-context"), "--help"],
            capture_output=True,
            text=True,
            check=True,
        )
        assert cli.returncode == 0

        # 3. dev-context-mcp ping
        mcp = subprocess.run(
            [str(bin_dir / "dev-context-mcp")],
            input=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping"}) + "\n",
            capture_output=True,
            text=True,
            check=True,
        )
        resp = json.loads(mcp.stdout.strip().splitlines()[-1])
        assert resp == {"jsonrpc": "2.0", "id": 1, "result": {}}


def test_install_sh_security_and_syntax():
    """Verify install.sh passes bash -n, pins DEV_CONTEXT_VERSION, fails loudly on curl, and backs up rc files."""
    install_sh = ROOT / "install.sh"
    subprocess.run(["bash", "-n", str(install_sh)], check=True)

    text = install_sh.read_text(encoding="utf-8")
    assert "DEV_CONTEXT_VERSION=" in text
    assert "/main/dev_context_mcp.py" not in text
    assert "/main/dev_context.py" not in text
    assert "|| true" not in "\n".join(line for line in text.splitlines() if "curl " in line)
    assert ".bak-dev-context" in text
