# 十二个坑、急诊室与常见问题

> 主手册：[把本地项目发布到 GitHub](../README.md) · 对应原 §7、§8、§10、§12。
>
> 踩过的坑、出事后的急救步骤、常见问题；完整排错见 [排错手册](troubleshooting.md)。

## 7. 十二个坑

### 坑 1 · 中文描述变成 `??????`

**原因**：PowerShell 的 `Invoke-RestMethod -Body "<字符串>"` 用系统 ANSI 编码发送。

```powershell
gh repo edit --description "中文描述"       # ✅ 用 gh
# 或
$bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
Invoke-RestMethod ... -Body $bytes -ContentType 'application/json; charset=utf-8'
```

已写坏的原地改：`gh repo edit --description "正确的描述"`。

### 坑 2 · Release 资产名被吃掉

中文进 URL 被替换。资产名用 ASCII，中文说明放正文。

### 坑 3 · `src refspec main does not match any`

本地分支叫 `master`。`git branch -M main` 再推；新建时用 `git init -b main`。

### 坑 4 · 改许可证改变不了已经发出去的授权

授权一旦给出不能撤销，改许可证只管之后的版本。
**推论**：fork 别人仓库不要改 LICENSE，对上游毫无作用。

### 坑 5 · 干净克隆里测试全红

