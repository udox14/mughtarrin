#!/usr/bin/env python3
"""Gabung data.json + syarah/ -> dist/Tanbihul-Mughtarrin-{1,2}.html, lalu perbarui ringkasan di PROGRES.md.
Dijalankan oleh orkestrator di tahap akhir (atau kapan saja untuk melihat hasil); tidak menghalangi agen penulis.

  python3 build.py            -> bangun semua jilid
  python3 build.py 1          -> bangun Jilid 1 saja
  python3 build.py --cek      -> validasi JSON & HTML tanpa menulis
"""
import copy, datetime, glob, json, os, re, sys
import alat
from cek_mutu import UNIT_FIELDS, BAB_FIELDS, BUKU_FIELDS, PROSA, tag_balance


def jload(f, errors):
    try:
        return json.load(open(f, encoding='utf-8'))
    except Exception as e:
        errors.append(f'{os.path.relpath(f, alat.ROOT)}: JSON rusak ({e})')
        return None


KOREKSI = {}


def merge(J):
    errors, done = [], []
    U = {u['id']: u for b in J['BAB'] for k in b['kh'] for u in k['u']}
    BB = {b['bn']: b for b in J['BAB']}
    BK = jload(alat.P('syarah', 'buku.json'), errors) if os.path.exists(alat.P('syarah', 'buku.json')) else {}
    TK = alat.tokoh()
    global KOREKSI
    KOREKSI = alat.koreksi()
    for d in sorted(glob.glob(alat.P('syarah', '[0-9][0-9][0-9]'))):
        bn = int(os.path.basename(d))
        for f in sorted(glob.glob(os.path.join(d, '*.json'))):
            S = jload(f, errors)
            if S is None:
                continue
            nm = os.path.relpath(f, alat.ROOT)
            if os.path.basename(f) == 'bab.json':
                if bn not in BB:
                    errors.append(f'{nm}: bab {bn} tidak ada'); continue
                for fk in ('intro', 'ks'):
                    if S.get(fk):
                        e = tag_balance(S[fk])
                        if e:
                            errors.append(f'{nm} {fk}: {"; ".join(e)}')
                        BB[bn][fk] = S[fk]
                if S.get('id'):
                    BB[bn]['id'] = S['id']
                continue
            uid = os.path.basename(f)[:-5]
            if uid not in U:
                errors.append(f'{nm}: unit {uid} tidak ada di data.json'); continue
            bad = False
            for fk, v in S.items():
                if fk not in UNIT_FIELDS:
                    errors.append(f'{nm}: field tidak dikenal "{fk}"'); bad = True
                elif fk in PROSA and isinstance(v, str) and tag_balance(v):
                    errors.append(f'{nm} {fk}: {"; ".join(tag_balance(v))}'); bad = True
            if bad:
                continue
            for fk, v in S.items():
                if fk not in ('id', 'catatan'):
                    U[uid][fk] = v
            kx = [[e['salah'], e['benar']] for e in KOREKSI.get(uid, []) if U[uid]['mt'].count(e['salah']) == 1]
            if kx:
                U[uid]['kx'] = kx
            done.append(uid)
    for b in J['BAB']:
        for k in b['kh']:
            if k['u']:
                for salah, benar in k['u'][0].get('kx', []):
                    if salah in k['ar']:
                        k['ar'] = k['ar'].replace(salah, benar, 1)
    return errors, done, BK or {}, TK


# ---------- ayat ----------
def _load_quran():
    f = alat.P('sumber', 'quran.json')
    q = json.load(open(f, encoding='utf-8'))
    return {s['n']: s['lat'] for s in q['surah']}, q['ayat'], q['id']

_QS, _QAR, _QID = _load_quran()

def _clean_qtr(s):
    s = s.replace('`', "'")
    s = re.sub(r'(?<=\S)\s*\d+\)', '', s)
    return re.sub(r'\s{2,}', ' ', s).strip()

def lookup_ayat(ref):
    keys = alat.ayat_ref_parse(ref)
    if not keys:
        return None
    s = int(keys[0].split(':')[0])
    nums = [int(k.split(':')[1]) for k in keys]
    cite = f"QS. {_QS.get(s, s)}: {nums[0]}" + (f"–{nums[-1]}" if len(nums) > 1 else '')
    return [cite, ' '.join(_QAR.get(k, '') for k in keys), _clean_qtr(' '.join(_QID.get(k, '') for k in keys))]

def enrich_ayat(h):
    """Tambahkan terjemah di bawah ayat blok <p class="ayb"> bila penulis belum menuliskannya."""
    if not h or 'class="ayb"' not in h:
        return h
    def rep(m):
        inner = m.group(1)
        if 'ay-tr' in inner:
            return m.group(0)
        refs = re.findall(r'data-r="([^"]+)"', inner)
        res = [lookup_ayat(r) for r in refs]
        res = [r for r in res if r]
        if not res:
            return m.group(0)
        tr = ' '.join(r[2] for r in res); cite = '; '.join(r[0] for r in res)
        return f'<p class="ayb">{inner}<span class="ay-tr">“{tr}” <cite>{cite}</cite></span></p>'
    return re.sub(r'<p class="ayb">(.*?)</p>', rep, h, flags=re.S)


