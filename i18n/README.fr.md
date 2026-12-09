# Meta Ads App

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · **🇫🇷 Français** · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

CLI en Python pour gérer les publicités Facebook et Instagram via la Meta Marketing API v25.0. Pour les marketeurs et fondateurs qui veulent piloter leurs campagnes avec un agent IA (Claude Code) ou leurs propres scripts, au lieu de cliquer dans le Gestionnaire de publicités.

Le Gestionnaire de publicités est lent pour le travail répétitif, et l'API brute demande de coder. Ce CLI donne à un agent IA ou à tes scripts un accès sûr au compte : chaque écriture est d'abord une simulation (dry-run) et tout ce qui est nouveau est créé en pause, donc rien ne dépense par erreur.

Auteur: [Jindřich Fáborský](https://www.faborsky.com)

## Ce qu'il fait

- 52 commandes pour les campagnes, ensembles de publicités, publicités, créas (y compris FLEX et lead ads), insights et recherche de ciblage.
- Sûr par défaut : sans `--confirm`, chaque écriture n'est qu'un dry-run, et tout ce qui est nouveau est créé PAUSED.
- Protège le compte des limites de l'API (s'arrête à 95 %) et renouvelle le token de 60 jours en une commande.
- Fourni avec le skill `/meta-ads` pour Claude Code et une sortie `--json` stable pour tes propres scripts.

## Démarrage rapide

```bash
git clone https://github.com/faborsky/meta-ads-app.git
cd meta-ads-app
./setup.sh          # creates .venv, installs dependencies, creates .env
# fill in .env (see the full English docs)
./run.sh account    # smoke test
```

La documentation complète (accès à l'API Meta pas à pas, toutes les commandes, limites) est en anglais : **[README.md](../README.md)**.

## Licence

MIT · [LICENSE](../LICENSE)

## Auteur

[Jindřich Fáborský](https://www.faborsky.com), marketeur et formateur à Brno, en République tchèque. J'apprends aux marketeurs à créer leurs propres outils avec l'IA.
