import asyncio
import hashlib
import os
import sys
import time
import traceback
import urllib.request
import json

GITHUB_REPO = os.getenv("GITHUB_REPO", "Itzcriminal83/V2")
GITHUB_TOKEN = os.getenv("GH_AUTOFIX_TOKEN", "")

# Ek hi error ko baar-baar report karne se rokne ke liye (15 min cooldown)
_REPORTED_HASHES: dict[str, float] = {}
COOLDOWN_SECONDS = 900


def _should_report(error_signature: str) -> bool:
    now = time.time()
    last_time = _REPORTED_HASHES.get(error_signature, 0)
    if now - last_time < COOLDOWN_SECONDS:
        return False
    _REPORTED_HASHES[error_signature] = now
    return True


def report_crash_to_github(exc_type, exc_value, exc_tb, context: str = "Unhandled Crash") -> None:
    """Synchronous GitHub Issue creator (crash ke waqt event loop band hone par bhi kaam karta hai)."""
    if not GITHUB_TOKEN:
        return

    # KeyboardInterrupt ya normal exit ko ignore karein
    if issubclass(exc_type, (KeyboardInterrupt, SystemExit)):
        return

    tb_lines = traceback.format_exception(exc_type, exc_value, exc_tb)
    full_traceback = "".join(tb_lines)

    # Duplicate error spam rokne ke liye unique hash banayein
    sig = hashlib.sha256(f"{exc_type.__name__}:{exc_value}".encode()).hexdigest()[:12]
    if not _should_report(sig):
        return

    short_msg = str(exc_value).splitlines()[0][:80] if str(exc_value) else "Unknown Error"
    title = f"[AUTO-CRASH] {exc_type.__name__}: {short_msg}"

    body = (
        f"### Crash Context\n"
        f"- **Context:** `{context}`\n"
        f"- **Error Signature:** `{sig}`\n\n"
        f"### Full Python Traceback\n"
        f"```python\n{full_traceback[-3500:]}\n```\n"
    )

    url = f"https://api.github.com/repos/{GITHUB_REPO}/issues"
    payload = json.dumps({"title": title, "body": body, "labels": ["auto-crash"]}).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "AnonyMusic-Crash-Reporter",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 201:
                print(f"[AUTO-FIX] GitHub issue created successfully: {title}")
    except Exception as api_err:
        print(f"[AUTO-FIX] Failed to create GitHub issue: {api_err}")


def install_global_error_handlers() -> None:
    """Main startup file mein call karein taaki har crash automatically report ho."""

    # 1. Normal Python uncaught exceptions ke liye
    def _sys_hook(exc_type, exc_value, exc_tb):
        report_crash_to_github(exc_type, exc_value, exc_tb, context="Main Process Crash")
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = _sys_hook

    # 2. Asyncio / Pyrogram background tasks ke uncaught errors ke liye
    try:
        loop = asyncio.get_running_loop()

        def _asyncio_hook(loop, context):
            exc = context.get("exception")
            if exc:
                report_crash_to_github(
                    type(exc), exc, exc.__traceback__, context=f"Asyncio Task: {context.get('message', '')}"
                )
            loop.default_exception_handler(context)

        loop.set_exception_handler(_asyncio_hook)
    except RuntimeError:
        pass
