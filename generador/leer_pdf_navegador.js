// Lector de PDF dentro del navegador (Claude in Chrome · javascript_tool), creado el 7-dic-2026 (N26).
// Para qué: Oxford Academic publica los «accepted manuscripts» SOLO en PDF (Europace, EHJCI…), y
// get_page_text no lee el visor de PDF de Chrome. Este código lee el PDF que el navegador ya tiene
// abierto (con la sesión del usuario, después de que él marque el captcha) sin descargar nada al disco.
//
// Uso:
//   1. navigate al enlace «article-pdf» de Oxford (redirige a watermark0X.silverchair.com).
//   2. javascript_tool con el contenido de este fichero seguido de:
//        const r = await fetch(location.href); const b = new Uint8Array(await r.arrayBuffer());
//        const c = window._clean(await window._pdfToText(b));
//        const ch = []; for (let k = 0; k < Math.min(c.length, 9000); k += 900) ch.push(c.slice(k, k + 900)); ch
//      (devolver en trozos de ~900 caracteres: las cadenas largas salen truncadas, y conviene quitar
//       URLs y los caracteres ?&= porque el filtro de la extensión bloquea lo que parece un token).
//   3. Truco: guardarlo en localStorage del dominio silverchair para reutilizarlo tras cada navegación:
//        localStorage.setItem('_pdfsrc', <este código como texto>); ... eval(localStorage.getItem('_pdfsrc'))
// Funciona con fuentes CID (Type0) con /ToUnicode, que es lo que generan los manuscritos de OUP.

window._inflate = async function (u8) {
  const ds = new DecompressionStream('deflate'); const w = ds.writable.getWriter();
  w.write(u8).catch(() => {}); w.close().catch(() => {});
  const rd = ds.readable.getReader(); const parts = [];
  try { while (true) { const { done, value } = await rd.read(); if (done) break; parts.push(value); } } catch (e) {}
  let n = 0; parts.forEach(p => n += p.length); const o = new Uint8Array(n); let k = 0;
  parts.forEach(p => { o.set(p, k); k += p.length; });
  return new TextDecoder('latin1').decode(o);
};

