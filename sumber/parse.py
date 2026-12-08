#!/usr/bin/env python3
"""Bangun data.json (kerangka kitab) dari teks sumber Tanbih al-Mughtarrin.

  python3 sumber/parse.py            -> pakai sumber/ablibrary.txt bila ada (UTAMA), selain itu openiti-ocr.txt (CADANGAN)
  python3 sumber/parse.py --ocr      -> paksa pakai OCR OpenITI (hanya untuk uji alat; JANGAN dipakai menulis syarah)

Kerangka:
  Bab 0  = Muqaddimah pengarang (unit m1, m2, …)
  Bab 1–4 = empat bab "fi jumlah min al-akhlaq"; isinya khuluq bernomor urut seluruh kitab (1, 2, 3, …)
  Khuluq = satu akhlak salaf, dibuka "ومن أخلاقهم رضي الله عنهم: …"
  Unit   = satu bahasan pembaca. Khuluq pendek = 1 unit (k12). Khuluq panjang dipecah per paragraf
           menjadi beberapa bagian (k12a, k12b, …), sasaran ±TARGET kata per bagian.
Catatan kaki tahqiq (as-Sayih/OCR) dibuang; matan pengarang tidak dikurangi.
Laporan pemecahan: sumber/laporan-parse.txt
"""
import json, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(D)
TARGET, MAKS, PECAH_PARA = 380, 620, 700

DIAC = re.compile(r'[ؐ-ًؚ-ٰٟۖ-ۭـ]')


def nw(w):
    w = DIAC.sub('', w)
    w = re.sub('[أإآٱ]', 'ا', w)
    return w.replace('ى', 'ي').replace('ة', 'ه')


def kata(t):
    return len(re.findall(r'[ء-ي]+', t))


# ------------------------------------------------------------------ baca sumber -> [(halaman_cetak, paragraf, is_judul)]
def baca_ablibrary(f):
    paras, pg, catatan = [], '', False
    mulai, baru_hlm = False, False
    # Buffer halaman saat ini sampai '### مقدمة المؤلف' ditemukan (agar basmalah di halaman yg sama ikut masuk)
    buf_awal = []
    for l in open(f, encoding='utf-8').read().splitlines():
        l = l.strip()
        if not l:
            continue
        m = re.match(r'@@HLM\s+\d+\s*\|\s*(\S*)', l)
        if m:
            pg, catatan, baru_hlm = m.group(1), False, True
            if not mulai:
                buf_awal = []
            continue
        if re.fullmatch(r'[_ـ\-–—*]{5,}', l):          # garis pemisah catatan kaki tahqiq
            catatan = True
            continue
        if catatan:
            continue
        judul = l.startswith('### ')
        teks = l[4:].strip() if judul else l
        if judul and re.match(r'^فهرس\b', nw(teks)):   # akhir kitab: mulai Fihris
            break
        if not mulai:
            if judul and 'مقدمه المؤلف' in nw(teks):
                mulai = True
                paras.extend(buf_awal)
                buf_awal = []
                baru_hlm = False
            elif not judul:
                buf_awal.append([pg, teks, False])
            continue
        if re.match(r'^[(\[]\s*\d{1,3}\s*[)\]]\s', teks):  # baris catatan kaki
            continue
        # Judul editorial ablibrary (### ...) dibuang, kecuali kepala Bab
        if judul:
            if kepala_bab(teks):
                paras.append([pg, teks, True])
                baru_hlm = False
            continue
        # Gabung paragraf terpotong di pergantian halaman bila baris sebelumnya tidak berakhir tanda akhir kalimat
        if (baru_hlm and paras and not paras[-1][2]
                and not kepala_bab(teks) and not awal_khuluq(teks)
                and not re.search(r'[.؟!]$', paras[-1][1].rstrip())):
            paras[-1][1] = paras[-1][1].rstrip() + ' ' + teks
            if pg and pg != paras[-1][0]:
                p0 = paras[-1][0].split('–')[0]
                paras[-1][0] = f'{p0}–{pg}'
        else:
            paras.append([pg, teks, False])
        baru_hlm = False
    return paras


