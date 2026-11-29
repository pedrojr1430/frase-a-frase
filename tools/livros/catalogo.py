#!/usr/bin/env python3
"""Gera o bloco LIVROS_EN do index.html (entre // <livros-en> e // </livros-en>)
a partir de tools/livros/capitulos.json e dos capítulos já alinhados em data/en/livros/.
Só entram capítulos que têm o JSON alinhado. Rodar: python3 tools/livros/catalogo.py"""
import json, os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))

LV = 'Áudio: LibriVox, %s (domínio público). Texto: Project Gutenberg.'
LIVROS = [  # ordem no app: por nível
    dict(livro='aesop', title='The Aesop for Children', source='Esopo · LibriVox', nivel='Básico',
         credito=LV % 'voluntários', url='https://archive.org/details/aesopforchildren_1308_librivox',
         desc='146 fábulas curtas e clássicas, como A Lebre e a Tartaruga, O Leão e o Rato e A Raposa e as Uvas, com frases simples e uma moral no fim de cada história.',
         tip='Cada fábula dura um ou dois minutos. Ouça uma por vez e tente contar a história com suas palavras.'),
    dict(livro='potter', title='The Tales of Beatrix Potter', source='Beatrix Potter · LibriVox', nivel='Básico',
         credito=LV % 'voluntários', url='https://archive.org/details/potter_treasury_librivox',
         desc='As histórias de Peter Rabbit, Benjamin Bunny, Jemima Puddle-Duck e outros bichinhos do campo inglês. Frases curtas e vocabulário do dia a dia.',
         tip='Comece por Peter Rabbit, a mais curta e conhecida.'),
    dict(livro='justso', title='Just So Stories', source='Rudyard Kipling · LibriVox, leitura de Kara Shallenberg', nivel='Básico',
         credito=LV % 'leitura de Kara Shallenberg', url='https://archive.org/details/just_so_kara_librivox',
         desc='Histórias divertidas que explicam como o camelo ganhou a corcova, o leopardo as manchas e o elefante a tromba. Muita repetição, ótimo para fixar palavras.',
         tip='Kipling repete frases de propósito. Repita junto em voz alta.'),
    dict(livro='voa', title='American Stories', source='Voice of America · Learning English', nivel='Intermediário', fonte='VOA',
         credito='Áudio e texto: VOA Learning English (domínio público).', url='https://learningenglish.voanews.com/z/1581',
         desc='Contos de Poe, Mark Twain e O. Henry adaptados para quem aprende inglês: vocabulário controlado e leitura mais lenta que a normal.',
         tip='O melhor ponto de partida para livros: a leitura é devagar e bem clara.'),
    dict(livro='oz', title='The Wonderful Wizard of Oz', source='L. Frank Baum · LibriVox, leitura de Phil Chenevert', nivel='Intermediário',
         credito=LV % 'leitura de Phil Chenevert', url='https://archive.org/details/wizardofoz_pc_librivox',
         desc='O Mágico de Oz no texto original: Dorothy, o Espantalho, o Homem de Lata e o Leão a caminho da Cidade das Esmeraldas. Linguagem clara e narração tranquila.',
         tip='Na primeira vez, ouça lendo junto. Na segunda, toque em "Ocultar" e tente entender só pelo áudio.'),
    dict(livro='alice', title="Alice's Adventures in Wonderland", source='Lewis Carroll · LibriVox, leitura de Kara Shallenberg', nivel='Avançado',
         credito=LV % 'leitura de Kara Shallenberg', url='https://archive.org/details/alices_adventures_1003',
         desc='Alice no País das Maravilhas no texto original, com os jogos de palavras e poemas de Lewis Carroll.',
         tip='Muitas piadas são trocadilhos. Se não entender uma frase, use a tradução e ouça de novo.'),
    dict(livro='sherlock', title='The Adventures of Sherlock Holmes', source='Arthur Conan Doyle · LibriVox, leitura de Mark F. Smith', nivel='Avançado',
         credito=LV % 'leitura de Mark F. Smith', url='https://archive.org/details/adventures_sherlockholmes_1007_librivox',
         desc='Os 12 contos clássicos de Sherlock Holmes no texto original de 1892, de "A Scandal in Bohemia" a "The Copper Beeches".',
         tip='Cada conto tem cerca de uma hora: o app guarda onde você parou. Use 0,9x se estiver rápido.'),
    dict(livro='ohenry', title='The Four Million', source='O. Henry · LibriVox', nivel='Avançado',
         credito=LV % 'voluntários', url='https://archive.org/details/four_million_librivox',
         desc='25 contos de O. Henry sobre a vida em Nova York, com finais surpreendentes. Inclui "The Gift of the Magi".',
         tip='Contos de 10 a 15 minutos, bons para ouvir num trajeto.'),
    dict(livro='gatsby', title='The Great Gatsby', source='F. Scott Fitzgerald · LibriVox, leitura de Kara Shallenberg', nivel='Avançado',
         credito=LV % 'leitura de Kara Shallenberg', url='https://archive.org/details/greatgatsby_2101_librivox',
         desc='O Grande Gatsby no texto original: Nova York nos anos 1920, festas, dinheiro e um amor do passado. Texto literário e mais difícil.',
         tip='Capítulos de 30 a 60 minutos. Ouça um pedaço por dia.'),
]


