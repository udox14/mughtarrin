#!/usr/bin/env python3
"""Bahan kerja Tanbihul Mughtarrin tanpa membaca data.json / sumber utuh.

  python3 ambil.py --daftar            -> semua bab & khuluq beserta status (✓ = berkas ada)
  python3 ambil.py 2                   -> peta Bab 2: daftar khuluq, unit, jumlah kata, halaman
  python3 ambil.py k12                 -> SATU KHULUQ utuh: semua bagiannya + matan lengkap (baca ini sebelum menulis)
  python3 ambil.py k12b                -> satu unit: matan + saran potongan (Arab–terjemah) bernomor
  python3 ambil.py m1                  -> Muqaddimah bagian 1
  python3 ambil.py --bagi 1 12         -> bagi khuluq Jilid 1 ke 12 paket seimbang (khuluq utuh per paket) -> paket/jilid-1.json
  python3 ambil.py --paket 1 3         -> isi & status paket 3 Jilid 1

Id: kN = khuluq ke-N (nomor urut seluruh kitab); kNa, kNb, … = bagian-bagian khuluq panjang; mN = Muqaddimah bagian N.
Satu khuluq SELALU dikerjakan utuh oleh satu agen (semua bagiannya).
"""
import glob, json, os, re, signal, sys
if hasattr(signal, 'SIGPIPE'):
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
import alat


def selesai():
    return {os.path.basename(f)[:-5] for f in glob.glob(alat.P('syarah', '[0-9][0-9][0-9]', '*.json'))
            if os.path.basename(f) != 'bab.json'}


def peringatan_sumber():
    if alat.sumber() != 'ablibrary':
        print('!! KERANGKA DARI OCR SEMENTARA — jangan menulis syarah sebelum sumber/ablibrary.txt diproses (PROMPT-SUMBER.md).\n')


def daftar():
    peringatan_sumber()
    S = selesai()
    tu = td = 0
    for b in alat.bab():
        bj = '✓bab' if os.path.exists(alat.P('syarah', f"{b['bn']:03d}", 'bab.json')) else '    '
        print(f"\n=== Bab {b['bn']} {b['ar']} {b['sub']} {bj}")
        for k in b['kh']:
            n = len(k['u']); d = sum(1 for u in k['u'] if u['id'] in S)
            tu += n; td += d
            kw = sum(u['kata'] for u in k['u'])
            nama = 'Muqaddimah' if k['kn'] == 0 else f"k{k['kn']}"
            print(f"  {nama:>10} {d}/{n} bagian · {kw:5d} kata · {k['ar'][:70]}")
    print(f'\nTOTAL: {td} / {tu} unit selesai')


def peta_bab(bn):
    peringatan_sumber()
    B = alat.bab()
    if bn < 0 or bn >= len(B):
        sys.exit(f'Bab {bn} tidak ada')
    b = B[bn]; S = selesai()
    print(f"Bab {bn} · {b['ar']} {b['sub']} · bab.json: {'ADA' if os.path.exists(alat.P('syarah', f'{bn:03d}', 'bab.json')) else 'belum'}")
    for k in b['kh']:
        print(f"\n  Khuluq {k['kn']}: {k['ar']}")
        for u in k['u']:
            print(f"    {'✓' if u['id'] in S else '·'} {u['id']:6s} {u['kata']:4d} kata · hlm {u['pg']}")


def potongan(mt, sasaran=30):
    """Saran potongan Arab: per kalimat, digabung sampai ±sasaran kata. Agen BOLEH mengubah batasnya."""
    out = []
    for para in mt.split('\n'):
        buf = ''
        for s in re.split(r'(?<=[.؟!:])\s+', para):
            if buf and len(alat.words(buf)) + len(alat.words(s)) > sasaran:
                out.append(buf.strip()); buf = ''
            buf += ' ' + s
        if buf.strip():
            out.append(buf.strip())
    return out


