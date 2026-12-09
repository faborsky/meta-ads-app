# Meta Ads App

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · **🇨🇳 简体中文** · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

一个用 Python 写的命令行工具，通过 Meta Marketing API v25.0 管理 Facebook 和 Instagram 广告。适合想用 AI 代理（Claude Code）或自己的脚本来管理广告系列、而不是在广告管理工具里一个个点的营销人员和创业者。

广告管理工具做重复工作太慢，直接调用 API 又得写代码。这个 CLI 让 AI 代理或你的脚本安全地操作广告账户：每次写入默认先做模拟（dry-run），新建的一切都处于暂停状态，不会误花一分钱。

作者：[Jindřich Fáborský](https://www.faborsky.com)

## 功能

- 52 个命令，覆盖广告系列、广告组、广告、创意（包括 FLEX 和潜在客户广告）、数据洞察和定向搜索。
- 默认安全：不加 `--confirm` 的写入只做 dry-run，新建对象一律为 PAUSED。
- 保护账户不触发 API 限额（到 95 % 自动停止），一条命令续期 60 天 token。
- 自带 Claude Code 的 `/meta-ads` 技能，并提供稳定的 `--json` 输出，方便接入你自己的脚本。

## 快速开始

```bash
git clone https://github.com/faborsky/meta-ads-app.git
cd meta-ads-app
./setup.sh          # creates .venv, installs dependencies, creates .env
# fill in .env (see the full English docs)
./run.sh account    # smoke test
```

完整文档（逐步获取 Meta API 权限、全部命令、限额）为英文：**[README.md](../README.md)**。

## 许可证

MIT · [LICENSE](../LICENSE)

## 作者

[Jindřich Fáborský](https://www.faborsky.com)，来自捷克布尔诺的营销人和讲师，教营销人员用 AI 自己做工具。
