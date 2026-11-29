#!/usr/bin/env python3
"""Etapa 1 do piloto de livros: baixa o texto do Gutenberg e lista as
gravações do LibriVox (archive.org) de cada livro em tools/livros/piloto.json.
Saída em tools/livros/fontes/<livro>/ (texto + candidatos.json)."""
import json, os, sys, urllib.parse, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'FraseAFrase-livros/1.0 (github.com/pedrojr1430/frase-a-frase)'}


def baixar(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def candidatos(busca, n=8):
    q = 'collection:librivoxaudio AND title:(%s)' % busca
    params = [('q', q), ('rows', str(n)), ('output', 'json'), ('sort[]', 'downloads desc')]
    for f in ('identifier', 'title', 'avg_rating', 'num_reviews', 'downloads', 'runtime'):
        params.append(('fl[]', f))
    url = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode(params)
    docs = json.loads(baixar(url))['response']['docs']
    out = []
    for d in docs:
        meta = json.loads(baixar('https://archive.org/metadata/' + d['identifier']))
        m = meta.get('metadata', {})
        mp3 = [
            {'nome': f['name'], 'titulo': f.get('title', ''), 'dur': f.get('length', ''),
             'autor': f.get('artist', '')}
            for f in meta.get('files', [])
            if f.get('format') == '64Kbps MP3' or (f['name'].endswith('_64kb.mp3'))
        ]
        if not mp3:
            mp3 = [{'nome': f['name'], 'titulo': f.get('title', ''), 'dur': f.get('length', '')}
                   for f in meta.get('files', []) if f['name'].endswith('.mp3')]
        out.append({'id': d['identifier'], 'titulo': d.get('title'), 'nota': d.get('avg_rating'),
                    'avaliacoes': d.get('num_reviews'), 'downloads': d.get('downloads'),
                    'duracao': d.get('runtime'), 'descricao': m.get('description', '')[:600],
                    'mp3': mp3})
    return out


def main():
    cfg = json.load(open(os.path.join(AQUI, 'piloto.json'), encoding='utf-8'))
    for livro in cfg['livros']:
        pasta = os.path.join(AQUI, 'fontes', livro['id'])
        os.makedirs(pasta, exist_ok=True)
        if os.path.exists(os.path.join(pasta, 'candidatos.json')):
            continue
        try:
            g = livro['gutenberg']
            if not g:
                raise ValueError('sem número do Gutenberg')
            txt = baixar('https://www.gutenberg.org/cache/epub/%d/pg%d.txt' % (g, g))
            open(os.path.join(pasta, 'gutenberg.txt'), 'wb').write(txt)
            print(livro['id'], 'texto ok', len(txt))
        except Exception as e:
            print(livro['id'], 'ERRO texto', e, file=sys.stderr)
        try:
            c = candidatos(livro['busca'])
            json.dump(c, open(os.path.join(pasta, 'candidatos.json'), 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=1)
            print(livro['id'], 'candidatos', len(c))
        except Exception as e:
            print(livro['id'], 'ERRO candidatos', e, file=sys.stderr)


def voa():
    """Guarda o HTML das páginas da VOA (American Stories) para extrair texto e MP3 depois."""
    cfg = json.load(open(os.path.join(AQUI, 'piloto.json'), encoding='utf-8'))
    pasta = os.path.join(AQUI, 'fontes', 'voa')
    os.makedirs(pasta, exist_ok=True)
    for v in cfg.get('voa', []):
        dest = os.path.join(pasta, v['slug'] + '.html')
        if os.path.exists(dest):
            continue
        try:
            open(dest, 'wb').write(baixar(v['url']))
            print('voa', v['slug'], 'ok')
        except Exception as e:
            print('voa', v['slug'], 'ERRO', e, file=sys.stderr)


if __name__ == '__main__':
    main()
    voa()
