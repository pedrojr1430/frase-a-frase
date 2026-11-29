# Dicionário (protótipo) — como desligar ou remover

Criado em 29/11/2026. Só funciona na versão em **inglês**. Segure o dedo numa palavra em qualquer texto do app.

## Desligar rápido (sem apagar nada)
1. Em `dicionario.js`, troque `var DICIONARIO_LIGADO = true;` para `false`.
2. No `index.html`, suba o número em `dicionario.js?v=1` (ex.: `?v=2`) e a versão do service worker em `sw.js` (`faf-vNN`).

## Remover de vez
1. `index.html`: apague a linha `<script src="dicionario.js?v=…" defer></script>` (tem um comentário DICIONÁRIO ao lado).
2. Apague `dicionario.js`, a pasta `data/en/dic/`, a pasta `tools/dicionario/` e `.github/workflows/dicionario.yml`.
3. `ia/worker.js`: apague o bloco que começa em `// Dicionário (protótipo` (modo `explicar`) e publique a Lía de novo no Cloudflare.
4. Suba a versão do service worker em `sw.js`.

Nada mais no app depende do dicionário. As palavras salvas ficam em `localStorage` (`fraseafrase.en.palavras`) e não afetam o resto; podem ficar ou ser apagadas.

## Dados
- `tools/dicionario/gerar.py` gera `data/en/dic/<letra>.json` no GitHub Action (workflow `dicionario.yml`, branch `dicionario`).
- Fonte: Wiktionary em inglês e em português (extrações do kaikki.org), licença CC BY-SA 4.0 — o crédito aparece no cartão. Lista de palavras: as 30 mil mais comuns do pacote `wordfreq`.
