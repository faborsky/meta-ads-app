# Meta Ads App

**🇬🇧 English** · [🇨🇿 Čeština](README.cs.md) · [🇪🇸 Español](i18n/README.es.md) · [🇧🇷 Português](i18n/README.pt-BR.md) · [🇩🇪 Deutsch](i18n/README.de.md) · [🇫🇷 Français](i18n/README.fr.md) · [🇨🇳 简体中文](i18n/README.zh-CN.md) · [🇯🇵 日本語](i18n/README.ja.md) · [🇸🇪 Svenska](i18n/README.sv.md) · [🇳🇴 Norsk](i18n/README.nb.md) · [🇩🇰 Dansk](i18n/README.da.md)

A Python CLI for managing Facebook and Instagram ads through the Meta Marketing API v25.0. For marketers and founders who want to run their campaigns through an AI agent (Claude Code) or their own scripts instead of clicking around Ads Manager.

Author: [Jindřich Fáborský](https://www.faborsky.com)

> 🆕 Current version **2.7.0**, release history in **[CHANGELOG.md](CHANGELOG.md)**. Want to hear about new versions? Set the repo to **Watch → Custom → Releases**.

> [!TIP]
> **The app is free and it's yours.** Clone it, use it, rebuild it your way.
>
> Want to build tools like this for your own marketing? That's what I teach: **[faborsky.com](https://www.faborsky.com)**.

## 🆕 What's new (2.7.0)

- **`creative-create --type placement` checks the aspect ratios** (#9, suggested by **@digivibecz**): it reads the image dimensions from the account library and warns when `--story-image` isn't 9:16, `--feed-image` 4:5 or `--image-hash` 1:1. Meta accepts swapped images without a word, even in `validate_only`. It only warns, it never blocks the write.

## What was new in 2.6.0

- **`creative-create --type placement`**: the same motif in several aspect ratios, one image per placement — `--story-image` (9:16) for Stories + Reels, `--feed-image` (4:5) for feeds + Explore, `--image-hash` (1:1) for the rest. Text variants (max 5) still rotate everywhere. Before this, the only multi-image option was `--type flex`, where Meta treats the ratios as interchangeable variants and happily puts a square into Stories with grey bars. Needs an ad set **without** `--dynamic-creative`; the Instagram identity is resolved automatically.

## What was new in 2.5.0

Community release built on GitHub issues #6–#8 from **@wofer357** and PR #5 from **@perfectionist-london**:

- **Listings no longer cut off silently** (#7): `campaigns`, `adsets`, `ads`, `creatives`, `ad-review`, `activities`, `audiences` … print `⚠ Truncated` on stderr when more rows exist beyond `--limit`, and `--limit 1000` works (pages are fetched 100 rows at a time instead of one oversized page). `pulse` shows `100+` instead of a misleading exact count of ads with issues.
- **`creative-from-ig` sends `NO_BUTTON` by default** (#6): without a CTA, Ads Manager shows error #2061015 in awareness ad sets, and `ad-review` can't see it.
- **Instagram profile-visit ads ("followers" campaigns)** (#8): `--optimization-goal PROFILE_VISIT` / `PROFILE_AND_PAGE_ENGAGEMENT`, `adset-create --destination-type INSTAGRAM_PROFILE`, CTA `VIEW_INSTAGRAM_PROFILE`, and `--ig-user-id` on every `creative-create` type.
- **Custom audiences** (PR #5): `audiences`, `audience-create-website` (pixel events, e.g. checkout without purchase), `audience-create-customerlist` and `audience-add-users` (CSV, emails/phones SHA256-hashed locally, raw data never leaves your machine), `audience-create-lookalike`.
- **Fixes from PR #5**: `adset-create --dynamic-creative` (required for `--type flex`), `--status` takes several values incl. `CAMPAIGN_PAUSED`/`ADSET_PAUSED`, `creative-clone` carries `product_set_id` (catalogue ads), and a warning when `--account-id` points at another account but the Page comes from `.env`.
- `META_API_VERSION` in `.env` lets you try v26.0 without changing code (default stays v25.0).
- **Tests**: 78 → 148.

Full list of changes: [CHANGELOG.md](CHANGELOG.md).

## Two ways to use the app

**A) Orchestration through Claude Code (recommended).** An AI agent drives the app and you give it tasks in plain language. Copy this prompt into Claude Code:

> Clone the repo `https://github.com/faborsky/meta-ads-app.git` into `~/dev/meta-ads-app`, run `./setup.sh`, install the skill following `skill/INSTALL.md` and walk me through filling in `.env` (I need a Meta app, a token and an ad account ID; the steps are in the README under "Getting access"). Then check that it works with `./run.sh account`.

The `/meta-ads` skill then handles create / optimize / review-check / creative refresh scenarios with built-in safety rules (plan → approval → write, PAUSED starts, dry-run).

**B) Your own automations.** The CLI has stable `--json` output, dry-run by default, a rate-limit guard and retry logic, so you can safely call it from scripts, cron jobs or your own agents:

```bash
./run.sh campaigns --status ACTIVE --json | jq '.[].name'
./run.sh insights --date-preset last_7d --level campaign --json
./run.sh campaign-create --name "Test" --objective OUTCOME_TRAFFIC --daily-budget 200          # dry-run
./run.sh campaign-create --name "Test" --objective OUTCOME_TRAFFIC --daily-budget 200 --confirm # write
```

## Requirements

- Python 3.9+
- A Meta developer app with Marketing API access (steps below)
- An ad account where you have the advertiser role

## Installation

```bash
git clone https://github.com/faborsky/meta-ads-app.git
cd meta-ads-app
./setup.sh          # creates .venv, installs dependencies, creates .env
# fill in .env (see below)
./run.sh account    # smoke test
```

### Windows

`setup.sh`/`run.sh` are bash scripts. On Windows, use **Git Bash** (part of [Git for Windows](https://git-scm.com/download/win)) or **WSL** and the steps above work unchanged. Or plain PowerShell:

```powershell
git clone https://github.com/faborsky/meta-ads-app.git; cd meta-ads-app
python -m venv .venv; .venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # fill in credentials
python meta_ads_cli.py account
```

## Getting access, step by step

Meta uses a different model than Google OAuth: instead of a refresh token you get a **user access token valid for 60 days**, which you swap for a new one before it expires (the CLI does this for you). So about once every two months you renew the token with one command. If you let it lapse (or change your Facebook password), you have to generate a new one by hand.

**You don't need any approval from Meta (app review) to work with your own ad account.** The default Marketing API access level ("Limited access", formerly "development") covers everything the CLI does. It only limits the number of API calls per hour, which is plenty for one person.

### 0) Register as a Meta developer (one-time)

If you've never done anything on [developers.facebook.com](https://developers.facebook.com):

1. Log in with your **regular Facebook account** (the one that has a role on the ad account; you don't create a new account).
2. Click **Get Started** (top right) and go through the developer registration: accept the terms, **verify your email and phone number**, pick a role ("Other" is fine).
3. Done. Your account doesn't change, it's just allowed to create apps.

### 1) Meta app

1. [developers.facebook.com](https://developers.facebook.com) → **My Apps → Create App** → use case / type **Business** (any app name works, e.g. "My Ads CLI"; the app is yours only and nobody else will see it).
2. Add the **Marketing API** product to the app (Dashboard → Add product).
3. **App settings → Basic**: copy the **App ID** and **App Secret** → `META_APP_ID`, `META_APP_SECRET`.
4. The app has to be in **Live mode** (not Development), otherwise you can't create creatives that generate page posts. The switch is at the top of the app dashboard. Live mode may ask for a Privacy Policy URL in Basic settings; for a personal tool, a link to any existing page with a policy is enough.

### 2) Access token

1. [Graph API Explorer](https://developers.facebook.com/tools/explorer) → on the right, under **Meta App**, pick the app from step 1.
2. **Permissions** ("Add a permission" field): `ads_management`, `ads_read`, `business_management`, `pages_show_list`, `pages_read_engagement`, `instagram_basic` (the last two for promoting organic posts and `ig-media`).
3. **Generate Access Token** (log in with the account that has a role on the ad account) → copy the token → `META_ACCESS_TOKEN`. If the dialog asks which Pages to grant access to, **select all the relevant ones**. Without that, the Page scopes aren't enough and reading posts or IG through the Page fails (ads commands still work, the CLI has a fallback).
4. A token from the Explorer only lasts ~1–2 hours, so **swap it for a 60-day one right away**: `./run.sh token-extend --write-env` (writes the new token to `.env` and backs up the old one to `.env.bak`).

### 3) Ad account and Page

1. Find your ad account ID in [Ads Manager](https://adsmanager.facebook.com) (the `act=` URL parameter) → `META_AD_ACCOUNT_ID` in the format `act_XXXXXXXXX`.
2. Default Facebook Page for creatives: `./run.sh pages` lists the available Pages → `META_PAGE_ID`.

### 4) Token maintenance

- `./run.sh token-info`: expiry and scopes. Every command also warns on stderr when the token expires in < 7 days.
- `./run.sh token-extend --write-env`: renews for another 60 days (repeatable as long as the token is valid).
- For server-to-server automations, consider a **system user token** from Business Manager (it can be never-expiring). The CLI works with it unchanged.

> **Security:** all 5 values belong **only in `.env`** (it's in `.gitignore`). Never put them in code, git or a chat.

## Usage: conventions

- **Dry-run by default**: every write command without `--confirm` only validates (Meta `validate_only`); for endpoints without validation it prints the plan. For a real write, add `--confirm`.
- **Everything new is created PAUSED.** Create and duplicate commands never launch anything live. **The only way to start spending through the CLI is an explicit `--status ACTIVE` (or `--status-option ACTIVE`) together with `--confirm`**. Nothing starts by accident.
- **DELETE is permanent**: `campaign/adset/ad-delete` only delete PAUSED/ARCHIVED entities (`--force` overrides). Prefer `--status ARCHIVED`. (`creative-delete` has no such brake because creatives have no PAUSED state. Meta itself refuses to delete a creative that's in use.)
- **Amounts in the account currency** (the CLI converts to and from API cents automatically). Note: the account currency isn't necessarily CZK; for currencies without minor units (JPY, HUF, …) the CLI refuses to set budgets.
- **`--json`** whenever a machine parses the output.
- **`--account-id act_XXX`** before the command switches the account (default from `.env`). With another account, pass `--page-id` too: the Page from `.env` usually belongs to a different brand (the CLI warns).
- **Listings print `⚠ Truncated`** on stderr when more rows exist beyond `--limit` (stdout `--json` stays clean).
- `--version` prints the version; the colored banner is only printed for a human in a terminal (respects `NO_COLOR`, never with `--json`).

### Account protection (rate limits)

The CLI parses the rate-limit headers after every call, persists usage to `.usage/`, warns above 75 %, throttles above 90 % and **refuses further calls at ≥ 95 %** for that account. Rate-limited requests are retried with a 5/15/60 s backoff (respecting `estimated_time_to_regain_access`; if the estimate is > 5 min, it doesn't block the terminal and tells you to wait). Status: `./run.sh api-limits`. Only use the `METAADS_IGNORE_USAGE_GUARD=1` override when you know the hourly window has already reset. The guard is there to keep your account from getting blocked.

## Commands

### Account & token

| Command | Description |
|---|---|
| `account` | Ad account info (status, currency, spend) |
| `pages` | FB/IG Pages usable in creatives |
| `api-limits` | Current API usage %, tier, reference limits |
| `token-info` | Token validity and scopes |
| `token-extend` | Swap for a 60-day token (`--write-env` writes it to .env) |

### Campaigns

| Command | Description |
|---|---|
| `campaigns` | List campaigns (`--status`, also comma-separated, DELETED hidden; warns when truncated) |
| `campaign-detail` | Detail incl. Advantage+ state and issues |
| `campaign-create` | New campaign (PAUSED; `--objective`, `--daily-budget` = CBO, `--bid-strategy`; no budget = ABO + `--adset-budget-sharing`) |
| `campaign-update` | Change name/status/budget/bid strategy |
| `campaign-duplicate` | Copy a campaign (`--deep-copy` incl. ad sets and ads) |
| `campaign-delete` | Permanent delete (PAUSED/ARCHIVED only, `--force`) |
| `budget-schedule` | Scheduled budget increases for peak periods (`--list` / create) |

### Ad sets

| Command | Description |
|---|---|
| `adsets` | List ad sets (`--campaign-id`, `--status` incl. `CAMPAIGN_PAUSED`) |
| `adset-detail` | Detail incl. targeting, DSA and issues |
| `adset-create` | New ad set (PAUSED; `--countries`, `--advantage-audience`, placements, `--roas-floor`, `--dsa-payor/--dsa-beneficiary`, `--cbo`, `--dynamic-creative` for flex, `--destination-type` e.g. `INSTAGRAM_PROFILE` for profile visits) |
| `adset-update` | Changes incl. targeting merge via convenience flags |
| `adset-duplicate` | Copy an ad set (`--campaign-id` = target campaign) |
| `adset-delete` | Permanent delete (PAUSED/ARCHIVED only, `--force`) |

### Ads

| Command | Description |
|---|---|
| `ads` | List ads (`--adset-id`/`--campaign-id`/`--status` incl. `ADSET_PAUSED`, `CAMPAIGN_PAUSED`) |
| `ad-detail` | Detail incl. creative, issues and review feedback |
| `ad-review` | Ads in review / rejected / with issues + reasons |
| `ad-create` | New ad (PAUSED; `--creative-id`) |
| `ad-update` | Change name/status/creative (swap = re-review) |
| `ad-duplicate` | Copy an ad |
| `ad-delete` | Permanent delete (PAUSED/ARCHIVED only, `--force`) |

### Creatives & media

| Command | Description |
|---|---|
| `creatives` | List creatives |
| `creative-detail` | Detail incl. asset_feed_spec |
| `creative-create` | Link/video/photo/carousel/**flex**/**placement** creative (flex = multiple texts and media, repeatable flags, needs an ad set with `--dynamic-creative`; placement = same motif in 9:16/4:5/1:1 via `--story-image`/`--feed-image`/`--image-hash`, ad set WITHOUT `--dynamic-creative`; `--lead-gen-form-id` for lead ads; `--ig-user-id` + `VIEW_INSTAGRAM_PROFILE` for profile visits; `--no-enhancements` turns off Advantage+ enhancements) |
| `creative-clone` | Clone an Advantage+ creative with a video/image/URL swap (carries over `url_tags` and `product_set_id`; `--url-tags`/`--product-set-id` override, `--no-enhancements`) |
| `creative-from-post` | Creative from an existing FB post (promoting organic; `--no-enhancements`) |
| `creative-from-ig` | Creative from an IG post/Reel (promoting organic; CTA defaults to `NO_BUTTON`; `--no-enhancements`) |
| `ig-media` | List IG media of the page-connected account |
| `preview` | HTML preview of an ad/creative (`--format`, `--out file.html`) |
| `creative-delete` | Permanent creative delete (no PAUSED brake, creatives have no status; Meta refuses one in use) |
| `image-upload` | Upload an image → hash (with a dimension lint check; **writes immediately**, no dry-run, only fills the media library) |
| `video-upload` | Upload a video → ID (`--wait` waits for processing; > 100 MB chunked automatically, `--chunked` forces it; **writes immediately**, only fills the media library) |

### Insights & analysis

| Command | Description |
|---|---|
| `insights` | Performance data (breakdowns incl. asset, attribution `1d_click`/`7d_click`/`28d_click`/`1d_view`/`1d_ev`, filtering, sort; warns when truncated above `--limit`) |
| `insights-report` | Async report for large queries (warns when it hits the 5000-row cap) |
| `pulse` | Account digest: deltas, movers, review, limits, token (`--days`) |
| `activities` | Account change history (`--since`, `--category`, `--object-id`) |

### Conversions (read-only)

| Command | Description |
|---|---|
| `pixels` | The account's pixels/datasets (last_fired_time) |
| `custom-conversions` | Custom conversions incl. policy flags |

### Custom audiences

| Command | Description |
|---|---|
| `audiences` | List custom audiences (size, retention, status) |
| `audience-create-website` | Website audience from pixel events (`--event InitiateCheckout --exclude-event Purchase --days 30`, `--url-contains`) |
| `audience-create-customerlist` | Customer list from a UTF-8 CSV (`email`/`phone` columns, `--country-code 420` for numbers without +); normalised and SHA256-hashed locally, dry-run shows masked samples |
| `audience-add-users` | Add people from a CSV to an existing customer list (Meta dedupes on the hash) |
| `audience-create-lookalike` | Lookalike from a source audience (`--country CZ --ratio 2`, `--starting-ratio` for a band) |

### Targeting search

| Command | Description |
|---|---|
| `interest-search` | Search interests (`--q`) |
| `interest-suggest` | Suggestions for related interests |
| `interest-validate` | Validate interest names |
| `geo-search` | Geo keys (country/region/city/ZIP) |
| `locale-search` | Locale keys for language targeting |

## Claude Code skill (/meta-ads)

`skill/meta-ads/` contains an operator skill with scenarios (create, optimize, review-check, promoting organic posts, creative refresh) and safety rules. Installation: [skill/INSTALL.md](skill/INSTALL.md).

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests/
```

The suite covers the safety mechanisms (token redaction, rate-limit guard, mutation dry-run, retry policy, atomic `.env` writes). It runs fully offline, without credentials.

## Documentation

- [CHANGELOG.md](CHANGELOG.md): version history (follow via Watch → Custom → Releases)
- [docs/api-notes.md](docs/api-notes.md): how the Marketing API actually behaves, incl. live-verified quirks
- [CLAUDE.md](CLAUDE.md): orientation for AI agents (code structure, safety, release checklist)

## Bugs and ideas

If something is broken or missing, open a **GitHub Issue**. Pull requests are welcome; the repo is primarily for learning. Match the style of the surrounding code and include a test.

## License

[MIT](LICENSE) © 2026 Jindřich Fáborský

## Author

[Jindřich Fáborský](https://www.faborsky.com), marketer and educator from Brno, Czech Republic. I teach marketers to build their own tools with AI.
