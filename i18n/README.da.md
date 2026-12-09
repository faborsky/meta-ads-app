# Meta Ads App

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · **🇩🇰 Dansk**

Et Python-CLI til at styre annoncer på Facebook og Instagram via Meta Marketing API v25.0. Til marketingfolk og iværksættere, der vil køre deres kampagner via en AI-agent (Claude Code) eller egne scripts i stedet for at klikke rundt i Ads Manager.

Ads Manager er langsom til gentaget arbejde, og det rå API kræver kode. Dette CLI giver en AI-agent eller dine scripts sikker adgang til kontoen: hver skrivning er først en prøvekørsel (dry-run), og alt nyt oprettes på pause, så intet begynder at bruge penge ved en fejl.

Forfatter: [Jindřich Fáborský](https://www.faborsky.com)

## Hvad det gør

- 52 kommandoer til kampagner, annoncesæt, annoncer, kreativer (inklusive FLEX og lead ads), insights og målgruppesøgning.
- Sikkert som standard: uden `--confirm` er hver skrivning kun en dry-run, og alt nyt oprettes PAUSED.
- Beskytter kontoen mod API-grænser (stopper ved 95 %) og fornyer 60-dages token med én kommando.
- Med skillen `/meta-ads` til Claude Code og stabilt `--json`-output til dine egne scripts.

## Hurtig start

```bash
git clone https://github.com/faborsky/meta-ads-app.git
cd meta-ads-app
./setup.sh          # creates .venv, installs dependencies, creates .env
# fill in .env (see the full English docs)
./run.sh account    # smoke test
```

Den fulde dokumentation (Meta API-adgang trin for trin, alle kommandoer, grænser) er på engelsk: **[README.md](../README.md)**.

## Licens

MIT · [LICENSE](../LICENSE)

## Forfatter

[Jindřich Fáborský](https://www.faborsky.com), marketingmand og underviser fra Brno i Tjekkiet. Jeg lærer marketingfolk at bygge deres egne værktøjer med AI.
