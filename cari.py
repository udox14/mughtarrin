#!/usr/bin/env python3
"""Pencarian untuk syarah Tanbihul Mughtarrin.

  python3 cari.py ayat 2:286               -> teks ayat (rasm Utsmani) + terjemah Kemenag; boleh rentang 2:285-286
  python3 cari.py quran "لا يكلف الله"     -> tebak rujukan ayat dari potongan teks (untuk ayat yang dikutip pengarang)
  python3 cari.py kitab "الجنيد"           -> cari frasa di matan Tanbih al-Mughtarrin sendiri (rujuk silang antar-khuluq)
  python3 cari.py tokoh "Fudhail"          -> cek entri tokoh di syarah/tokoh.json (+ tokoh-tambahan) dan bahan warisan Ghafilin
  python3 cari.py nama                     -> peringkat nama tokoh yang paling sering disebut di matan (bahan menyusun tokoh.json)
  python3 cari.py nama k12                 -> nama-nama tokoh yang disebut dalam khuluq/unit tertentu

Ayat di syarah ditulis: <span class="ay" data-r="2:286">﴿…teks dari cari.py ayat…﴾</span>
(ayat ≥ 5 kata diletakkan sendiri dalam <p class="ayb">…</p>).
"""
import collections, re, signal, sys
if hasattr(signal, 'SIGPIPE'):
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
import alat

# pola penyebutan tokoh: "وكان X يقول", "وقد كان X …", "قال X", "سئل X", ditutup doa رحمه/رضي
POLA_NAMA = re.compile(
    r'(?:وكان|وقد كان|كان|وقال|قال|وسئل|سئل|وبلغنا أن|وقد بلغنا أن)\s+'
    r'((?:(?:سيدي|سيدى|الشيخ|الإمام|الامام)\s+)?[ء-ي]+(?:\s+(?:بن|ابن|أبو|أبي|أبى|ابو|ابي|عبد|ال)?[ء-ي]+){0,4}?)'
    r'\s*-?\s*(?:رحمه|رضي|رضى|قدس|عليه)')


def nama_dari(t):
    out = []
    for m in POLA_NAMA.finditer(alat.tanpa_harakat(t)):
        n = re.sub(r'\s+', ' ', m.group(1)).strip()
        if 2 <= len(n) <= 45:
            out.append(n)
    return out


a = sys.argv[1:]
if not a:
    print(__doc__); sys.exit()
cmd = a[0]

if cmd == 'ayat' and len(a) > 1:
    keys = alat.ayat_ref_parse(a[1])
    Q = alat.quran()
    if not keys or not all(k in Q['ayat'] for k in keys):
        print('Rujukan tidak sah:', a[1]); sys.exit(1)
    for k in keys:
        s, _ = k.split(':')
        print('QS. %s (%s) %s' % (alat.surah_name(s), Q['surah'][int(s) - 1]['ar'], k))
        print('  AR: %s' % Q['ayat'][k])
        print('  ID: %s' % Q['id'][k])
    print('\nTempel di syarah: <span class="ay" data-r="%s">﴿%s﴾</span>' % (a[1], ' '.join(Q['ayat'][k] for k in keys)))

elif cmd == 'quran' and len(a) > 1:
    hasil = alat.cari_ayat(' '.join(a[1:]), 8)
    for r, k in hasil:
        print('%3.0f%%  %-8s %s  %s' % (r * 100, k, alat.surah_name(k.split(':')[0]), alat.quran()['ayat'][k][:90]))
    if not hasil:
        print('Tidak ditemukan (coba potongan lain yang lebih khas).')

elif cmd == 'kitab' and len(a) > 1:
    q = ' '.join(alat.words(' '.join(a[1:])))
    n = 0
    for uid in alat.order():
        b, k, u = alat.units()[uid]
        w = ' '.join(alat.words(u['mt']))
        p = w.find(q)
        if p >= 0:
            print('%-6s Bab %d · hlm %-8s · …%s…' % (uid, b['bn'], u['pg'], w[max(0, p - 40):p + len(q) + 50]))
            n += 1
            if n >= 60:
                print('… (60 pertama)'); break
    if not n:
        print('Tidak ditemukan.')

elif cmd == 'tokoh' and len(a) > 1:
    q = ' '.join(a[1:]).lower()
    T = alat.tokoh()
    hit = [(k, v) for k, v in T.items() if q in k.lower() or q in alat.nw(v.get('ar', ''))]
    for k, v in hit[:20]:
        print(f'[tokoh.json] {k} · {v.get("w", "")} · {v.get("ar", "")}\n   {v.get("ket", "")[:300]}')
    W = alat.tokoh_warisan()
    hw = [(k, v) for k, v in W.items() if q in k.lower()]
    for k, v in hw[:10]:
        print(f'[warisan Ghafilin — bahan saja, tulis ulang lebih lengkap] {k} · {v.get("w", "")}\n   {v.get("ket", "")[:300]}')
    if not hit and not hw:
        print('Belum ada. Tambahkan ke syarah/tokoh-tambahan/<agen>.json (format di PANDUAN.md §7).')

elif cmd == 'nama':
    if len(a) > 1:
        U = alat.units()
        ids = [x for x in alat.order() if x == a[1] or re.fullmatch(re.escape(a[1]) + r'[a-z]?', x)]
        c = collections.Counter(n for x in ids for n in nama_dari(U[x][2]['mt']))
    else:
        c = collections.Counter(n for x in alat.order() for n in nama_dari(alat.units()[x][2]['mt']))
    for n, j in c.most_common(400 if len(a) == 1 else 60):
        print(f'{j:4d}  {n}')
    print(f'({len(c)} nama berbeda; pola otomatis, periksa manual — sebagian nama tidak tertangkap)')
else:
    print(__doc__)
