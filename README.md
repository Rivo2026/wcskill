# wcskill

望川的学员内容创作工具箱。当前提供 13 个 Skill：一个入口、十一项内容与学习能力和一项更新工具。

Codex 和 Claude Code 装好后，中文名和英文名都能调用（`/内容准备` 或 `/wc-content-prep`，Codex 把 `/` 换成 `$`）；不记得名字时，直接跟 `/望川工具箱` 说要干什么。仓库目录和安装命令用英文安装名，因为 Skills CLI 不支持中文 Skill 名。

## 工具

| Skill | 安装名 | 功能 | 输入 | 输出 |
| --- | --- | --- | --- | --- |
| `望川工具箱` | `wc` | 工具箱入口 | 你当前想完成的任务 | 选好工具并直接开始；要几步的任务按顺序接着做 |
| `内容准备` | `wc-content-prep` | 内容准备与观点共创 | 素材、经历、观点或同行文案 | 经讨论形成的写作依据和中心判断 |
| `作者画像` | `wc-author-voice` | 作者思维画像 | 指定作者的多篇文案 | 思维方式、论证逻辑和表达习惯画像 |
| `写正文` | `wc-draft` | 短视频正文写作 | 用户材料及可选作者语料 | 完整口播正文或结构化方案 |
| `框架提取` | `wc-framework` | 爆款写作框架提取与仿照写稿 | 一条爆款文案或对标账号作品；对标和自己的产品、价值主张，或自己的选题 | 框架工作单；确认选题、对谁说和人群宽度后，照框架写好的口播稿（编的信息逐处标出） |
| `文本共性分析` | `wc-pattern` | 多篇爆款共性与文风分析 | 1–10 篇爆款文案（最好同一作者）；可再附自己的文章 | 全文方法论报告，或作者母版与文风指纹；附上自己的文章时给三版改写（高相似、同效果、突破）并自检文风 |
| `全稿检查` | `wc-check` | 全稿检查与修订 | 完整口播稿或独立稿件 | 修订稿或诊断报告 |
| `红线检查` | `wc-redline` | 发布前红线检查 | 要发的标题、口播或字幕、画面文字及发布平台 | 卡在哪一关（机器、审核、观众）、会怎样、改哪几个字，以及现在这样发的总判断；需要时附视频声明卡片 |
| `抖音开头` | `wc-dy-hook` | 抖音开头分析与生成 | 对标文案和数据表；或正文与已有范式库 | 开头范式库，或 5–10 个备选开头 |
| `小红书标题` | `wc-xhs-title` | 小红书标题生成 | 话题／正文及目标受众 | 从 62 套结构中匹配的标题方案 |
| `思想家圆桌` | `wc-research` | 思想家研究圆桌 | 一个问题、主题或材料；可指定人物或沿用已有圆桌 | 独立观点、交叉回应、主持审议及研究依据；也可转入知识讲解与持续学习 |
| `人设定位` | `wc-position` | 人设定位方案 | 产品与价格、目标客户、履历案例；代运营补充性格、竞争环境与初步判断 | 人设建议、表达示范、视觉建议、差异化、落地清单和成长路径；代运营草案含结论依据与验证安排 |
| `更新工具箱` | `wc-update` | 一句话更新工具箱 | “帮我更新 wcskill” | 更新当前客户端的正式工具，备份本地修改，保留用户存档 |

## 安装

对 AI 说：

> 帮我从 https://github.com/Rivo2026/wcskill 安装 wcskill，按仓库 INSTALL.md 安装到当前客户端。

这会安装整套工具箱。WorkBuddy、Codex 和 Claude Code 的安装步骤见 [安装入口](INSTALL.md)，由助手执行，学员不用逐个下载子工具。

只说“安装 wcskill”需要当前助手能检索到本仓库，或所用技能市场已收录这个名字；本仓库不承诺所有客户端都已收录。找不到时补上上述仓库链接即可。

使用 Skills CLI 将全部工具安装到 Codex，或只安装内容准备工具：

```bash
DISABLE_TELEMETRY=1 npx -y skills add Rivo2026/wcskill --skill '*' --agent codex -g --yes
DISABLE_TELEMETRY=1 npx -y skills add Rivo2026/wcskill --skill wc-content-prep --agent codex -g --yes
```

装完后运行改名脚本，把英文目录改成中文名（Codex 用户级目录通常是 `~/.agents/skills`，Claude Code 是 `~/.claude/skills`）：

