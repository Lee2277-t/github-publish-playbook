# 准备工作与发布前整理

> 主手册：[把本地项目发布到 GitHub](../README.md) · 对应原 §1–§2。
>
> 把工具装好、认证配通，再在提交前把不该传的东西挡在仓库外。

## 1. 准备工作

### 1.1 装什么

| 工具 | 用途 | 安装 |
|---|---|---|
| **git** | 版本控制本身 | [git-scm.com](https://git-scm.com/downloads) |
| **GitHub CLI (`gh`)** | 建仓、发 Release、查 CI，比手搓 API 省事 | 见下 |
| **curl** | 传 Release 资产 | 系统自带 |

```bash
# Windows
winget install --id GitHub.cli
# macOS
brew install gh
# Debian / Ubuntu
sudo apt install gh
```

验证：`git --version`、`gh --version`。

### 1.2 认证：三选一

| 方式 | 适合 | 缺点 |
|---|---|---|
| **HTTPS + Token** | 大多数情况，尤其公司网络只放行 443 | token 要自己管好 |
| **SSH 密钥** | 长期使用，免输密码 | 公司网络可能封 22 端口 |
| **`gh auth login`** | 最省事，自动配好 git 凭据 | 需要浏览器 |

#### 方式 A：HTTPS + Token

1. <https://github.com/settings/tokens> → **Generate new token (classic)**
2. 勾 scope：`repo`（私有仓库必需）、`workflow`（要推 CI 文件时必需）
3. 生成后**立刻复制**（只显示一次）
4. 首次 `git push`：用户名填 GitHub 用户名，密码栏**粘贴 token**

记住凭据：

```bash
git config --global credential.helper store     # ⚠️ 明文存 ~/.git-credentials
git config --global credential.helper 'cache --timeout=3600'   # 更安全，1 小时过期
```

Windows 装 Git for Windows 时自带 `manager`，走系统凭据管理器，比 `store` 安全。

#### 方式 B：SSH

```bash
ssh-keygen -t ed25519 -C "you@example.com"     # 一路回车
cat ~/.ssh/id_ed25519.pub                      # 复制到 github.com/settings/keys
ssh -T git@github.com                          # 看到 Hi <username>! 就成了
```

#### 方式 C：`gh auth login`（推荐）

```bash
gh auth login    # 选 GitHub.com → HTTPS → 浏览器登录
```

它会自动配好 git 的凭据助手。

### 1.3 用已有凭据让 `gh` 免登录

`gh` 没登录、但 git 已经存了凭据时，别重新授权——把凭据喂给它：

```bash
export GH_TOKEN=$(printf 'protocol=https\nhost=github.com\n\n' \
  | git credential fill | sed -n 's/^password=//p')

gh auth status
# ✓ Logged in to github.com account <username> (GH_TOKEN)
```

Windows PowerShell：

```powershell
$cred = "protocol=https`nhost=github.com`n`n" | git credential fill 2>$null
$env:GH_TOKEN = ($cred | Where-Object { $_ -like 'password=*' }) -replace '^password=',''
```

只管当前终端，关掉就没了，不往磁盘写第二份凭据。

> 提示 `Missing required token scopes: 'read:org'` 不影响个人仓库，只在操作组织仓库时要补。

### 1.4 身份与匿名邮箱

```bash
git config --global user.name  "Your Name"
git config --global user.email "you@example.com"
```

**邮箱会公开**——提交记录里任何人可见。想藏就用 GitHub 匿名邮箱：

```
<你的数字ID>+<用户名>@users.noreply.github.com
```

数字 ID 在 <https://github.com/settings/emails> 能看到。

---

## 2. 发布前：把东西整理干净

这一步比后面所有步骤都重要。

### 2.1 三分钟体检

```bash
# 顶层清单 + 各目录体积
du -sh */ 2>/dev/null | sort -rh | head -20

# 大文件（>5 MB）
find . -type f -size +5M -not -path './.git/*' -exec ls -lh {} \;
```

要警惕的：

| 类型 | 例子 | 处理 |
|---|---|---|
| **真实数据** | 客户资料、聊天记录、导出的表格 | 绝不入库 |
| **运行产物** | `out/`、`dist/`、`build/`、`*.log` | 加 `.gitignore` |
| **密钥令牌** | `.env`、`*.key`、`*.pem`、config 里的 token | 绝不入库 |
| **个人文档** | 交接文档、工作笔记、内部备注 | 加 `.gitignore` |
| **模型权重** | `*.onnx`、`*.pt`、`*.safetensors` | Release 资产 / LFS |
| **依赖目录** | `.venv/`、`node_modules/` | 加 `.gitignore` |

### 2.2 `.gitignore`：别自己编

用官方模板库 <https://github.com/github/gitignore>（CC0，随便抄）：

```bash
# Python
curl -s https://raw.githubusercontent.com/github/gitignore/main/Python.gitignore > .gitignore

# Node
curl -s https://raw.githubusercontent.com/github/gitignore/main/Node.gitignore > .gitignore

# 再加项目自己的
printf '\n.venv/\nout/\nsamples/\n*.log\n.env\n' >> .gitignore
```

通用补充（几乎每个项目都该有）：

```gitignore
# 编辑器
.vscode/
.idea/
*.swp

# 系统
.DS_Store
Thumbs.db
desktop.ini

# 密钥
.env
.env.*
*.key
*.pem
secrets.json

# 运行数据
*.log
tmp/
temp/
```

> 已经误提交的文件，加 `.gitignore` **不会**让它消失——见 [§5.3](troubleshooting.md#53-想让已追踪文件不再被追踪但保留本地)。

### 2.3 `.gitattributes`：统一换行

不写这个，Windows 的 CRLF 和 Linux 的 LF 互相污染，每个提交都显示"整个文件都改了"。

```gitattributes
* text=auto eol=lf

# 源码
*.py   text eol=lf
*.js   text eol=lf
*.ts   text eol=lf
*.css  text eol=lf
*.html text eol=lf
*.md   text eol=lf
*.json text eol=lf
*.yml  text eol=lf
*.sh   text eol=lf

# Windows 脚本必须 CRLF
*.bat  text eol=crlf
*.cmd  text eol=crlf
*.ps1  text eol=crlf

# 二进制，不转换
*.png  binary
*.jpg  binary
*.gif  binary
*.pdf  binary
*.zip  binary
*.onnx binary
```

### 2.4 隐私扫描

**这一步最容易假干净。**

#### 先扫描，再提交

```bash
git add -A

for pat in '1[3-9][0-9]{9}' 'qq\.com' 'wxid_[a-z0-9]+' \
           'ghp_[A-Za-z0-9]+' 'sk-[A-Za-z0-9]{20,}' \
           'C:\\Users' 'D:\\'; do
  echo "--- $pat ---"
  git grep --cached -nIE "$pat" | head -5
done
```

#### 三条硬规矩

**① `--cached` 必须排在模式前面。**

```bash
git grep -nIE 'pattern' --cached    # ❌ fatal: option '--cached' must come before non-option arguments
git grep --cached -nIE 'pattern'    # ✅
```

错误写法退出码 128、stdout 空。如果再把 stderr 丢掉（`2>/dev/null`），看到的就是"0 命中"——
**而实际上一个文件都没扫**。

这不是假设：曾因此漏掉一个 IM 账号 ID，在公开仓库里躺了一整天才发现。

**② 检查退出码。**

| 退出码 | 含义 |
|---|---|
| `0` | 有命中 |
| `1` | 真的没有命中 |
| `≥2` | **命令本身出错了**，结果无效 |

**③ 先跑正例自检。**

```bash
git grep --cached -lIE '.' | head -3    # 必须能扫出东西
```

扫不出来就说明命令坏了，此时的"0 命中"不能当证据。

#### 用专门工具

```bash
# gitleaks：按规则库扫密钥，能扫历史提交
gitleaks detect --source . --verbose

# trufflehog
trufflehog git file://. --only-verified
```

手写正则只能覆盖你想到的模式；工具覆盖几百种真实泄漏形态。

#### 看位置，不看数量

- 在 `README.md` 的示例里 → 正常（但要用明显假的：`13800000000`、`example@example.com`）
- 在 `scripts/*.py` 的**硬编码路径**里 → 通常真泄漏
- 在测试夹具里 → 确认是合成数据

### 2.5 体积

| 项目 | 限制 |
|---|---|
| 单文件 | 100 MB 硬限制（超过直接拒绝推送） |
| 单文件提醒 | 50 MB |
| 仓库建议 | < 1 GB |
| Release 单个资产 | 2 GB |

超过 50 MB 先问：**它该不该进 git？**

```bash
git lfs install
git lfs track "*.onnx"
git add .gitattributes
```

> LFS 免费额度 1 GB 存储 / 1 GB 月流量。

---

## 文档地图

- 主手册：[把本地项目发布到 GitHub](../README.md)

- [建仓、CI 与验收](workflow.md) · [打 Release 与许可证](publishing.md) · [命令速查](commands.md)
- [十二个坑与急诊室](faq.md) · [完整排错手册](troubleshooting.md) · [来源、致谢与附录](appendix.md)
