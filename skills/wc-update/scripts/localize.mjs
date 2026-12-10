#!/usr/bin/env node
// Rename freshly installed wcskill folders to their Chinese names.
// Usage: node localize.mjs <skills-dir> [--backup-dir <dir>] [--dry-run]
// Runs after `npx skills add Rivo2026/wcskill`. Needs Node.js only.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const NAMES = [
  ["wc", "望川工具箱"],
  ["wc-content-prep", "内容准备"],
  ["wc-author-voice", "作者画像"],
  ["wc-draft", "写正文"],
  ["wc-framework", "框架提取"],
  ["wc-pattern", "文本共性分析"],
  ["wc-check", "全稿检查"],
  ["wc-redline", "红线检查"],
  ["wc-dy-hook", "抖音开头"],
  ["wc-xhs-title", "小红书标题"],
  ["wc-research", "思想家圆桌"],
  ["wc-position", "人设定位"],
  ["wc-update", "更新工具箱"],
];

// Tools no longer published. When found (English or Chinese folder whose SKILL.md name matches),
// they are moved to the backup folder so old installs stop offering them.
const RETIRED = [
  ["wc-hook", "写开头"],
  ["wc-organize", "语料整理"],
  ["wc-corpus"],
  ["wc-hook-dy"],
];

function parseArgs(argv) {
  const args = { dir: null, backupDir: null, dryRun: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--dry-run") args.dryRun = true;
    else if (a === "--backup-dir") args.backupDir = argv[++i];
    else if (!args.dir) args.dir = a;
    else throw new Error(`Unexpected argument: ${a}`);
  }
  if (!args.dir) throw new Error("Usage: node localize.mjs <skills-dir> [--backup-dir <dir>] [--dry-run]");
  return args;
}

const exists = (p) => { try { fs.lstatSync(p); return true; } catch { return false; } };

// An alias is a tiny English-named skill that sends /wc-draft or $wc-draft to the Chinese folder.
// It is generated here and rewritten on every run; its frontmatter carries `wc-alias-of`.
function isAlias(folder) {
  try {
    const front = fs.readFileSync(path.join(folder, "SKILL.md"), "utf8").match(/^---\r?\n([\s\S]*?)\r?\n---/);
    return Boolean(front && /^\s+wc-alias-of:/m.test(front[1]));
  } catch { return false; }
}

function aliasText(en, zh) {
  return [
    "---",
    `name: ${en}`,
    `description: 「${zh}」的英文名入口。用户输入 /${en} 或 $${en} 时使用，按「${zh}」的流程做。`,
    "disable-model-invocation: true",
    "metadata:",
    `  wc-alias-of: ${zh}`,
    "---",
    "",
    `# ${en} → ${zh}`,
    "",
    `这是「${zh}」的英文名入口，由改名脚本生成，每次更新都会重新生成，不要在这里改内容。`,
    "",
    `读取同级目录里 \`${zh}/SKILL.md\` 的全文（相对本文件是 \`../${zh}/SKILL.md\`），按它的流程、要求和交付格式做；\`${zh}\` 文件夹就是它说的所在目录。用户在 \`/${en}\` 后面写的内容，原样当作给「${zh}」的输入。`,
    "",
  ].join("\n");
}

function realOf(p) {
  if (!fs.lstatSync(p).isSymbolicLink()) return p;
  try { return fs.realpathSync(p); } catch { return null; }
}

