#!/usr/bin/env python3
"""Etapa 2 do piloto: alinhamento forçado (aeneas) entre o texto original do
livro e o MP3 do LibriVox. Não usa reconhecimento de voz: o texto já existe,
a ferramenta só calcula onde cada frase começa e termina.

Entrada (por capítulo em piloto.json -> "capitulos"):
  { "livro": "sherlock", "n": 1, "titulo": "...", "archive": "<identifier>", "mp3": "<arquivo>.mp3" }
  Texto em content/en/livros/<livro>/<nn>.txt, uma frase por linha.
  Linhas que começam com "@" são o aviso falado do LibriVox: entram no
  alinhamento (para não deslocar o começo) mas não aparecem no app.

Saída: data/en/livros/<livro>/<nn>.json  { "frases": [ {i, ini, fim, en} ] }
Relatório: tools/livros/relatorio.txt
"""
import hashlib, json, os, subprocess, sys, tempfile, urllib.parse, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
UA = {'User-Agent': 'FraseAFrase-livros/1.0 (github.com/pedrojr1430/frase-a-frase)'}
REL = []


def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s)
    REL.append(s)


def baixar(url, destino):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r, open(destino, 'wb') as f:
        f.write(r.read())


def duracao(arq):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                   '-of', 'default=nw=1:nk=1', arq])
    return float(out.strip())


def alinhar(cap):
    livro, n = cap['livro'], cap['n']
    nome = '%02d' % n
    txt = os.path.join(RAIZ, 'content', 'en', 'livros', livro, nome + '.txt')
    linhas = [l.strip() for l in open(txt, encoding='utf-8') if l.strip()]
    url0 = 'https://archive.org/download/%s/%s' % (cap['archive'], urllib.parse.quote(cap['mp3'])) if cap.get('archive') else cap['audio']
    assinatura = hashlib.sha1(('\n'.join(linhas) + '|' + url0).encode('utf-8')).hexdigest()[:12]
    saida = os.path.join(RAIZ, 'data', 'en', 'livros', livro, nome + '.json')
    if os.path.exists(saida):
        try:
            if json.load(open(saida, encoding='utf-8')).get('assinatura') == assinatura:
                return  # já alinhado com este texto e este áudio
        except Exception:
            pass
    url = url0
    tmp = tempfile.mkdtemp()
    mp3 = os.path.join(tmp, 'a.mp3')
    baixar(url, mp3)
    dur = duracao(mp3)
    frag = os.path.join(tmp, 't.txt')
    open(frag, 'w', encoding='utf-8').write('\n'.join(l.lstrip('@').strip() for l in linhas) + '\n')
    mapa = os.path.join(tmp, 'm.json')
    conf = ('task_language=eng|is_text_type=plain|os_task_file_format=json'
            '|task_adjust_boundary_algorithm=percent|task_adjust_boundary_percent_value=50')
    subprocess.check_call([sys.executable, '-m', 'aeneas.tools.execute_task', mp3, frag, conf, mapa,
                           '-r=tts=espeak|dtw_algorithm=stripe'])
    frags = json.load(open(mapa))['fragments']
    assert len(frags) == len(linhas), 'fragmentos %d != linhas %d' % (len(frags), len(linhas))

    frases, alertas, ant = [], [], 0.0
    for l, f in zip(linhas, frags):
        ini, fim = float(f['begin']), float(f['end'])
        if ini < ant - 0.01 or fim < ini:
            alertas.append('tempo fora de ordem: %.2f-%.2f "%s"' % (ini, fim, l[:50]))
        ant = fim
        if l.startswith('@'):
            continue
        cps = len(l) / max(fim - ini, 0.01)
        if cps > 30 or cps < 5:
            alertas.append('ritmo estranho (%.0f car/s, %.2fs): "%s"' % (cps, fim - ini, l[:60]))
        frases.append({'i': len(frases), 'ini': round(ini, 2), 'fim': round(fim, 2), 'en': l})

    saida_dir = os.path.join(RAIZ, 'data', 'en', 'livros', livro)
    os.makedirs(saida_dir, exist_ok=True)
    json.dump({'audio': url, 'duracao': round(dur, 1), 'assinatura': assinatura, 'frases': frases},
              open(saida, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)
    log('== %s cap %d: %d frases, áudio %.0fs, última frase termina em %.0fs'
        % (livro, n, len(frases), dur, frases[-1]['fim'] if frases else 0))
    for a in alertas[:40]:
        log('   !', a)
    log('   alertas: %d' % len(alertas))
    # amostras para conferir no ouvido: começo, meio e fim
    for k in (0, len(frases) // 2, len(frases) - 1):
        if frases:
            f = frases[k]
            log('   amostra %.2f-%.2f  %s' % (f['ini'], f['fim'], f['en'][:80]))


def main():
    # capitulos.json (montar.py) é a lista completa; piloto.json fica como reserva
    arq = os.path.join(AQUI, 'capitulos.json')
    caps = json.load(open(arq, encoding='utf-8')) if os.path.exists(arq) else \
        json.load(open(os.path.join(AQUI, 'piloto.json'), encoding='utf-8')).get('capitulos', [])
    so = sys.argv[1:]  # opcional: só estes livros
    if so:
        caps = [c for c in caps if c['livro'] in so]
    for cap in caps:
        try:
            alinhar(cap)
        except Exception as e:
            log('== ERRO %s cap %s: %s' % (cap.get('livro'), cap.get('n'), e))
    if REL:
        os.makedirs(os.path.join(AQUI, 'relatorios'), exist_ok=True)
        nome = '-'.join(so) if so else 'todos'
        open(os.path.join(AQUI, 'relatorios', nome + '.txt'), 'w', encoding='utf-8').write('\n'.join(REL) + '\n')


if __name__ == '__main__':
    main()
