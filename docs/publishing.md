# 打 Release 与许可证

> 主手册：[把本地项目发布到 GitHub](../README.md) · 对应原 §4、§11 与附录 A。
>
> 版本号、Release 资产、源码包、仓库自带的发布脚本，以及许可证怎么选。

## 4. 打 Release

Release 是"给外面人下载的东西"。构建产物、模型权重放这里，别塞进 git 历史。

### 4.1 标签规范

语义化版本 `v主.次.修`：

| 场景 | 版本变化 |
|---|---|
| 修 bug，不改接口 | `v1.0.0` → `v1.0.1` |
| 加功能，向后兼容 | `v1.0.1` → `v1.1.0` |
| 不兼容改动 | `v1.1.0` → `v2.0.0` |

```bash
git tag -a v1.0.0 -m "第一个可用版本"
git push origin v1.0.0          # 或 --tags 推全部
```

### 4.2 发 Release

```bash
gh release create v1.0.0 --title "v1.0.0" --notes "第一个可用版本"
gh release create v1.0.0 --title "v1.0.0" --notes-file RELEASE_NOTES.md
gh release create v1.0.0 --generate-notes        # 按提交自动生成
```

### 4.3 挂资产

```bash
gh release create v1.0.0 ./dist/my-app.zip ./dist/my-app.tar.gz \
  --title "v1.0.0" --notes-file RELEASE_NOTES.md
```

**资产名只能用 ASCII。**

真实教训：上传 `项目-源码分享包.zip`，GitHub 上变成 `-.-.zip`——中文在 URL 拼接时被吃掉。
用拼音或英文命名（`myapp-src-v1.0.0.zip`），中文说明写正文里。

### 4.4 源码包：用 `git archive`

想让"下载包 == 仓库内容"，别手写文件清单：

```bash
git archive --prefix=my-app/ -o my-app-src-v1.0.0.zip HEAD
```

只打包已追踪文件，天然排除 `.gitignore` 里的东西。

### 4.5 更新已发布的 Release

```bash
gh release edit v1.0.0 --notes-file NEW_NOTES.md    # 改说明
gh release upload v1.0.0 ./dist/extra.zip           # 补资产
gh api -X DELETE repos/<owner>/<repo>/releases/assets/<id>   # 删资产
```

**资产不能覆盖，只能删了重传。** 名字带版本号能省事。

---

## 11. 许可证怎么选

| 许可证 | 别人能做什么 | 典型场景 |
|---|---|---|
| **MIT** | 随便用、改、闭源卖，保留版权声明 | 希望尽可能多人用 |
| **Apache-2.0** | 同 MIT，另加专利授权 | 企业项目 |
| **GPL-3.0** | 分发修改版必须开源 | 希望改进回流 |
| **AGPL-3.0** | 同 GPL，**且通过网络提供服务也要开源** | 防止被做成闭源 SaaS |
| **CC0 / Unlicense** | 完全放弃权利 | 公共领域素材 |
| **CC-BY-4.0** | 署名即可随意用 | 文档、教程、数据集 |

**放哪里**：

```
LICENSE            ← 全文
README.md          ← 末段写一句"本项目采用 XXX 许可证"
package.json       ← Node 项目再加 "license": "AGPL-3.0-only"
```

**AGPL 一句话**：管的是"改了代码 + 通过网络给别人用 + 不公开源码"；
自己用、给同事拷、公司内网搭、收钱做服务，都不受影响。

**文档类项目**用 **CC-BY-4.0** 比代码许可证更合适——它按"署名"授权，
不涉及"源码""分发"这些代码概念。想彻底放开用 **CC0**。

---

## 附录 A：发布脚本

仓库带两个跨平台脚本：

- `scripts/publish.sh` — macOS / Linux / WSL / Git Bash
- `scripts/publish.ps1` — Windows PowerShell

```bash
# 先预演，看它准备做什么
./scripts/publish.sh --name my-app --description "一句话说明" --tag v1.0.0 --dry-run

# 确认没问题再真跑
./scripts/publish.sh --name my-app --description "一句话说明" --tag v1.0.0
```

流程：隐私扫描（带正例自检）→ 检查忽略清单 → 提交 → 建仓 → 推 → 打标签 →
生成源码包 → 发 Release → 打印验收结果。

隐私扫描命中时**默认中止**，确认无误加 `--force` 才继续。

---

## 文档地图

- 主手册：[把本地项目发布到 GitHub](../README.md)

- [准备工作与发布前整理](getting-started.md) · [建仓、CI 与验收](workflow.md) · [命令速查](commands.md)
- [十二个坑与急诊室](faq.md) · [完整排错手册](troubleshooting.md) · [来源、致谢与附录](appendix.md)