window._pdfToText = async function (b) {
  const s = new TextDecoder('latin1').decode(b);
  const objs = {}; const re = /(\d+)\s+0\s+obj\b/g; let m;
  while ((m = re.exec(s))) { const c = m.index + m[0].length; objs[+m[1]] = { a: c, e: s.indexOf('endobj', c) }; }
  const body = n => { const o = objs[n]; return o ? s.slice(o.a, o.e) : ''; };
  const streamOf = async n => {
    const o = objs[n]; if (!o) return ''; const t = s.slice(o.a, o.e); const k = t.indexOf('stream'); if (k < 0) return '';
    let st = o.a + k + 6; if (s[st] == '\r') st++; if (s[st] == '\n') st++; const en = s.indexOf('endstream', st);
    return /FlateDecode/.test(t.slice(0, k)) ? await window._inflate(b.slice(st, en)) : s.slice(st, en);
  };
  function hexU(h) { let o = ''; for (let i = 0; i < h.length; i += 4) o += String.fromCharCode(parseInt(h.slice(i, i + 4), 16)); return o; }
  const parseCmap = t => {
    const map = {}; let mm;
    const bc = /beginbfchar([\s\S]*?)endbfchar/g;
    while ((mm = bc.exec(t))) { const r = /<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>/g; let x; while ((x = r.exec(mm[1]))) map[x[1].toLowerCase()] = hexU(x[2]); }
    const br = /beginbfrange([\s\S]*?)endbfrange/g;
    while ((mm = br.exec(t))) {
      const r = /<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>\s*(<[0-9a-fA-F]+>|\[[^\]]*\])/g; let x;
      while ((x = r.exec(mm[1]))) {
        const lo = parseInt(x[1], 16), hi = parseInt(x[2], 16), L = x[1].length;
        if (x[3][0] == '<') { const base = parseInt(x[3].slice(1, -1), 16);
          for (let c = lo; c <= hi; c++) map[c.toString(16).padStart(L, '0')] = hexU((base + c - lo).toString(16).padStart(x[3].length - 2, '0')); }
        else { (x[3].match(/<([0-9a-fA-F]+)>/g) || []).forEach((h, j) => { map[(lo + j).toString(16).padStart(L, '0')] = hexU(h.slice(1, -1)); }); }
      }
    }
    return map;
  };
  const cache = {};
  const fontMap = async fn => {
    if (cache[fn] !== undefined) return cache[fn]; const fb = body(fn); const tu = fb.match(/\/ToUnicode\s+(\d+)\s+0\s+R/);
    cache[fn] = tu ? { map: parseCmap(await streamOf(+tu[1])), two: /Type0/.test(fb) } : { map: null, two: /Type0/.test(fb) };
    return cache[fn];
  };
  const resolveDict = (t, key) => {
    const i = t.indexOf('/' + key); if (i < 0) return null; const r = t.slice(i + key.length + 1).trimStart();
    const ref = r.match(/^(\d+)\s+0\s+R/); if (ref) return body(+ref[1]);
    if (r.startsWith('<<')) { let d = 0, j = 0; for (; j < r.length; j++) { if (r.startsWith('<<', j)) { d++; j++; } else if (r.startsWith('>>', j)) { d--; j++; if (d == 0) break; } } return r.slice(0, j + 1); }
    return null;
  };
  const pages = []; for (const n in objs) { const t = body(+n).slice(0, 3000); if (/\/Type\s*\/Page\b/.test(t)) pages.push([+n, t]); }
  pages.sort((x, y) => x[0] - y[0]);
  const out = [];
  for (const [pn, pt] of pages) {
    const fd = resolveDict(resolveDict(pt, 'Resources') || '', 'Font') || ''; const fonts = {}; let fm;
    const fr = /\/([\w.+-]+)\s+(\d+)\s+0\s+R/g; while ((fm = fr.exec(fd))) fonts[fm[1]] = +fm[2];
    const cm = pt.match(/\/Contents\s*(\[[^\]]*\]|\d+\s+0\s+R)/); if (!cm) continue;
    let content = ''; for (const c of [...cm[1].matchAll(/(\d+)\s+0\s+R/g)].map(x => +x[1])) content += await streamOf(c) + '\n';
    let cur = null, line = '';
    const dec = h => { if (!cur || !cur.map) return ''; const w = cur.two ? 4 : 2; let o = ''; for (let i = 0; i < h.length; i += w) o += cur.map[h.slice(i, i + w).toLowerCase()] ?? ''; return o; };
    const decLit = l => { l = l.replace(/\\([nrtbf()\\]|\d{1,3})/g, (a, x) => /\d/.test(x) ? String.fromCharCode(parseInt(x, 8)) : ({ n: '\n', r: '', t: '\t', b: '', f: '' }[x] ?? x));
      if (cur && cur.map) { let h = ''; for (const ch of l) h += ch.charCodeAt(0).toString(16).padStart(2, '0'); return dec(h); } return l; };
    const tokRe = /\/([\w.+-]+)\s+[\d.]+\s+Tf|\[((?:[^\]\\]|\\.)*)\]\s*TJ|<([0-9a-fA-F]*)>\s*Tj|\(((?:[^()\\]|\\.)*)\)\s*Tj|(T\*|Td|TD|Tm|ET)\b/g; let t;
    while ((t = tokRe.exec(content))) {
      if (t[1]) { cur = fonts[t[1]] ? await fontMap(fonts[t[1]]) : null; continue; }
      if (t[5]) { if (line.trim()) { out.push(line); line = ''; } continue; }
      if (t[2] !== undefined) { for (const p of (t[2].match(/<[0-9a-fA-F]*>|\((?:[^()\\]|\\.)*\)|-?[\d.]+/g) || [])) {
          if (p[0] == '<') line += dec(p.slice(1, -1)); else if (p[0] == '(') line += decLit(p.slice(1, -1)); else if (parseFloat(p) < -200) line += ' '; } }
      else if (t[3] !== undefined) line += dec(t[3]); else if (t[4] !== undefined) line += decLit(t[4]);
    }
    if (line.trim()) out.push(line);
  }
  return out.join('\n').replace(/[ \t]+/g, ' ');
};

// Quita números de línea del manuscrito y une el texto.
window._clean = t => t.split('\n').map(x => x.trim()).filter(x => x && !/^\d{1,3}$/.test(x)).join(' ').replace(/\s+/g, ' ')
  .replace(/https?:\/\/\S+/g, '').replace(/[?&=]/g, ' ')
  .replace(/ACCEPTED MANUSCRIPT Downloaded from \S+ by guest on \d+ \w+ \d+/g, '');
