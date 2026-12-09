# Meta Ads App

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · **🇩🇪 Deutsch** · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

Python-CLI zur Verwaltung von Facebook- und Instagram-Anzeigen über die Meta Marketing API v25.0. Für Marketer und Gründer, die ihre Kampagnen über einen KI-Agenten (Claude Code) oder eigene Skripte steuern wollen, statt sich durch den Werbeanzeigenmanager zu klicken.

Der Werbeanzeigenmanager ist für wiederkehrende Arbeit zu langsam, und die rohe API verlangt Programmierung. Dieses CLI gibt einem KI-Agenten oder deinen Skripten sicheren Zugriff auf das Konto: Jeder Schreibvorgang ist zunächst ein Probelauf (Dry-Run), und alles Neue wird pausiert angelegt, damit nichts versehentlich Budget ausgibt.

Autor: [Jindřich Fáborský](https://www.faborsky.com)

## Was es kann

- 52 Befehle für Kampagnen, Anzeigengruppen, Anzeigen, Creatives (inkl. FLEX und Lead Ads), Insights und Targeting-Suche.
- Standardmäßig sicher: Ohne `--confirm` ist jeder Schreibvorgang nur ein Dry-Run, alles Neue entsteht PAUSED.
- Schützt das Konto vor API-Limits (stoppt bei 95 %) und verlängert den 60-Tage-Token mit einem Befehl.
- Mit dem Skill `/meta-ads` für Claude Code und stabiler `--json`-Ausgabe für eigene Skripte.

## Schnellstart

```bash
git clone https://github.com/faborsky/meta-ads-app.git
cd meta-ads-app
./setup.sh          # creates .venv, installs dependencies, creates .env
# fill in .env (see the full English docs)
./run.sh account    # smoke test
```

Die vollständige Dokumentation (Meta-API-Zugang Schritt für Schritt, alle Befehle, Limits) gibt es auf Englisch: **[README.md](../README.md)**.

## Lizenz

MIT · [LICENSE](../LICENSE)

## Autor

[Jindřich Fáborský](https://www.faborsky.com), Marketer und Dozent aus Brno, Tschechien. Ich bringe Marketern bei, mit KI eigene Tools zu bauen.