CONTOS = [  # seção Histórias (contos de fadas)
    dict(livro='jacobs', title='English Fairy Tales', curto='Contos ingleses', source='Joseph Jacobs · LibriVox, leitura de Joy Chan',
         credito=LV % 'leitura de Joy Chan', url='https://archive.org/details/english_fairy_tales_joy_librivox',
         desc='João e o Pé de Feijão, Os Três Porquinhos, Cachinhos Dourados e outros contos ingleses tradicionais.'),
    dict(livro='grimm', title="Grimms' Fairy Tales", curto='Grimm', source='Irmãos Grimm · LibriVox, leitura de Cliff Stone',
         credito=LV % 'leitura de Cliff Stone', url='https://archive.org/details/grimmsfairytales_2104_librivox',
         desc='João e Maria, Rapunzel, Chapeuzinho Vermelho, Rumpelstiltskin e mais 58 contos dos irmãos Grimm.'),
    dict(livro='perrault', title='The Fairy Tales of Charles Perrault', curto='Perrault', source='Charles Perrault · LibriVox',
         credito=LV % 'voluntários', url='https://archive.org/details/fairy_tales_perrault_1105_librivox',
         desc='Cinderela, A Bela Adormecida, O Gato de Botas e Barba Azul na coletânea que deu início aos contos de fadas.'),
    dict(livro='andersen', title="Andersen's Fairy Tales", curto='Andersen', source='Hans Christian Andersen · LibriVox',
         credito=LV % 'voluntários', url='https://archive.org/details/andersens_fairytales_librivox',
         desc='A Roupa Nova do Imperador, A Rainha da Neve, A Pequena Vendedora de Fósforos e outros contos de Andersen.'),
]
ICONES = [  # (palavras no título, ícone) — a primeira que bater vale
    ('beanstalk', 'feijao'), ('fox|dog|sultan|robber', 'lobo'), ('thumb|tit tot|rumpel|elves|holle|ettin', 'estrela'),
    ('sillies|lazy|vinegar|peasant|frederick|old woman', 'casa'), ('pig', 'porco'), ('bear', 'urso'), ('snow', 'neve'), ('wolf|red-cap|riding', 'lobo'),
    ('giant|ettin|heads of', 'gigante'), ('mouse|tatty', 'rato'), ('cat|puss', 'gato'), ('frog|leap', 'sapo'),
    ('swan|duck|goose|hen|henny|bird|wren|sparrow|raven|magpie|cock|fundevogel', 'passaro'),
    ('shoe|slipper|cinder|ashputtel', 'sapato'), ('fish|well|water|sea', 'peixe'),
    ('tree|fir|briar|rose|juniper|elder|turnip|salad|pink|lily', 'arvore'), ('apple', 'maca'), ('house|hansel', 'casa'),
    ('king|queen|prince|princess|emperor|grisly|tsar|earl|childe|tailor', 'coroa'),
    ('castle|beauty|beard|riquet|bridegroom|mr. fox', 'castelo'),
    ('moon|dream|shadow|match|night|visitor|golden arm|teeny', 'lua'), ('star|fairy|wish|ointment|light|golden|bell', 'estrela'),
]


def icone(t):
    tl = t.lower()
    for pal, ic in ICONES:
        if re.search(r'\b(%s)' % pal, tl):
            return ic
    return ['livro', 'estrela', 'lua', 'castelo', 'arvore', 'coroa', 'passaro', 'gigante'][sum(map(ord, t)) % 8]  # sem palavra-chave: varia


