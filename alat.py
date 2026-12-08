#!/usr/bin/env python3
"""Pustaka bersama proyek Tanbihul Mughtarrin (ambil.py, cari.py, cek_mutu.py, build.py, audit.py). Tidak dijalankan langsung."""
import difflib, glob, json, os, re
try:
    import sys; sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

ROOT = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ROOT, *a)

# ------------------------------------------------------------------ kerangka
_J = None
def data():
    global _J
    if _J is None:
        _J = json.load(open(P('data.json'), encoding='utf-8'))
    return _J

def sumber():
    return data().get('SUMBER', '?')

def bab():
    return data()['BAB']

def khuluq_list():
    """[(bab, khuluq)] urut kitab (Muqaddimah = khuluq 0)."""
    return [(b, k) for b in bab() for k in b['kh']]

def khuluq(kn):
    for b, k in khuluq_list():
        if k['kn'] == kn:
            return b, k
    return None, None

def units():
    """{uid: (bab, khuluq, unit)}"""
    return {u['id']: (b, k, u) for b, k in khuluq_list() for u in k['u']}

def order():
    return [u['id'] for b, k in khuluq_list() for u in k['u']]

def berkas(uid):
    U = units()
    b = U[uid][0]
    return P('syarah', f"{b['bn']:03d}", f'{uid}.json')

def jilid():
    return json.load(open(P('jilid.json'), encoding='utf-8'))

def label(u):
    if u['kn'] == 0:
        return f"Muqaddimah · bagian {u['id'][1:]}"
    s = f"Khuluq {u['kn']}"
    if u.get('bagn'):
        s += f" (bagian {u['bag']}/{u['bagn']})"
    return s

def plain(h):
    h = re.sub(r'</p>\s*<p[^>]*>', '\n', h or '')
    return re.sub(r'<[^>]+>', '', h).strip()

def text_len(h):
    return len(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h or '')).strip())

# ------------------------------------------------------------------ normalisasi Arab
DIAC = re.compile(r'[ؐ-ًؚ-ٰٟۖ-ۭـ]')
WORD = re.compile(r'[ء-يٱً-ٰٟۖ-ۭـ]+')
HURUF = re.compile(r'[ء-يٱ]')

def nw(w, alif=True):
    w = DIAC.sub('', w)
    w = re.sub('[أإآٱ]', 'ا', w)
    w = w.replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي').replace('ء', '')
    w = re.sub(r'[^ء-ي]', '', w)
    if not alif:
        w = w.replace('ا', '').replace('و', '').replace('ي', '')
    return w

def words(t, alif=True):
    return [x for x in (nw(m, alif) for m in WORD.findall(t or '')) if x]

def tanpa_harakat(t):
    """Teks tanpa tag, harakat, tatwil; spasi dirapikan. Dipakai membandingkan matan agar huruf tidak berubah."""
    t = re.sub(r'<[^>]+>', ' ', t or '')
    t = DIAC.sub('', t)
    t = t.replace('‏', '').replace('‎', '')
    return re.sub(r'\s+', ' ', t).strip()

def kepadatan_harakat(t):
    t = re.sub(r'<[^>]+>', '', t or '')
    h = len(HURUF.findall(t))
    return (len(DIAC.findall(t)) / h) if h else 0.0

# ------------------------------------------------------------------ Al-Qur'an (sumber/quran.json)
_Q = None
def quran():
    global _Q
    if _Q is None:
        _Q = json.load(open(P('sumber', 'quran.json'), encoding='utf-8'))
        _Q['_w'] = {k: words(v, False) for k, v in _Q['ayat'].items()}
    return _Q

def surah_name(s):
    return quran()['surah'][int(s) - 1]['lat']

def ayat_ref_parse(r):
    m = re.fullmatch(r'(\d{1,3}):(\d{1,3})(?:-(\d{1,3}))?', (r or '').strip())
    if not m:
        return []
    s, a, b = int(m.group(1)), int(m.group(2)), int(m.group(3) or m.group(2))
    return [f'{s}:{i}' for i in range(a, b + 1)]

def ayat_match(text, ref):
    keys = ayat_ref_parse(ref)
    if not keys or not all(k in quran()['ayat'] for k in keys):
        return -1
    src = [w for k in keys for w in quran()['_w'][k]]
    qw = words(text, False)
    if not qw:
        return 0
    sm = difflib.SequenceMatcher(None, qw, src, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(qw)

def cari_ayat(text, n=5):
    Q = quran(); qw = words(text, False)
    if len(qw) < 2:
        return []
    first = qw[:3]
    res = []
    for k, aw in Q['_w'].items():
        if not any(w in aw for w in first):
            continue
        sm = difflib.SequenceMatcher(None, qw, aw, autojunk=False)
        r = sum(b.size for b in sm.get_matching_blocks()) / len(qw)
        if r >= 0.6:
            res.append((r, k))
    res.sort(key=lambda x: (-x[0], [int(z) for z in x[1].split(':')]))
    return res[:n]

# ------------------------------------------------------------------ tokoh
def tokoh(tambahan=True):
    f = P('syarah', 'tokoh.json')
    T = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    if tambahan:
        for g in sorted(glob.glob(P('syarah', 'tokoh-tambahan', '*.json'))):
            try:
                for k, v in json.load(open(g, encoding='utf-8')).items():
                    T.setdefault(k, v)
            except Exception:
                pass
    return T

_W = None
def tokoh_warisan():
    """Data tokoh proyek Ghafilin (ringkas) sebagai bahan awal, bukan untuk dipakai langsung."""
    global _W
    if _W is None:
        f = P('sumber', 'tokoh-warisan.json')
        _W = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    return _W


# ------------------------------------------------------------------ koreksi salah cetak (sumber/koreksi/*.json)
def koreksi():
    """{uid: [ {salah, benar, alasan, _f}, ... ]} dari semua berkas sumber/koreksi/*.json (tiap agen punya berkas sendiri)."""
    K = {}
    for f in sorted(glob.glob(P('sumber', 'koreksi', '*.json'))):
        try:
            for e in json.load(open(f, encoding='utf-8')):
                e = dict(e); e['_f'] = os.path.basename(f)
                K.setdefault(e.get('id'), []).append(e)
        except Exception:
            pass
    return K

def mt_benar(u, K=None):
    """Matan unit setelah koreksi salah cetak diterapkan (data.json sendiri tidak pernah diubah)."""
    K = koreksi() if K is None else K
    t = u['mt']
    for e in K.get(u['id'], []):
        if e.get('salah') and t.count(e['salah']) == 1:
            t = t.replace(e['salah'], e.get('benar', ''))
    return t
