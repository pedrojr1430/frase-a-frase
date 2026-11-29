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
    open(p, 'w', encoding='utf-8').write(s)
    print('%d livros, %d capítulos' % (len(partes), total))


if __name__ == '__main__':
    main()
