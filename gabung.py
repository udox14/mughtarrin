#!/usr/bin/env python3
"""Tahap akhir (SATU orkestrator, setelah semua agen selesai): pindahkan tokoh dari syarah/tokoh-tambahan/*.json
ke syarah/tokoh.json (urut abjad), lalu hapus berkas tambahan. Selama kerja paralel, JANGAN dijalankan:
agen membaca tokoh-tambahan secara otomatis lewat alat.tokoh().

  python3 gabung.py          -> gabungkan
  python3 gabung.py --cek    -> laporkan saja (tokoh baru & bentrok), tanpa menulis
"""
import glob, json, os, sys
R = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(R, 'syarah', 'tokoh.json')
T = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
files = sorted(glob.glob(os.path.join(R, 'syarah', 'tokoh-tambahan', '*.json')))
baru, bentrok = 0, []
for g in files:
    for k, v in json.load(open(g, encoding='utf-8')).items():
        if k in T:
            if T[k] != v:
                # pakai versi yang lebih lengkap
                if len(v.get('ket', '')) > len(T[k].get('ket', '')):
                    T[k] = v
                bentrok.append('%s (%s)' % (k, os.path.basename(g)))
            continue
        T[k] = v; baru += 1
print('tokoh baru: %d dari %d berkas' % (baru, len(files)))
for b in bentrok:
    print('  ganda (dipakai versi yang ket-nya lebih panjang):', b)
if '--cek' in sys.argv:
    sys.exit()
json.dump(dict(sorted(T.items(), key=lambda x: x[0].lower().lstrip("'"))), open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for g in files:
    os.remove(g)
print('tokoh.json: %d tokoh' % len(T))
