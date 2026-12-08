#!/usr/bin/env python3
"""Bahan audit akhir per jilid (dijalankan orkestrator SETELAH semua paket selesai).

  python3 audit.py 1            -> daftar periksa Jilid 1: unit bermasalah menurut cek_mutu, sampel acak isi per paket,
                                   daftar semua SVG (untuk cek_svg.py), dan klaim hadits yang perlu dicek ulang
  python3 audit.py 1 --sampel 4 -> jumlah sampel acak per paket (bawaan 3)

Hasil ditulis juga ke audit/jilid-N.md supaya auditor (agen yang TIDAK ikut menulis) bisa bekerja dari daftar itu.
"""
import json, os, random, re, sys
import alat
import cek_mutu

a = sys.argv[1:]
if not a or not a[0].isdigit():
    print(__doc__); sys.exit()
j = int(a[0])
n = int(a[a.index('--sampel') + 1]) if '--sampel' in a else 3
T = alat.tokoh()
ids, J = cek_mutu.unit_jilid(j)
L = [f'# Audit {J["nama"]}', '']

# 1. masalah gerbang mutu
bermasalah = {}
for uid in ids:
    iss, _ = cek_mutu.check_unit(uid, T)
    if iss:
        bermasalah[uid] = iss
L.append(f'## 1. Unit yang belum lulus cek_mutu ({len(bermasalah)})')
for uid, iss in bermasalah.items():
    L.append(f'- **{uid}**: ' + ' | '.join(iss[:4]) + (' …' if len(iss) > 4 else ''))
L.append('')

# 2. sampel isi per paket
pf = alat.P('paket', f'jilid-{j}.json')
L.append('## 2. Sampel acak pemeriksaan isi (terjemah setia, penjelasan dalam, catatan kritis tepat, tidak ada matan terlewat)')
random.seed(f'mughtarrin-{j}')
if os.path.exists(pf):
    for p in json.load(open(pf, encoding='utf-8')):
        ada = [u for u in p['unit'] if os.path.exists(alat.berkas(u))]
        s = random.sample(ada, min(n, len(ada)))
        L.append(f"- Paket {p['paket']}: " + ', '.join(s))
else:
    ada = [u for u in ids if os.path.exists(alat.berkas(u))]
    L.append('- ' + ', '.join(random.sample(ada, min(n * 6, len(ada)))))
L.append('')

# 3. SVG
L.append('## 3. SVG (uji render: python3 cek_svg.py jilid-%d --foto, lalu LIHAT fotonya)' % j)
for uid in ids:
    f = alat.berkas(uid)
    if os.path.exists(f):
        S = json.load(open(f, encoding='utf-8'))
        for fk in cek_mutu.PROSA:
            for m in re.finditer(r'data-bentuk="([^"]+)"', S.get(fk, '') or ''):
                L.append(f'- {uid}.{fk}: {m.group(1)}')
L.append('')

# 4. hadits yang dinilai shahih/hasan — pastikan tidak menaikkan riwayat lemah
L.append('## 4. Penilaian hadits yang perlu dicek ulang (kr menyebut shahih/hasan)')
for uid in ids:
    f = alat.berkas(uid)
    if os.path.exists(f):
        kr = re.sub(r'<[^>]+>', ' ', json.load(open(f, encoding='utf-8')).get('kr', ''))
        if re.search(r'\b(shahih|hasan)\b', kr, re.I):
            L.append(f'- {uid}')
os.makedirs(alat.P('audit'), exist_ok=True)
out = alat.P('audit', f'jilid-{j}.md')
open(out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L[:60]))
print(f'\n… lengkap di {os.path.relpath(out, alat.ROOT)}')
