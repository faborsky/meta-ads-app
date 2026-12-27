# Meta Ads App

[🇬🇧 English](README.md) · **🇨🇿 Čeština** · [🇪🇸 Español](i18n/README.es.md) · [🇧🇷 Português](i18n/README.pt-BR.md) · [🇩🇪 Deutsch](i18n/README.de.md) · [🇫🇷 Français](i18n/README.fr.md) · [🇨🇳 简体中文](i18n/README.zh-CN.md) · [🇯🇵 日本語](i18n/README.ja.md) · [🇸🇪 Svenska](i18n/README.sv.md) · [🇳🇴 Norsk](i18n/README.nb.md) · [🇩🇰 Dansk](i18n/README.da.md)

Python CLI pro správu reklam na Facebooku a Instagramu přes Meta Marketing API v25.0. Pro marketéry a foundery, kteří chtějí kampaně řídit přes AI agenta (Claude Code) nebo vlastními skripty, místo klikání v Ads Manageru.

Autor: [Jindřich Fáborský](https://www.faborsky.cz) · kurz [AI First](https://aifirst.cz)

> 🆕 Aktuální verze **2.7.0**, historie verzí: **[CHANGELOG.md](CHANGELOG.md)**. Chceš vědět o nových verzích? Dej repu **Watch → Custom → Releases**.

> [!TIP]
> **Appka je zdarma a je tvoje.** Naklonuj si ji, používej ji, přestav si ji po svém.
>
> Nevíš, jak ji rozjet? Nebo chceš AI v marketingu používat systematicky: řídit z jednoho místa všechny kanály, automatizovat rutinu, postavit si vlastní znalostní bázi a vibe codovat si nástroje na míru své firmě? To učím v kurzu **[AI First](https://aifirst.cz)**. Tahle appka je v něm vysvětlená i s tím, jak si postavit vlastní.

## 🆕 Co je nového (2.7.0)

- **`creative-create --type placement` kontroluje poměr stran** (#9, navrhl **@digivibecz**): přečte si rozměry obrázků z knihovny účtu a varuje, když `--story-image` není 9:16, `--feed-image` 4:5 nebo `--image-hash` 1:1. Meta prohozené obrázky bez řečí přijme, i ve `validate_only`. Jen varuje, zápis nezastaví.

## Co bylo nového ve 2.6.0

- **`creative-create --type placement`**: jeden motiv v několika poměrech stran, každé umístění dostane svůj obrázek — `--story-image` (9:16) pro Stories + Reels, `--feed-image` (4:5) pro feedy + Explore, `--image-hash` (1:1) pro zbytek. Varianty textů (max 5) se dál střídají všude. Dřív šlo víc obrázků jen přes `--type flex`, kde Meta bere poměry jako zaměnitelné varianty a do Stories klidně pustí čtverec s šedými pruhy. Potřebuje ad set **bez** `--dynamic-creative`; instagramová identita se dohledá sama.

## Co bylo nového ve 2.5.0

Komunitní verze postavená na GitHub issues #6–#8 od **@wofer357** a PR #5 od **@perfectionist-london**:

- **Výpisy se už potichu neusekávají** (#7): `campaigns`, `adsets`, `ads`, `creatives`, `ad-review`, `activities`, `audiences` … vypíšou na stderr `⚠ Truncated`, když nad `--limit` existují další řádky. `--limit 1000` funguje, stránky se stahují po 100 řádcích místo jedné přerostlé. `pulse` ukáže `100+` místo zavádějícího přesného počtu reklam s problémy.
- **`creative-from-ig` posílá ve výchozím stavu `NO_BUTTON`** (#6): bez CTA ukazuje Ads Manager v awareness ad setech chybu #2061015, kterou `ad-review` nevidí.
- **Reklamy na návštěvy IG profilu („kampaň na sledující")** (#8): `--optimization-goal PROFILE_VISIT` / `PROFILE_AND_PAGE_ENGAGEMENT`, `adset-create --destination-type INSTAGRAM_PROFILE`, CTA `VIEW_INSTAGRAM_PROFILE` a `--ig-user-id` u všech typů `creative-create`.
- **Custom audiences** (PR #5): `audiences`, `audience-create-website` (z pixel eventů, např. košík bez nákupu), `audience-create-customerlist` a `audience-add-users` (CSV, e-maily a telefony se hashují SHA256 lokálně, syrová data nikam neodchází), `audience-create-lookalike`.
- **Opravy z PR #5**: `adset-create --dynamic-creative` (nutné pro `--type flex`), `--status` bere víc hodnot vč. `CAMPAIGN_PAUSED`/`ADSET_PAUSED`, `creative-clone` přenáší `product_set_id` (katalogové reklamy) a varování, když `--account-id` míří na jiný účet, ale stránka se bere z `.env`.
- `META_API_VERSION` v `.env` umožní vyzkoušet v26.0 bez úpravy kódu (výchozí zůstává v25.0).
- **Testy**: 78 → 148.

Kompletní seznam změn: [CHANGELOG.md](CHANGELOG.md).

## Dva způsoby, jak appku používat

**A) Orchestrace přes Claude Code (doporučeno).** Appku řídí AI agent, ty zadáváš úkoly česky. Zkopíruj si tento prompt do Claude Code:

> Naklonuj si repo `https://github.com/faborsky/meta-ads-app.git` do `~/dev/meta-ads-app`, spusť `./setup.sh`, nainstaluj skill podle `skill/INSTALL.md` a proveď mě vyplněním `.env` (potřebuju Meta app, token a ad account ID, postup je v README v sekci „Získání přístupů“). Pak ověř funkčnost přes `./run.sh account`.

Skill `/meta-ads` pak umí scénáře create / optimize / review-check / creative refresh se zabudovanými bezpečnostními pravidly (plán → schválení → zápis, PAUSED starty, dry-run).

**B) Vlastní automatizace.** CLI má stabilní `--json` výstupy, dry-run default, rate-limit guard a retry logiku, takže jde bezpečně volat ze skriptů, cronů nebo vlastních agentů:

```bash
./run.sh campaigns --status ACTIVE --json | jq '.[].name'
./run.sh insights --date-preset last_7d --level campaign --json
./run.sh campaign-create --name "Test" --objective OUTCOME_TRAFFIC --daily-budget 200          # dry-run
./run.sh campaign-create --name "Test" --objective OUTCOME_TRAFFIC --daily-budget 200 --confirm # zápis
```

## Požadavky

- Python 3.9+
- Meta developerská aplikace s přístupem k Marketing API (postup níže)
- Reklamní účet, ke kterému máš roli inzerenta

## Instalace

```bash
git clone https://github.com/faborsky/meta-ads-app.git
cd meta-ads-app
./setup.sh          # vytvoří .venv, nainstaluje závislosti, založí .env
# vyplň .env (viz níže)
./run.sh account    # test funkčnosti
```

### Windows

Skripty `setup.sh`/`run.sh` jsou bashové, na Windows použij **Git Bash** (součást [Git for Windows](https://git-scm.com/download/win)) nebo **WSL** a postup výše funguje beze změny. Alternativně čistý PowerShell:

```powershell
git clone https://github.com/faborsky/meta-ads-app.git; cd meta-ads-app
python -m venv .venv; .venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # vyplň credentials
python meta_ads_cli.py account
```

## Získání přístupů krok za krokem

Meta používá jiný model než Google OAuth: místo refresh tokenu máš **user access token s platností 60 dní**, který před vypršením vyměňuješ za nový (CLI to umí samo). Jednou za ~2 měsíce tedy token obnovíš jedním příkazem; když ho necháš propadnout (nebo si změníš heslo na Facebooku), musíš vygenerovat nový ručně.

**Pro práci s vlastním reklamním účtem nepotřebuješ žádné schvalování od Mety** (app review). Výchozí přístupová úroveň Marketing API („Limited access“, dřív „development“) stačí na všechno, co CLI umí. Limituje jen počet API callů za hodinu, což pro jednoho člověka bohatě stačí.

### 0) Registrace jako Meta developer (jednorázově)

Pokud jsi na [developers.facebook.com](https://developers.facebook.com) ještě nikdy nic nedělal/a:

1. Přihlas se **běžným facebookovým účtem** (tím, který má roli na reklamním účtu, žádný nový účet se nezakládá).
2. Klikni na **Get Started** (pravý horní roh) a projdi registraci developera: odsouhlasení podmínek, **ověření e-mailu a telefonního čísla**, výběr role (klidně „Other“).
3. Hotovo, účet se tím nijak nemění, jen smí vytvářet aplikace.

### 1) Meta aplikace

1. [developers.facebook.com](https://developers.facebook.com) → **My Apps → Create App** → use case / typ **Business** (název appky je libovolný, třeba „Moje Ads CLI“, appka je jen tvoje a nikdo jiný ji neuvidí).
2. V aplikaci přidej produkt **Marketing API** (Dashboard → Add product).
3. **App settings → Basic**: zkopíruj **App ID** a **App Secret** → `META_APP_ID`, `META_APP_SECRET`.
4. Aplikace musí být v **Live mode** (ne Development), jinak nejde vytvářet kreativy generující page posty. Přepínač je nahoře na dashboardu appky; Live mode může chtít doplnit Privacy Policy URL v Basic settings, pro osobní nástroj stačí odkaz na libovolnou existující stránku s policy.

### 2) Access token

1. [Graph API Explorer](https://developers.facebook.com/tools/explorer) → vpravo v **Meta App** vyber aplikaci z kroku 1.
2. **Permissions** (pole „Add a permission“): `ads_management`, `ads_read`, `business_management`, `pages_show_list`, `pages_read_engagement`, `instagram_basic` (poslední dvě kvůli promoci organiky a `ig-media`).
3. **Generate Access Token** (přihlásíš se účtem, který má roli na reklamním účtu) → zkopíruj token → `META_ACCESS_TOKEN`. Pokud se dialog ptá, ke kterým stránkám dát přístup, **vyber všechny relevantní**. Bez toho scopes stránek nestačí a čtení postů nebo IG přes stránku selhává (ads příkazy fungují i tak, CLI má fallback).
4. Token z Exploreru platí jen ~1–2 hodiny, **hned ho vyměň za 60denní**: `./run.sh token-extend --write-env` (zapíše nový token do `.env`, starý zálohuje do `.env.bak`).

### 3) Ad account a Page

1. ID reklamního účtu najdeš v [Ads Manageru](https://adsmanager.facebook.com) (URL parametr `act=`) → `META_AD_ACCOUNT_ID` ve formátu `act_XXXXXXXXX`.
2. Výchozí Facebook Page pro kreativy: `./run.sh pages` vypíše dostupné stránky → `META_PAGE_ID`.

### 4) Údržba tokenu

- `./run.sh token-info`: expiry a scopes, každý příkaz navíc varuje na stderr, když token expiruje za < 7 dní.
- `./run.sh token-extend --write-env`: obnova na dalších 60 dní (jde opakovat, dokud je token platný).
- Pro server-to-server automatizace zvaž **system user token** z Business Manageru (může být never-expiring), CLI s ním funguje beze změn.

> **Bezpečnost:** všech 5 hodnot patří **výhradně do `.env`** (je v `.gitignore`). Nikdy je nedávej do kódu, gitu ani chatu.

## Použití: konvence

- **Dry-run default**: každý zápisový příkaz bez `--confirm` jen validuje (Meta `validate_only`), u endpointů bez validace vytiskne plán. Reálný zápis = přidej `--confirm`.
- **Vše nové vzniká PAUSED.** Create a duplicate příkazy nic nespouštějí live. **Jediná cesta, jak přes CLI spustit útratu, je explicitní `--status ACTIVE` (resp. `--status-option ACTIVE`) spolu s `--confirm`**. Nic se nespustí omylem.
- **DELETE je trvalé**: `campaign/adset/ad-delete` mažou jen PAUSED/ARCHIVED entity (`--force` obejde). Preferuj `--status ARCHIVED`. (`creative-delete` brzdu nemá, kreativy PAUSED stav neznají. Použitou kreativu odmítne smazat Meta sama.)
- **Částky v měně účtu** (CLI ↔ API centy převádí automaticky). Pozor: měna účtu nemusí být CZK; u měn bez haléřů (JPY, HUF, …) CLI nastavování rozpočtů odmítne.
- **`--json`** kdykoli výstup parsuje stroj.
- **`--account-id act_XXX`** před příkazem přepne účet (default z `.env`). U jiného účtu zadej i `--page-id`: stránka z `.env` obvykle patří jiné značce (CLI varuje).
- **Výpisy hlásí `⚠ Truncated`** na stderr, když nad `--limit` existují další řádky (stdout `--json` zůstává čistý).
- `--version` vypíše verzi; barevný banner se tiskne jen člověku v terminálu (respektuje `NO_COLOR`, s `--json` nikdy).

### Ochrana účtu (rate limity)

CLI parsuje limitové hlavičky po každém callu, persistuje usage do `.usage/`, varuje > 75 %, throttluje > 90 % a **odmítne další cally ≥ 95 %** na daném účtu. Rate-limited požadavky opakuje s backoffem 5/15/60 s (respektuje `estimated_time_to_regain_access`; při odhadu > 5 min neblokuje terminál a poradí počkat). Stav: `./run.sh api-limits`. Override `METAADS_IGNORE_USAGE_GUARD=1` používej jen, když víš, že hodinové okno už se resetovalo. Guard je tu od toho, aby tě chránil před zablokováním účtu.

## Příkazy

### Účet & token

| Příkaz | Popis |
|---|---|
| `account` | Info o reklamním účtu (stav, měna, spend) |
| `pages` | FB/IG stránky použitelné v kreativách |
| `api-limits` | Aktuální API usage %, tier, referenční limity |
| `token-info` | Platnost a scopes tokenu |
| `token-extend` | Výměna za 60denní token (`--write-env` zapíše do .env) |

### Kampaně

| Příkaz | Popis |
|---|---|
| `campaigns` | Výpis kampaní (`--status`, i víc hodnot oddělených čárkou, DELETED skryté; varuje při ořezu) |
| `campaign-detail` | Detail vč. Advantage+ stavu a issues |
| `campaign-create` | Nová kampaň (PAUSED; `--objective`, `--daily-budget` = CBO, `--bid-strategy`; bez budgetu = ABO + `--adset-budget-sharing`) |
| `campaign-update` | Změna názvu/statusu/rozpočtu/bid strategie |
| `campaign-duplicate` | Kopie kampaně (`--deep-copy` vč. sad a reklam) |
| `campaign-delete` | Trvalé smazání (jen PAUSED/ARCHIVED, `--force`) |
| `budget-schedule` | Naplánované navýšení rozpočtu na špičky (`--list` / create) |

### Ad sety

| Příkaz | Popis |
|---|---|
| `adsets` | Výpis ad setů (`--campaign-id`, `--status` vč. `CAMPAIGN_PAUSED`) |
| `adset-detail` | Detail vč. cílení, DSA a issues |
| `adset-create` | Nový ad set (PAUSED; `--countries`, `--advantage-audience`, placementy, `--roas-floor`, `--dsa-payor/--dsa-beneficiary`, `--cbo`, `--dynamic-creative` pro flex, `--destination-type` např. `INSTAGRAM_PROFILE` pro návštěvy profilu) |
| `adset-update` | Změny vč. merge cílení přes convenience flagy |
| `adset-duplicate` | Kopie ad setu (`--campaign-id` = cílová kampaň) |
| `adset-delete` | Trvalé smazání (jen PAUSED/ARCHIVED, `--force`) |

### Reklamy

| Příkaz | Popis |
|---|---|
| `ads` | Výpis reklam (`--adset-id`/`--campaign-id`/`--status` vč. `ADSET_PAUSED`, `CAMPAIGN_PAUSED`) |
| `ad-detail` | Detail vč. kreativy, issues a review feedbacku |
| `ad-review` | Reklamy v review / zamítnuté / s problémy + důvody |
| `ad-create` | Nová reklama (PAUSED; `--creative-id`) |
| `ad-update` | Změna názvu/statusu/kreativy (swap = re-review) |
| `ad-duplicate` | Kopie reklamy |
| `ad-delete` | Trvalé smazání (jen PAUSED/ARCHIVED, `--force`) |

### Kreativy & média

| Příkaz | Popis |
|---|---|
| `creatives` | Výpis kreativ |
| `creative-detail` | Detail vč. asset_feed_spec |
| `creative-create` | Kreativa link/video/photo/carousel/**flex**/**placement** (flex = více textů a médií, opakovatelné flagy, potřebuje ad set s `--dynamic-creative`; placement = jeden motiv v 9:16/4:5/1:1 přes `--story-image`/`--feed-image`/`--image-hash`, ad set BEZ `--dynamic-creative`; `--lead-gen-form-id` pro lead ads; `--ig-user-id` + `VIEW_INSTAGRAM_PROFILE` pro návštěvy profilu; `--no-enhancements` vypne Advantage+ úpravy) |
| `creative-clone` | Klon Advantage+ kreativy se swapem videa/obrázku/URL (přenáší `url_tags` a `product_set_id`; `--url-tags`/`--product-set-id` přepíšou, `--no-enhancements`) |
| `creative-from-post` | Kreativa z existujícího FB postu (promoce organiky; `--no-enhancements`) |
| `creative-from-ig` | Kreativa z IG postu/Reelu (promoce organiky; CTA ve výchozím stavu `NO_BUTTON`; `--no-enhancements`) |
| `ig-media` | Výpis IG médií page-connected účtu |
| `preview` | HTML náhled reklamy/kreativy (`--format`, `--out soubor.html`) |
| `creative-delete` | Trvalé smazání kreativy (bez PAUSED brzdy, kreativy status nemají; použitou odmítne Meta) |
| `image-upload` | Upload obrázku → hash (s lint kontrolou rozměrů; **zapisuje rovnou**, bez dry-runu, plní jen knihovnu médií) |
| `video-upload` | Upload videa → ID (`--wait` počká na zpracování; > 100 MB automaticky chunked, `--chunked` vynutí; **zapisuje rovnou**, plní jen knihovnu médií) |

### Insights & analýza

| Příkaz | Popis |
|---|---|
| `insights` | Výkonová data (breakdowny vč. asset, atribuce `1d_click`/`7d_click`/`28d_click`/`1d_view`/`1d_ev`, filtering, sort; varuje při ořezu nad `--limit`) |
| `insights-report` | Async report pro velké dotazy (varuje při dosažení stropu 5000 řádků) |
| `pulse` | Digest účtu: delty, movery, review, limity, token (`--days`) |
| `activities` | Historie změn účtu (`--since`, `--category`, `--object-id`) |

### Konverze (read-only)

| Příkaz | Popis |
|---|---|
| `pixels` | Pixely/datasety účtu (last_fired_time) |
| `custom-conversions` | Custom konverze vč. policy příznaků |

### Custom audiences

| Příkaz | Popis |
|---|---|
| `audiences` | Výpis custom audiences (velikost, retence, stav) |
| `audience-create-website` | Website audience z pixel eventů (`--event InitiateCheckout --exclude-event Purchase --days 30`, `--url-contains`) |
| `audience-create-customerlist` | Zákaznický seznam z CSV v UTF-8 (sloupce `email`/`phone`, `--country-code 420` pro čísla bez +); normalizace a SHA256 hash lokálně, dry-run ukáže maskované vzorky |
| `audience-add-users` | Doplní lidi z CSV do existujícího zákaznického seznamu (Meta deduplikuje podle hashe) |
| `audience-create-lookalike` | Lookalike ze zdrojové audience (`--country CZ --ratio 2`, `--starting-ratio` pro pásmo) |

### Targeting search

| Příkaz | Popis |
|---|---|
| `interest-search` | Hledání zájmů (`--q`) |
| `interest-suggest` | Návrhy příbuzných zájmů |
| `interest-validate` | Validace názvů zájmů |
| `geo-search` | Geo klíče (země/region/město/PSČ) |
| `locale-search` | Locale klíče pro jazykové cílení |

## Skill pro Claude Code (/meta-ads)

V `skill/meta-ads/` je operátorská skill se scénáři (create, optimize, review-check, promoce organiky, creative refresh) a bezpečnostními pravidly. Instalace: [skill/INSTALL.md](skill/INSTALL.md).

## Testy

```bash
pip install -r requirements-dev.txt
python -m pytest tests/
```

Suite pokrývá bezpečnostní mechanismy (redakce tokenů, rate-limit guard, dry-run mutací, retry politiku, atomický zápis `.env`). Běží kompletně offline, bez credentials.

## Dokumentace

- [CHANGELOG.md](CHANGELOG.md): historie verzí (sleduj přes Watch → Custom → Releases)
- [docs/api-notes.md](docs/api-notes.md): reálné chování Marketing API vč. živě ověřených quirků
- [CLAUDE.md](CLAUDE.md): orientace pro AI agenty (struktura kódu, safety, release checklist)

## Chyby a náměty

Když něco nefunguje nebo chybí, založ **GitHub Issue**. Pull requesty vítám, repo je primárně výukové. Drž se stylu okolního kódu a přilož test.

## Licence

[MIT](LICENSE) © 2026 Jindřich Fáborský

## Autor

[Jindřich Fáborský](https://www.faborsky.cz), marketér a lektor. Vibe coding a AI v marketingu učím v kurzu [AI First](https://aifirst.cz).

Další appky pro foundery a marketéry najdeš na **[faborsky.cz/appky](https://www.faborsky.cz/appky)**.
