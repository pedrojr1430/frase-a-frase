/* Frase a Frase — DICIONÁRIO (protótipo, 29/11/2026). Só na versão em inglês.
   Segure o dedo numa palavra em qualquer texto do app: abre um cartão com pronúncia,
   tradução, definição, forma base e a frase. Dá para salvar a palavra e pedir à Lía
   uma explicação no contexto.

   PARA DESLIGAR RÁPIDO: troque DICIONARIO_LIGADO para false (e suba o ?v= no index.html).
   PARA REMOVER DE VEZ: apague a linha <script src="dicionario.js…"> do index.html,
   este arquivo, a pasta data/en/dic/ e tools/dicionario/ (passo a passo em tools/dicionario/LEIA.md).
   Nada mais no app depende deste arquivo. Palavras salvas ficam em localStorage
   (fraseafrase.en.palavras) e não afetam o resto. */
(function () {
  'use strict';
  var DICIONARIO_LIGADO = true;
  if (!DICIONARIO_LIGADO || window.FAF_IDIOMA !== 'en') return;

  var LIA_URL = 'https://lia.pedrolima1430.workers.dev';
  var KEY = 'fraseafrase.palavras'; // no inglês o app grava como fraseafrase.en.palavras
  var SEGURAR_MS = 450, MOVER_PX = 10;
  var cache = {}, timer = null, start = null, travaClique = false;

  // ---------- estilos (todos com prefixo dic-) ----------
  var css = document.createElement('style');
  css.textContent = [
    'html[data-idioma="en"] .faf-line-text, html[data-idioma="en"] #app p, html[data-idioma="en"] #app span{-webkit-touch-callout:none}',
    '.dic-ov{position:fixed;inset:0;z-index:9000;background:rgba(10,18,40,.42);display:flex;align-items:flex-end;justify-content:center;animation:dicFade .2s ease}',
    '.dic-card{width:100%;max-width:560px;max-height:82vh;overflow:auto;background:var(--deck,#fff);color:var(--text,#0F1B3D);border-radius:24px 24px 0 0;padding:10px 18px calc(18px + env(safe-area-inset-bottom));box-shadow:0 -12px 40px rgba(10,18,40,.25);animation:dicUp .32s cubic-bezier(.16,1,.3,1)}',
    '.dic-grab{width:44px;height:5px;border-radius:999px;background:var(--line2,#D3D9E6);margin:2px auto 12px}',
    '.dic-top{display:flex;align-items:center;gap:10px}',
    '.dic-w{font-family:Fraunces,Georgia,serif;font-weight:800;font-size:30px;line-height:1.1;letter-spacing:-.01em}',
    '.dic-ipa{font-size:14px;color:var(--muted,#5B6684);margin-top:2px}',
    '.dic-say{margin-left:auto;flex:0 0 auto;width:46px;height:46px;border-radius:999px;border:none;background:var(--brand,#14244A);color:#fff;display:flex;align-items:center;justify-content:center}',
    '.dic-x{flex:0 0 auto;width:40px;height:40px;border-radius:999px;border:1px solid var(--line2,#D3D9E6);background:transparent;color:var(--text,#0F1B3D);font-size:18px}',
    '.dic-lema{margin:10px 0 0;padding:8px 12px;border-radius:12px;background:var(--cream,#FDF3E3);color:var(--gold-deep,#B07A1C);font-size:13.5px;font-weight:600}',
    '.dic-lema button{border:none;background:none;color:inherit;font:inherit;text-decoration:underline;padding:0}',
    '.dic-s{display:flex;flex-direction:column;gap:12px;margin-top:14px}',
    '.dic-sense{display:flex;flex-direction:column;gap:4px;padding-bottom:12px;border-bottom:1px solid var(--line,#E8EBF2)}',
    '.dic-sense:last-child{border-bottom:none;padding-bottom:0}',
    '.dic-cls{align-self:flex-start;padding:2px 8px;border-radius:999px;background:var(--tint-blue,#E8F0FE);color:var(--blue-t,#1D4ED8);font-size:11px;font-weight:700}',
    '.dic-pt{font-size:18px;font-weight:700;line-height:1.3}',
    '.dic-def{font-size:14px;line-height:1.45;color:var(--text2,#3A4566)}',
    '.dic-en{font-size:13px;line-height:1.4;color:var(--muted,#5B6684);font-style:italic}',
    '.dic-frase{margin-top:14px;padding:12px 14px;border-left:3px solid var(--gold,#F2B33D);border-radius:0 12px 12px 0;background:var(--deck2,#F1F3F8);font-family:Fraunces,Georgia,serif;font-size:15px;line-height:1.5;color:var(--text2,#3A4566)}',
    '.dic-frase mark{background:color-mix(in srgb,var(--gold,#F2B33D) 40%,transparent);color:inherit;border-radius:4px;padding:0 2px}',
    '.dic-exp{margin-top:12px;padding:12px 14px;border-radius:14px;background:var(--tint-purple,#F1EDFF);color:var(--text,#0F1B3D);font-size:14.5px;line-height:1.5}',
    '.dic-exp b{display:block;font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:var(--accent-t2,#5B3DF5);margin-bottom:4px}',
    '.dic-btns{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:16px}',
    '.dic-b{min-height:48px;border-radius:14px;border:1px solid var(--line2,#D3D9E6);background:var(--deck,#fff);color:var(--text,#0F1B3D);font-size:14px;font-weight:700}',
    '.dic-b.is-main{background:var(--brand,#14244A);border-color:var(--brand,#14244A);color:#fff}',
    '.dic-b.is-on{background:var(--tint-green,#E6F6EE);border-color:var(--line-green,#BFE8D3);color:var(--green-t,#0E7A4D)}',
    '.dic-link{display:block;width:100%;margin-top:10px;min-height:42px;border:none;background:transparent;color:var(--muted,#5B6684);font-size:13.5px;font-weight:600;text-decoration:underline}',
    '.dic-vazio{margin-top:14px;font-size:14.5px;line-height:1.5;color:var(--text2,#3A4566)}',
    '.dic-cred{margin-top:12px;font-size:11px;color:var(--faint,#8A93AD);text-align:center}',
    '.dic-list{display:flex;flex-direction:column;gap:8px;margin-top:12px}',
    '.dic-item{display:grid;grid-template-columns:1fr auto;gap:2px 10px;align-items:center;padding:10px 12px;border-radius:12px;border:1px solid var(--line,#E8EBF2);text-align:left;background:var(--deck,#fff);color:var(--text,#0F1B3D);width:100%}',
    '.dic-item b{font-size:16px}.dic-item small{grid-column:1/2;font-size:12.5px;color:var(--muted,#5B6684)}',
    '.dic-item span{grid-row:1/3;grid-column:2;font-size:12px;color:var(--faint,#8A93AD)}',
    '.dic-hl{background:color-mix(in srgb,var(--gold,#F2B33D) 45%,transparent);border-radius:4px}',
    '@keyframes dicUp{from{transform:translateY(100%)}to{transform:none}}@keyframes dicFade{from{opacity:0}to{opacity:1}}',
    '@media (prefers-reduced-motion:reduce){.dic-ov,.dic-card{animation:none}}'
  ].join('\n');
  document.head.appendChild(css);

  // ---------- dados ----------
  function carregar(letra) {
    if (cache[letra]) return cache[letra];
    cache[letra] = fetch('data/en/dic/' + letra + '.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).catch(function () { delete cache[letra]; return {}; });
    return cache[letra];
  }
  function buscar(w) {
    w = w.toLowerCase().replace(/[’‘]/g, "'");
    var cand = [w];
    if (/'s$/.test(w)) cand.push(w.slice(0, -2));
    if (/ies$/.test(w)) cand.push(w.slice(0, -3) + 'y');
    if (/es$/.test(w)) cand.push(w.slice(0, -2));
    if (/s$/.test(w)) cand.push(w.slice(0, -1));
    if (/ied$/.test(w)) cand.push(w.slice(0, -3) + 'y');
    if (/ed$/.test(w)) { cand.push(w.slice(0, -2)); cand.push(w.slice(0, -1)); if (/(.)\1ed$/.test(w)) cand.push(w.slice(0, -3)); }
    if (/ing$/.test(w)) { cand.push(w.slice(0, -3)); cand.push(w.slice(0, -3) + 'e'); if (/(.)\1ing$/.test(w)) cand.push(w.slice(0, -4)); }
    if (/er$/.test(w)) cand.push(w.slice(0, -2));
    if (/est$/.test(w)) cand.push(w.slice(0, -3));
    if (/ly$/.test(w)) cand.push(w.slice(0, -2));
    return Promise.all(cand.map(function (c) { return carregar(c[0] || '_').then(function (d) { return d[c] ? { w: c, d: d[c] } : null; }); })).then(function (rs) {
      var hit = rs.filter(Boolean)[0];
      if (!hit) return null;
      if (hit.d.b && hit.d.b.length < hit.w.length) { // forma flexionada (went → go): traz também o verbete da forma base
        return carregar(hit.d.b[0]).then(function (d2) { return { w: hit.w, d: hit.d, lema: d2[hit.d.b] ? { w: hit.d.b, d: d2[hit.d.b] } : null }; });
      }
      return hit;
    });
  }
  function salvas() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } }
  function gravar(l) { try { localStorage.setItem(KEY, JSON.stringify(l)); } catch (e) {} }

  // ---------- achar a palavra embaixo do dedo ----------
  function palavraEm(x, y) {
    var node, off;
    if (document.caretPositionFromPoint) { var p = document.caretPositionFromPoint(x, y); if (!p) return null; node = p.offsetNode; off = p.offset; }
    else if (document.caretRangeFromPoint) { var r = document.caretRangeFromPoint(x, y); if (!r) return null; node = r.startContainer; off = r.startOffset; }
    if (!node || node.nodeType !== 3) return null;
    var t = node.textContent, re = /[A-Za-z'’\-]/;
    var a = off, b = off;
    while (a > 0 && re.test(t[a - 1])) a--;
    while (b < t.length && re.test(t[b])) b++;
    var w = t.slice(a, b).replace(/^['’\-]+|['’\-]+$/g, '');
    if (!/[A-Za-z]{2,}/.test(w) && !/^[aI]$/.test(w)) return null;
    var bloco = node.parentElement && node.parentElement.closest('.faf-line-text, p, li, .ht-first, .ht-bubble, [data-dic-frase]') || node.parentElement;
    return { w: w, frase: (bloco ? bloco.textContent : t).replace(/\s+/g, ' ').trim().slice(0, 400), el: node.parentElement };
  }
  function podeAqui(el) {
    if (!el || el.closest('input, textarea, select, .dic-ov, [contenteditable="true"]')) return false;
    return !!el.closest('#app, #faf-sheet');
  }

  // ---------- gesto: segurar ----------
  document.addEventListener('pointerdown', function (e) {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    if (!podeAqui(e.target)) return;
    start = { x: e.clientX, y: e.clientY };
    clearTimeout(timer);
    timer = setTimeout(function () {
      var hit = palavraEm(start.x, start.y);
      if (!hit) return;
      travaClique = true; setTimeout(function () { travaClique = false; }, 700);
      if (navigator.vibrate) try { navigator.vibrate(12); } catch (x) {}
      var sel = window.getSelection && window.getSelection(); if (sel) sel.removeAllRanges();
      abrir(hit.w, hit.frase);
    }, SEGURAR_MS);
  }, true);
  function cancelar() { clearTimeout(timer); }
  document.addEventListener('pointermove', function (e) { if (start && (Math.abs(e.clientX - start.x) > MOVER_PX || Math.abs(e.clientY - start.y) > MOVER_PX)) cancelar(); }, true);
  document.addEventListener('pointerup', cancelar, true);
  document.addEventListener('pointercancel', cancelar, true);
  document.addEventListener('scroll', cancelar, true);
  // o toque que abriu o dicionário não pode também "clicar" (pular o áudio, abrir card)
  document.addEventListener('click', function (e) { if (travaClique && !e.target.closest('.dic-ov')) { e.preventDefault(); e.stopPropagation(); travaClique = false; } }, true);
  document.addEventListener('contextmenu', function (e) { if (podeAqui(e.target) && timer) e.preventDefault(); }, true);

  // ---------- cartão ----------
  var ov = null;
  function el(tag, cls, html) { var x = document.createElement(tag); if (cls) x.className = cls; if (html != null) x.innerHTML = html; return x; }
  function esc(s) { return String(s || '').replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function fechar() { if (ov) { ov.remove(); ov = null; document.removeEventListener('keydown', esc_); } }
  function esc_(e) { if (e.key === 'Escape') fechar(); }
  function moldura() {
    fechar();
    ov = el('div', 'dic-ov'); ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true'); ov.setAttribute('aria-label', 'Dicionário');
    ov.addEventListener('click', function (e) { if (e.target === ov) fechar(); });
    var card = el('div', 'dic-card'); card.appendChild(el('div', 'dic-grab'));
    ov.appendChild(card); document.body.appendChild(ov);
    document.addEventListener('keydown', esc_);
    return card;
  }
  var SVG_SOM = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13"/></svg>';
  function falar(w) { try { if (window.FAF && window.FAF.say) window.FAF.say(w, { lang: (window.fafLang ? fafLang() : 'en-US'), rate: 0.85 }); } catch (e) {} }

  function abrir(palavra, frase) {
    if (palavra.length > 1 && palavra === palavra.toUpperCase()) palavra = palavra.toLowerCase(); // títulos em maiúsculas
    var card = moldura();
    var top = el('div', 'dic-top');
    var tit = el('div', '', '<div class="dic-w">' + esc(palavra) + '</div><div class="dic-ipa">Procurando…</div>');
    var som = el('button', 'dic-say', SVG_SOM); som.type = 'button'; som.setAttribute('aria-label', 'Ouvir a pronúncia'); som.onclick = function () { falar(palavra); };
    var x = el('button', 'dic-x', '✕'); x.type = 'button'; x.setAttribute('aria-label', 'Fechar'); x.onclick = fechar;
    top.appendChild(tit); top.appendChild(som); top.appendChild(x); card.appendChild(top);
    var corpo = el('div'); card.appendChild(corpo);
    buscar(palavra).then(function (r) { if (ov && card.isConnected) pintar(card, corpo, tit, palavra, frase, r); });
  }

  var CHULO = /(fuck|shit|cunt|wank|twat|blowjob|asshole|arsehole|\b(cock|dick|pussy|bitch|tits?|vulgar|obscene)\b)/i; // tira sentidos chulos do Wiktionary

  function pintar(card, corpo, tit, palavra, frase, r) {
    var d = r && r.d, base = r && r.lema;
    var ipa = (d && d.i) || (base && base.d.i) || '';
    tit.querySelector('.dic-ipa').textContent = ipa || (r ? '' : 'Não está no dicionário');
    var temProprio = (d && d.s || []).some(function (s) { return (s[1] && s[1].length) || s[3]; });
    var lemaW = r ? ((d && d.b) || r.w) : '';
    if (r && lemaW !== palavra.toLowerCase() && (lemaW.length < palavra.length || !temProprio)) { // "went → go"; evita formas raras ("run" → "rin")
      var lm = el('div', 'dic-lema'); lm.innerHTML = 'Forma de <button type="button">' + esc(lemaW) + '</button>';
      lm.querySelector('button').onclick = function () { abrir(lemaW, frase); };
      corpo.appendChild(lm);
    }
    var proprios = (d && d.s || []).filter(function (s) { return (s[1] && s[1].length) || s[3]; });
    var senses = (proprios.length ? proprios.concat((d.s || []).filter(function (s) { return proprios.indexOf(s) < 0; })) : [].concat(d && d.s || [], base && base.d.s || []))
      .filter(function (s) { return ((s[1] && s[1].length) || s[2] || s[3]) && !CHULO.test(s[2] || ''); }).slice(0, 4);
    var temPt = senses.some(function (s) { return (s[1] && s[1].length) || s[3]; });
    if (senses.length) {
      var box = el('div', 'dic-s');
      senses.forEach(function (s) {
        var it = el('div', 'dic-sense');
        if (s[0]) it.appendChild(el('span', 'dic-cls', esc(s[0])));
        if (s[1] && s[1].length) it.appendChild(el('div', 'dic-pt', esc(s[1].join(', '))));
        if (s[3]) it.appendChild(el('div', 'dic-def', esc(s[3])));
        if (s[2]) it.appendChild(el('div', 'dic-en', esc(s[2])));
        box.appendChild(it);
      });
      corpo.appendChild(box);
    } else {
      corpo.appendChild(el('p', 'dic-vazio', '<b>' + esc(palavra) + '</b> não está no dicionário do app (pode ser nome próprio, palavra rara ou antiga). Veja a tradução automática ou peça a explicação da Lía no contexto.'));
    }
    if (!temPt) { // sem português no Wiktionary: tradução automática da palavra (MyMemory, serviço gratuito)
      var auto = el('div', 'dic-sense'); auto.innerHTML = '<span class="dic-cls">tradução automática</span><div class="dic-pt">…</div>';
      corpo.insertBefore(auto, corpo.querySelector('.dic-s') || corpo.firstChild.nextSibling);
      fetch('https://api.mymemory.translated.net/get?langpair=en|pt-BR&q=' + encodeURIComponent((base && base.w) || palavra))
        .then(function (r) { return r.json(); })
        .then(function (j) { var t = j && j.responseData && j.responseData.translatedText; auto.querySelector('.dic-pt').textContent = t && !/MYMEMORY|QUERY LENGTH/i.test(t) ? t : 'Sem tradução agora'; })
        .catch(function () { auto.querySelector('.dic-pt').textContent = 'Sem conexão para traduzir'; });
    }
    if (frase && frase.toLowerCase().indexOf(palavra.toLowerCase()) >= 0) {
      var i = frase.toLowerCase().indexOf(palavra.toLowerCase());
      corpo.appendChild(el('div', 'dic-frase', esc(frase.slice(0, i)) + '<mark>' + esc(frase.substr(i, palavra.length)) + '</mark>' + esc(frase.slice(i + palavra.length))));
    }
    var exp = el('div'); corpo.appendChild(exp);
    var btns = el('div', 'dic-btns');
    var lista = salvas(), chave = palavra.toLowerCase();
    var ja = lista.some(function (p) { return p.w === chave; });
    var bS = el('button', 'dic-b' + (ja ? ' is-on' : ''), ja ? 'Salva ✓' : 'Salvar palavra'); bS.type = 'button';
    bS.onclick = function () {
      var l = salvas(), k = l.findIndex(function (p) { return p.w === chave; });
      if (k >= 0) { l.splice(k, 1); bS.className = 'dic-b'; bS.textContent = 'Salvar palavra'; }
      else {
        var at = corpo.querySelector('.dic-sense .dic-pt'), tr = senses.map(function (s) { return (s[1] || [])[0] || s[3] || ''; }).filter(Boolean)[0] || (at ? at.textContent : '');
        l.unshift({ w: chave, b: (d && d.b) || '', t: tr, f: frase || '', at: Date.now() });
        bS.className = 'dic-b is-on'; bS.textContent = 'Salva ✓';
      }
      gravar(l);
      var lk = corpo.querySelector('.dic-link'); if (lk) lk.textContent = 'Minhas palavras (' + l.length + ')';
    };
    var bE = el('button', 'dic-b is-main', 'Explicar no contexto'); bE.type = 'button';
    bE.onclick = function () { explicar(palavra, frase, exp, bE); };
    btns.appendChild(bS); btns.appendChild(bE); corpo.appendChild(btns);
    var bL = el('button', 'dic-link', 'Minhas palavras (' + salvas().length + ')'); bL.type = 'button'; bL.onclick = minhas;
    corpo.appendChild(bL);
    corpo.appendChild(el('div', 'dic-cred', 'Protótipo · Dicionário: Wiktionary (CC BY-SA 4.0) · tradução automática: MyMemory'));
  }

  function explicar(palavra, frase, box, btn) {
    btn.disabled = true; btn.textContent = 'A Lía está pensando…';
    box.innerHTML = '';
    fetch(LIA_URL, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ lang: 'en', explicar: { palavra: palavra, frase: frase || '' } }) })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (res) {
        var t = res.j && res.j.explicacao;
        if (t) box.appendChild(el('div', 'dic-exp', '<b>Lía explica</b>' + esc(t).replace(/\n/g, '<br>')));
        else if (res.j && res.j.error === 'rate_limited') box.appendChild(el('div', 'dic-exp', '<b>Lía</b>Muitas perguntas seguidas. Tente de novo em alguns minutos.'));
        else box.appendChild(el('div', 'dic-exp', '<b>Lía</b>A explicação no contexto precisa da atualização da Lía no Cloudflare (modo "explicar" no ia/worker.js).'));
      })
      .catch(function () { box.appendChild(el('div', 'dic-exp', '<b>Lía</b>Sem conexão com a Lía agora.')); })
      .then(function () { btn.disabled = false; btn.textContent = 'Explicar no contexto'; });
  }

  function minhas() {
    var card = moldura();
    var top = el('div', 'dic-top', '<div><div class="dic-w" style="font-size:24px">Minhas palavras</div><div class="dic-ipa">Toque para rever · segure qualquer palavra do app para adicionar</div></div>');
    var x = el('button', 'dic-x', '✕'); x.type = 'button'; x.setAttribute('aria-label', 'Fechar'); x.onclick = fechar; top.appendChild(x); card.appendChild(top);
    var l = salvas();
    if (!l.length) { card.appendChild(el('p', 'dic-vazio', 'Nenhuma palavra salva ainda. Segure o dedo numa palavra em qualquer texto em inglês e toque em "Salvar palavra".')); return; }
    var box = el('div', 'dic-list');
    l.forEach(function (p) {
      var it = el('button', 'dic-item', '<b>' + esc(p.w) + '</b><span>' + new Date(p.at).toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' }) + '</span><small>' + esc(p.t || '—') + '</small>');
      it.type = 'button'; it.onclick = function () { abrir(p.w, p.f); };
      box.appendChild(it);
    });
    card.appendChild(box);
  }

  window.FAF_DIC = { abrir: abrir, minhas: minhas, buscar: buscar }; // usado só para testes
})();
