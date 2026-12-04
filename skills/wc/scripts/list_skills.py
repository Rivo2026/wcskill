#!/usr/bin/env python3
"""找出本机装好的正式 wcskill 工具。

正式名单在 references/official-skills.txt，每行「安装名<Tab>中文名」。
查找顺序：入口所在的 skills 目录 → ~/.claude/skills → ~/.agents/skills → ~/.codex/skills → ~/.workbuddy/skills。
文件夹叫中文名或安装名都认，但 SKILL.md 头部的 name 要和文件夹同名，否则不算。
输出一个 JSON：skills 是找到的工具，missing 是没找到的中文名，warnings 是需要提醒的情况。
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
BLOCK_MARKS = {"", "|", "|-", ">", ">-"}


def places():
    home = Path.home()
    candidates = [HERE.parent] + [home / sub / "skills" for sub in (".claude", ".agents", ".codex", ".workbuddy")]
    seen, order = set(), []
    for place in candidates:
        key = place.resolve() if place.exists() else place
        if key not in seen:
            seen.add(key)
            order.append(place)
    return order


def roster():
    pairs = []
    for raw in (HERE / "references" / "official-skills.txt").read_text(encoding="utf-8").splitlines():
        if raw.strip() and not raw.lstrip().startswith("#"):
            install_name, _, name = raw.partition("\t")
            pairs.append((install_name.strip(), name.strip()))
    return pairs


def read_head(skill_md):
    """把 SKILL.md 头部两条 --- 之间的内容读成字典；没有头部时返回 None。

    顶层字段取单行值或多行块（多行块按空格接起来）；metadata 下只取 wc-handoff 列表，放在 handoff 里。
    """
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return None
    body = lines[1:end]
    head = {"handoff": []}
    i = 0
    while i < len(body):
        line = body[i]
        i += 1
        if not line.strip() or line[0].isspace():
            continue
        key, _, value = line.partition(":")
        key, value = key.strip(), value.strip()
        block = []
        while i < len(body) and (not body[i].strip() or body[i][0].isspace()):
            block.append(body[i])
            i += 1
        if key == "metadata":
            head["handoff"] = handoff_items(block)
            head["alias_of"] = next((part.split(":", 1)[1].strip() for part in block
                                     if part.strip().startswith("wc-alias-of:")), "")
        elif value in BLOCK_MARKS:
            head[key] = " ".join(part.strip() for part in block if part.strip())
        else:
            head[key] = value.strip("\"'")
    return head


def handoff_items(block):
    for n, line in enumerate(block):
        if line.strip() not in ("wc-handoff: |", "wc-handoff: |-"):
            continue
        depth = len(line) - len(line.lstrip())
        items = []
        for rest in block[n + 1:]:
            if not rest.strip():
                continue
            if len(rest) - len(rest.lstrip()) <= depth:
                break
            items.append(rest.strip().removeprefix("- ").strip())
        return items
    return []


def fingerprint(folder):
    return hashlib.sha256((folder / "SKILL.md").read_bytes()).hexdigest()


def locate(install_name, name, search, notes):
    """按查找顺序收集一件工具的有效副本，指向同一处的只算一份。返回 [(位置, 头部)]。"""
    copies = []
    for place in search:
        for folder_name in (name, install_name):
            folder = place / folder_name
            skill_md = folder / "SKILL.md"
            if not skill_md.is_file():
                continue
            head = read_head(skill_md)
            if head and head.get("alias_of"):
                continue  # 英文名入口只是转到中文目录，不算一份副本
            if not head or head.get("name") != folder_name:
                notes.append(f"{folder} 的 SKILL.md 里写的名字和文件夹不一样，跳过")
                continue
            real = folder.resolve()
            if all(real != seen for seen, _ in copies):
                copies.append((real, head))
    return copies


def main():
    report = {"skills": [], "missing": [], "warnings": []}
    search = places()
    for install_name, name in roster():
        copies = locate(install_name, name, search, report["warnings"])
        if not copies:
            report["missing"].append(name)
            continue
        used, head = copies[0]
        if len({fingerprint(path) for path, _ in copies}) > 1:
            rest = "、".join(str(path) for path, _ in copies[1:])
            report["warnings"].append(f"{name} 在本机不止一份，内容也不一样：这次用 {used}，另外还有 {rest}")
        report["skills"].append({
            "name": name,
            "install_name": install_name,
            "description": head.get("description", ""),
            "handoff": head["handoff"],
            "source": str(used),
        })
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