def baca_ocr(f):
    paras, pg = [], ''
    for raw in open(f, encoding='utf-8').read().splitlines():
        if raw.startswith('#META') or raw.startswith('######OpenITI'):
            continue
        if raw.startswith('PageV'):
            continue
        baru = raw.startswith('# ')
        l = re.sub(r'^(~~|# )', '', raw)
        l = re.sub(r'\bms\d+\b', ' ', l).strip()
        mp = re.fullmatch(r'\(?\s*(\d{1,3})\s*\)?', l)
        if mp:
            pg = mp.group(1); continue
        if re.search(r'(المغترين|المفترين|المقترين)', l) and len(l) < 45:
            continue                                     # kepala halaman berjalan
        if not l:
            continue
        if baru or not paras or re.match(r'^[(\[]\d{1,3}[)\]]', l) or awal_khuluq(l) or kepala_bab(l):
            paras.append([pg, l, False])
        else:
            paras[-1][1] += ' ' + l
    return [p for p in paras if not re.match(r'^[(\[]\d{1,3}[)\]]\s', p[1])]


def bersihkan(t):
    t = re.sub(r'«\s*\d{1,3}\s*»|\(\s*\d{1,3}\s*\)|\[\s*\d{1,3}\s*\]', '', t)  # nomor rujukan catatan kaki / ayat editorial
    t = re.sub(r'\s+', ' ', t).strip()
    return t


# ------------------------------------------------------------------ pengenal struktur
BAB_NAMA = {'الثاني': 2, 'الثالث': 3, 'الرابع': 4, 'الاول': 1}


def kepala_bab(t):
    w = nw(t).split()
    if len(w) <= 10 and w and w[0] in ('الباب', 'الياب'):
        for x in w[1:3]:
            if x in BAB_NAMA:
                return BAB_NAMA[x]
    return None


def awal_khuluq(t):
    s = nw(t).lstrip('([{-ـ:،. ').strip()
    w = s.split()
    if len(w) < 2:
        return False
    if w[0] in ('ومن', 'فمن', 'من', 'وم') and re.match(r'^ا?[خحج]ل[اادق]', w[1]):
        return True
    if s.startswith('اخذ علينا العهود في اخلاقهم'):
        return True
    return False


def judul_khuluq(t):
    s = t
    awalan = ''
    m = re.search(r'[:：]', s[:140])
    if m and awal_khuluq(t):
        awalan = s[:m.start()].strip(' -،:()')
        s = s[m.end():]
    elif awal_khuluq(t):
        s2 = re.sub(r'^\(?\s*\S+\s+\S+\s*', '', s)
        s2 = re.sub(r'^-?\s*رض[يى]\s+الله\s+(?:تعالى\s+)?عنهم\s*-?\)?\s*', '', s2)
        awalan = s[:len(s) - len(s2)].strip(' -،:()')
        s = s2
    s = s.strip(' -،:()')
    w = s.split()
    out = []
    for x in w[:14]:
        out.append(x)
        if re.search(r'[.،؛]$', x) and len(out) >= 3:
            break
    isi = ' '.join(out).rstrip('.،؛ ')
    return f'{awalan}: {isi}' if awalan else isi


# ------------------------------------------------------------------ pemecahan bagian
def kalimat(p):
    return [x for x in re.split(r'(?<=[.؟!])\s+', p) if x.strip()]


def pecah(paras):
    """paras: [(pg, teks)] milik satu khuluq -> [[(pg, teks), …], …]"""
    blok = []
    for pg, t in paras:
        if kata(t) > PECAH_PARA:
            buf = ''
            for k in kalimat(t):
                if buf and kata(buf) + kata(k) > TARGET:
                    blok.append((pg, buf.strip())); buf = ''
                buf += ' ' + k
            if buf.strip():
                blok.append((pg, buf.strip()))
        else:
            blok.append((pg, t))
    total = sum(kata(t) for _, t in blok)
    if total <= MAKS:
        return [blok]
    n = max(2, round(total / TARGET))
    sasaran = total / n
    bag, cur, jml = [], [], 0
    for pg, t in blok:
        k = kata(t)
        if (cur and not cur[-1][1].rstrip().endswith((':', '：'))
                and jml + k / 2 > sasaran and len(bag) < n - 1):
            bag.append(cur); cur, jml = [], 0
        cur.append((pg, t)); jml += k
    if cur:
        bag.append(cur)
    # bagian terakhir terlalu pendek -> gabung ke sebelumnya
    if len(bag) > 1 and sum(kata(t) for _, t in bag[-1]) < TARGET * 0.35:
        bag[-2].extend(bag.pop())
    return bag


