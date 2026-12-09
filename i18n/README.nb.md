# Meta Ads App

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · **🇳🇴 Norsk** · [🇩🇰 Dansk](README.da.md)

Et Python-CLI for å styre annonser på Facebook og Instagram via Meta Marketing API v25.0. For markedsførere og gründere som vil drive kampanjene sine via en AI-agent (Claude Code) eller egne skript i stedet for å klikke seg rundt i Ads Manager.

Ads Manager er tregt for repeterende arbeid, og det rå API-et krever kode. Dette CLI-et gir en AI-agent eller skriptene dine trygg tilgang til kontoen: hver skriving er først en prøvekjøring (dry-run), og alt nytt opprettes pauset, så ingenting begynner å bruke penger ved en feil.

Forfatter: [Jindřich Fáborský](https://www.faborsky.com)

## Hva det gjør

- 52 kommandoer for kampanjer, annonsesett, annonser, kreativer (inkludert FLEX og lead ads), insights og målgruppesøk.
- Trygt som standard: uten `--confirm` er hver skriving bare en dry-run, og alt nytt opprettes PAUSED.
- Beskytter kontoen mot API-grenser (stopper ved 95 %) og fornyer 60-dagers token med én kommando.
- Med skillen `/meta-ads` for Claude Code og stabil `--json`-utdata for egne skript.

## Hurtigstart

```bash
git clone https://github.com/faborsky/meta-ads-app.git
cd meta-ads-app
./setup.sh          # creates .venv, installs dependencies, creates .env
# fill in .env (see the full English docs)
./run.sh account    # smoke test
```

Den fullstendige dokumentasjonen (Meta API-tilgang trinn for trinn, alle kommandoer, grenser) er på engelsk: **[README.md](../README.md)**.

## Lisens

MIT · [LICENSE](../LICENSE)

## Forfatter

[Jindřich Fáborský](https://www.faborsky.com), markedsfører og underviser fra Brno i Tsjekkia. Jeg lærer markedsførere å bygge egne verktøy med AI.