def js(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def slim(b):
    b = copy.deepcopy(b)
    for fk in ('intro', 'ks'):
        if b.get(fk):
            b[fk] = enrich_ayat(b[fk])
    for k in b['kh']:
        for u in k['u']:
            for x in ('len', 'kata'):
                u.pop(x, None)
            if u.get('pt'):
                u.pop('mt', None)
            for fk in PROSA:
                if u.get(fk):
                    u[fk] = enrich_ayat(u[fk])
    return b


def render(sub, BK, TK, nama):
    tpl = open(alat.P('template.html'), encoding='utf-8').read()
    css = open(alat.P('style.css'), encoding='utf-8').read()
    babs = [slim(b) for b in sub]
    bk = {k: enrich_ayat(v) for k, v in BK.items() if k != 'catatan'}
    payload = js(babs) + js(bk)
    used_t = set(re.findall(r'data-t=\\?"([^"\\]+)', payload))
    used_a = sorted(set(re.findall(r'data-r=\\?"([^"\\]+)', payload)))
    ay = {r: lookup_ayat(r) for r in used_a if lookup_ayat(r)}
    out = (tpl.replace('{{STYLE}}', css).replace('{{BAB}}', js(babs)).replace('{{BUKU}}', js(bk))
           .replace('{{TOKOH}}', js({k: v for k, v in TK.items() if k in used_t})).replace('{{AYAT}}', js(ay)))
    if nama:
        out = out.replace('<title>Tanbihul Mughtarrin</title>', f'<title>Tanbihul Mughtarrin · {nama}</title>', 1)
        out = out.replace('<p class="brand-lat">Tanbihul Mughtarrin</p>', f'<p class="brand-lat">Tanbihul Mughtarrin · {nama}</p>', 1)
    return out


def status_agen():
    """Gabungkan status/*.json (ditulis tiap agen untuk dirinya sendiri) -> ringkasan."""
    out = []
    for f in sorted(glob.glob(alat.P('status', '*.json'))):
        try:
            S = json.load(open(f, encoding='utf-8'))
        except Exception:
            out.append(f'- `{os.path.basename(f)}`: JSON rusak'); continue
        out.append(f"- `{os.path.basename(f)[:-5]}`: {len(S.get('selesai', []))} unit selesai"
                   + (f" · catatan: {S['catatan'][:160]}" if S.get('catatan') else ''))
    return out


def update_progres(J, done):
    f = alat.P('PROGRES.md')
    if not os.path.exists(f):
        return
    t = open(f, encoding='utf-8').read()
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).strftime('%Y-%m-%d %H:%M WIB')
    D = set(done)
    baris = []
    for b in J['BAB']:
        ids = [u['id'] for k in b['kh'] for u in k['u']]
        baris.append(f"- Bab {b['bn']}: {sum(1 for x in ids if x in D)} / {len(ids)} unit"
                     + (' · bab.json ✓' if os.path.exists(alat.P('syarah', f"{b['bn']:03d}", 'bab.json')) else ''))
    tot = sum(len(k['u']) for b in J['BAB'] for k in b['kh'])
    blok = (f'<!-- OTOMATIS:MULAI -->\n_Diperbarui build.py, {now} · sumber: {J.get("SUMBER")}_\n\n'
            f'- **Total: {len(D)} / {tot} unit** · buku.json: {"✓" if os.path.exists(alat.P("syarah", "buku.json")) else "belum"} · '
            f'tokoh: {len(alat.tokoh())}\n' + '\n'.join(baris) + '\n\nStatus per agen:\n' + ('\n'.join(status_agen()) or '- (belum ada)')
            + '\n<!-- OTOMATIS:SELESAI -->')
    t = re.sub(r'<!-- OTOMATIS:MULAI -->.*?<!-- OTOMATIS:SELESAI -->', lambda m: blok, t, flags=re.S)
    open(f, 'w', encoding='utf-8').write(t)


def main():
    cek = '--cek' in sys.argv
    only = [int(x) for x in sys.argv[1:] if x.isdigit()]
    J = json.load(open(alat.P('data.json'), encoding='utf-8'))
    errors, done, BK, TK = merge(J)
    for e in errors:
        print('GALAT', e)
    print(f'Unit bersyarah: {len(done)}')
    if errors:
        print('Build dibatalkan: perbaiki galat di atas.'); sys.exit(1)
    if cek:
        print('Cek OK.'); return
    os.makedirs(alat.P('dist'), exist_ok=True)
    for i, j in enumerate(alat.jilid(), 1):
        if only and i not in only:
            continue
        sub = [b for b in J['BAB'] if j['dari'] <= b['bn'] <= j['sampai']]
        html = render(sub, BK if i == 1 else {}, TK, j['nama'])
        open(alat.P('dist', j['file']), 'w', encoding='utf-8').write(html)
        mb = len(html.encode('utf-8')) / 1e6
        print(f"Tulis dist/{j['file']}  {mb:.2f} MB" + ('  <-- MENDEKATI 10 MB' if mb > 9 else ''))
    update_progres(J, done)


if __name__ == '__main__':
    main()
