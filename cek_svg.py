#!/usr/bin/env python3
"""Uji render SVG di browser sungguhan (Chromium + font asli Figtree & Scheherazade New dari fonts/).

  DIPAKAI DI AUDIT AKHIR SAJA (bukan oleh agen penulis), supaya kerja paralel tidak tertahan uji render.
  python3 cek_svg.py jilid-1 --foto    -> uji semua SVG Jilid 1 + foto terang & gelap ke foto-svg/ (LIHAT hasilnya!)
  python3 cek_svg.py k12               -> uji SVG satu khuluq
  python3 cek_svg.py contoh            -> uji contoh di contoh-svg/

Yang diuji (mode terang DAN gelap):
  [LUBER]    teks keluar dari bentuk (rect/circle/ellipse) yang menampungnya
  [TUMPUK]   dua teks saling menimpa
  [SENGGOL]  teks menabrak bentuk berisi yang bukan wadahnya
  [KELUAR]   teks keluar dari viewBox
  [TEMBUS]   garis/panah (path/line tanpa isi) menembus teks
  [KONTRAS]  teks sulit dibaca di atas bentuknya (rasio kontras < 3,0)
  [KECIL]    huruf lebih kecil dari 11 px (Arab < 16 px)
Syarat: pip install playwright && python3 -m playwright install chromium
Target: TOTAL ISSUES: 0.
"""
import glob, hashlib, json, os, re, sys
import alat

R = alat.ROOT

