#!/usr/bin/env python3
"""wcskill 新版提醒。

用法：python3 check_update.py <本机版本号>
24 小时内最多联网一次；官方版本比本机新时输出一行提醒，其他情况（没有新版、没网、出错）什么都不输出。
"""
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

UPDATE_URL = os.environ.get("WCSKILL_UPDATE_URL", "https://raw.githubusercontent.com/Rivo2026/wcskill/main/UPDATE.json")
CHECK_EVERY = 24 * 3600
SEMVER = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")


def parse_version(text):
    match = SEMVER.fullmatch(text) if isinstance(text, str) else None
    return tuple(int(part) for part in match.groups()) if match else None


def main(argv):
    local = parse_version(argv[1] if len(argv) > 1 else "")
    if local is None:
        return
    state = Path.home() / ".wcskill"
    stamp = state / "last_check"
    now = int(time.time())
    try:
        last = int(stamp.read_text(encoding="utf-8").strip())
        if 0 <= now - last < CHECK_EVERY:
            return
    except (OSError, ValueError):
        pass
    try:
        state.mkdir(parents=True, exist_ok=True)
        stamp.write_text(f"{now}\n", encoding="utf-8")
    except OSError:
        return
    request = urllib.request.Request(UPDATE_URL, headers={"User-Agent": "wcskill-update-check"})
    with urllib.request.urlopen(request, timeout=5) as response:
        data = json.loads(response.read(64 * 1024).decode("utf-8"))
    remote = parse_version(data.get("version"))
    notice = data.get("notice")
    if remote is None or not isinstance(notice, str):
        return
    notice = notice.strip()
    if not 1 <= len(notice) <= 80 or any(ch in notice for ch in "\r\n\t"):
        return
    if remote > local:
        print(f"wcskill 出新版了（v{data['version']}）：{notice} 想更新就回复 1。")


if __name__ == "__main__":
    try:
        main(sys.argv)
    except Exception:
        pass
