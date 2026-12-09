# Meta Ads App

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · **🇯🇵 日本語** · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

Meta Marketing API v25.0 経由で Facebook と Instagram の広告を管理する Python 製 CLI です。広告マネージャでクリックを繰り返す代わりに、AI エージェント（Claude Code）や自作スクリプトでキャンペーンを運用したいマーケターや創業者向け。

広告マネージャは繰り返し作業には遅く、API を直接使うにはコードが必要です。この CLI は AI エージェントやスクリプトに安全なアカウント操作を提供します。書き込みはまずドライランで検証され、新規作成はすべて一時停止状態なので、誤って配信が始まることはありません。

作者：[Jindřich Fáborský](https://www.faborsky.com)

## できること

- キャンペーン、広告セット、広告、クリエイティブ（FLEX とリード広告を含む）、インサイト、ターゲティング検索をカバーする 52 のコマンド。
- デフォルトで安全：`--confirm` なしの書き込みはドライランのみ、新規作成はすべて PAUSED。
- API の上限からアカウントを保護（95 % で停止）し、60 日間のトークンをコマンド 1 つで更新。
- Claude Code 用の `/meta-ads` スキルと、自作スクリプト向けの安定した `--json` 出力付き。

## クイックスタート

```bash
git clone https://github.com/faborsky/meta-ads-app.git
cd meta-ads-app
./setup.sh          # creates .venv, installs dependencies, creates .env
# fill in .env (see the full English docs)
./run.sh account    # smoke test
```

完全なドキュメント（Meta API アクセスの手順、全コマンド、上限）は英語です：**[README.md](../README.md)**

## ライセンス

MIT · [LICENSE](../LICENSE)

## 作者

[Jindřich Fáborský](https://www.faborsky.com)、チェコ・ブルノ在住のマーケター・講師。マーケターが AI で自分のツールを作れるよう教えています。
