# 命令速查

> 主手册：[把本地项目发布到 GitHub](../README.md) · 对应原 §9。
>
> 按「每天会用 / 撤销 / 找回 / 分支 / 远程 / 搜索 / 清理 / gh」分组。

## 9. 命令速查

### 9.1 每天都会用

```bash
git status -sb                 # 简短状态 + 分支
git add -p                     # 逐块暂存（比 -A 安全）
git commit -m "msg"            # 提交
git commit --amend             # 改上一次提交（没推过才能用）
git push                       # 推
git pull --rebase              # 拉并变基（历史干净）
git log --oneline --graph -20  # 看历史
git diff --stat                # 改了哪些文件
git switch -c feature          # 建分支并切过去
```

### 9.2 撤销

| 想做的事 | 命令 |
|---|---|
| 丢弃工作区某文件的改动 | `git restore <file>` |
| 取消暂存（保留改动） | `git restore --staged <file>` |
| 改上一条提交信息 | `git commit --amend -m "新信息"` |
| 补文件到上一条提交 | `git add <file> && git commit --amend --no-edit` |
| 撤销最近一次提交（保留改动） | `git reset --soft HEAD~1` |
| 撤销最近一次提交（连暂存一起） | `git reset HEAD~1` |
| 撤销最近一次提交（**丢弃改动**） | `git reset --hard HEAD~1` |
| 撤销**已推送**的提交 | `git revert <sha>`（产生反向提交，安全） |
| 撤销已推送的提交并强推 | `git reset --hard <sha> && git push --force-with-lease` |

> 已推送优先用 `revert`：不改历史，别人不用重新拉。
> 必须改历史时用 `--force-with-lease`，别用 `--force`（前者会在别人有新提交时拒绝）。

### 9.3 找回

```bash
git reflog                     # 所有 HEAD 移动记录，找回误删分支/误 reset 的第一站
git reset --hard HEAD@{3}      # 回到 reflog 里的某个位置
git checkout -b rescue <sha>   # 从某个 sha 建分支救回来
git fsck --lost-found          # 找游离对象
```

### 9.4 分支

```bash
git branch -a                  # 本地 + 远端分支
git branch -d old              # 删本地（已合并）
git branch -D old              # 强删（未合并）
git push origin --delete old   # 删远端分支
git push -u origin feature     # 首次推送并建立追踪
```

### 9.5 远程

```bash
git remote -v                        # 看远端地址
git remote set-url origin <url>      # 换地址（HTTPS ↔ SSH）
git fetch --prune                    # 拉取并清理已删除的远端分支
git remote add upstream <url>        # 加原仓库（fork 后同步上游用）
```

### 9.6 搜索

```bash
git grep -n "关键词"                  # 当前工作区
git grep --cached -n "关键词"          # 暂存区（发布前扫描用这个）
git log -S "关键词" --oneline         # 哪些提交增删了这个词
git log -G "正则" --oneline           # 同上，支持正则
git log --author="名字" --oneline      # 按作者
git blame <file>                     # 每行是谁改的
```

### 9.7 清理

```bash
git clean -n                   # 预演：会删哪些未追踪文件
git clean -fd                  # 真删（不可恢复）
git stash                      # 临时收起改动
git stash pop                  # 取回
git gc --prune=now             # 清理游离对象、压缩仓库
```

### 9.8 `gh` 常用

```bash
gh repo view --web                    # 浏览器打开当前仓库
gh repo clone <owner>/<repo>
gh repo edit --add-topic cli
gh pr create --fill                   # 从当前分支开 PR
gh pr checks                          # 看 CI
gh run list --limit 5                 # 最近的 workflow
gh run watch                          # 实时跟一个 run
gh release list
gh api repos/{owner}/{repo}/commits --jq '.[].commit.author.email' | sort -u
```

---

## 文档地图

- 主手册：[把本地项目发布到 GitHub](../README.md)

- [准备工作与发布前整理](getting-started.md) · [建仓、CI 与验收](workflow.md) · [打 Release 与许可证](publishing.md)
- [十二个坑与急诊室](faq.md) · [完整排错手册](troubleshooting.md) · [来源、致谢与附录](appendix.md)
