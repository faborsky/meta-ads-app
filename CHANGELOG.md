# Changelog

Všechny podstatné změny v tomto projektu. Formát vychází z [Keep a Changelog](https://keepachangelog.com/), verzování je [SemVer](https://semver.org/) (verze žije v `metaads/__init__.py`).

## [2.7.0] — 2026-12-27 — Kontrola poměru stran u placement kreativ 📏

### Přidáno
- **`creative-create --type placement` kontroluje poměr stran** (#9, nahlásil @digivibecz): před zápisem si jedním GET přečte rozměry obrázků z knihovny účtu a varuje, když `--story-image` není 9:16, `--feed-image` 4:5 nebo `--image-hash` 1:1 (tolerance 0,03), nebo když hash v účtu není. Meta záměnu sama nehlásí ani ve `validate_only`. Jen varuje, zápis nezastaví.

### Změněno
- Hláška „No Instagram business account reachable“ nově radí i `--ig-user-id <id>`.

### Testy
- 154 → **157 testů**.

## [2.6.0] — 2026-12-09 — Kreativa podle umístění 📐

### Přidáno
- **`creative-create --type placement`**: jeden motiv ve více poměrech stran, každá skupina umístění dostane svůj obrázek — `--story-image` (9:16) → FB/IG/Messenger Stories + FB/IG Reels, `--feed-image` (4:5) → FB feed, Marketplace, profil, IG feed, Explore, profil, `--image-hash` (1:1) → všechna ostatní umístění (catch-all pravidlo). `asset_feed_spec` s `optimization_type: PLACEMENT` a `asset_customization_rules`; texty (max 5 od každého) sdílí jeden label, takže se střídají ve všech umístěních. `instagram_user_id` se při chybějícím `--ig-user-id` dohledá automaticky (u pravidel pro IG je povinné, PBIA fallback platí jen pro flex). Ověřeno živě (validate_only i ostré kreativy v kampani Marketing Festivalu).

### Proč
- Jediná cesta k víc obrázkům byla `--type flex` (dynamic creative). Tam Meta bere 9:16/4:5/1:1 jako rovnocenné varianty a sama rozhoduje, kam co dá — ve Stories/Reels se pak zobrazoval čtverec nebo 4:5 s šedou výplní.

### Zjištěno živě (docs/api-notes.md)
- Flex reklamu nejde přepnout na placement kreativu ani obráceně („You cannot convert dynamic creative ad without asset customisation to be with asset customisation") → nová reklama.
- Placement kreativa nejde do ad setu s `is_dynamic_creative=true` („Only dynamic creative ads can be created as the ad set is a dynamic creative ad set") → ad set bez `--dynamic-creative`; jeden takový ad set unese víc reklam.
- `facebook_positions: video_feeds` je v v25 v targetingu ad setu odmítnuté jako deprecated; z placement pravidel ho CLI vynechává.

### Testy
- 148 → **154 testů**.

## [2.5.0] — 2026-11-01 — Úplné výpisy, návštěvy IG profilu, custom audiences 👥

Komunitní verze z GitHub issues #6–#8 od **@wofer357** (živě ověřené reprodukce na několika účtech) a PR #5 od **@perfectionist-london** (převzaté části, viz níž).

### Opraveno
- **Výpisy entit se tiše usekávaly na `--limit`** (#7): `campaigns`, `adsets`, `ads`, `creatives`, `ad-review`, `activities`, `custom-conversions`, `ig-media`, `audiences` nově varují na stderr `⚠ Truncated`, když za limitem zbývá `paging.next` (`--json` stdout beze změny). Velikost stránky je oddělená od `--limit` (stránky po 100), takže `ads --limit 1000` už nepadá na „(#1) Please reduce the amount of data". DELETED řádky se filtrují během stránkování a nežerou limit. `pulse` při ořezu ukáže `100+` a v JSON `review.truncated: true`; `insights-report` hlásí ořez jen když opravdu existují další řádky.
- **`creative-from-ig` bez CTA vyráběl v awareness ad setech chybu #2061015 v editoru Ads Manageru** (#6), kterou API ani `ad-review` nevidí. Bez `--call-to-action` se nově posílá `{"type":"NO_BUTTON"}`; explicitní CTA beze změny. `creative-from-post` beze změny (nutnost nedoložena).
- **`--status` u výpisů** bral jen ACTIVE/PAUSED/ARCHIVED/DELETED, takže snímek účtu tiše vynechal všechno pod pozastaveným rodičem. Nově bere víc hodnot oddělených čárkou a stavy podle úrovně (`CAMPAIGN_PAUSED`, `ADSET_PAUSED`, `WITH_ISSUES`, `DISAPPROVED`, …); chybná hodnota dostane konkrétní hlášku. (z PR #5)
- **`creative-clone` nepřenášel `product_set_id`**, takže klon každé katalogové (DPA) kreativy padal na „Dynamic Creative Missing Product Set ID". Přenáší se ze zdroje, `--product-set-id` přepíše. (z PR #5)

### Přidáno
- **Reklamy na návštěvy IG profilu** (#8): cíle `PROFILE_VISIT` (OUTCOME_TRAFFIC) a `PROFILE_AND_PAGE_ENGAGEMENT` (OUTCOME_ENGAGEMENT), `adset-create --destination-type` (např. `INSTAGRAM_PROFILE`, s varováním, když u profile-visit chybí), CTA `VIEW_INSTAGRAM_PROFILE` mezi známými, `creative-create --ig-user-id` u všech typů (dřív jen flex) a u `VIEW_INSTAGRAM_PROFILE` se link propíše i do `call_to_action.value`. Ověřeno proti oficiálním docs a živým validate_only.
- **`adset-create --dynamic-creative`** (`is_dynamic_creative=true`): bez něj Meta FLEX/dynamic kreativu do ad setu nepustí; flag jde nastavit jen při vytvoření. (z PR #5)
- **Custom audiences** — 5 příkazů (z PR #5, převzato bez registru klientů): `audiences` (výpis), `audience-create-website` (pixel eventy, include/exclude, URL filtr, retence 1–365 dní), `audience-create-customerlist` a `audience-add-users` (CSV → normalizace → SHA256 lokálně → `/users` po dávkách 10 000; syrové údaje neopustí stroj, dry-run ukáže jen maskované vzorky), `audience-create-lookalike` (`--ratio` v procentech, `--starting-ratio` pro pásmo). Při převzetí doplněno: `--country-code` musí být předvolba v číslicích (ne ISO kód), varování u telefonů bez předvolby, `--country` u lookalike povinná, srozumitelná hláška s návodem k dokončení při pádu uploadu v půlce, oprava ošetření chyby při čtení zdrojové audience.
- **Varování proti reklamě pod cizí stránkou**: když `--account-id` míří na jiný účet než `.env` a stránka se doplní z `META_PAGE_ID`, CLI výrazně varuje (incident z PR #5: reklama běžela pod značkou jiného klienta).
- **`META_API_VERSION`** v `.env` přepne verzi Graph API (výchozí zůstává v25.0) — pro vyzkoušení v26.0 bez úpravy kódu.
- `docs/api-notes.md`: profile visit ads (tvary a chyby 2446383/2238146/2016153), editor artefakt 2061015, stránkování a stavy podle úrovně, custom audiences (rule spec, hashování, `subtype`), dynamic creative flag, `product_set_id`, poznámky k v26.

### Nepřevzato z PR #5
- Registr klientů s pevně zadanými ID účtů a stránek, povinné `--page-id` všude (rozbilo by stávající skripty), bump na v26.0, katalogové příkazy a `token-set` — díky za ně, ať případně přijdou jako samostatné menší PR.

### Testy
- 78 → **148 testů** (stránkování a ořez, filtr DELETED před limitem, víc stavů, dynamic creative, profile visit, NO_BUTTON default, product_set_id v klonu, varování u stránky, `META_API_VERSION`, custom audiences vč. ochrany PII).

## [2.4.0] — 2026-08-19 — FLEX kreativa od nuly + lead ads 🧩

Dokončení issue #3 od **Honzy Kašeho** — zbývající dva náměty z produkce.

### Přidáno
- **`creative-create --type flex`**: FLEX kreativa (asset_feed_spec bez customization rules — Meta míchá texty a média per impression) postavená od nuly, s lokálním lintem textů. `--message`/`--headline`/`--description` jsou nově opakovatelné (pro flex, max 5 dle limitu asset_feed_spec), stejně jako `--image-hash`/`--video-id` (média lze kombinovat; `ad_formats` se odvodí). `--ig-user-id` doplní IG identitu; bez ní CLI poradí PBIA cestu (`--no-enhancements` → přítomný `degrees_of_freedom_spec` → Meta použije page-backed IG identitu místo erroru 1772103). Duplicitní hashe/ID odmítne lokálně (subcode 1815629). U ostatních typů dají opakované flagy čistou chybu; jednoduché stringy zůstávají zpětně kompatibilní pro skripty importující `cmd_creative_create`.
- **`creative-create --lead-gen-form-id`** (typ link/video): lead formulář v `call_to_action.value.lead_gen_form_id`; bez `--call-to-action` se použije `SIGN_UP`. Vyžaduje `--link` — Meta na lead kreativě link vynucuje (error 2061015), placeholder `http://fb.me/` funguje; CLI to hlídá lokálně s nápovědou.
- `docs/api-notes.md`: FLEX payload recept, lead-gen sekce (2061015 + fb.me).

### Testy
- 64 → **78 testů** (flex asset_feed_spec obrázek/video/mix, limity a duplicity, PBIA hint, lead-gen CTA link/video, zpětná kompatibilita string flagů).

## [2.3.0] — 2026-08-19 — Komunitní zpětná vazba: url_tags, enhancementy, velká videa 🤝

První verze postavená na komunitních GitHub issues — díky **Honzovi Kašemu** (@HonzaKase) za issues #1, #2 a #3 včetně živě ověřených poznatků z produkce.

### Opraveno
- **`creative-clone` tiše ztrácel `url_tags`** (#1): UTM parametry vč. dynamických maker (`{{ad.name}}` apod.) jsou top-level pole kreativy — klon je nečetl ani neposílal, a protože kreativa bez `url_tags` je validní, dry-run ztrátu nechytil (s `--swap-on-ad` se rovnou přepnula živá reklama na kreativu bez měření). Klon je nově přenáší ze zdroje automaticky; `--url-tags` je přepíše. Stejná mezera opravena i v receptu bundlovaného skillu (`meta-creative-editing.md`).
- **Velká videa padala na HTTP 413 s nic neříkající hláškou** (#3): jeden multipart POST na `/advideos` má limit velikosti (pozorováno 413 na 234 MB, prázdné body → „Non-JSON response"). `video-upload` nad 100 MB automaticky přepíná na resumable **chunked upload** (`upload_phase` start/transfer/finish, hranice chunků řídí server; `--chunked` vynutí i pro menší soubory). Transfer chunky jsou offset-adresované (idempotentní), takže jako jediný zápis v CLI smí retryovat transient chyby. HTTP 413 má nově srozumitelnou hlášku.
- **Tiše neúplná insights čísla** (#3): `insights` varuje na stderr, když API vrací `paging.next` (další řádky nad `--limit`); `insights-report` varuje při dosažení stropu 5000 řádků. `--json` stdout zůstává čisté pole řádků.

### Přidáno
- **`--no-enhancements`** na `creative-create`, `creative-from-post`, `creative-from-ig` a `creative-clone` (#2): pošle `degrees_of_freedom_spec` se všemi **14 user-facing Advantage+ enhancementy** na `enroll_status: OPT_OUT` (touchupy, přepisy textů, generovaná pozadí, CTA úpravy, …). Bez něj nové kreativy vznikají s defaultním chováním Mety (enhancementy typicky zapnuté) — u klientských účtů se tak do reklam dostávaly úpravy, které nikdo neschválil. Featury neaplikovatelné na daný typ kreativy server sám vyhodí, plný seznam je proto bezpečný pro všechny typy. U klonu `--no-enhancements` nahradí spec zdroje; default zůstává „zachovej zdrojový spec".
- `docs/api-notes.md`: seznam 14 enhancement featur; `url_tags` jako top-level pole; chunked upload protokol; **PBIA nuance k error 1772103** — FLEX kreativa (asset_feed_spec bez customization rules) s page-only identitou projde bez IG účtu, když payload obsahuje `degrees_of_freedom_spec` (komunitně ověřeno živě).

### Testy
- Suite rozšířena ze 45 na **64 testů**: přenos/override/vynechání `url_tags` u klonu, 14-featurový OPT_OUT set (a že neobsahuje deprecated pole), chunked vs. single-request cesta uploadu vč. offset-adresovaných chunků a retry opt-inu, insights varování při ořezu.

### V plánu (issue #3 zůstává otevřené)
- FLEX kreativa od nuly (`creative-create --type flex` s více texty), lead-gen na úrovni kreativy (`lead_gen_form_id` + povinný link).

## [2.2.0] — 2026-08-13 — Bezpečnostní hardening před zveřejněním 🛡️

Zapracování kompletního bezpečnostního a API auditu před otevřením repa veřejnosti a studentům AI First.

### Bezpečnost
- **Token cestuje v `Authorization: Bearer` hlavičce** místo query parametru — nedostane se do URL, proxy logů ani textu výjimek. Chybové hlášky navíc **redigují tajemství** (`access_token`, `client_secret`, `fb_exchange_token`, `input_token` → `REDACTED`), takže výpadek Wi-Fi nevypíše živý token do terminálu.
- `token-extend` posílá `client_secret` v **POST těle** (dřív GET query string).
- `.env` se při `--write-env` přepisuje **atomicky** (temp + rename) a `.env`/`.env.bak` dostávají práva **600**; `setup.sh` nastavuje 600 při založení.
- `.usage/token.json` ukládá **hash tokenu** místo jeho posledních 12 znaků; JSON stavové soubory se zapisují atomicky.
- `_api_call` odmítne následovat URL mimo `graph.facebook.com` a nemodifikuje volajícímu předaný dict.

### Ochrana účtu
- **Oprava obejití rate-limit guardu**: víc BUC záznamů v jedné hlavičce (ads_management + ads_insights) se nově vyhodnocuje přes `max()` — chladnější záznam už nepřepíše horký a neodzbrojí hard-stop.
- Guard blokuje **per účet** (horký účet A neblokuje práci na účtu B) a `api-limits` jím projde vždy (je to diagnostický nástroj).
- **Transient chyby se u zápisů (POST) neopakují** — Meta občas hlásí `is_transient` až PO provedeném zápisu a retry by založil kampaň dvakrát. CLI řekne, že zápis mohl projít, a poradí kontrolu list příkazem. Čtení se retryují dál.
- Čekání odvozené z `estimated_time_to_regain_access` má strop 5 minut — CLI nebude tiše spát hodinu.
- Denní kontrola expirace tokenu je **nefatální**: její selhání (captive portál, offline, permission chyba na `debug_token`) už nikdy neshodí samotný příkaz; neúspěch se cachuje s 1h back-offem.

### Aktualizace na stav API (srpen 2026)
- Atribuční okna **`7d_view`/`28d_view` Meta odstranila 2026-01-12** (API vrací tiché nuly) — CLI je odmítá s vysvětlením; `1d_ev` (engaged view) je validní.
- **Ochrana měn bez haléřů** (JPY, HUF, IDR, …): CLI odmítne nastavovat rozpočty tam, kde by převod ×100 nastavil 100× vyšší částku (měna účtu se cachuje v `.usage/accounts.json`).
- `docs/api-notes.md`: v26.0 vyšla 2026-07-29 (v25 sunset TBD, auto-upgrade mechanismus), přejmenování tierů na Limited/Full access, retention limity insights (37/13/6 měsíců).

### UX pro nováčky
- `--help` a `--version` fungují **i před vyplněním `.env`**.
- Nevalidní JSON ve flazích (`--targeting`, `--special-ad-categories`, `--child-attachments`) a `--genders male` dávají čistou chybovou hlášku místo Python tracebacku.
- `*-delete --json` vrací **validní JSON i v dry-runu** (dřív lidský text); výsledky delete nesou `executed` klíč.
- README: HTTPS clone URL, sekce pro **Windows** (Git Bash/WSL/PowerShell), kompletní walkthrough od **registrace Meta developera** po 60denní token, sekce Licence a Chyby a náměty.

### Nové
- **MIT LICENSE**.
- **Testovací suite** `tests/` (45 testů, pytest, kompletně offline) — pokrývá redakci tokenů, guard, retry politiku, dry-run mutací, JSON kontrakty a atomický zápis `.env`. Dev závislosti: `requirements-dev.txt`.

## [2.1.0] — 2026-07-19 — Vizuální podpis 🎨

- **ASCII banner s barvami** („META" v modré + verze, tagline a „by Jindřich Fáborský · AIFirst.cz") — vypíše se **jen člověku v terminálu** (stdout je TTY a neběží `--json`). Pipe, skripty a agentní tool-cally dostávají dál čistý výstup bez jediného znaku navíc. Respektuje `NO_COLOR`. Přidán `--version` flag.

## [2.0.0] — 2026-07-19 — Velký refresh: 47 příkazů, dry-run všech zápisů, pulse 🚀

**Breaking change:** všechny zápisové příkazy (create/update/duplicate/delete) nově běží defaultně jako **dry-run** — kampaně/sady/reklamy/kreativy se validují přes `execution_options=["validate_only"]`, ale nic se nezapíše. Reálný zápis vyžaduje `--confirm`. Výjimka: `image-upload`/`video-upload` nahrávají rovnou (plní jen knihovnu médií, nic nejde live).

- **Refaktor na balík `metaads/`**: engine `api.py` (auth, rate-limit guard, retry, mutace), `formatting.py`, `lint.py`, `commands/*` po doménách, `cli.py` s `_cmd()` helperem (parita parser/dispatch konstrukcí). `meta_ads_cli.py` zůstává jako tenký entrypoint se zpětně kompatibilními re-exporty (`_api_call`, `META_AD_ACCOUNT_ID`, …).
- **`pulse`** — account-wide digest v ~6 API callech: spend/metriky s deltami vs. předchozí okno, top kampaňové movery, reklamy v review/zamítnuté, API usage %, token expiry.
- **Kontrola pravidel inzerce a limitů:**
  - preflight lint textů (délky vs. ořezy placementů, CAPS, interpunkce, emoji), URL, CTA a obrázků (rozměry, poměr stran) — lokálně, před jakýmkoli API callem;
  - `ad-review` — reklamy ve stavu WITH_ISSUES / DISAPPROVED / PENDING_REVIEW včetně důvodů (`ad_review_feedback`, `issues_info`);
  - `api-limits` — aktuální usage % per účet, tier, referenční tabulka limitů a error kódů; persistentní guard v `.usage/` s hard-stopem nad 95 %;
  - varování na stderr u každého příkazu, když token expiruje za < 7 dní (cache, max 1 kontrola denně);
  - **pojistka mazání**: nové `*-delete` příkazy mažou jen PAUSED/ARCHIVED entity (`--force` obejde) a doporučují ARCHIVED místo trvalého DELETE.
- **Promoce organiky**: `creative-from-post` (FB post → kreativa přes `object_story_id`), `creative-from-ig` (IG post/Reel přes `source_instagram_media_id`), `ig-media` (výpis IG médií page-connected účtu).
- **`preview`** — HTML náhled reklamy/kreativy před publikací (`generatepreviews`, 92 formátů, iframe platí ~24 h).
- **Insights upgrade**: `--action-breakdowns`, `--attribution-windows`, `--unified-attribution` (shoda s Ads Managerem), `--filtering`, `--sort`; asset breakdowny (image_asset, title_asset, …) pro Advantage+ analýzu; async report od v25.0 vrací plné error fieldy.
- **`activities`** — historie změn účtu (kdo co změnil), filtry since/until/kategorie/objekt.
- **Cílení**: `interest-search` / `interest-suggest` / `interest-validate`, `geo-search` (vč. radius klíčů), `locale-search`; `adset-create/update` umí convenience flagy (`--countries`, `--advantage-audience`, manuální placementy, `--dsa-payor`/`--dsa-beneficiary` pro EU DSA).
- **Advantage+ & bidding**: `campaign-detail` čte `advantage_state_info` (stav Advantage+ Sales/Leads), bid strategie vč. `LOWEST_COST_WITH_MIN_ROAS` (`--roas-floor`), `budget-schedule` (navýšení rozpočtu na špičky), `adset-create --cbo` pro kampaně s rozpočtem na úrovni kampaně.
- **Konverze read-only**: `pixels`, `custom-conversions` (vč. příznaku `is_unavailable` z policy sweepu 2025).
- Výpisy defaultně skrývají DELETED entity (Meta je nechává v edge listech).
- `token-extend --write-env` zapíše nový token rovnou do `.env` (záloha v `.env.bak`).
- Opraven zastaralý rate-limit model v dokumentaci (bodový model „60/5 min" → hodinový BUC model `300/100k + 40×aktivních reklam`).
- Živě objevené a ošetřené quirky (viz `docs/api-notes.md`): ABO kampaně nově vyžadují `is_adset_budget_sharing_enabled` (CLI posílá default, flag `--adset-budget-sharing`); `/copies` ignoruje validate_only (dry-run duplikací proto neposílá žádný call); fallback IG resolution přes `connected_instagram_accounts`, když token nemá granted stránky.
- Nové: README (poprvé!), `docs/api-notes.md`, CHANGELOG, bundled skill `skill/meta-ads/`, `scripts/check_docs_consistency.py`, `run.sh`, `setup.sh`.

## [1.1.0] — 2026-06-06 — creative-clone a video-upload --wait

- **`creative-clone`** — klonování immutable Advantage+ kreativ se swapem videa/obrázku/URL při zachování textů, adlabels a `asset_customization_rules`; automaticky řeší duplicate-image-hash (subcode 1815629) a deprecated `degrees_of_freedom_spec` pole; `--swap-on-ad` rovnou přepne reklamu na novou kreativu.
- **`video-upload --wait`** — poll do stavu `ready` (kreativa odkazující na ještě zpracovávané video umí selhat).
- 27 příkazů.

## [1.0.0] — 2026-04-06 — První verze

- Meta Ads CLI pro Marketing API v25.0: 26 příkazů — účet, kampaně, ad sety, reklamy, kreativy, upload médií, insights (sync i async), token management (`token-info`, `token-extend`).
- Rate-limit tracking z hlaviček (`X-Business-Use-Case-Usage`) s retry 5/15/60 s; částky v měně účtu (CLI ↔ centy převádí automaticky); `--json` výstupy.
