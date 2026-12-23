import asyncio
import hashlib
import json
import sys
import traceback
import urllib.request
from urllib.error import HTTPError, URLError

import config

_reported_hashes = set()

# Transient Pyrogram / asyncio network-reconnect noise to ignore
_IGNORED_SUBSTRINGS = (
    "'NoneType' object has no attribute 'read'",
    "read() called while another coroutine",
    "socket.send()",
    "Request timed out",
    "ConnectionResetError",
    "BrokenPipeError",
)


def _is_ignored_error(exc, context_msg=""):
    exc_text = f"{type(exc).__name__}: {exc} | {context_msg}" if exc else context_msg
    return any(pattern in exc_text for pattern in _IGNORED_SUBSTRINGS)


def _get_repo_slug():
    repo = getattr(config, "UPSTREAM_REPO", "") or ""
    repo = repo.strip().rstrip("/")
    if repo.endswith(".git"):
        repo = repo[:-4]
    if "github.com/" in repo:
        return repo.split("github.com/")[-1]
    return repo


def report_crash_to_github(exc_type, exc_value, exc_tb, context="Runtime Crash"):
    if _is_ignored_error(exc_value, context):
        return

    token = getattr(config, "GIT_TOKEN", None)
    repo_slug = _get_repo_slug()
    if not token or not repo_slug:
        return

    tb_text = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    # Duplicate issues rokne ke liye error hash check
    err_hash = hashlib.md5(f"{exc_type}:{exc_value}:{context}".encode()).hexdigest()
    if err_hash in _reported_hashes:
        return
    _reported_hashes.add(err_hash)

    title = f"[AUTO-CRASH] {context}: {exc_type.__name__}"
    if len(title) > 120:
        title = title[:117] + "..."

    body = (
        f"### Context\n{context}\n\n"
        f"### Exception\n`{exc_type.__name__}: {exc_value}`\n\n"
        f"### Traceback\n```python\n{tb_text[-3500:]}\n```"
    )

    url = f"https://api.github.com/repos/{repo_slug}/issues"
    payload = json.dumps({"title": title, "body": body}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "AnonyMusic-AutoFix-Reporter",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 201:
                print(f"[AutoFix] GitHub issue created for: {title}")
    except (HTTPError, URLError, Exception) as e:
        print(f"[AutoFix] Failed to report crash: {e}")


def install_global_error_handlers():
    # Normal uncaught Python exceptions ke liye
    def _handle_exception(exc_type, exc_value, exc_tb):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_tb)
            return
        report_crash_to_github(exc_type, exc_value, exc_tb, context="Uncaught Exception")
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = _handle_exception

    # Asyncio / Pyrogram background task errors ke liye
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        return

    default_handler = loop.get_exception_handler()

    def _handle_async_exception(loop, context):
        exc = context.get("exception")
        message = context.get("message", "")

        # Ignore noisy Pyrogram TCP/socket reconnect tracebacks completely
        if _is_ignored_error(exc, message):
            return

        if exc is not None:
            report_crash_to_github(
                type(exc),
                exc,
                exc.__traceback__,
                context=f"Asyncio Error: {message}",
            )
        if default_handler:
            default_handler(loop, context)
        else:
            loop.default_exception_handler(context)

    loop.set_exception_handler(_handle_async_exception)