def rentang(pgs):
    flat = []
    for p in pgs:
        if not p:
            continue
        for x in p.split('–'):
            if x:
                flat.append(x)
    if not flat:
        return ''
    return flat[0] if flat[0] == flat[-1] else f'{flat[0]}–{flat[-1]}'


def main():
    abl = os.path.join(D, 'ablibrary.txt')
    pakai_ocr = '--ocr' in sys.argv or not os.path.exists(abl)
    sumber = 'ocr' if pakai_ocr else 'ablibrary'
    P = baca_ocr(os.path.join(D, 'openiti-ocr.txt')) if pakai_ocr else baca_ablibrary(abl)
    P = [[pg, bersihkan(t), j] for pg, t, j in P if bersihkan(t)]

    BAB = [{'bn': 0, 'ar': 'مُقَدِّمَةُ الْمُؤَلِّفِ', 'id': 'Muqaddimah Pengarang', 'sub': '', 'kh': [{'kn': 0, 'ar': 'مقدمة المؤلف', 'p': []}]}]
    bn_aktif, kh = 0, BAB[0]['kh'][0]
    tunggu_sub = False
    lap = []
    for pg, t, judul in P:
        b = kepala_bab(t)
        if b and b > bn_aktif:
            bn_aktif = b
            w = t.split()
            BAB.append({'bn': b, 'ar': ' '.join(w[:2]), 'id': '', 'sub': ' '.join(w[2:]), 'kh': []})
            tunggu_sub = len(w) <= 2
            continue
        if tunggu_sub and kata(t) <= 12 and re.search(r'جمل', nw(t)):
            BAB[-1]['sub'] = t; tunggu_sub = False
            continue
        tunggu_sub = False
        if awal_khuluq(t) or (bn_aktif > 0 and not BAB[-1]['kh']):
            if bn_aktif == 0:
                bn_aktif = 1
                BAB.append({'bn': 1, 'ar': 'الباب الأول', 'id': '', 'sub': '', 'kh': []})
            kh = {'kn': 0, 'ar': judul_khuluq(t), 'p': []}
            BAB[-1]['kh'].append(kh)
        kh['p'].append((pg, t))

    # nomori khuluq & pecah menjadi unit
    no = 0
    for b in BAB:
        for k in b['kh']:
            if b['bn'] > 0:
                no += 1; k['kn'] = no
            bag = pecah(k.pop('p'))
            n = len(bag)
            k['u'] = []
            for i, isi in enumerate(bag, 1):
                if b['bn'] == 0:
                    uid = f'm{i}'
                else:
                    uid = f'k{no}' + (chr(96 + i) if n > 1 else '')
                mt = '\n'.join(t for _, t in isi)
                u = {'id': uid, 'kn': k['kn'], 'bag': i if n > 1 else 0, 'bagn': n if n > 1 else 0,
                     'mt': mt, 'kata': kata(mt), 'len': len(DIAC.sub('', mt)), 'pg': rentang([p for p, _ in isi])}
                k['u'].append(u)
            lap.append(f"B{b['bn']} K{k['kn']:>3} {sum(u['kata'] for u in k['u']):>5} kata · {n} bagian · hlm {rentang([u['pg'] for u in k['u']])} · {k['ar'][:60]}")

    out = {'SUMBER': sumber, 'BAB': BAB}
    json.dump(out, open(os.path.join(ROOT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    nk = sum(len(b['kh']) for b in BAB if b['bn'] > 0)
    nu = sum(len(k['u']) for b in BAB for k in b['kh'])
    ringkas = [f'SUMBER: {sumber}', f'Bab: {len(BAB) - 1} (+ Muqaddimah) · khuluq: {nk} · unit bahasan: {nu}']
    for b in BAB:
        ringkas.append(f"  Bab {b['bn']}: {len(b['kh']) if b['bn'] else '-'} khuluq · "
                       f"{sum(len(k['u']) for k in b['kh'])} unit · {sum(u['kata'] for k in b['kh'] for u in k['u'])} kata · {b['sub'][:50]}")
    open(os.path.join(D, 'laporan-parse.txt'), 'w', encoding='utf-8').write('\n'.join(ringkas + [''] + lap) + '\n')
    print('\n'.join(ringkas))
    if sumber == 'ocr':
        print('PERINGATAN: kerangka dari OCR (sementara). Jalankan sumber/ambil_ablibrary.py lalu parse ulang sebelum menulis syarah.')


if __name__ == '__main__':
    main()
