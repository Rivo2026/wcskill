import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
ENTRY = SKILLS / "wc"


def official():
    rows = {}
    for line in (ENTRY / "references/official-skills.txt").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            install_name, name = line.split("\t")
            rows[install_name] = name
    return rows


def run(script, *args, home, env=None):
    environment = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), **(env or {})}
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, env=environment, check=True)


class ReleaseTests(unittest.TestCase):
    def test_version_matches_update_notice_and_entry(self):
        version = (ROOT / "VERSION").read_text().strip()
        update = json.loads((ROOT / "UPDATE.json").read_text(encoding="utf-8"))
        self.assertEqual(update["version"], version)
        self.assertTrue(1 <= len(update["notice"].strip()) <= 80)
        self.assertIn(f'check_update.py" {version}', (ENTRY / "SKILL.md").read_text(encoding="utf-8"))

    def test_official_list_matches_skills_and_installers(self):
        names = official()
        folders = sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").is_file() and p.name != "wc")
        self.assertEqual(sorted(names), folders)
        localize = (SKILLS / "wc-update/scripts/localize.mjs").read_text(encoding="utf-8")
        pairs = dict(re.findall(r'\["(wc[\w-]*)", "([^"]+)"\]', localize.split("const RETIRED")[0]))
        self.assertEqual(pairs.pop("wc"), "望川工具箱")
        self.assertEqual(pairs, names)
        spec = importlib.util.spec_from_file_location("workbuddy", SKILLS / "wc-update/scripts/workbuddy_install.py")
        workbuddy = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(workbuddy)
        self.assertEqual(sorted(workbuddy.DESCRIPTIONS), sorted([*folders, "wc"]))
        self.assertFalse(set(workbuddy.RETIRED) & set(folders))


class RoutingContractTests(unittest.TestCase):
    def test_every_tool_declares_handoff(self):
        with tempfile.TemporaryDirectory() as home:
            result = json.loads(run(ENTRY / "scripts/list_skills.py", home=home).stdout)
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["warnings"], [])
        for skill in result["skills"]:
            self.assertGreaterEqual(len(skill["handoff"]), 2, skill["name"])
            self.assertTrue(all("→" in line for line in skill["handoff"][:-1]), skill["name"])
            self.assertTrue(skill["handoff"][-1].startswith("不交出："), skill["name"])

    def test_tools_do_not_name_each_other(self):
        # The entry arranges the order; tools only say what they still need. The updater renames
        # folders, so it is allowed to list every name.
        names = {**official(), "wc-hook": "写开头", "wc-organize": "语料整理"}
        problems = []
        for folder in SKILLS.iterdir():
            if folder.name in ("wc", "wc-update") or not folder.is_dir():
                continue
            for file in folder.rglob("*"):
                if not file.is_file() or file.suffix not in (".md", ".yaml", ".txt"):
                    continue
                for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
                    for install_name, name in names.items():
                        if install_name == folder.name:
                            continue
                        patterns = [f"「{name}」", f"`{name}`", f"${name}", f"/{name}"]
                        if any(p in line for p in patterns) or re.search(rf"(?<![\w-]){re.escape(install_name)}(?![\w-])", line):
                            problems.append(f"{file.relative_to(ROOT)}:{number} {name}")
        self.assertEqual(problems, [])


