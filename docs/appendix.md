# 来源、致谢与附录

> 主手册：[把本地项目发布到 GitHub](../README.md) · 对应原 §13 与附录 B。
>
> 内容来源与许可说明，以及提交信息怎么写。

## 13. 来源与致谢

这份手册的内容分两类，来源都标清楚：

### 原创：实测得来

[§2.4 隐私扫描](getting-started.md#24-隐私扫描)的三条硬规矩、[§5.3 本地绿 CI 红的三类原因](workflow.md#53-本地绿ci-红的三个原因)、[§7 十二个坑](faq.md#7-十二个坑)、
[§8.4 网络不通时用 API 绕过 git 传输](faq.md#84-网络把-git-打死)、[附录 A 的脚本](publishing.md#附录-a发布脚本)——**都是实际操作中踩出来的**，
在别处找不到同样的记录。

### 整合：把散在各处的知识收拢

| 主题 | 主要来源 | 许可 |
|---|---|---|
| `.gitignore` 模板 | [github/gitignore](https://github.com/github/gitignore) | CC0 |
| 命令速查（[§9](commands.md#9-命令速查)） | [tiimgreen/github-cheat-sheet](https://github.com/tiimgreen/github-cheat-sheet)、[521xueweihan/git-tips](https://github.com/521xueweihan/git-tips) | MIT |
| 排错思路（[§10](faq.md#10-排错手册)） | [k88hudson/git-flight-rules](https://github.com/k88hudson/git-flight-rules) | CC BY-NC-SA 4.0 |
| 系统讲解 | [zhongyi-tong/git-recipes](https://github.com/zhongyi-tong/git-recipes) | 见仓库 |
| `gh` 用法 | [cli/cli](https://github.com/cli/cli) | MIT |

**重要说明**：上表列的是"概念来源"，不是逐字转载。
所有文字都是按本项目结构和场景重写的，没有复制原文段落——
这样既避免许可证冲突（git-flight-rules 是 NC 协议，原文转载会有问题），
也让内容贴合"发布"这个具体场景而不是泛泛讲 git。

### 官方文档（最权威）

- GitHub CLI 手册：<https://cli.github.com/manual/>
- GitHub REST 文档：<https://docs.github.com/rest>
- 从已有源码建仓：<https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github>
- 管理 Release：<https://docs.github.com/repositories/releasing-projects-on-github>
- Actions：<https://docs.github.com/actions>
- 许可证选择：<https://choosealicense.com>

### 工具

| 用途 | 工具 |
|---|---|
| 洗历史（替代 filter-branch） | [git-filter-repo](https://github.com/newren/git-filter-repo) |
| 密钥扫描 | [gitleaks](https://github.com/gitleaks/gitleaks)、[trufflehog](https://github.com/trufflesecurity/trufflehog) |
| 提交前拦截 | [pre-commit](https://github.com/pre-commit/pre-commit) |
| 大文件 | [Git LFS](https://git-lfs.com/) |

---

## 附录 B：提交信息怎么写

### 最小要求

说清"这次改了什么"，别写 `update`、`fix bug`。

```
❌ 修复 bug
❌ update
✅ 修复导出 CSV 时中文乱码：改用 UTF-8-SIG 编码
```

### Conventional Commits（可选，但很值）

```
<type>(<scope>): <subject>

<body>
```

| type | 含义 | 版本影响 |
|---|---|---|
| `feat` | 新功能 | 次版本 +1 |
| `fix` | 修 bug | 修订号 +1 |
| `docs` | 只改文档 | — |
| `refactor` | 重构，不改行为 | — |
| `perf` | 性能优化 | 修订号 +1 |
| `test` | 加测试 | — |
| `chore` | 构建、依赖、杂项 | — |
| `BREAKING CHANGE:` | 不兼容改动（写 body） | 主版本 +1 |

示例：

```
feat(export): 支持导出为 PDF

原来只能导 CSV。加了 PDF 导出，用 pdfkit，中文字体走系统字体，
找不到时退回内置子集。

Closes #42
```

好处：`gh release create --generate-notes` 能按 type 自动分类生成 Release 说明。

---

## 文档地图

- 主手册：[把本地项目发布到 GitHub](../README.md)

- [准备工作与发布前整理](getting-started.md) · [建仓、CI 与验收](workflow.md) · [打 Release 与许可证](publishing.md) · [命令速查](commands.md)
- [十二个坑与急诊室](faq.md) · [完整排错手册](troubleshooting.md)