三类原因、三种改法见 [§5.3](workflow.md#53-本地绿ci-红的三个原因)。

反面教材：

```python
# ❌ 模块顶层打开字体，任何 import 都会崩
_FONTS = {"song": fitz.Font(fontfile="C:/Windows/Fonts/simsun.ttc")}

# ✅ 第一次真正用到时才打开
_FONT_CACHE = {}
def _font(name):
    if name not in _FONT_CACHE:
        path = FONT_PATHS[name]
        if not os.path.exists(path):
            raise RuntimeError(f"缺少字体 {path}：Windows 自带，Linux 装 fonts-wqy-zenhei")
        _FONT_CACHE[name] = fitz.Font(fontfile=path)
    return _FONT_CACHE[name]
```

前者的后果不是"生成报错"，而是**连测试都跑不起来**。

### 坑 6 · 私有文件混进仓库

1. **先写 `.gitignore`**，再 `git add`
2. `git add -A` 后先看清单：`git status --short`
3. 预演：`git add --dry-run .`
4. 已提交：`git rm -r --cached <路径>`——**历史里还在**，要真清见 [§8.2](#82-误传了个人文件非密钥)

### 坑 7 · PowerShell 读 `.ps1` 报一堆语法错

Windows PowerShell 5.1 读**无 BOM 的 UTF-8** `.ps1` 时按系统 ANSI（中文是 GBK）解析，
中文变乱码、引号配对被破坏。

```powershell
$text = [System.IO.File]::ReadAllText($path, [System.Text.Encoding]::UTF8)
[System.IO.File]::WriteAllText($path, $text, (New-Object System.Text.UTF8Encoding($true)))
```

PowerShell 7（`pwsh`）没这问题，但别人可能用 5.1，存 BOM 更稳。

### 坑 8 · `git grep` 写了"0 命中"，其实命令根本没跑

`--cached` 位置写错。详见 [§2.4](getting-started.md#24-隐私扫描)。

### 坑 9 · 推完不算完，要验远端实际内容

把输出管道给 `Select-String` / `grep` 过滤，错误信息也被滤掉，屏幕上却一片空白。

1. 别用过滤器处理推送输出——看 `$LASTEXITCODE` / `$?`，或看全量
2. 验收读远端：`gh api .../git/ref/heads/main`，或克隆下来看

### 坑 10 · 用 API 建提交，会把账号主邮箱写进去

`POST /git/commits` 不指定 `author`/`committer` 时，GitHub 用账号主邮箱兜底，公开可见。

```powershell
author    = @{ name='Your Name'; email='<数字ID>+<用户名>@users.noreply.github.com'; date=$now }
committer = @{ name='Your Name'; email='<同上>'; date=$now }
```

自查：

```bash
gh api repos/<owner>/<repo>/commits --jq '.[].commit.author.email' | sort -u
```

### 坑 11 · 本地和远端提交哈希对不上

`git status` 干净，但 `HEAD` 和远端不同。**先比树**：

```bash
git write-tree                                        # 本地
gh api repos/<o>/<r>/git/commits/HEAD --jq .tree.sha   # 远端
```

一样就说明内容完全一致，只差提交元数据；`git fetch && git reset --hard origin/main` 对齐。

**别手工拼提交对象凑哈希**——tree、作者、时间戳、消息尾换行、时区全对齐也未必匹配，实测 8 种组合都失败。

---

### 坑 12 · `.gitattributes` / `.gitignore` 带了 BOM，第一行失效

**症状**：git 报 `统一换行 is not a valid attribute name: .gitattributes:1`，
或者 `.gitignore` 的第一条规则明明写了却不起作用。

**原因**：文件开头有 UTF-8 BOM（`EF BB BF`）。`.gitattributes` / `.gitignore` 是**逐行纯文本解析**的，
BOM 会被当成第一行内容的一部分，于是注释变成"属性名"、第一条规则变成"带前缀的模式"。

**怎么来的**：Windows PowerShell 5.1 的 `Set-Content -Encoding UTF8` **默认写 BOM**。
写 `.md`、`.py` 没事（大多数工具能跳过 BOM），但这两个点文件不行。

**修法**：写成无 BOM 的 UTF-8。

```powershell
$enc = New-Object System.Text.UTF8Encoding($false)     # $false = 不加 BOM
[System.IO.File]::WriteAllLines('C:\path\.gitattributes', $lines, $enc)
```

或者用 PowerShell 6+（`pwsh`）的 `Set-Content -Encoding utf8NoBOM`。

**注意跟[坑 7](#坑-7--powershell-读-ps1-报一堆语法错)的区别**：
`.ps1` **要** BOM（否则 5.1 按 ANSI 解析），`.gitattributes` / `.gitignore` **不能**要 BOM。
两类文件要求相反，别一刀切。

---

## 8. 急诊室：出事了怎么办

### 8.1 误传了密钥 / token

**顺序很重要：先撤销，再清理。**

1. **立刻作废**：GitHub → Settings → Developer settings → Tokens → Revoke；
   云服务密钥去对应控制台禁用
2. 删除文件并提交
3. **洗历史**（旧提交里还在）：

```bash
pip install git-filter-repo

# 把字符串从所有历史换掉
git filter-repo --replace-text <(echo 'literal:AKIAIOSFODNN7EXAMPLE==>REMOVED')

# 或删掉某文件的所有历史
git filter-repo --path secrets.json --invert-paths

git push --force --all
```

4. **假设它已泄露**：查该密钥对应账号的异常操作、账单变化
5. 涉及很多人时可请求 GitHub 清理缓存：<https://github.com/contact>

> 私有仓库也当公开处理——协作者、GitHub 员工、曾 fork 过的人都能看到。

### 8.2 误传了个人文件（非密钥）

```bash
git rm --cached path/to/private.pdf
printf 'path/to/private.pdf\n' >> .gitignore
git commit -m "移除个人文件"
git push

# 历史里还在，要真清：
git filter-repo --path path/to/private.pdf --invert-paths
git push --force --all
```

`filter-repo` 会自动清备份引用，`filter-branch` 不会，需手动：

```bash
git for-each-ref --format='%(refname)' refs/original | xargs -n1 git update-ref -d
git reflog expire --expire=now --all
git gc --prune=now
```

### 8.3 想删仓库

```bash
gh repo delete <owner>/<repo> --yes
```

删之前想清楚：fork 出去的副本、别人本地的克隆、搜索引擎缓存都不会消失。

### 8.4 网络把 git 打死

**症状**：`schannel: failed to receive handshake`、`OpenSSL SSL_read: unexpected eof`、
`RPC failed; curl 56`，但浏览器能打开 GitHub。

**排查顺序**：

1. **代理**。系统代理开着但 git 没走，或代理不支持 git 的 TLS 握手。关掉代理试，或给 `github.com` 设直连
2. **换协议**：`git remote set-url origin git@github.com:...`
3. **换端口**（公司封 22）：`~/.ssh/config` 里写
   ```
   Host github.com
     Hostname ssh.github.com
     Port 443
   ```
4. **临时降级**：`git -c http.sslBackend=openssl fetch`、`git -c http.version=HTTP/1.1 fetch`

**实在不行，用 API 绕过 git 传输**：

```powershell
# 1) 给改动文件建 blob（base64，避开编码坑）
POST /repos/{o}/{r}/git/blobs        @{ content = $base64; encoding = 'base64' }
# 2) base_tree + 覆盖项 + 删除项（sha = null）建树
POST /repos/{o}/{r}/git/trees        @{ base_tree = $old; tree = @(...) }
# 3) 建提交（parents = @() 就是全新的根提交）
POST /repos/{o}/{r}/git/commits      @{ message = ...; tree = $tree.sha; parents = @() }
# 4) 强制更新引用
PATCH /repos/{o}/{r}/git/refs/heads/main   @{ sha = $commit.sha; force = $true }
```

**动引用前先比树**：`/git/trees/<sha>?recursive=1` 数文件，只少掉该少的再动手。

> 被换掉的历史成为**不可达对象**，只有知道旧 SHA 才能取到；要彻底清只能删库重建。

---

## 10. 排错手册

**「我干了 XX，怎么救」的完整版单独成册了 → [`docs/troubleshooting.md`](troubleshooting.md)**

那份手册按「搜报错原文」组织，**42 个场景 + 24 条报错索引**。这里只留最常用的六条：

| 症状 | 一句话解法 |
|---|---|
| `push` 被拒（non-fast-forward） | `git pull --rebase && git push` |
| `src refspec main does not match any` | 分支叫 `master`：`git branch -M main` |
| 提交到了错误分支 | 没推：`git branch 正确名 && git reset --hard HEAD~1` |
| 误 `reset --hard` 丢了提交 | `git reflog` 找到位置 → `git reset --hard HEAD@{n}` |
| 误删分支 | `git reflog` 找 sha → `git checkout -b 名字 <sha>` |
| 想撤销已推送的提交 | `git revert <sha> && git push`（别强推） |

其余（冲突、rebase 搞乱、大文件、密钥泄露、认证失败、TLS 中断、多账号、
fork 同步、仓库改名、克隆太慢……）都在分册里。

---

## 12. 常见问题

**Q：仓库能改私有吗？改了之后公开的内容会消失吗？**
能改（Settings → Danger Zone）。改后新访客看不到，但已 fork / 克隆 / 缓存的内容不会消失。

**Q：`gh` 提示 token 缺 `read:org`？**
个人仓库不需要。组织仓库时才补：`gh auth refresh -h github.com`。

**Q：`git push` 一直要输密码？**
凭据助手没配好。Windows 用 `manager`，Linux 用 `credential.helper cache`。

**Q：历史里有个大文件，删了文件还是推不上去？**
历史里的 blob 还在。`git filter-repo --path <file> --invert-paths`，
或 `git lfs migrate import`。

**Q：Release 资产能覆盖吗？**
不能。删了重传，或用不同文件名。

**Q：怎么知道别人下载了多少次？**

```bash
gh api repos/<o>/<r>/releases --jq '.[].assets[].download_count'
```

**Q：Actions 免费额度？**
公开仓库免费无限。私有仓库 GitHub Free 每月 2000 分钟（Windows runner ×2，macOS ×10）。

**Q：必须写 README 吗？**
技术上不必，实际上不写等于没人会用。最低限度：一句话说明 + 一条能跑起来的命令 + 许可证。

---

## 文档地图

- 主手册：[把本地项目发布到 GitHub](../README.md)

- [准备工作与发布前整理](getting-started.md) · [建仓、CI 与验收](workflow.md) · [打 Release 与许可证](publishing.md) · [命令速查](commands.md)
- [完整排错手册](troubleshooting.md) · [来源、致谢与附录](appendix.md)
