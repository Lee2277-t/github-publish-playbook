# 建仓、CI 与验收

> 主手册：[把本地项目发布到 GitHub](../README.md) · 对应原 §3、§5、§6。
>
> 从 `git init` 到第一次推送，接上 CI，最后按清单逐项验收。

## 3. 建仓与推送

### 3.1 初始化

```bash
git init -b main        # 关键：指定 main，否则老版本 git 建成 master
```

### 3.2 第一次提交并推送

#### 方式 A：`gh`（最简单）

```bash
git add -A
git commit -m "初始提交"
gh repo create my-app --source . --public --push --description "一句话说明"
```

| 参数 | 作用 |
|---|---|
| `--public` / `--private` | 可见性 |
| `-d, --description` | 描述（支持中文，`gh` 自己处理编码） |
| `--push` | 推送本地提交 |
| `--add-readme` | 顺便建 README（本地已有就别加） |

#### 方式 B：网页建仓 + 手动关联

1. 网页 New repository，**不要**勾 "Initialize with README"（否则推送冲突）
2. 本地：

```bash
git remote add origin https://github.com/<username>/my-app.git
git push -u origin main
```

#### 方式 C：纯 REST API

```bash
curl -s -X POST https://api.github.com/user/repos \
  -H "Authorization: token $TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -d '{"name":"my-app","private":false,"description":"一句话说明"}'
```

**中文描述要小心**：PowerShell 的 `Invoke-RestMethod -Body "<字符串>"` 用系统 ANSI 编码发送，
中文变 `??????`。先转 UTF-8 字节：

```powershell
$bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
Invoke-RestMethod -Uri $url -Method Patch -Headers $h -Body $bytes `
  -ContentType 'application/json; charset=utf-8'
```

或者直接用 `gh`——它按 UTF-8 发。

### 3.3 补充仓库信息

```bash
gh repo edit --description "中文描述" --add-topic python --add-topic cli
gh repo edit --homepage "https://example.com"
```

话题（topics）能让别人搜到，花两分钟想 3–5 个。

---

## 5. 持续集成（CI）

CI 的价值：**证明这个仓库在别人的机器上也能跑起来。**

### 5.1 最小工作流

`.github/workflows/tests.yml`：

```yaml
name: tests

on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: pip
      - run: pip install -r requirements.txt
      - run: python -m unittest discover -s tests -v
```

Node 版：

```yaml
      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: npm
      - run: npm ci
      - run: npm test
```

### 5.2 跨平台

**办法一：矩阵**

```yaml
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    runs-on: ${{ matrix.os }}
```

**办法二：让测试自己跳过**（推荐，代价小）

```python
import unittest
from pathlib import Path

CJK_FONTS = Path("C:/Windows/Fonts/simhei.ttf").exists()

@unittest.skipUnless(CJK_FONTS, "需要系统中文字体，CI 上没有")
class ChinesePdfTests(unittest.TestCase):
    ...
```

### 5.3 "本地绿、CI 红"的三个原因

| 现象 | 原因 | 改法 |
|---|---|---|
| 导入阶段 `ImportError`/`FileNotFoundError` | 模块顶层就打开系统字体、读配置 | 改惰性加载 |
| "仓库里应该有某文件"失败 | 那是生成物，没进仓库 | `skipUnless(文件存在, "先跑生成命令")` |
| 时间断言失败 | 写死 `+08:00` | 加环境守卫，或改 UTC 比较 |

**最值钱的验证**：推完之后在**另一个目录**克隆下来跑一遍。

```bash
git clone https://github.com/<username>/<repo>.git /tmp/clone_test
cd /tmp/clone_test && <跑你的测试>
```

能抓到的都是本地抓不到的：绝对路径、缺字体、缺语料、时区假设、`.gitignore` 漏掉的依赖。

---

## 6. 验收清单

### 仓库

- [ ] 默认分支是 `main`
- [ ] 描述是正常中文/英文，不是 `??????`
- [ ] 有话题（topics）
- [ ] LICENSE 存在且 GitHub 侧识别正确（仓库页右上角显示）
- [ ] README 写了"这是什么、怎么跑、许可证"

### 内容

- [ ] 远端文件数 == 本地 `git ls-files`
- [ ] 没有 `.env` / `*.key` / 密钥
- [ ] 没有个人路径、真实数据、真实联系方式
- [ ] 大文件检查过

### 功能

- [ ] 干净克隆能装依赖
- [ ] 干净克隆测试能过（或明确跳过并说明原因）
- [ ] CI 是绿的

### Release

- [ ] 标签格式对（`v1.0.0`）
- [ ] 资产名是 ASCII
- [ ] 资产大小和本地一致
- [ ] 说明写了"这个版本能干什么"

核对命令：

```bash
gh api repos/<owner>/<repo>/git/trees/main?recursive=1 \
  --jq '[.tree[]|select(.type=="blob")]|length'      # 远端文件数
git ls-files | wc -l                                  # 本地文件数
gh run list --limit 3                                 # CI
gh release view v1.0.0 --json assets --jq '.assets[]|"\(.name) \(.size)"'
```

---

## 文档地图

- 主手册：[把本地项目发布到 GitHub](../README.md)

- [准备工作与发布前整理](getting-started.md) · [打 Release 与许可证](publishing.md) · [命令速查](commands.md)
- [十二个坑与急诊室](faq.md) · [完整排错手册](troubleshooting.md) · [来源、致谢与附录](appendix.md)
