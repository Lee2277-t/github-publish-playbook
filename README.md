# 把本地项目发布到 GitHub

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/Lee2277-t/github-publish-playbook?display_name=tag)](https://github.com/Lee2277-t/github-publish-playbook/releases)

> **一份就够。** 不用同时翻十篇文档、十几个仓库。
>
> 这份手册把三样东西合在了一起：
> ① 从本地到 Release 的完整流程（社区里少见，多数教程到 `push` 就结束了）
> ② 天天要用的命令速查（撤销、改写、找回、冲突）
> ③ 出事时的排错手册（"我干了 XX，怎么救"）
>
> 每条命令都跑过，每个坑都真踩过。

## 这是什么

一份从「本地项目」走到「GitHub Release」的实操手册：发布流程、命令速查、排错手册三合一。
不止教你怎么 `push`，还包括发布前的隐私扫描、Release 资产、CI、验收，以及搞砸之后怎么救。

## 适合谁

- 第一次把本地项目发到 GitHub，怕把密钥、真实数据、个人文件一起传上去的人
- 已经会 `git push`，但 Release、CI、验收还没完整走通一遍的人
- 已经搞砸了，想按报错原文或按场景快速找回的人

## 怎么用这份手册

**赶时间，只想传上去** → [5 分钟快速开始](#5-分钟快速开始)

**第一次发布，不想出事** → 从 [§1 准备工作](docs/getting-started.md#1-准备工作) 开始，按 [目录索引](#目录索引) 做到 [§6 验收清单](docs/workflow.md#6-验收清单)，重点是 [§2.4 隐私扫描](docs/getting-started.md#24-隐私扫描)

**已经会了，只想要命令** → [§9 命令速查](docs/commands.md#9-命令速查)

**搞砸了** → [§8 急诊室](docs/faq.md#8-急诊室出事了怎么办)，或看专门的 [`docs/troubleshooting.md`](docs/troubleshooting.md)

**想知道这些内容从哪来** → [§13 来源与致谢](docs/appendix.md#13-来源与致谢)

## 5 分钟快速开始

只想赶紧传上去，照这个顺序做，细节回头再补：

```bash
cd ~/projects/my-app

# 1. 先看有什么不该传
ls -la
find . -type f -size +5M -not -path './.git/*'

# 2. 写忽略清单（四类：运行数据、构建产物、密钥、个人文档）
curl -s https://raw.githubusercontent.com/github/gitignore/main/Python.gitignore > .gitignore
printf '\n.venv/\nout/\n*.log\n.env\n' >> .gitignore

# 3. 建仓并推送
git init -b main
git add -A
git status --short          # ← 停一下，看清要传什么
git commit -m "初始提交"
gh repo create my-app --source . --public --push
```

⚠️ 第 3 步的 `git status --short` **别跳过**。这一步花 10 秒，能省掉后面洗历史的几小时。

**公开仓库撤不回来**——被搜索引擎、镜像站、爬虫抓到之后，删库也没用。

## 目录索引

| 章节 | 这一册讲什么 |
|---|---|
| [准备工作与发布前整理](docs/getting-started.md) | 装 git / gh、三种认证方式、`.gitignore` / `.gitattributes`、隐私扫描、体积与 LFS |
| [建仓、CI 与验收](docs/workflow.md) | `gh repo create`、首次推送、最小 CI 工作流、跨平台测试、六步验收清单 |
| [打 Release 与许可证](docs/publishing.md) | 版本标签、Release 资产、`git archive` 源码包、仓库自带发布脚本、许可证怎么选 |
| [命令速查](docs/commands.md) | 每天会用、撤销、找回、分支、远程、搜索、清理、`gh` 常用命令 |
| [十二个坑与急诊室](docs/faq.md) | 十二个常见坑、密钥 / 个人文件误传、删库、网络不通，以及常见问题 |
| [完整排错手册](docs/troubleshooting.md) | 42 个场景 + 24 条报错索引，按报错原文直接搜 |
| [来源、致谢与附录](docs/appendix.md) | 内容来源与许可说明、提交信息怎么写（Conventional Commits） |

> 章节号沿用原手册（§1–§13、附录 A/B），跨文件引用时可直接按号找。
> 改完文档跑 `python scripts/check-links.py`，检查相对链接与锚点（0 断链才提交）。

## 许可

本手册采用 [MIT](LICENSE)。

发现新坑欢迎提 Issue——尤其是上面没列到的。