function declaredName(folder) {
  const file = path.join(folder, "SKILL.md");
  if (!fs.existsSync(file)) return null;
  const text = fs.readFileSync(file, "utf8");
  const front = text.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!front) return null;
  const m = front[1].match(/^name:\s*["']?(.+?)["']?\s*$/m);
  return m ? m[1] : null;
}

function move(from, to) {
  fs.mkdirSync(path.dirname(to), { recursive: true });
  try {
    fs.renameSync(from, to);
  } catch (err) {
    if (err.code !== "EXDEV") throw err;
    fs.cpSync(from, to, { recursive: true, verbatimSymlinks: true });
    fs.rmSync(from, { recursive: true, force: true });
  }
}

function setName(folder, from, to) {
  const file = path.join(folder, "SKILL.md");
  const text = fs.readFileSync(file, "utf8");
  const front = text.match(/^---\r?\n[\s\S]*?\r?\n---/)[0];
  const escaped = from.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const updated = front
    .replace(new RegExp(`^name:\\s*["']?${escaped}["']?\\s*$`, "m"), `name: ${to}`)
    .replace(new RegExp(`^skill:\\s*["']?${escaped}["']?\\s*$`, "m"), `skill: ${to}`);
  fs.writeFileSync(file, updated + text.slice(front.length), "utf8");
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  const dir = path.resolve(args.dir);
  if (!fs.statSync(dir).isDirectory()) throw new Error(`Not a directory: ${dir}`);
  const stamp = new Date().toISOString().replace(/[:.]/g, "-");
  const backupDir = path.resolve(args.backupDir || path.join(os.homedir(), ".wcskill", "backups", `${stamp}-localize`));
  const result = { dir, backupDir: null, renamed: [], backedUp: [], retired: [], aliases: [], skipped: [], conflicts: [] };

  for (const [en, zh] of NAMES) {
    const src = path.join(dir, en);
    const dest = path.join(dir, zh);
    if (!exists(src)) { result.skipped.push(en); continue; }
    const real = realOf(src);
    if (!real) { result.conflicts.push({ folder: src, reason: "broken symlink" }); continue; }
    if (isAlias(real)) continue;
    if (declaredName(real) !== en) { result.conflicts.push({ folder: src, reason: "SKILL.md name does not match" }); continue; }
    if (args.dryRun) { result.renamed.push({ from: en, to: zh }); continue; }

    if (exists(dest)) {
      move(dest, path.join(backupDir, zh));
      result.backupDir = backupDir;
      result.backedUp.push(zh);
    }
    if (real !== src) {
      // A symlinked install would rename the shared source too; keep a standalone copy instead.
      fs.cpSync(real, dest, { recursive: true });
      fs.unlinkSync(src);
    } else {
      fs.renameSync(src, dest);
    }
    setName(dest, en, zh);
    if (declaredName(dest) !== zh) throw new Error(`Readback failed: ${dest}`);
    result.renamed.push({ from: en, to: zh });
  }

  for (const folders of RETIRED) {
    for (const folder of folders) {
      const src = path.join(dir, folder);
      if (!exists(src)) continue;
      const real = realOf(src);
      // A folder whose SKILL.md says something else belongs to another source; leave it alone.
      if (!real || declaredName(real) !== folder) { result.skipped.push(folder); continue; }
      if (!args.dryRun) {
        move(src, path.join(backupDir, folder));
        result.backupDir = backupDir;
      }
      result.retired.push(folder);
    }
  }

  for (const [en, zh] of NAMES) {
    const target = path.join(dir, zh);
    const alias = path.join(dir, en);
    const realTarget = exists(target) ? realOf(target) : null;
    if (!realTarget || declaredName(realTarget) !== zh) continue;
    // A real English folder left behind (a conflict, or a dry run) is never turned into an alias.
    if (exists(alias) && !(fs.lstatSync(alias).isDirectory() && isAlias(alias))) continue;
    if (!args.dryRun) {
      fs.mkdirSync(alias, { recursive: true });
      fs.writeFileSync(path.join(alias, "SKILL.md"), aliasText(en, zh), "utf8");
    }
    result.aliases.push(en);
  }

  console.log(JSON.stringify(result, null, 2));
  if (result.conflicts.length) process.exitCode = 2;
}

try {
  main();
} catch (err) {
  console.error(JSON.stringify({ error: err.message }, null, 2));
  process.exitCode = 1;
}
