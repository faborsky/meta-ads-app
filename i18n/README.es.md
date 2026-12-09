# Meta Ads App

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · **🇪🇸 Español** · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

CLI en Python para gestionar anuncios de Facebook e Instagram a través de la Meta Marketing API v25.0. Para marketers y founders que quieren llevar sus campañas con un agente de IA (Claude Code) o con sus propios scripts, en lugar de hacer clic en Ads Manager.

Ads Manager es lento para el trabajo repetitivo y la API pura exige escribir código. Este CLI da a un agente de IA o a tus scripts un acceso seguro a la cuenta: cada escritura es primero una simulación (dry-run) y todo lo nuevo se crea en pausa, así que nada empieza a gastar por error.

Autor: [Jindřich Fáborský](https://www.faborsky.com)

## Qué hace

- 52 comandos para campañas, conjuntos de anuncios, anuncios, creatividades (incluidas FLEX y lead ads), insights y búsqueda de segmentación.
- Seguro por defecto: sin `--confirm` cada escritura es solo un dry-run y todo lo nuevo se crea PAUSED.
- Protege la cuenta de los límites de la API (se detiene al 95 %) y renueva el token de 60 días con un solo comando.
- Incluye el skill `/meta-ads` para Claude Code y una salida `--json` estable para tus propios scripts.

## Inicio rápido

```bash
git clone https://github.com/faborsky/meta-ads-app.git
cd meta-ads-app
./setup.sh          # creates .venv, installs dependencies, creates .env
# fill in .env (see the full English docs)
./run.sh account    # smoke test
```

La documentación completa (acceso a la API de Meta paso a paso, todos los comandos, límites) está en inglés: **[README.md](../README.md)**.

## Licencia

MIT · [LICENSE](../LICENSE)

## Autor

[Jindřich Fáborský](https://www.faborsky.com), marketer y formador de Brno, República Checa. Enseño a los marketers a crear sus propias herramientas con IA.
