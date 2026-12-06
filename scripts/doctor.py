#!/usr/bin/env python3
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def command_version(command, args):
    try:
        result = subprocess.run([command, *args], capture_output=True, text=True, timeout=10)
        return result.returncode == 0, (result.stdout or result.stderr).splitlines()[0]
    except Exception as exc:
        return False, str(exc)


def main():
    checks = {}
    checks["python"] = {"ok": sys.version_info >= (3, 10), "detail": sys.version.split()[0]}
    for module in ("numpy", "PIL", "faster_whisper"):
        try:
            __import__(module)
            checks[f"module:{module}"] = {"ok": True}
        except Exception as exc:
            checks[f"module:{module}"] = {"ok": False, "detail": str(exc)}
    for name, command, args in (
        ("node", "node", ["--version"]),
        ("ffmpeg", os.getenv("FFMPEG_BIN", "ffmpeg"), ["-version"]),
        ("ffprobe", os.getenv("FFPROBE_BIN", "ffprobe"), ["-version"]),
    ):
        ok, detail = command_version(command, args)
        checks[name] = {"ok": ok, "detail": detail}
        if name == "node" and ok:
            major = int(detail.lstrip("v").split(".")[0])
            checks[name]["ok"] = major >= 22
            checks[name]["required"] = ">=22"
    chrome_candidates = [
        os.getenv("CHROME_PATH", ""),
        shutil.which("chrome") or "",
        shutil.which("chromium") or "",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome",
    ]
    chrome = next((p for p in chrome_candidates if p and Path(p).exists()), "")
    checks["chrome"] = {"ok": bool(chrome), "detail": chrome or "Set CHROME_PATH"}
    dashi = Path(os.getenv("DASHI_HOME", str(Path.home() / ".codex" / "skills" / "dashi-animationstyle")))
    renderer = dashi / "pipeline" / "render.mjs"
    checks["dashi"] = {"ok": renderer.exists(), "detail": str(renderer)}
    failed = [name for name, value in checks.items() if not value["ok"]]
    report = {"ok": not failed, "checks": checks, "missing": failed}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