class ListSkillsTests(unittest.TestCase):
    def test_finds_chinese_folders_prefers_sibling_and_reports_missing(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            installed = temp / "skills"
            shutil.copytree(ENTRY, installed / "望川工具箱")
            shutil.copytree(SKILLS / "wc-draft", installed / "写正文")
            text = (installed / "写正文/SKILL.md").read_text(encoding="utf-8")
            (installed / "写正文/SKILL.md").write_text(text.replace("name: wc-draft", "name: 写正文", 1), encoding="utf-8")
            other = temp / "home/.claude/skills/写正文"
            other.mkdir(parents=True)
            (other / "SKILL.md").write_text("---\nname: 写正文\ndescription: other\n---\n", encoding="utf-8")
            result = json.loads(run(installed / "望川工具箱/scripts/list_skills.py", home=temp / "home").stdout)
        self.assertEqual([s["name"] for s in result["skills"]], ["写正文"])
        self.assertEqual(result["skills"][0]["install_name"], "wc-draft")
        self.assertTrue(result["skills"][0]["source"].endswith("skills/写正文"))
        self.assertIn("内容准备", result["missing"])
        self.assertEqual(len(result["warnings"]), 1)


class CheckUpdateTests(unittest.TestCase):
    def test_reminds_once_a_day_only_when_newer(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            feed = temp / "UPDATE.json"
            feed.write_text(json.dumps({"version": "9.0.0", "notice": "测试新版。"}, ensure_ascii=False), encoding="utf-8")
            env = {"WCSKILL_UPDATE_URL": feed.as_uri()}
            script = ENTRY / "scripts/check_update.py"
            first = run(script, "2.9.0", home=temp, env=env).stdout
            self.assertEqual(first.strip(), "wcskill 出新版了（v9.0.0）：测试新版。 想更新就回复 1。")
            self.assertEqual(run(script, "2.9.0", home=temp, env=env).stdout, "")
            (temp / ".wcskill/last_check").unlink()
            self.assertEqual(run(script, "9.0.0", home=temp, env=env).stdout, "")
            (temp / ".wcskill/last_check").unlink()
            self.assertEqual(run(script, "2.9.0", home=temp, env={"WCSKILL_UPDATE_URL": (temp / "missing.json").as_uri()}).stdout, "")


@unittest.skipUnless(shutil.which("node"), "needs Node.js")
class LocalizeTests(unittest.TestCase):
    def test_renames_tools_and_moves_retired_ones_to_backup(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            target = temp / "skills"
            shutil.copytree(SKILLS, target)
            for folder, name in [("wc-hook", "wc-hook"), ("写开头", "写开头"), ("语料整理", "别人的工具")]:
                (target / folder).mkdir()
                (target / folder / "SKILL.md").write_text(f"---\nname: {name}\n---\n", encoding="utf-8")
            backup = temp / "backup"
            output = subprocess.run(["node", str(target / "wc-update/scripts/localize.mjs"), str(target), "--backup-dir", str(backup)],
                                    capture_output=True, text=True, check=True).stdout
            result = json.loads(output)
            self.assertEqual(len(result["renamed"]), len(official()) + 1)
            self.assertEqual(sorted(result["retired"]), ["wc-hook", "写开头"])
            self.assertTrue((backup / "wc-hook/SKILL.md").is_file())
            self.assertTrue((backup / "写开头/SKILL.md").is_file())
            self.assertTrue((target / "语料整理/SKILL.md").is_file())
            self.assertTrue((target / "内容准备/SKILL.md").is_file())

    def test_english_aliases_point_to_chinese_folders_and_survive_updates(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            target = temp / "skills"
            shutil.copytree(SKILLS, target)
            localize = ["node", str(target / "wc-update/scripts/localize.mjs"), str(target), "--backup-dir", str(temp / "backup")]
            first = json.loads(subprocess.run(localize, capture_output=True, text=True, check=True).stdout)
            self.assertEqual(len(first["aliases"]), len(official()) + 1)
            alias = (target / "wc-draft/SKILL.md").read_text(encoding="utf-8")
            self.assertIn("name: wc-draft\n", alias)
            self.assertIn("disable-model-invocation: true\n", alias)
            self.assertIn("wc-alias-of: 写正文\n", alias)
            self.assertIn("../写正文/SKILL.md", alias)
            # A second run (e.g. the next update without a fresh install) keeps the real tool in place.
            before = (target / "写正文/SKILL.md").read_text(encoding="utf-8")
            localize[1] = str(target / "更新工具箱/scripts/localize.mjs")
            second = json.loads(subprocess.run(localize, capture_output=True, text=True, check=True).stdout)
            self.assertEqual(second["renamed"], [])
            self.assertEqual(second["backedUp"], [])
            self.assertEqual((target / "写正文/SKILL.md").read_text(encoding="utf-8"), before)
            # The finder ignores aliases instead of reporting them as a second copy.
            found = json.loads(run(target / "望川工具箱/scripts/list_skills.py", home=temp / "home").stdout)
            self.assertEqual(found["missing"], [])
            self.assertEqual(found["warnings"], [])
            self.assertTrue(all(not s["source"].endswith(s["install_name"]) for s in found["skills"]))


if __name__ == "__main__":
    unittest.main()