def tampil_unit(uid, saran=True):
    U = alat.units()
    if uid not in U:
        sys.exit(f'Unit {uid} tidak ada.')
    b, k, u = U[uid]
    print(f"=== {uid} · {alat.label(u)} · Bab {b['bn']} · {u['kata']} kata · hlm {u['pg']} ===")
    if k['kn']:
        print(f"Khuluq {k['kn']}: {k['ar']}")
    if u.get('bagn'):
        print('Bagian-bagian khuluq ini: ' + ' · '.join(x['id'] for x in k['u'])
              + ('  (bagian pertama: wajib field ik)' if u['bag'] == 1 else '')
              + ('  (bagian terakhir: wajib nt & mh)' if u['bag'] == u['bagn'] else ''))
    print('\n--- MATAN (paragraf dipisah baris kosong) ---')
    print(u['mt'].replace('\n', '\n\n'))
    if saran:
        print('\n--- SARAN POTONGAN untuk field pt (gabungan potongan HARUS sama persis dengan matan, hanya ditambah harakat) ---')
        for i, p in enumerate(potongan(u['mt']), 1):
            print(f'[{i}] {p}')


def tampil_khuluq(kn):
    b, k = alat.khuluq(kn)
    if not k:
        sys.exit(f'Khuluq {kn} tidak ada.')
    S = selesai()
    print(f"### KHULUQ {kn} · Bab {b['bn']} · {k['ar']}")
    print('Unit: ' + ' · '.join(f"{u['id']}{'✓' if u['id'] in S else ''} ({u['kata']} kata)" for u in k['u']))
    print('Kerjakan semua unit khuluq ini berurutan oleh agen yang sama.\n')
    for u in k['u']:
        tampil_unit(u['id'], saran=len(k['u']) == 1)
        print()


def bagi(j, n):
    J = alat.jilid()[j - 1]
    KH = [(b, k) for b, k in alat.khuluq_list() if J['dari'] <= b['bn'] <= J['sampai']]
    beban = lambda k: sum(u['kata'] for u in k['u']) + 250 * len(k['u'])   # tiap unit punya beban tetap
    urut = sorted(KH, key=lambda x: -beban(x[1]))
    pk = [{'paket': i + 1, 'khuluq': [], 'unit': [], 'beban': 0} for i in range(n)]
    for b, k in urut:
        p = min(pk, key=lambda x: x['beban'])
        p['khuluq'].append(k['kn']); p['unit'].extend(u['id'] for u in k['u']); p['beban'] += beban(k)
    for p in pk:
        p['khuluq'].sort()
        p['unit'] = [u for u in alat.order() if u in set(p['unit'])]
    os.makedirs(alat.P('paket'), exist_ok=True)
    f = alat.P('paket', f'jilid-{j}.json')
    json.dump(pk, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for p in pk:
        kh = ', '.join('Muqaddimah' if x == 0 else f'k{x}' for x in p['khuluq'])
        print(f"Paket {p['paket']:2d}: {len(p['unit']):3d} unit · beban {p['beban']:6d} · {kh}")
    print(f'tulis {os.path.relpath(f, alat.ROOT)}')


def paket(j, i):
    f = alat.P('paket', f'jilid-{j}.json')
    if not os.path.exists(f):
        sys.exit(f'Belum ada paket Jilid {j}: python3 ambil.py --bagi {j} N')
    p = json.load(open(f, encoding='utf-8'))[i - 1]
    S = selesai()
    kh = ', '.join('Muqaddimah' if x == 0 else f'k{x}' for x in p['khuluq'])
    print(f"Paket {i} Jilid {j}: khuluq {kh}")
    print(f"Selesai {sum(1 for u in p['unit'] if u in S)} / {len(p['unit'])}: " + ' '.join(u + ('✓' if u in S else '') for u in p['unit']))


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return
    if a[0] == '--daftar':
        daftar()
    elif a[0] == '--bagi' and len(a) == 3:
        bagi(int(a[1]), int(a[2]))
    elif a[0] == '--paket' and len(a) == 3:
        paket(int(a[1]), int(a[2]))
    elif a[0].isdigit():
        peta_bab(int(a[0]))
    elif re.fullmatch(r'k\d+', a[0]):
        peringatan_sumber(); tampil_khuluq(int(a[0][1:]))
    elif re.fullmatch(r'k\d+[a-z]|m\d+', a[0]):
        peringatan_sumber(); tampil_unit(a[0])
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