JS = r"""
(theme) => {
  document.documentElement.dataset.theme = theme;
  const out = [];
  const lum = c => {
    const m = c.match(/[\d.]+/g); if (!m) return null;
    let [r, g, b] = m.slice(0, 3).map(Number);
    if (c.startsWith('color(')) { r *= 255; g *= 255; b *= 255; }
    const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); if (x == null || y == null) return 99; return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  document.querySelectorAll('svg[data-uji]').forEach(svg => {
    const id = svg.dataset.uji, sr = svg.getBoundingClientRect();
    const k = sr.width / svg.viewBox.baseVal.width;
    const push = (kind, msg) => out.push([id, kind, msg]);
    const texts = [...svg.querySelectorAll('text')].filter(t => t.textContent.trim());
    const T = texts.map(t => ({ t, r: t.getBoundingClientRect(), s: t.textContent.trim().slice(0, 28) }));
    const shapes = [...svg.querySelectorAll('rect,circle,ellipse')].map(e => ({ e, r: e.getBoundingClientRect(), tag: e.tagName }))
      .filter(o => o.r.width > 4 && o.r.height > 4);
    T.forEach(o => {
      const cs = getComputedStyle(o.t), fs = parseFloat(cs.fontSize);
      const ar = /[؀-ۿ]/.test(o.t.textContent);
      if (fs < (ar ? 16 : 11) - 0.01) push('KECIL', `"${o.s}" ${fs}px`);
      if (o.r.left < sr.left - 1 || o.r.right > sr.right + 1 || o.r.top < sr.top - 1 || o.r.bottom > sr.bottom + 1) push('KELUAR', `"${o.s}"`);
      const cx = (o.r.left + o.r.right) / 2, cy = (o.r.top + o.r.bottom) / 2;
      const inside = shapes.filter(s => {
        const r = s.r; if (!(cx > r.left && cx < r.right && cy > r.top && cy < r.bottom)) return false;
        if (s.tag === 'rect') return true;
        const ex = (cx - (r.left + r.right) / 2) / (r.width / 2), ey = (cy - (r.top + r.bottom) / 2) / (r.height / 2);
        return ex * ex + ey * ey < 1;
      }).sort((a, b) => a.r.width * a.r.height - b.r.width * b.r.height);
      const host = inside[0];
      // teks menyenggol bentuk berisi yang tidak menampungnya (mis. label menabrak lingkaran)
      const svgA = sr.width * sr.height;
      shapes.forEach(s => {
        if (inside.includes(s)) return;
        const f = getComputedStyle(s.e); if (f.fill === 'none') return;
        const r = s.r; if (r.width * r.height > svgA * 0.4) return;
        const w = Math.min(r.right, o.r.right - 1) - Math.max(r.left, o.r.left + 1), h = Math.min(r.bottom, o.r.bottom - o.r.height * 0.2) - Math.max(r.top, o.r.top + o.r.height * 0.25);
        if (w <= 0 || h <= 0) return;
        if (s.tag !== 'rect') {  // uji titik sudut irisan terhadap elips
          const ecx = (r.left + r.right) / 2, ecy = (r.top + r.bottom) / 2, ax = r.width / 2, ay = r.height / 2;
          const xs = [Math.max(r.left, o.r.left), Math.min(r.right, o.r.right)], ys = [Math.max(r.top, o.r.top + o.r.height * 0.25), Math.min(r.bottom, o.r.bottom - o.r.height * 0.2)];
          let any = false; for (let x = xs[0]; x <= xs[1]; x += 2) for (let y = ys[0]; y <= ys[1]; y += 2) if (((x - ecx) / ax) ** 2 + ((y - ecy) / ay) ** 2 < 0.92) any = true;
          if (!any) return;
        }
        push('SENGGOL', `"${o.s}" menabrak <${s.tag}>`);
      });
      if (host) {
        const r = host.r, tol = 1.5;
        let ok;
        if (host.tag === 'rect') ok = o.r.left >= r.left - tol && o.r.right <= r.right + tol && o.r.top >= r.top - tol && o.r.bottom <= r.bottom + tol;
        else {
          const ecx = (r.left + r.right) / 2, ecy = (r.top + r.bottom) / 2, ax = r.width / 2 + tol, ay = r.height / 2 + tol;
          const yy = [o.r.top + o.r.height * 0.2, o.r.bottom - o.r.height * 0.2];
          ok = [o.r.left, o.r.right].every(x => yy.every(y => ((x - ecx) / ax) ** 2 + ((y - ecy) / ay) ** 2 <= 1.0));
        }
        if (!ok) push('LUBER', `"${o.s}" keluar dari <${host.tag}>`);
        const fill = getComputedStyle(host.e).fill;
        if (fill && fill !== 'none' && !fill.startsWith('url')) {
          const op = parseFloat(getComputedStyle(host.e).opacity || '1') * parseFloat(getComputedStyle(host.e).fillOpacity || '1');
          if (op > 0.6) { const cr = ratio(cs.fill, fill); if (cr < 3) push('KONTRAS', `"${o.s}" rasio ${cr.toFixed(2)}`); }
        }
      }
    });
    for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) {
      const a = T[i].r, b = T[j].r;
      const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (w > 0 && h > 0) {
        const s = Math.min(a.width * a.height, b.width * b.height);
        if (s > 0 && (w * h) / s > 0.12) push('TUMPUK', `"${T[i].s}" × "${T[j].s}"`);
      }
    }
    [...svg.querySelectorAll('path,line,polyline')].forEach(p => {
      if (p.closest('defs,marker')) return;
      const st = getComputedStyle(p);
      if (st.fill !== 'none' && p.tagName === 'path') return;
      if (st.stroke === 'none' || parseFloat(st.strokeOpacity || '1') * parseFloat(st.opacity || '1') < 0.35) return;
      let L = 0; try { L = p.getTotalLength(); } catch (e) { return; }
      const m = p.getScreenCTM(); if (!m) return;
      const hit = new Set();
      for (let d = 0; d <= L; d += 2.5) {
        const pt = p.getPointAtLength(d), x = m.a * pt.x + m.c * pt.y + m.e, y = m.b * pt.x + m.d * pt.y + m.f;
        T.forEach((o, i) => { const r = o.r; if (x > r.left + 1.5 && x < r.right - 1.5 && y > r.top + r.height * 0.28 && y < r.bottom - r.height * 0.22) hit.add(i); });
      }
      hit.forEach(i => {
        // abaikan bila teks berada di dalam bentuk berisi yang digambar SETELAH garis (garis tertutup bentuk itu)
        const o = T[i], cx = (o.r.left + o.r.right) / 2, cy = (o.r.top + o.r.bottom) / 2;
        const tutup = shapes.some(s => {
          const r = s.r; if (!(cx > r.left && cx < r.right && cy > r.top && cy < r.bottom)) return false;
          const f = getComputedStyle(s.e); if (f.fill === 'none' || parseFloat(f.fillOpacity || '1') * parseFloat(f.opacity || '1') < 0.9) return false;
          return (p.compareDocumentPosition(s.e) & Node.DOCUMENT_POSITION_FOLLOWING) &&
                 o.r.left >= r.left - 1 && o.r.right <= r.right + 1 && o.r.top >= r.top - 1 && o.r.bottom <= r.bottom + 1;
        });
        if (!tutup) push('TEMBUS', `garis menembus "${o.s}"`);
      });
    });
  });
  return out;
};
"""


