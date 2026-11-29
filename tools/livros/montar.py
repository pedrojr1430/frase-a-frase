#!/usr/bin/env python3
"""Monta os capítulos de todos os livros: corta o texto de cada livro (tools/livros/textos/)
no mesmo ponto em que a gravação do LibriVox muda de arquivo, divide em uma frase por linha
e grava content/en/livros/<livro>/<nn>.txt. Também grava tools/livros/capitulos.json, a lista
que o alinhar.py usa (livro, n, título, gravação, arquivo MP3).

Rodar no ambiente do Claude: python3 tools/livros/montar.py [livro ...]
"""
import difflib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from preparar import frases, limpar  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
LV = ('This is a LibriVox recording. All LibriVox recordings are in the public domain. '
      'For more information or to volunteer, please visit librivox.org.')

GRAVACAO = {
    'aesop': 'aesopforchildren_1308_librivox',
    'potter': 'potter_treasury_librivox',
    'justso': 'just_so_kara_librivox',
    'oz': 'wizardofoz_pc_librivox',
    'alice': 'alices_adventures_1003',
    'sherlock': 'adventures_sherlockholmes_1007_librivox',
    'ohenry': 'four_million_librivox',
    'gatsby': 'greatgatsby_2101_librivox',
}
FONTE_CAND = {'potter': 'potter2'}  # pasta de candidatos com outro nome
TITULO = {
    'aesop': 'The Aesop for Children', 'potter': 'The Great Big Treasury of Beatrix Potter',
    'justso': 'Just So Stories', 'oz': 'The Wonderful Wizard of Oz',
    'alice': "Alice's Adventures in Wonderland", 'sherlock': 'The Adventures of Sherlock Holmes',
    'ohenry': 'The Four Million', 'gatsby': 'The Great Gatsby',
}
ROMANOS = {r: i for i, r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV'.split(), 1)}


def norm(s):
    return re.sub(r'[^a-z]', '', s.lower().replace('&', 'and'))


def mp3s(livro):
    pasta = FONTE_CAND.get(livro, livro)
    c = json.load(open(os.path.join(AQUI, 'fontes', pasta, 'candidatos.json'), encoding='utf-8'))
    item = [x for x in c if x['id'] == GRAVACAO[livro]][0]
    return item['mp3']


def dur_seg(d):
    d = str(d or '')
    if ':' in d:
        p = [float(x) for x in d.split(':')]
        return int(p[-1] + 60 * p[-2] + (3600 * p[-3] if len(p) > 2 else 0))
    try:
        return int(float(d))
    except ValueError:
        return 0


def linhas_de(livro):
    return open(os.path.join(AQUI, 'textos', livro + '.txt'), encoding='utf-8-sig').read().splitlines()


def fim_do_livro(L):
    for i, l in enumerate(L):
        if re.search(r'End of (the )?Project Gutenberg|^End Project Gutenberg|END OF TH(E|IS) PROJECT GUTENBERG|^GATSBY END', l):
            return i
    return len(L)


VERSO = {'alice', 'justso'}  # livros com poemas no meio do texto


def blocos(trecho, verso=False):
    """Parágrafos; nos livros com poemas, blocos de linhas curtas viram uma linha por verso."""
    pars, atual = [], []
    for l in trecho + ['']:
        if l.strip():
            atual.append(l.rstrip())
        elif atual:
            pars.append(atual); atual = []
    out = []
    for p in pars:
        curtas = verso and len(p) >= 3 and max(len(x.strip()) for x in p) < 58
        if curtas:
            out.extend(limpar(x) for x in p)
        else:
            out.append(limpar(' '.join(x.strip() for x in p)))
    return [x for x in out if x]


def texto_capitulo(trecho, verso=False):
    out = []
    for p in blocos(trecho, verso):
        if re.fullmatch(r'[IVX]+\.?|\d+\.?|\*+|[* .]+', p):
            continue
        out.extend(f for f in frases(p) if not re.fullmatch(r'\d+\.|[IVX]+\.', f))
    return out


# ---------- cortes por livro: devolve [(início, fim, título)] na ordem dos MP3 ----------

def cortes_regex(L, padrao, depois=0):
    fim = fim_do_livro(L)
    ini = [i for i in range(depois, fim) if re.match(padrao, L[i])]
    return [(a, (ini[k + 1] if k + 1 < len(ini) else fim)) for k, a in enumerate(ini)]


def cortes_titulos(L, titulos, depois=0, alvo=None):
    """Acha cada título (linha inteira, comparação sem pontuação) em ordem, a partir de `depois`."""
    fim = fim_do_livro(L)
    pos, i = [], depois
    for t in titulos:
        n = norm(t)
        j = next((k for k in range(i, fim) if L[k].strip() and norm(L[k]) == n), None)
        if j is None:
            raise SystemExit('título não achado: %s' % t)
        pos.append(j); i = j + 1
    return [(a, (pos[k + 1] if k + 1 < len(pos) else fim)) for k, a in enumerate(pos)]


def montar(livro):
    L = linhas_de(livro)
    arqs = mp3s(livro)
    caps = []  # (início, fim, título_app, intro, fim_falado)
    nome = TITULO[livro]

    if livro == 'aesop':
        fim = fim_do_livro(L)
        hs = [i for i in range(220, fim) if re.fullmatch(r"[A-Z][A-Z ,;:'\-’]+[A-Z]", L[i].strip() or 'x') and not L[i].startswith('[')]
        hnorm = [norm(L[i]) for i in hs]
        k = 0
        for m in arqs:
            num, lista = m['titulo'].split(':', 1)
            a, b = re.findall(r'\d+', num.split('Fables')[-1])[:2] if '-' in num else (re.findall(r'\d+', num)[-1],) * 2
            titulos = [x.strip() for x in re.split(r';|: ', lista) if x.strip()]
            pos = []
            for t in titulos:
                cand = [j for j in range(k, len(hs)) if hnorm[j] == norm(t)]
                if not cand:
                    cand = [j for j in range(k, min(k + 3, len(hs))) if difflib.SequenceMatcher(None, hnorm[j], norm(t)).ratio() > 0.75]
                if not cand:  # mesmas palavras em outra ordem ("The Fox and the Cock" x "The Cock and the Fox")
                    ws = sorted(re.findall(r'[a-z]+', t.lower()))
                    cand = [j for j in range(k, min(k + 3, len(hs))) if sorted(re.findall(r'[a-z]+', L[hs[j]].lower())) == ws]
                if not cand:
                    raise SystemExit('fábula não achada: %s' % t)
                pos.append(cand[0]); k = cand[0] + 1
            ini = hs[pos[0]]
            fimc = hs[pos[-1] + 1] if pos[-1] + 1 < len(hs) else fim
            caps.append((ini, fimc, 'Fábulas %s–%s: %s' % (a, b, ', '.join(titulos)),
                         ['Fables %s to %s of %s.' % (a, b, nome), LV], ['End of fables %s to %s.' % (a, b)]))

    elif livro == 'oz':
        for k, (a, b) in enumerate(cortes_regex(L, r'^\s*\d+\.  \S', depois=100)):
            t = re.sub(r'^\s*\d+\.\s+', '', L[a]).strip()
            caps.append((a, b, 'Chapter %d — %s' % (k + 1, t), ['Chapter %d of %s.' % (k + 1, nome), LV, '%s, by L. Frank Baum. Chapter %d.' % (nome, k + 1)], ['End of chapter %d.' % (k + 1)]))

    elif livro == 'alice':
        for k, (a, b) in enumerate(cortes_regex(L, r'^CHAPTER [IVX]+\.')):
            t = L[a].split('.', 1)[1].strip()
            caps.append((a, b, 'Chapter %d — %s' % (k + 1, t), ['Chapter %d of %s.' % (k + 1, nome), LV], ['End of chapter %d.' % (k + 1)]))

    elif livro == 'sherlock':
        for k, (a, b) in enumerate(cortes_regex(L, r'^(ADVENTURE [IVX]+\. |[IVX]+\. THE ADVENTURE)')):
            t = L[a].split('. ', 1)[1].strip().title().replace("'S", "'s")
            caps.append((a, b, t, ['%s, from %s, by Sir Arthur Conan Doyle.' % (t, nome), LV], ['End of %s.' % t]))

    elif livro in ('justso', 'ohenry'):
        titulos = [re.sub(r'^\d+\s*-?\s*', '', m['titulo']).strip() for m in arqs]
        depois = {'justso': 50, 'ohenry': 84}[livro]
        oficiais = {
            'ohenry': ["TOBIN'S PALM", 'THE GIFT OF THE MAGI', 'A COSMOPOLITE IN A CAFE', 'BETWEEN ROUNDS', 'THE SKYLIGHT ROOM', 'A SERVICE OF LOVE',
                       'THE COMING-OUT OF MAGGIE', 'MAN ABOUT TOWN', 'THE COP AND THE ANTHEM', 'AN ADJUSTMENT OF NATURE', 'MEMOIRS OF A YELLOW DOG',
                       'THE LOVE-PHILTRE OF IKEY SCHOENSTEIN', 'MAMMON AND THE ARCHER', 'SPRINGTIME A LA CARTE', 'THE GREEN DOOR', "FROM THE CABBY'S SEAT",
                       'AN UNFINISHED STORY', 'THE CALIPH, CUPID AND THE CLOCK', 'SISTERS OF THE GOLDEN CIRCLE', 'THE ROMANCE OF A BUSY BROKER',
                       'AFTER TWENTY YEARS', 'LOST ON DRESS PARADE', 'BY COURIER', 'THE FURNISHED ROOM', 'THE BRIEF DEBUT OF TILDY'],
            'justso': ['HOW THE WHALE GOT HIS THROAT', 'HOW THE CAMEL GOT HIS HUMP', 'HOW THE RHINOCEROS GOT HIS SKIN', 'HOW THE LEOPARD GOT HIS SPOTS',
                       "THE ELEPHANT'S CHILD", 'THE SING-SONG OF OLD MAN KANGAROO', 'THE BEGINNING OF THE ARMADILLOS', 'HOW THE FIRST LETTER WAS WRITTEN',
                       'HOW THE ALPHABET WAS MADE', 'THE CRAB THAT PLAYED WITH THE SEA', 'THE CAT THAT WALKED BY HIMSELF', 'THE BUTTERFLY THAT STAMPED'],
        }[livro]
        autor = {'justso': 'Rudyard Kipling', 'ohenry': 'O. Henry'}[livro]
        for k, (a, b) in enumerate(cortes_titulos(L, oficiais, depois)):
            t = oficiais[k].title().replace("'S", "'s").replace(' A La ', ' à la ').replace('Debut', 'Début')
            caps.append((a, b, t, ['%s, from %s, by %s.' % (t, nome, autor), LV], ['End of %s.' % t]))

    elif livro == 'potter':
        ultimas = ['PETER RABBIT', 'GLOUCESTER', 'SQUIRREL NUTKIN', 'BENJAMIN BUNNY', 'TWO BAD MICE', 'MRS. TIGGY-WINKLE', 'THE PATTY-PAN',
                   'MR. JEREMY FISHER', 'A FIERCE BAD RABBIT', 'MISS MOPPET', 'TOM KITTEN', 'JEMIMA PUDDLE-DUCK', 'ROLY-POLY PUDDING',
                   'THE FLOPSY BUNNIES', 'MRS. TITTLEMOUSE', 'TIMMY TIPTOES', 'MR. TOD', 'PIGLING BLAND', 'GINGER AND PICKLES']
        fim = fim_do_livro(L)
        pos, i = [], 396
        for u in ultimas:
            j = next(k for k in range(i, fim) if norm(L[k]) == norm(u))
            if L[j - 1].strip() in ('THE TALE OF', 'THE STORY OF', 'THE PIE AND', 'THE TAILOR OF'):
                j -= 1
            pos.append(j); i = j + 2
        for k, a in enumerate(pos):
            b = pos[k + 1] if k + 1 < len(pos) else fim
            t = re.sub(r'^\d+\s*-\s*', '', arqs[k]['titulo']).strip()
            caps.append((a, b, t, ['%s, from %s.' % (t, nome), LV], ['End of %s.' % t]))

    elif livro == 'gatsby':
        for k, (a, b) in enumerate(cortes_regex(L, r'^GATSBY CHAPTER \d')):
            extra = []
            if k == 0:
                extra = ['Once again to Zelda.', 'Then wear the gold hat, if that will move her;', 'If you can bounce high, bounce for her too,',
                         'Till she cry “Lover, gold-hatted, high-bouncing lover,', 'I must have you!”', 'Thomas Parke D’Invilliers']
            caps.append((a + 1, b, 'Chapter %d' % (k + 1), ['Chapter %d of %s, by F. Scott Fitzgerald.' % (k + 1, nome), LV], ['End of chapter %d.' % (k + 1)], extra))

    if len(caps) != len(arqs):
        raise SystemExit('%s: %d capítulos no texto, %d arquivos MP3' % (livro, len(caps), len(arqs)))

    pasta = os.path.join(RAIZ, 'content', 'en', 'livros', livro)
    os.makedirs(pasta, exist_ok=True)
    lista = []
    for n, (c, m) in enumerate(zip(caps, arqs), 1):
        a, b, titulo, intro, fimf = c[:5]
        extra = c[5] if len(c) > 5 else []
        corpo = extra + texto_capitulo(L[a:b], livro in VERSO)
        linhas = ['@' + x for x in intro] + corpo + ['@' + x for x in fimf]
        open(os.path.join(pasta, '%02d.txt' % n), 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')
        lista.append({'livro': livro, 'n': n, 'titulo': titulo, 'archive': GRAVACAO[livro], 'mp3': m['nome'], 'dur': dur_seg(m['dur']), 'frases': len(corpo)})
    return lista


VOA = [  # (arquivo em fontes/voa, título, autor) — American Stories, VOA Learning English (domínio público)
    ('tell-tale-heart', 'The Tell-Tale Heart', 'Edgar Allan Poe'),
    ('jumping-frog', 'The Celebrated Jumping Frog of Calaveras County', 'Mark Twain'),
    ('red-chief', 'The Ransom of Red Chief', 'O. Henry'),
    ('thousand-dollars', 'One Thousand Dollars', 'O. Henry'),
    ('thanksgiving', 'Two Thanksgiving Day Gentlemen', 'O. Henry'),
]


def montar_voa():
    import html as H
    pasta = os.path.join(RAIZ, 'content', 'en', 'livros', 'voa')
    os.makedirs(pasta, exist_ok=True)
    lista = []
    for n, (slug, titulo, autor) in enumerate(VOA, 1):
        x = open(os.path.join(AQUI, 'fontes', 'voa', slug + '.html'), encoding='utf-8').read()
        corpo = x[x.find('class="wsw"'):]
        audio = re.search(r'<source src="(https://voa-audio[^"]+?\.mp3)"', corpo).group(1)
        ps = [re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', p))).strip() for p in re.findall(r'<p[^>]*>(.*?)</p>', corpo, flags=re.S)]
        ps = [p for p in ps if p and p != 'No media source currently available' and not p.startswith("Editor's note")]
        fim = next(i for i, p in enumerate(ps) if re.match(r'_{5,}|Download activities|Now it.s your turn|How well do you understand', p))
        linhas = []
        for p in ps[:fim]:
            linhas.extend(frases(limpar(p)))
        open(os.path.join(pasta, '%02d.txt' % n), 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')
        lista.append({'livro': 'voa', 'n': n, 'titulo': '%s — %s' % (titulo, autor), 'audio': audio, 'dur': 0, 'frases': len(linhas)})
    return lista


# Contos de fadas (seção Histórias): um MP3 por conto; o título do MP3 acha o título do conto no texto.
CONTOS = {
    'jacobs': dict(gravacao='english_fairy_tales_joy_librivox', pular=['Preface'], livro='English Fairy Tales', autor='collected by Joseph Jacobs',
                   depois=212, fim=r'^NOTES AND REFERENCES'),
    'grimm': dict(gravacao='grimmsfairytales_2104_librivox', pular=[], livro="Grimms' Fairy Tales", autor='by Jacob and Wilhelm Grimm', depois=124, fim=None),
    'perrault': dict(gravacao='fairy_tales_perrault_1105_librivox', pular=['Introduction'], livro='The Fairy Tales of Charles Perrault', autor='by Charles Perrault',
                     depois=440, fim=None),
    'andersen': dict(gravacao='andersens_fairytales_librivox', pular=[], livro="Andersen's Fairy Tales", autor='by Hans Christian Andersen', depois=58, fim=None),
}
MINUSC = {'And', 'The', 'Of', 'In', 'A', 'An', 'With', 'Or', 'To', 'His', 'Her', 'Their', 'At', 'On', 'For', 'From', 'By'}


def titulo_bonito(t):
    t = re.sub(r'[.;:]+$', '', t.replace('_', '').strip())
    p = t.title().replace("'S", "'s").replace('’S', '’s').split(' ')
    return ' '.join(w if i == 0 or w not in MINUSC else w.lower() for i, w in enumerate(p)).replace('; Or, ', ', or ').replace('; or, ', ', or ').replace(';', '')


def montar_contos(livro):
    cfg = CONTOS[livro]
    L = linhas_de(livro)
    c = json.load(open(os.path.join(AQUI, 'fontes', livro, 'candidatos.json'), encoding='utf-8'))
    arqs = [m for m in [x for x in c if x['id'] == cfg['gravacao']][0]['mp3']
            if not any(norm(re.sub(r'^\d+\w?\s*-\s*', '', m['titulo'])) == norm(pl) for pl in cfg['pular'])]
    fim = fim_do_livro(L)
    if cfg['fim']:
        fim = min(fim, next(i for i in range(cfg['depois'] + 100, len(L)) if re.match(cfg['fim'], L[i])))

    def cabecalho(i):  # linha curta isolada por linhas em branco
        l = L[i].strip()
        return l and len(l) < 70 and (i == 0 or not L[i - 1].strip()) and (i + 1 >= len(L) or not L[i + 1].strip())

    pos, i = [], cfg['depois']
    for m in arqs:
        t = norm(re.sub(r'\(.*?\)', '', re.sub(r'^\d+\w?\s*-\s*', '', m['titulo'])))
        achou = None
        for k in range(i, fim):
            if not cabecalho(k):
                continue
            h = norm(re.sub(r'\[.*?\]|\(.*?\)', '', L[k]))
            if not h:
                continue
            if h == t or h.startswith(t) or t.startswith(h) and len(h) > 6 or difflib.SequenceMatcher(None, h, t).ratio() > 0.86:
                achou = k; break
        if achou is None:
            raise SystemExit('%s: conto não achado: %s' % (livro, m['titulo']))
        pos.append(achou); i = achou + 1
    pasta = os.path.join(RAIZ, 'content', 'en', 'livros', livro)
    os.makedirs(pasta, exist_ok=True)
    lista = []
    for n, (a, m) in enumerate(zip(pos, arqs), 1):
        b = pos[n] if n < len(pos) else fim
        t = titulo_bonito(re.sub(r'\[.*?\]', '', L[a]))
        corpo = texto_capitulo(L[a:b], True)
        intro = ['%s, from %s, %s.' % (t, cfg['livro'], cfg['autor']), LV]
        linhas = ['@' + x for x in intro] + corpo + ['@End of %s.' % t]
        open(os.path.join(pasta, '%02d.txt' % n), 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')
        lista.append({'livro': livro, 'n': n, 'titulo': t, 'archive': cfg['gravacao'], 'mp3': m['nome'], 'dur': dur_seg(m['dur']), 'frases': len(corpo)})
    return lista


def main():
    livros = sys.argv[1:] or list(GRAVACAO) + ['voa'] + list(CONTOS)
    arq = os.path.join(AQUI, 'capitulos.json')
    todos = json.load(open(arq, encoding='utf-8')) if os.path.exists(arq) else []
    todos = [c for c in todos if c['livro'] not in livros]
    for lv in livros:
        caps = montar_voa() if lv == 'voa' else montar_contos(lv) if lv in CONTOS else montar(lv)
        todos += caps
        print('%-9s %3d capítulos, %5d frases' % (lv, len(caps), sum(c['frases'] for c in caps)))
    ordem = list(GRAVACAO) + ['voa'] + list(CONTOS)
    todos.sort(key=lambda c: (ordem.index(c['livro']), c['n']))
    json.dump(todos, open(arq, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
