---
name: wc-update
description: 把本机的望川 wcskill 工具箱换成 GitHub 上的最新版，别处装的 Skill 和 ~/.wcskill 里的存档不动。用户说「帮我更新 wcskill」「升级 wcskill」、想核对 wcskill 版本，或者看到新版提醒后回了 1，都用这个；只问版本号时只回答、不安装。
metadata:
  wc-handoff: |
    - 用户要求更新 wcskill，或在更新提醒后回复 1 → 更新后的工具箱和备份位置
    - 只问版本或更新内容 → 当前版本和新版内容，不安装
    - 不交出：其他来源 Skill 的更新
---

# 更新工具箱：更新 wcskill

走到这里只有两种情况：用户直接说要更新 wcskill；或者上一条回复带了 wcskill 的新版提醒，用户回了 `1`。两种都直接开始装，不用再问一遍「确定要更新吗」。客户端弹出的命令执行授权，由用户自己在弹窗里点。

`1` 只在紧挨着的上一条回复带了 wcskill 新版提醒时才算「要更新」。看不到这条提醒，就不把 `1` 当成更新，也不替用户猜它指什么。

## 动什么、不动什么

- 来源只有 `Rivo2026/wcskill` 这一个仓库。
- `~/.wcskill/` 里的备份、安装记录和用户存档原样留着。
- 用户从别处装的 Skill 一个都不碰。
- 装完不留下后台进程、定时任务或 Agent Hook。

## 怎么装

**WorkBuddy 分支**：当前客户端是 WorkBuddy、当前 Skill 装在 `.workbuddy/skills/` 下，或用户明确要更新 WorkBuddy 里的 wcskill 时，读取 [WorkBuddy 安装与更新](references/workbuddy.md)，用随附的安装器装完就结束。下面的 Skills CLI 命令用于它支持的其他客户端。

1. 从当前会话和实际 Skill 路径确定客户端及安装范围，读取当前入口，解析符号链接指向。Codex 和 Claude Code 中，本工具箱装好后是中文目录（`望川工具箱`、`内容准备` 等，对照见 `scripts/localize.mjs`）；早期版本是英文目录（`wc`、`wc-content-prep` 等）。用户级安装沿用用户级；项目级安装在原项目目录执行，不加 `-g`。Codex 使用 `--agent codex`，Claude Code 使用 `--agent claude-code`；其他客户端先核对 Skills CLI 支持的名称。首次安装默认当前客户端的用户级目录。目录确有歧义且会改变覆盖范围时才询问，不重复确认已明确的更新意图。

2. 查看官方仓库的 Skill 清单，备份目标范围内将被覆盖的英文同名文件夹和入口（中文目录由第 4 步的改名脚本备份），包括符号链接指向及本地修改；备份放在安装目录外，记录原路径和本来不存在的目标。无法判断是否被修改时也备份，不能仅备份入口文件。`~/.wcskill/` 中的用户存档及其他仓库的 Skill 不参与覆盖；遇到同名但属于其他来源的工具时，先报告具体冲突，不能视为本工具箱的旧版。

3. 使用 Skills CLI 同步本仓库的全部正式 Skill。以下是 Codex 用户级安装的命令；根据步骤 1 调整客户端和范围，保留原先使用的复制方式（原来是独立副本时加 `--copy`）：

   ```bash
   DISABLE_TELEMETRY=1 npx -y skills add Rivo2026/wcskill --skill '*' --agent codex -g --yes
   ```

   `--skill '*'` 选择本仓库全部 Skill，`--yes` 跳过安装器的重复确认。不要使用 `--all`，它也会选中所有客户端。需要可用的 Git、Node.js 与 npm/npx；缺失或宿主拒绝执行时如实报告未完成，不宣称更新成功。

4. 把刚装好的英文目录改成中文名。目录用 Skills CLI 输出里显示的安装位置（Codex 用户级通常是 `~/.agents/skills/`，Claude Code 是 `~/.claude/skills/`），脚本用刚装好的那份：

   ```bash
   node <安装目录>/wc-update/scripts/localize.mjs <安装目录>
   ```

   脚本把 `wc-content-prep` 等文件夹改成 `内容准备` 等中文名，并改掉 `SKILL.md` 里的 `name:`。同名的旧中文目录先移到 `~/.wcskill/backups/` 再替换，结果里的 `backupDir` 就是备份位置。返回 `conflicts` 时，说明那个英文目录不属于本工具箱，按第 2 步的冲突处理，不要手动改名。Skills CLI 不支持中文 Skill 名，所以仓库保持英文名，由这一步改成中文。

   脚本也会给每个工具生成一个英文名入口：比如 `wc-draft` 文件夹，里面的 `SKILL.md` 只写着转到 `写正文`。这样 `/写正文` 和 `/wc-draft` 都能叫出同一个工具。英文名入口的头部带 `wc-alias-of`，每次运行都重新生成，结果里的 `aliases` 列出生成了哪些。

   脚本还会把已经下架的旧工具（`写开头`、`语料整理`，以及更早的 `wc-corpus`、`wc-hook-dy`）移到同一个备份位置，结果里的 `retired` 列出移走了哪些。`SKILL.md` 里的名字对不上的同名目录属于别的来源，不会动。

5. 核对命令退出状态、安装器结果和目标目录：正式清单中的每个 Skill 都已改成中文目录，`SKILL.md` 及附属文件已落盘，入口已包含更新工具，目标目录里除了英文名入口，没有残留的英文同名目录和已下架的工具，并且没有安装失败的项目。只有实际安装成功且读回一致后，才记录这次查过新版的时间（时间不是版本号），入口一天内就不会再提醒：

   ```bash
   node -e 'const fs=require("node:fs"),os=require("node:os"),path=require("node:path");const dir=path.join(os.homedir(),".wcskill");fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(path.join(dir,"last_check"),String(Math.floor(Date.now()/1000))+"\n");'
   ```

6. 告诉用户更新已完成；若有本地修改，给出备份位置，不把「已备份」说成「已合并进新版」。移走了已下架的工具时，说明移走了哪几个、放在哪里。这个对话可能还在用旧版规则，提醒用户开个新对话再用。

7. 命令或读回失败时，不记录时间。若安装器或改名脚本已改动文件，按本次备份（含改名脚本的 `backupDir`）恢复受影响的文件夹及入口；仅清理确认由本次失败安装新建的目标，不扩大到其他 Skill。读回后报告失败原因及恢复结果；恢复不完整时明确哪些位置仍待处理，不谎报已经恢复。终端原始输出不整段贴给用户，用户要看再给。

## 怎么回复

装好了：

> wcskill 已经是最新版。这个对话里还用不到新功能的话，开一个新对话就好。

没装成：

> 这次 wcskill 没更新成：{一句话原因}。先解决 {权限或网络问题}，再跟我说「更新 wcskill」就行。

## 什么时候不装

- 用户只问版本、问更新了什么、问要不要更新：只读官方 `VERSION`、变更记录和本机安装记录来回答，不跑安装命令。本机没有版本记录就说版本未知，不拿更新时间倒推版本号。
- 用户说「检查更新」，并且明确要装上：照上面的步骤装。
- 不跑不带范围的 `npx skills update`，它会连别处装的 Skill 一起更新；本工具只用指定仓库的 `skills add`。

---

更新做完就收尾。用户主动问下一步做什么，而且本机装了 `望川工具箱` 时，提一句：「不确定下一步做什么，可以输入 `/望川工具箱`（Codex 中是 `$望川工具箱`）。」

安装命令带 `DISABLE_TELEMETRY=1`，只是关掉 Skills CLI 的匿名使用统计，安装和更新照常。