def kumpul(target):
    """-> [(label, svg_html)]. target: contoh | jilid-N | kN | kNa | mN"""
    res = []
    if target == 'contoh':
        for f in sorted(glob.glob(os.path.join(R, 'contoh-svg', '[0-9][0-9]-*.html'))):
            for i, m in enumerate(re.finditer(r'<svg\b.*?</svg>', open(f, encoding='utf-8').read(), re.S)):
                res.append((f'{os.path.basename(f)}#{i + 1}', m.group(0)))
        return res
    U = alat.units()
    if target.startswith('jilid-'):
        J = alat.jilid()[int(target[6:]) - 1]
        ids = [u for u in alat.order() if J['dari'] <= U[u][0]['bn'] <= J['sampai']]
    elif re.fullmatch(r'k\d+', target):
        ids = [u['id'] for u in alat.khuluq(int(target[1:]))[1]['u']]
    elif target in U:
        ids = [target]
    else:
        sys.exit(f'{target} tidak dikenal')
    for uid in ids:
        f = alat.berkas(uid)
        if not os.path.exists(f):
            continue
        S = json.load(open(f, encoding='utf-8'))
        for k, v in S.items():
            if isinstance(v, str):
                for i, m in enumerate(re.finditer(r'<svg\b.*?</svg>', v, re.S)):
                    res.append((f'{uid}.{k}#{i + 1}', m.group(0)))
    return res


def halaman(items):
    css = open(alat.P('style.css'), encoding='utf-8').read()
    fd = 'file://' + alat.P('fonts')
    ff = ''.join(
        f"@font-face{{font-family:'Figtree';font-weight:{w};src:url('{fd}/figtree-latin-{w}-normal.woff2')}}" for w in (400, 600, 700)
    ) + ''.join(
        f"@font-face{{font-family:'Scheherazade New';font-weight:{w};src:url('{fd}/scheherazade-new-arabic-{w}-normal.woff2')}}" for w in (400, 700)
    )
    body = ''.join(
        f'<div class="blk" id="b{i}"><p class="lbl">{lb}</p><figure class="viz">{s.replace("<svg", f"<svg data-uji=\"{lb}\"", 1)}</figure></div>'
        for i, (lb, s) in enumerate(items))
    return (f'<!doctype html><html lang="id"><head><meta charset="utf-8"><style>{ff}{css}'
            '\nbody{padding:20px;width:800px}.lbl{font:600 12px Figtree;color:var(--ink-3);margin:18px 0 4px}</style></head>'
            f'<body>{body}</body></html>')


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit()
    target, foto = a[0], '--foto' in a
    items = kumpul(target)
    if not items:
        print(f'Tidak ada SVG di {target}.\nTOTAL ISSUES: 0'); return
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit('Playwright belum terpasang: pip install playwright && python3 -m playwright install chromium')
    tmp = alat.P('.cek_svg.html')
    open(tmp, 'w', encoding='utf-8').write(halaman(items))
    issues = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 840, 'height': 1000}, device_scale_factor=2 if foto else 1)
        pg.goto('file://' + tmp)
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(300)
        for theme in ('light', 'dark'):
            for sid, kind, msg in pg.evaluate(JS, theme):
                if kind in ('KONTRAS',) or theme == 'light':
                    issues.append(f'{sid} [{kind}{"/gelap" if theme == "dark" and kind == "KONTRAS" else ""}] {msg}')
            if foto:
                od = alat.P('foto-svg'); os.makedirs(od, exist_ok=True)
                for i, (lb, _) in enumerate(items):
                    pg.locator(f'#b{i} figure').screenshot(path=os.path.join(od, f'{re.sub(r"[^A-Za-z0-9.]+", "_", lb)}-{theme}.png'))
        b.close()
    os.remove(tmp)
    issues = list(dict.fromkeys(issues))
    for e in issues:
        print('  -', e)
    print(f'SVG diuji: {len(items)}' + (' · foto di foto-svg/ (buka & periksa dengan mata!)' if foto else ''))
    print(f'TOTAL ISSUES: {len(issues)}')
    sys.exit(1 if issues else 0)


if __name__ == '__main__':
    main()
