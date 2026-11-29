#!/usr/bin/env python3
"""Protótipo do dicionário (inglês → português), 29/11/2026.
Gera data/en/dic/<letra>.json a partir do Wiktionary (dados do kaikki.org, licença CC BY-SA 4.0),
só para as ~30 mil palavras mais comuns do inglês (lista do pacote wordfreq).
Roda no GitHub Action (precisa de internet). Para desfazer o protótipo: ver tools/dicionario/LEIA.md.

Formato de cada palavra:  "word": {"i": "/ipa/", "b": "lema", "s": [[classe, [traduções pt], "gloss en", "definição pt"], ...]}
"""
import gzip, io, json, os, re, sys, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAIDA = os.path.join(RAIZ, 'data', 'en', 'dic')
UA = {'User-Agent': 'FraseAFrase-dicionario/1.0 (github.com/pedrojr1430/frase-a-frase)'}
EN_URL = 'https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl'
PT_URL = 'https://kaikki.org/dictionary/downloads/pt/pt-extract.jsonl.gz'
CLASSE = {'noun': 'subst.', 'verb': 'verbo', 'adj': 'adj.', 'adv': 'adv.', 'prep': 'prep.', 'pron': 'pron.', 'conj': 'conj.',
          'intj': 'interj.', 'det': 'det.', 'num': 'num.', 'article': 'art.', 'particle': 'part.', 'phrase': 'expr.', 'contraction': 'contr.'}


def linhas(url, gz=False):
    r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120)
    fluxo = gzip.GzipFile(fileobj=r) if gz else r
    for l in io.TextIOWrapper(fluxo, encoding='utf-8', errors='replace'):
        yield l


def curto(t, n=90):
    t = re.sub(r'\s+', ' ', str(t or '')).strip()
    return t if len(t) <= n else t[:n - 1].rsplit(' ', 1)[0] + '…'


def main():
    from wordfreq import top_n_list
    alvo = set(w.lower() for w in top_n_list('en', 30000) if re.fullmatch(r"[a-z][a-z'\-]*", w.lower()))
    print('palavras-alvo', len(alvo))
    dic = {}

    # 1) Wiktionary em inglês: pronúncia, traduções pt, gloss curto, forma base
    n = 0
    for l in linhas(EN_URL):
        n += 1
        if '"word": "' not in l[:200] and '"word":"' not in l[:200]:
            pass
        try:
            e = json.loads(l)
        except Exception:
            continue
        w = str(e.get('word', '')).lower()
        if w not in alvo or e.get('lang_code', 'en') != 'en':
            continue
        d = dic.setdefault(w, {'i': '', 'b': '', 's': []})
        if not d['i']:
            ipa = next((s['ipa'] for s in e.get('sounds', []) if s.get('ipa')), '')
            d['i'] = ipa
        senses = e.get('senses', [])
        for s in senses:
            fo = s.get('form_of') or s.get('alt_of')
            if fo and not d['b']:
                lema = str(fo[0].get('word', '')).lower()
                if lema and lema != w:
                    d['b'] = lema
        trs = []
        for t in e.get('translations', []):
            if t.get('code') == 'pt' or t.get('lang') == 'Portuguese':
                x = str(t.get('word', '')).strip()
                if x and x not in trs:
                    trs.append(x)
        gloss = ''
        for s in senses:
            if s.get('form_of'):
                continue
            g = (s.get('glosses') or [''])[0]
            if g:
                gloss = curto(g); break
        if (trs or gloss) and len(d['s']) < 3:
            d['s'].append([CLASSE.get(e.get('pos', ''), e.get('pos', '')), trs[:4], gloss, ''])
        if n % 500000 == 0:
            print('en', n, len(dic))
    print('en pronto', len(dic))

    # 2) Wiktionary em português: definições em português das palavras inglesas
    m = 0
    for l in linhas(PT_URL, gz=True):
        if '"lang_code": "en"' not in l and '"lang_code":"en"' not in l:
            continue
        try:
            e = json.loads(l)
        except Exception:
            continue
        w = str(e.get('word', '')).lower()
        if w not in alvo or e.get('lang_code') != 'en':
            continue
        g = next(((s.get('glosses') or [''])[0] for s in e.get('senses', []) if s.get('glosses')), '')
        if not g:
            continue
        d = dic.setdefault(w, {'i': '', 'b': '', 's': []})
        cls = CLASSE.get(e.get('pos', ''), e.get('pos', ''))
        alvo_s = next((s for s in d['s'] if s[0] == cls and not s[3]), None)
        if alvo_s:
            alvo_s[3] = curto(g, 110)
        elif len(d['s']) < 3:
            d['s'].append([cls, [], '', curto(g, 110)])
        m += 1
    print('pt definições', m)

    # 3) grava por letra (só palavras com algum conteúdo)
    os.makedirs(SAIDA, exist_ok=True)
    por = {}
    for w, d in dic.items():
        if not d['s'] and not d['b']:
            continue
        x = {k: v for k, v in d.items() if v}
        por.setdefault(w[0] if w[0].isalpha() else '_', {})[w] = x
    total = 0
    for letra, ws in por.items():
        json.dump(ws, open(os.path.join(SAIDA, letra + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        total += len(ws)
    json.dump({'palavras': total, 'fonte': 'Wiktionary (kaikki.org), CC BY-SA 4.0', 'lista': 'wordfreq top 30000'},
              open(os.path.join(SAIDA, 'info.json'), 'w'), ensure_ascii=False)
    print('gravado', total, 'palavras em', len(por), 'arquivos')


if __name__ == '__main__':
    main()