```bash
node ~/.agents/skills/wc-update/scripts/localize.mjs ~/.agents/skills
```

只装了部分工具时，脚本只改已装的那几个。Claude Code 用户把 `--agent codex` 改为 `--agent claude-code`。命令使用 [Skills CLI](https://github.com/vercel-labs/skills)，需要 Git、Node.js 和 npm/npx；安装与更新命令关闭其匿名使用统计。

也可以下载本仓库，或运行 `git clone https://github.com/Rivo2026/wcskill.git`，把 `skills/` 下的 13 个文件夹分别放进所用客户端的 Skill 目录，再运行上面的改名脚本。每个文件夹里应直接包含 `SKILL.md`，并保留随附的 `references/`、`scripts/`、`agents/`。

| 客户端 | 用户级 Skill 目录 | 调用示例 |
| --- | --- | --- |
| Codex | `~/.agents/skills/` 或 `~/.codex/skills/`，选一个入口即可 | `$望川工具箱`、`$内容准备` |
| Claude Code | `~/.claude/skills/` | `/望川工具箱`、`/内容准备` |
| WorkBuddy | `~/.workbuddy/skills/` | 用中文说明任务，或在技能列表选中 `wc` |

### WorkBuddy 安装

SkillHub 整套条目于 2026-09-06 以 v2.4.0 内容提交审核，名称为 **wcskill · 望川内容创作工具箱**，Slug 为 `wcskill`，发布者为“望川”。本次 GitHub v2.12.0 发布不代表 SkillHub 市场条目已同步更新；市场审核和上架状态仍以 SkillHub 为准。

市场版将十三个工具及全部资料、脚本放在一个 `wcskill` 包内，一次安装即可按任务读取使用。也可从 GitHub 下载 [wcskill 单包导入版](https://github.com/Rivo2026/wcskill/releases/download/v2.12.0/wcskill-skillhub-2.12.0.zip)，作为一个 Skill 导入。它与下面的离线安装包用途不同：单包版自带总入口，可直接使用；离线安装包将十三个工具分别安装到客户端。

直接把上面的一句话发给 WorkBuddy，由它读取 [INSTALL.md](INSTALL.md) 并安装十三个工具。以下下载方式仅作备用，下载包和仓库是同一版（2.12.0）。

也可以下载 [WorkBuddy 整套安装包](https://github.com/Rivo2026/wcskill/releases/download/v2.12.0/wcskill-workbuddy-2.12.0.zip)，解压后把文件夹交给 WorkBuddy，并说：

> 请读取安装说明，用随附的 install.py 将这套 wcskill 安装到 WorkBuddy，保留我的存档和已有修改。

也可以在解压后的文件夹中运行 `python3 install.py --source .`；Windows 使用 `py -3 install.py --source .`。需要 Python 3.9+。安装器默认写入 `~/.workbuddy/skills/`，安装前备份同名旧内容，失败时恢复原入口。若提示未标识来源的同名工具，确认它们属于旧版 wcskill 后才加 `--replace-existing`。

从 GitHub 下载或克隆了本仓库的用户，也可以在仓库目录运行：

```bash
python3 skills/wc-update/scripts/workbuddy_install.py --source .
```

喜欢界面导入的学员，可以在 [发布页](https://github.com/Rivo2026/wcskill/releases/tag/v2.12.0) 下载十三个单独的 WorkBuddy 技能 ZIP 包，通过“技能 → 添加技能 → 上传技能”逐个导入。整套安装包用于解压安装，不作为单个 Skill 上传。导入后在“已安装”中确认启用，再新建对话说“望川工具箱有哪些工具”。[WorkBuddy 官方安装说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)

WorkBuddy 包由同一套核心 Skill 自动生成，保留正文、参考资料和脚本，并补充导入所需的中文介绍、英文介绍、版本和作者信息。`wc` 是总入口，整套使用需要安装全部 Skill。

本版抖音开头 Skill 名称是 `wc-dy-hook`。旧版使用 `wc-hook-dy`，升级时请用新名称替换旧入口。

2.8.0 起下架 `写开头`（`wc-hook`，修改后再重新发布），删除 `语料整理`（`wc-organize`）。从 2.9.0 起，更新时会自动把已经装好的这两个移到备份（`~/.wcskill/backups/`），不会直接删除。

## 怎么开始

可以先调用入口，把任务直接说出来：

```text
$望川工具箱 我有一个想法，想做成一条口播视频。
```

也可以直接使用具体工具：

```text
$抖音开头 从这份对标文案和播放数据表里提炼开头范式。

$小红书标题 给这篇文章起小红书标题，目标读者是刚开始做内容的创作者。

$思想家圆桌 帮我为这个问题推荐一组思想家，共同研究不同解释与依据。

$人设定位 根据我的产品、客户和经历，制定人设定位方案。

$内容准备 整理我的素材和观点，形成一份写作依据。

$写正文 根据我确认的框架写完整口播正文。

$全稿检查 检查并修订这篇完整口播稿。

$红线检查 这条准备发抖音，帮我看看会不会违规、要不要加声明。
```

Claude Code 用户把示例中的 `$` 改为 `/`。

## 表格依赖

抖音开头工具附带 `scripts/table_to_md.py`，用 Python 3 读取表格。CSV、TSV 使用标准库；读取 XLSX、XLSM 时需安装 `openpyxl`：

```bash
python3 -m pip install openpyxl
```

## 知识研究圆桌

`思想家圆桌`（`wc-research`）组织社会学、哲学、传播学、心理学与消费研究人物的模拟圆桌。内置戈夫曼、布迪厄、杜威、维特根斯坦、麦克卢汉、霍尔、卡尼曼、班杜拉、西奥迪尼和贝尔克的方法卡，按问题推荐 3–5 位；也可以直接指定人物或让工具代选并开始。首次未确定阵容时，先确认人选。

每人先独立研究，主持人提取关键分歧，再把具体判断交给人物互相质询和回应，最后审议依据、修订与未决问题。继续追问时沿用同组人物和上一轮立场；输入“结束圆桌”即可退出。人物发言是根据公开框架进行的模拟分析，原著观点、当代应用和核实事实分别说明。

遇到不懂的概念可以插入讲解，也能从一段内容反推知识地图，再按实际回答持续陪学。要求保存课题时，记录人物、分歧、证据、讲解和进度，下次从实际停下的位置继续。

完整圆桌需要客户端提供并允许独立子代理工具。不支持时会说明情况，可改用单助手多视角模拟；不会把这种执行方式称为独立代理讨论。

```text
$思想家圆桌 你来选人直接开始，研究“为什么觉得一篇内容有用，却迟迟没有行动”。
$思想家圆桌 让戈夫曼、杜威、霍尔和卡尼曼共同研究这个问题，并互相回应。
$思想家圆桌 从这篇文章的具体判断出发，帮我梳理值得学的知识和必要基础，先给知识地图。
$思想家圆桌 带我从零学习这个主题，每轮讲一个知识点，根据我的回答调整。
$思想家圆桌 继续上次圆桌，让原来那组人回应我补充的这个反例。
```

## 一句话更新

安装包含 `wc-update` 的版本并新建对话后，直接对助手说：

> 帮我更新 wcskill

也可以在 Codex 中输入 `$更新工具箱`，或在 Claude Code 中输入 `/更新工具箱`。

使用 `望川工具箱` 时，它每天最多查一次新版；有新版会在回复最后提醒，回复 1 就会更新。查新版和找已装工具用的是入口附带的 Python 3 脚本，没有 Python 时入口照样能用，只是不提醒新版。工具会沿用当前客户端和安装范围，更新本仓库的正式 Skill；更新前备份将被覆盖的内容，保留用户存档和其他来源的 Skill。本地修改会留在备份中，不自动合并进新版。

WorkBuddy 同样可以说“帮我更新 wcskill”，会使用随附的 Python 安装器下载官方最新版并写入 WorkBuddy 的实际技能目录。只检查新版时不改文件。它使用独立的 WorkBuddy 分支，不要求 Skills CLI 识别这个客户端。

早期版本没有更新入口：先重新运行上面的完整安装命令，或对助手说“从 https://github.com/Rivo2026/wcskill 安装最新版到当前客户端，保留我的存档和本地修改”。只安装单个内容 Skill 的用户，也需要补装 `wc-update`（更新工具箱）才能使用这个入口。只询问版本或更新内容不会执行安装。

更新完成后，如果当前对话仍使用旧规则，新建一次对话即可。完整流程见 [更新 Skill](skills/wc-update/SKILL.md)。

## 许可证

[MIT License](LICENSE)
