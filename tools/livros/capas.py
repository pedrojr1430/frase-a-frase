#!/usr/bin/env python3
"""Busca candidatas a capa (primeiras edições em domínio público) no Wikimedia Commons.
Grava miniaturas e a licença de cada arquivo em tools/livros/capas/cand/<livro>/ para
escolha manual. Só roda para livros que ainda não têm a pasta de candidatas."""
import json, os, sys, urllib.parse, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'FraseAFrase-capas/1.0 (github.com/pedrojr1430/frase-a-frase)'}
BUSCAS = {
    'alice': ["Alice's Adventures in Wonderland 1865 cover", 'Alice Wonderland first edition cover'],
    'oz': ['Wonderful Wizard of Oz 1900 cover', 'Wizard of Oz first edition Denslow cover'],
    'sherlock': ['Adventures of Sherlock Holmes 1892 cover', 'Adventures of Sherlock Holmes first edition'],
    'potter': ['Tale of Peter Rabbit 1902 cover', 'Peter Rabbit first edition cover'],
    'justso': ['Just So Stories 1902 cover', 'Just So Stories Kipling first edition'],
    'ohenry': ['The Four Million O. Henry 1906', 'Four Million O Henry cover'],
    'aesop': ['Aesop for Children 1919 cover', 'Aesop for Children Milo Winter'],
    'gatsby': ['Great Gatsby 1925 first edition', 'Great Gatsby cover Cugat'],
    'jacobs': ['English Fairy Tales Jacobs 1890 cover', 'English Fairy Tales Joseph Jacobs Batten', 'English fairy tales book cover 1890'],
    'grimm': ["Grimm's Fairy Tales book cover Rackham", 'Grimm fairy tales cover 1909', 'Household Stories Grimm cover Crane'],
    'perrault': ['Fairy Tales of Charles Perrault Harry Clarke 1922 cover', 'Perrault fairy tales Harry Clarke', 'Perrault fairy tales book cover'],
    'andersen': ["Andersen's Fairy Tales book cover", 'Hans Andersen fairy tales cover Dulac', 'Andersen fairy tales cover 1900'],
}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def main():
    for livro, buscas in BUSCAS.items():
        pasta = os.path.join(AQUI, 'capas', 'cand', livro)
        if os.path.exists(os.path.join(pasta, 'meta.json')):
            continue
        os.makedirs(pasta, exist_ok=True)
        vistos, meta = set(), []
        for b in buscas:
            q = urllib.parse.urlencode({'action': 'query', 'generator': 'search', 'gsrsearch': b, 'gsrnamespace': 6, 'gsrlimit': 6,
                                        'prop': 'imageinfo', 'iiprop': 'url|extmetadata|size', 'iiurlwidth': 500, 'format': 'json'})
            try:
                d = json.loads(get('https://commons.wikimedia.org/w/api.php?' + q))
            except Exception as e:
                print(livro, 'erro busca', e, file=sys.stderr); continue
            for p in sorted(d.get('query', {}).get('pages', {}).values(), key=lambda x: x.get('index', 0)):
                t = p['title']
                if t in vistos or not p.get('imageinfo'):
                    continue
                vistos.add(t)
                ii = p['imageinfo'][0]; em = ii.get('extmetadata', {})
                if not t.lower().endswith(('.jpg', '.jpeg', '.png')):
                    continue
                n = len(meta) + 1
                try:
                    open(os.path.join(pasta, '%02d.jpg' % n), 'wb').write(get(ii['thumburl']))
                except Exception as e:
                    print(livro, 'erro baixar', t, e, file=sys.stderr); continue
                meta.append({'n': n, 'titulo': t, 'url': ii.get('url'), 'thumb': ii.get('thumburl'), 'w': ii.get('width'), 'h': ii.get('height'),
                             'licenca': em.get('LicenseShortName', {}).get('value'), 'autor': em.get('Artist', {}).get('value', '')[:200],
                             'data': em.get('DateTimeOriginal', {}).get('value', '')[:80], 'pagina': ii.get('descriptionurl')})
        json.dump(meta, open(os.path.join(pasta, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(livro, len(meta), 'candidatas')


if __name__ == '__main__':
    main()
