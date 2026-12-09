# Meta Ads App

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · **🇸🇪 Svenska** · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

Ett Python-CLI för att hantera annonser på Facebook och Instagram via Meta Marketing API v25.0. För marknadsförare och grundare som vill sköta sina kampanjer via en AI-agent (Claude Code) eller egna skript i stället för att klicka runt i Ads Manager.

Ads Manager är långsamt för återkommande arbete, och det råa API:et kräver kod. Det här CLI:t ger en AI-agent eller dina skript säker åtkomst till kontot: varje skrivning är först en provkörning (dry-run) och allt nytt skapas pausat, så inget börjar spendera av misstag.

Författare: [Jindřich Fáborský](https://www.faborsky.com)

## Vad det gör

- 52 kommandon för kampanjer, annonsgrupper, annonser, kreativ (inklusive FLEX och lead ads), insights och målgruppssökning.
- Säkert som standard: utan `--confirm` är varje skrivning bara en dry-run, och allt nytt skapas PAUSED.
- Skyddar kontot mot API-gränser (stannar vid 95 %) och förnyar 60-dagarstoken med ett kommando.
- Med skillen `/meta-ads` för Claude Code och stabil `--json`-utdata för dina egna skript.

## Snabbstart

```bash
git clone https://github.com/faborsky/meta-ads-app.git
cd meta-ads-app
./setup.sh          # creates .venv, installs dependencies, creates .env
# fill in .env (see the full English docs)
./run.sh account    # smoke test
```

Den fullständiga dokumentationen (Meta API-åtkomst steg för steg, alla kommandon, gränser) finns på engelska: **[README.md](../README.md)**.

## Licens

MIT · [LICENSE](../LICENSE)

## Författare

[Jindřich Fáborský](https://www.faborsky.com), marknadsförare och utbildare från Brno i Tjeckien. Jag lär marknadsförare att bygga egna verktyg med AI.
