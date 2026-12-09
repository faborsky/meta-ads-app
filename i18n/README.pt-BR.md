# Meta Ads App

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · **🇧🇷 Português** · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

CLI em Python para gerenciar anúncios do Facebook e do Instagram pela Meta Marketing API v25.0. Para profissionais de marketing e founders que querem tocar as campanhas com um agente de IA (Claude Code) ou com seus próprios scripts, em vez de clicar no Ads Manager.

O Ads Manager é lento para trabalho repetitivo e a API pura exige programação. Este CLI dá a um agente de IA ou aos seus scripts um acesso seguro à conta: toda escrita é primeiro uma simulação (dry-run) e tudo o que é novo nasce pausado, então nada começa a gastar por engano.

Autor: [Jindřich Fáborský](https://www.faborsky.com)

## O que ele faz

- 52 comandos para campanhas, conjuntos de anúncios, anúncios, criativos (incluindo FLEX e lead ads), insights e busca de segmentação.
- Seguro por padrão: sem `--confirm` toda escrita é só um dry-run, e tudo o que é novo é criado PAUSED.
- Protege a conta dos limites da API (para em 95 %) e renova o token de 60 dias com um único comando.
- Vem com o skill `/meta-ads` para o Claude Code e uma saída `--json` estável para os seus scripts.

## Início rápido

```bash
git clone https://github.com/faborsky/meta-ads-app.git
cd meta-ads-app
./setup.sh          # creates .venv, installs dependencies, creates .env
# fill in .env (see the full English docs)
./run.sh account    # smoke test
```

A documentação completa (acesso à API da Meta passo a passo, todos os comandos, limites) está em inglês: **[README.md](../README.md)**.

## Licença

MIT · [LICENSE](../LICENSE)

## Autor

[Jindřich Fáborský](https://www.faborsky.com), profissional de marketing e educador de Brno, República Tcheca. Ensino profissionais de marketing a criar suas próprias ferramentas com IA.
