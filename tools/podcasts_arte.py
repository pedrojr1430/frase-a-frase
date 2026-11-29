#!/usr/bin/env python3
"""Baixa a capa oficial de cada podcast (itunes:image do próprio feed), reduz para 320 px
e grava em assets/podcasts/<id>.jpg, para a estante de podcasts do app. Roda no GitHub Action
(o feed e a imagem ficam em sites que o ambiente do Claude não alcança)."""
import io, json, os, re, sys, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {'User-Agent': 'FraseAFrase-podcasts/1.0 (github.com/pedrojr1430/frase-a-frase)'}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def main():
    from PIL import Image
    html = open(os.path.join(RAIZ, 'index.html'), encoding='utf-8').read()
    shows = re.findall(r"\{ id: '([\w-]+)', kind: 'podcast',.*?feed: '([^']+)'", html)
    pasta = os.path.join(RAIZ, 'assets', 'podcasts')
    os.makedirs(pasta, exist_ok=True)
    rel = {}
    for pid, feed in shows:
        dest = os.path.join(pasta, pid + '.jpg')
        if os.path.exists(dest):
            continue
        try:
            xml = get(feed).decode('utf-8', 'replace')
            m = re.search(r'<itunes:image[^>]+href="([^"]+)"', xml) or re.search(r'<image>\s*<url>([^<]+)</url>', xml)
            if not m:
                rel[pid] = 'sem imagem no feed'; continue
            im = Image.open(io.BytesIO(get(m.group(1).replace('&amp;', '&')))).convert('RGB')
            im.thumbnail((320, 320), Image.LANCZOS)
            im.save(dest, quality=84, optimize=True, progressive=True)
            rel[pid] = m.group(1)
            print(pid, 'ok', im.size)
        except Exception as e:
            rel[pid] = 'erro: %s' % e
            print(pid, 'erro', e, file=sys.stderr)
    arq = os.path.join(RAIZ, 'tools', 'podcasts_arte.json')
    antigo = json.load(open(arq)) if os.path.exists(arq) else {}
    antigo.update(rel)
    json.dump(antigo, open(arq, 'w'), indent=1)


if __name__ == '__main__':
    main()
