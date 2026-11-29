#!/usr/bin/env python3
"""Prepara o texto de um capítulo: recorta o trecho do texto do Gutenberg,
limpa marcações e divide em uma frase por linha.

Uso:
  python3 tools/livros/preparar.py <gutenberg.txt> <inicio> <fim> <saida.txt> [--intro "frase" ...] [--fim-falado "frase" ...]

<inicio> e <fim> são linhas exatas do texto (o recorte inclui <inicio> e para antes de <fim>;
use FIM para ir até o fim do arquivo). --intro e --fim-falado viram linhas com "@" (aviso falado
do LibriVox: entra no alinhamento, não aparece no app)."""
import re, sys

ABREV = ['Mr', 'Mrs', 'Dr', 'St', 'Mt', 'Messrs', 'Jr', 'Sr', 'No']


def recortar(linhas, ini, fim):
    a = [i for i, l in enumerate(linhas) if l.strip() == ini][-1]  # última ocorrência (pula o sumário)
    if fim == 'FIM':
        b = len(linhas)
    else:
        b = next(i for i, l in enumerate(linhas) if i > a and l.strip() == fim)
    return linhas[a:b]


def paragrafos(linhas):
    pars, atual = [], []
    for l in linhas:
        if l.strip():
            atual.append(l.strip())
        elif atual:
            pars.append(' '.join(atual)); atual = []
    if atual:
        pars.append(' '.join(atual))
    return pars


def limpar(p):
    p = re.sub(r'\[Illustration[^\]]*\]', '', p)
    p = p.replace('_', '')
    p = p.replace('--', ' — ')
    p = re.sub(r'\s+', ' ', p).strip()
    return p


def frases(p):
    for a in ABREV:
        p = p.replace(a + '. ', a + '§ ')
    p = re.sub(r'\b([A-HJ-Z])\. (?=[A-Z])', r'\1§ ', p)  # iniciais: "O. Henry", "L. Frank Baum", "W. Smiley"
    partes = re.split(r'(?<=[.!?])(["\'”’)]?)\s+(?=["“\'‘(]?[A-Z0-9])', p)
    out, buf = [], ''
    # re.split com grupo devolve [texto, aspas, texto, aspas, ...]
    for i, s in enumerate(partes):
        if i % 2 == 0:
            buf += s
        else:
            buf += s
            out.append(buf); buf = ''
    if buf:
        out.append(buf)
    return [f.replace('§', '.').strip() for f in out if f.strip()]


def main():
    args = sys.argv[1:]
    src, ini, fim, saida = args[:4]
    intro, fim_falado, modo = [], [], None
    for a in args[4:]:
        if a == '--intro':
            modo = intro
        elif a == '--fim-falado':
            modo = fim_falado
        else:
            modo.append(a)
    linhas = open(src, encoding='utf-8-sig').read().splitlines()
    trecho = recortar(linhas, ini, fim)
    out = ['@' + x for x in intro]
    for p in paragrafos(trecho):
        p = limpar(p)
        if p and p not in ('I.', 'II.', 'III.', 'IV.'):
            out.extend(f for f in frases(p) if not re.fullmatch(r'\d+\.', f))
    out += ['@' + x for x in fim_falado]
    open(saida, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(saida, len(out), 'linhas')


if __name__ == '__main__':
    main()
