"""Bootstrap OpenCode (default helper) — install if missing, then Connect Helper.

Explicit operator action (ork bootstrap / ork connect --install).
Never silent: Detected ≠ Selected still holds until this command runs.
Does not import Runtime.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from orkestrator.helpers import connect_helper


def opencode_which() -> str | None:
    return shutil.which("opencode")


def _run(cmd: list[str], *, timeout: float = 300.0) -> tuple[int, str, str]:
    try:
        p = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,
        )
        return p.returncode, p.stdout or "", p.stderr or ""
    except FileNotFoundError:
        return 127, "", f"command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "", "install timed out"


def install_opencode() -> tuple[bool, str]:
    """Try platform installers in order. Returns (ok, log)."""
    if opencode_which():
        return True, f"OpenCode already on PATH: {opencode_which()}"

    attempts: list[str] = []
    # Windows: Scoop, then npm, then Chocolatey
    if os.name == "nt":
        for label, cmd in (
            ("scoop", ["scoop", "install", "opencode"]),
            ("npm", ["npm", "install", "-g", "opencode-ai"]),
            ("choco", ["choco", "install", "opencode", "-y"]),
        ):
            if shutil.which(cmd[0]) is None:
                attempts.append(f"skip {label}: not on PATH")
                continue
            code, out, err = _run(cmd)
            attempts.append(f"{label} exit={code}\n{out}\n{err}".strip())
            if code == 0 and opencode_which():
                return True, "\n".join(attempts)
        return False, "\n".join(attempts) + (
            "\n\nCould not install OpenCode automatically.\n"
            "Install manually, then re-run: ork bootstrap\n"
            "  scoop install opencode\n"
            "  npm install -g opencode-ai\n"
            "  choco install opencode\n"
        )

    # macOS / Linux: brew, npm, official script
    if shutil.which("brew"):
        code, out, err = _run(["brew", "install", "anomalyco/tap/opencode"])
        attempts.append(f"brew exit={code}\n{out}\n{err}".strip())
        if code == 0 and opencode_which():
            return True, "\n".join(attempts)

    if shutil.which("npm"):
        code, out, err = _run(["npm", "install", "-g", "opencode-ai"])
        attempts.append(f"npm exit={code}\n{out}\n{err}".strip())
        if code == 0 and opencode_which():
            return True, "\n".join(attempts)

    if shutil.which("curl") and shutil.which("bash"):
        # Official installer (macOS/Linux/WSL)
        code, out, err = _run(
            ["bash", "-lc", "curl -fsSL https://opencode.ai/install | bash"]
        )
        attempts.append(f"curl|bash exit={code}\n{out}\n{err}".strip())
        if code == 0 and opencode_which():
            return True, "\n".join(attempts)

    return False, "\n".join(attempts) + (
        "\n\nCould not install OpenCode automatically.\n"
        "Install manually, then re-run: ork bootstrap\n"
        "  curl -fsSL https://opencode.ai/install | bash\n"
        "  brew install anomalyco/tap/opencode\n"
        "  npm install -g opencode-ai\n"
    )


def bootstrap_opencode(workspace: Path) -> tuple[int, str]:
    """Install OpenCode if needed, then Connect Helper (Supported pair)."""
    lines: list[str] = []
    path = opencode_which()
    if path:
        lines.append(f"OpenCode found: {path}")
    else:
        lines.append("OpenCode not on PATH — installing…")
        ok, log = install_opencode()
        lines.append(log)
        if not ok:
            lines.append("Bootstrap failed: OpenCode still not on PATH.")
            return 2, "\n".join(lines)
        path = opencode_which()
        lines.append(f"OpenCode installed: {path}")

    sel = connect_helper(workspace, "opencode")
    lines.append(sel.label())
    lines.append("Bound for this workspace (Detected != selected until bootstrap/connect).")
    lines.append('Next: ork tui   or   ork run "Your request"')
    return 0, "\n".join(lines)