def contos_bloco(caps):
    partes, total = [], 0
    for b in CONTOS:
        cs = []
        for c in [c for c in caps if c['livro'] == b['livro']]:
            arq = os.path.join(RAIZ, 'data', 'en', 'livros', b['livro'], '%02d.json' % c['n'])
            if not os.path.exists(arq):
                continue
            d = json.load(open(arq, encoding='utf-8'))
            ini = next((f['en'] for f in d['frases'] if re.search(r'[a-z]', f['en']) and len(f['en']) > 25), d['frases'][0]['en'] if d['frases'] else '')
            if len(ini) > 120:
                ini = ini[:117].rsplit(' ', 1)[0] + '…'
            cs.append('{ titulo: %s, arq: %s, dur: %d, audio: %s, ini: %s, ico: %s }' % (
                js(c['titulo']), js('%02d' % c['n']), round(d['duracao']), js(d['audio']), js(ini), js(icone(c['titulo']))))
        if not cs:
            continue
        total += len(cs)
        campos = ', '.join('%s: %s' % (k, js(b[k])) for k in ('title', 'curto', 'source', 'credito', 'desc', 'url'))
        campos += ', cor: %s, ico: %s' % (js({'jacobs': '#2E9C6A', 'grimm': '#C2412D', 'perrault': '#7C5CE0', 'andersen': '#2A8BC9'}[b['livro']]),
                                          js({'jacobs': 'feijao', 'grimm': 'lobo', 'perrault': 'sapato', 'andersen': 'cisne'}[b['livro']]))
        if os.path.exists(os.path.join(RAIZ, 'assets', 'capas', b['livro'] + '.jpg')):
            campos += ', capa: %s' % js('assets/capas/' + b['livro'] + '.jpg')
        partes.append("  { id: 'conto-%s', kind: 'conto', conto: true, livro: '%s', nivel: 'Intermediário', rotulo: 'Conto', tip: 'Toque numa frase para ouvir a partir dela.', %s,\n    caps: [\n      %s\n    ] }" % (
            b['livro'], b['livro'], campos, ',\n      '.join(cs)))
    bloco = ('// <contos-en> gerado por tools/livros/catalogo.py — não editar à mão\nvar CONTOS_EN = [\n' + ',\n'.join(partes) + '\n];\n// </contos-en>')
    return bloco, len(partes), total


def js(v):
    return json.dumps(v, ensure_ascii=False)


def main():
    caps = json.load(open(os.path.join(AQUI, 'capitulos.json'), encoding='utf-8'))
    partes = []
    total = 0
    for b in LIVROS:
        cs = []
        for c in [c for c in caps if c['livro'] == b['livro']]:
            arq = os.path.join(RAIZ, 'data', 'en', 'livros', b['livro'], '%02d.json' % c['n'])
            if not os.path.exists(arq):
                continue
            d = json.load(open(arq, encoding='utf-8'))
            cs.append('{ titulo: %s, arq: %s, dur: %d, audio: %s }' % (js(c['titulo']), js('%02d' % c['n']), round(d['duracao']), js(d['audio'])))
        if not cs:
            continue
        total += len(cs)
        campos = ', '.join('%s: %s' % (k, js(b[k])) for k in ('title', 'source', 'nivel', 'credito', 'desc', 'tip', 'url'))
        extra = ', fonte: %s' % js(b['fonte']) if b.get('fonte') else ''
        ico, cor = {'aesop': ('lobo', '#D9822B'), 'potter': ('coelho', '#4E9F57'), 'justso': ('elefante', '#B98A2E'), 'voa': ('cidade', '#3B6FD8'), 'oz': ('sapatos', '#1F9D72'), 'alice': ('xicara', '#D14A7A'), 'sherlock': ('lupa', '#8A5A2B'), 'ohenry': ('lua', '#5A4FCF'), 'gatsby': ('taca', '#B8860B')}[b['livro']]
        extra += ', ico: %s, cor: %s' % (js(ico), js(cor))
        if os.path.exists(os.path.join(RAIZ, 'assets', 'capas', b['livro'] + '.jpg')):  # capa de 1ª edição em domínio público
            extra += ', capa: %s' % js('assets/capas/' + b['livro'] + '.jpg')
        rot = {'aesop': 'Parte', 'oz': 'Capítulo', 'alice': 'Capítulo', 'gatsby': 'Capítulo'}.get(b['livro'], 'História')
        extra += ', rotulo: %s' % js(rot)
        partes.append("  { id: 'livro-%s', kind: 'livro', livro: '%s', %s%s,\n    caps: [\n      %s\n    ] }" % (
            b['livro'], b['livro'], campos, extra, ',\n      '.join(cs)))
    bloco = ('// <livros-en> gerado por tools/livros/catalogo.py — não editar à mão\nvar LIVROS_EN = [\n' +
             ',\n'.join(partes) + '\n];\n// </livros-en>')
    p = os.path.join(RAIZ, 'index.html')
    s = open(p, encoding='utf-8').read()
    if '// <livros-en>' in s:
        s = re.sub(r'// <livros-en>.*?// </livros-en>', lambda m: bloco, s, flags=re.S)
    else:
        a = s.index('var LIVROS_EN = [')
        b2 = s.index('\n];\n', a) + 4
        s = s[:a] + bloco + '\n' + s[b2:]
    cb, nc, tc = contos_bloco(caps)
    if '// <contos-en>' in s:
        s = re.sub(r'// <contos-en>.*?// </contos-en>', lambda m: cb, s, flags=re.S)
    else:
        s = s.replace('// </livros-en>', '// </livros-en>\n' + cb, 1)
    open(p, 'w', encoding='utf-8').write(s)
    print('%d livros, %d capítulos; %d coleções de contos, %d contos' % (len(partes), total, nc, tc))


if __name__ == '__main__':
    main()
