#!/usr/bin/env python3
"""Gerbang mutu Tanbihul Mughtarrin (target: TOTAL ISSUES: 0). Dijalankan SENDIRI oleh agen penulis
setiap selesai satu unit — tidak perlu menunggu siapa pun.

  python3 cek_mutu.py k12b            -> satu unit
  python3 cek_mutu.py k12             -> seluruh bagian khuluq 12 (+ kuota SVG khuluq, anti-boilerplate)
  python3 cek_mutu.py m1              -> Muqaddimah bagian 1
  python3 cek_mutu.py bab 2           -> syarah/002/bab.json
  python3 cek_mutu.py buku            -> syarah/buku.json
  python3 cek_mutu.py tokoh           -> mutu entri syarah/tokoh.json + tokoh-tambahan/
  python3 cek_mutu.py --paket 1 3     -> semua unit paket 3 Jilid 1 (yang sudah ditulis; --lengkap = yang belum ada juga dihitung)
  python3 cek_mutu.py --jilid 1       -> seluruh Jilid 1, lengkap (dipakai di tahap akhir)
  python3 cek_mutu.py --semua         -> seluruh kitab, lengkap
"""
import glob, html.parser, json, os, re, sys
import alat

# ------------------------------------------------------------------ ambang (hanya diubah atas izin Udox)
# Ambang mengikuti panjang matan unit (L = jumlah huruf Arab tanpa harakat), bukan tier.
def clamp(x, a, b):
    return max(a, min(b, int(x)))

def AMBANG(L):
    return dict(
        mf=clamp(L / 350, 3, 8), mf_max=16,
        ik=450,
        ex=clamp(1.4 * L, 1000, 5500), h4=2 + (L > 1800) + (L > 2600),
        cz=clamp(0.35 * L, 350, 1500),
        am=350,
        kr_hadits=300, kr_karamah=250,
        mh=4,
        harakat=0.60,       # rasio harakat per huruf pada field pt[].ar (harakat lengkap ≈ 0,75–0,95)
        tr=1.0,             # panjang terjemah ≥ 1,0 × panjang matan Arab (huruf)
        pt_maks=70,         # kata Arab maksimal per potongan
    )

SVG_PER_KHULUQ = 1

HADITS = re.compile(r'الحديث|في الخبر|فى الخبر|قال رسول الله|قال النبي|قال النبى|أن رسول الله|أن النبي|أن النبى|عن النبي|عن النبى|عن رسول الله|كان رسول الله|كان النبي|كان النبى|وسلم قال|وسلم يقول|ﷺ قال|ﷺ يقول')
KARAMAH = re.compile(r'كرامة|كرامات|الكشف|مكاشف|في الهواء|فى الهواء|على الماء|الخضر|في المنام|فى المنام|رأيت في النوم|الفناء|الشطح|القطب|الأبدال|الابدال|ابن العربي|ابن عربي|محيي الدين|محى الدين')
DERAJAT_KATA = re.compile(r"shahih|hasan|dha'if|lemah|palsu|maudhu'|tidak ditemukan|tidak berasal|tanpa asal|tidak ada asalnya|munkar|mauquf|mursal", re.I)

JARGON_BARAT = re.compile(
    r'\b(epistemolog\w*|ontolog\w*|eksistensial\w*|pedagogi\w*|retorik\w*|retoris|dialektis|hermeneutik\w*|'
    r'diskursus|paradigma|konstruksi sosial|fenomenolog\w*|hegemoni|normativitas|historisitas|spiritualitas)\b', re.I)
INTERNAL_WORD = re.compile(r'\b(unit\s+ini|unit\s+[km]\d+|halaman\s+ini|di\s+halaman\s+(?:ini|lain|berikut)|tier\s+[ABC]|'
                           r'field\s+\w+|\b[km]\d+[a-z]?\b(?=\s|[.,;:)]))', re.I)

KATALOG_SVG = {
    'pohon', 'sungai', 'timeline', 'peta', 'spektrum', 'timbangan', 'perisai', 'cermin', 'kosmos', 'lingkaran',
    'radial', 'venn', 'tangga', 'piramida', 'gunung', 'jembatan', 'siklus', 'gelombang', 'naskah', 'simpul',
    'matriks', 'kartu', 'alur',
}
SV_CLASSES = {
    'sv-box', 'sv-acc', 'sv-q', 'sv-gold', 'sv-bad', 'sv-bg',
    'sv-acc-2', 'sv-gold-2', 'sv-q-2', 'sv-bad-2',
    'sv-acc-f', 'sv-gold-f', 'sv-q-f', 'sv-bad-f', 'sv-ink-f', 'sv-on',
    'sv-ln', 'sv-ln-acc', 'sv-ln-gold', 'sv-ln-q', 'sv-ln-bad',
    'sv-tk', 'sv-tp', 'sv-dash', 'sv-dot', 'sv-rd', 'sv-ns', 'sv-o3', 'sv-o6',
    'sv-arw', 'sv-arw-acc', 'sv-arw-gold',
    'sv-st-acc', 'sv-st-gold', 'sv-st-q', 'sv-st-bad', 'sv-st-bg', 'sv-st-soft', 'sv-st-0', 'sv-st-5',
    'sv-t', 'sv-s', 'sv-n', 'sv-h', 'sv-big', 'sv-lb', 'sv-cn', 'sv-sub', 'sv-ar', 'sv-ar-s',
    'sv-b', 'sv-i', 'sv-mid', 'sv-end',
    'sv-acc-t', 'sv-q-t', 'sv-gold-t', 'sv-bad-t',
}
SV_KUAT = {'sv-acc-f', 'sv-gold-f', 'sv-q-f', 'sv-bad-f', 'sv-acc-2', 'sv-gold-2', 'sv-q-2', 'sv-bad-2',
           'sv-ln-acc', 'sv-ln-gold', 'sv-ln-q', 'sv-ln-bad'}

VOID_TAGS = {'br', 'hr', 'img', 'input', 'meta', 'link', 'path', 'circle', 'ellipse', 'rect', 'line', 'polygon', 'polyline', 'col', 'source', 'stop', 'use'}

UNIT_FIELDS = {'id', 'title', 'pt', 'mf', 'mfn', 'ik', 'ex', 'cz', 'am', 'kr', 'nt', 'mh', 'catatan'}
PROSA = ('ik', 'mf', 'ex', 'cz', 'am', 'kr', 'nt', 'mh')
BAB_FIELDS = {'bn', 'id', 'intro', 'ks', 'catatan'}
BUKU_FIELDS = {'pengantar', 'biografi', 'metode', 'istilah', 'peta', 'catatan'}
BUKU_MIN = {'pengantar': 1000, 'biografi': 1800, 'metode': 1400, 'istilah': 1400, 'peta': 400}


class TagChecker(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(); self.stack = []; self.errs = []
    def handle_starttag(self, tag, attrs):
        if tag not in VOID_TAGS:
            self.stack.append(tag)
    def handle_endtag(self, tag):
        if tag in VOID_TAGS:
            return
        if not self.stack:
            self.errs.append(f'tag tutup berlebih </{tag}>')
        elif self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.errs.append(f'tag tidak seimbang: harap </{self.stack[-1]}>, dapat </{tag}>')
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                if self.stack:
                    self.stack.pop()
    def done(self):
        return self.errs + [f'tag <{t}> tidak ditutup' for t in reversed(self.stack)]


def tag_balance(h):
    p = TagChecker()
    try:
        p.feed(h or '')
    except Exception as e:
        return [f'HTML rusak: {e}']
    return p.done()


def check_svgs(h, issues, prefix):
    """SVG opsional. Pemeriksaan STATIS saja di sini (cepat). Uji render (cek_svg.py) hanya di audit akhir."""
    bentuk = []
    for fm in re.finditer(r'<figure\b([^>]*)>(.*?)</figure>', h or '', re.S):
        if '<svg' not in fm.group(2):
            continue
        if 'class="viz"' not in fm.group(1):
            issues.append(f'{prefix} [SVG] wadah wajib <figure class="viz">')
        if not re.search(r'<p class="vt">[^<]{6,}</p>', fm.group(2)):
            issues.append(f'{prefix} [SVG] wajib judul <p class="vt">…</p>')
        if not re.search(r'<figcaption>[^<]{40,}', fm.group(2)):
            issues.append(f'{prefix} [SVG] wajib <figcaption> ≥ 40 huruf')
    if h and '<svg' in h and not re.search(r'<figure\b[^>]*class="viz"', h):
        issues.append(f'{prefix} [SVG] SVG harus dibungkus <figure class="viz">')
    for m in re.finditer(r'<svg\b([^>]*)>(.*?)</svg>', h or '', re.S | re.I):
        attrs, body = m.group(1), m.group(2)
        mb = re.search(r'data-bentuk="([^"]+)"', attrs)
        b = mb.group(1) if mb else ''
        if not mb:
            issues.append(f'{prefix} [SVG] wajib data-bentuk="…" dari katalog SVG.md')
        elif b not in KATALOG_SVG:
            issues.append(f'{prefix} [SVG] data-bentuk="{b}" tidak ada di katalog')
        bentuk.append(b)
        vb = re.search(r'viewBox="0 0 (\d+(?:\.\d+)?) (\d+(?:\.\d+)?)"', attrs)
        if not vb or not (640 <= float(vb.group(1)) <= 760) or not (160 <= float(vb.group(2)) <= 560):
            issues.append(f'{prefix} [SVG] viewBox wajib "0 0 W H", W 640–760, H 160–560')
        if 'role="img"' not in attrs or 'aria-label="' not in attrs:
            issues.append(f'{prefix} [SVG] wajib role="img" dan aria-label')
        if re.search(r'#[0-9a-fA-F]{3,6}\b', attrs + body):
            issues.append(f'{prefix} [SVG] dilarang warna #hex')
        if re.search(r'\b(?:fill|stroke|stop-color|color)="(?!none"|url\()[^"]+"', body):
            issues.append(f'{prefix} [SVG] dilarang atribut warna langsung; pakai kelas sv-*')
        if re.search(r'\sstyle="', attrs + body):
            issues.append(f'{prefix} [SVG] dilarang style="…"')
        if re.search(r'font-size="(?:[0-9](?:\.\d+)?|10(?:\.\d+)?)"', body):
            issues.append(f'{prefix} [SVG] font-size < 11 dilarang')
        if re.search(r'<(?:image|foreignObject|script)\b', body):
            issues.append(f'{prefix} [SVG] dilarang <image>/<foreignObject>/<script>')
        if re.search(r'<text[^>]*>[^<]*ﷺ', body):
            issues.append(f'{prefix} [SVG] jangan tulis ﷺ di dalam SVG')
        kelas = {c for cm in re.finditer(r'class="([^"]+)"', body) for c in cm.group(1).split()}
        for c in sorted(kelas - SV_CLASSES):
            issues.append(f'{prefix} [SVG] kelas tidak resmi "{c}"')
        if not (kelas & SV_KUAT) and 'url(#' not in body:
            issues.append(f'{prefix} [SVG] terlalu kusam: pakai minimal satu warna kuat (lihat SVG.md)')
        rects = len(re.findall(r'<rect\b', body)); curves = len(re.findall(r'<(?:circle|ellipse|path|polygon)\b', body))
        if curves == 0:
            issues.append(f'{prefix} [SVG] minimal 1 circle/ellipse/path/polygon')
        if b not in ('matriks', 'kartu') and rects >= 4 and rects / max(1, rects + curves) >= 0.6:
            issues.append(f'{prefix} [SVG] terlalu monoton (kotak ≥ 60%)')
        if len(re.findall(r'<text\b', body)) > 34:
            issues.append(f'{prefix} [SVG] terlalu padat (> 34 teks)')
        for idm in re.finditer(r'\bid="([^"]+)"', body):
            if not re.fullmatch(r'[a-z0-9]+-[a-z0-9-]+', idm.group(1)):
                issues.append(f'{prefix} [SVG] id "{idm.group(1)}" wajib berawalan unik, mis. "k12b-g"')
    return bentuk


def check_ayat(h, issues, prefix):
    for m in re.finditer(r'<span\s+class="ay"\s+data-r="([^"]+)"[^>]*>(.*?)</span>', h or '', re.S):
        ref, txt = m.group(1), re.sub(r'<[^>]+>', '', m.group(2))
        r = alat.ayat_match(txt, ref)
        if r < 0:
            issues.append(f'{prefix} [AYAT] rujukan tidak sah: {ref}')
        elif r < 0.90:
            issues.append(f'{prefix} [AYAT] teks QS. {ref} hanya cocok {r:.2f} (salin dari cari.py ayat {ref})')
        if len(alat.words(txt)) >= 5 and '<p class="ayb">' not in h[max(0, m.start() - 40):m.start()]:
            issues.append(f'{prefix} [AYAT] ayat QS. {ref} ≥ 5 kata wajib dalam <p class="ayb">')


def check_tokoh_entri(k, v):
    e = []
    if not isinstance(v, dict):
        return [f'tokoh "{k}": format salah']
    if not v.get('ar') or not alat.DIAC.search(v.get('ar', '')):
        e.append(f'tokoh "{k}": "ar" (nama Arab berharakat) wajib')
    if not v.get('w'):
        e.append(f'tokoh "{k}": "w" (wafat/masa hidup) wajib, mis. "w. 187 H" atau "abad 10 H"')
    if alat.text_len(v.get('ket', '')) < 350:
        e.append(f'tokoh "{k}": "ket" minimal 350 huruf (dapat {alat.text_len(v.get("ket", ""))}) — jangan terlalu singkat')
    if alat.text_len(v.get('kt', '')) < 40:
        e.append(f'tokoh "{k}": "kt" (ciri khas / kata hikmah masyhur, terjemah Indonesia) minimal 40 huruf')
    for x in v:
        if x not in ('ar', 'w', 'ket', 'kt'):
            e.append(f'tokoh "{k}": field tidak dikenal "{x}"')
    return e


def check_prosa(h, issues, prefix, T):
    if not h:
        return
    for e in tag_balance(h):
        issues.append(f'{prefix} [HTML] {e}')
    if re.search(r'<a\s+href="#', h):
        issues.append(f'{prefix} [LARANGAN] jangan pakai <a href="#…">')
    plain = re.sub(r'<[^>]+>', ' ', h)
    m = JARGON_BARAT.search(plain)
    if m:
        issues.append(f'{prefix} [GAYA] jargon akademis Barat: "{m.group(0)}"')
    m = INTERNAL_WORD.search(plain)
    if m:
        issues.append(f'{prefix} [GAYA] istilah internal terbawa ke pembaca: "{m.group(0)}" (pakai "bahasan ini", "khuluq ke-12")')
    if re.search(r'\btobat\b', plain, re.I):
        issues.append(f'{prefix} [EJAAN] tulis "taubat"')
    if re.search(r"\bAl-?Quran\b|\bAlqur'an\b", plain):
        issues.append(f"{prefix} [EJAAN] tulis \"Al-Qur'an\"")
    for tm in re.finditer(r'<b\s+class="tkh"\s+data-t="([^"]+)"', h):
        if tm.group(1) not in T:
            issues.append(f'{prefix} [TOKOH] kunci "{tm.group(1)}" belum ada di tokoh.json / tokoh-tambahan/')
    check_ayat(h, issues, prefix)


def check_pt(S, u, issues, uid, A):
    pt = S.get('pt')
    if not isinstance(pt, list) or not pt:
        issues.append(f'{uid}.pt: wajib daftar potongan [{{"ar": …, "id": …}}, …]')
        return
    ar_all, id_len = [], 0
    for i, x in enumerate(pt, 1):
        if not isinstance(x, dict) or set(x) - {'ar', 'id'} or not x.get('ar') or not x.get('id'):
            issues.append(f'{uid}.pt[{i}]: tiap potongan wajib {{"ar": "…", "id": "…"}} dan keduanya terisi'); continue
        for e in tag_balance(x['ar']) + tag_balance(x['id']):
            issues.append(f'{uid}.pt[{i}] [HTML] {e}')
        if re.search(r'<(?!/?(?:span|b)\b)', x['ar']):
            issues.append(f'{uid}.pt[{i}].ar: hanya boleh tag <span class="hd"> (sabda Nabi) / <span class="qw"> (kalam tokoh)')
        kd = len(alat.words(x['ar']))
        if kd > A['pt_maks']:
            issues.append(f'{uid}.pt[{i}].ar: {kd} kata > {A["pt_maks"]}; pecah jadi potongan lebih pendek')
        if alat.kepadatan_harakat(x['ar']) < A['harakat'] and len(alat.HURUF.findall(x['ar'])) >= 8:
            issues.append(f'{uid}.pt[{i}].ar: harakat belum lengkap (rasio {alat.kepadatan_harakat(x["ar"]):.2f} < {A["harakat"]})')
        for tm in re.finditer(r'data-t="([^"]+)"', x['ar']):
            if tm.group(1) not in alat.tokoh():
                issues.append(f'{uid}.pt[{i}].ar [TOKOH] kunci "{tm.group(1)}" belum ada di tokoh.json / tokoh-tambahan/')
        ar_all.append(x['ar'])
        id_len += alat.text_len(x['id'])
        check_prosa(x['id'], issues, f'{uid}.pt[{i}].id', alat.tokoh())
    asli = alat.tanpa_harakat(alat.mt_benar(u))
    baru = alat.tanpa_harakat(' '.join(ar_all))
    if asli != baru:
        a, b = asli.split(), baru.split()
        j = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
        issues.append(f'{uid}.pt [MATAN] gabungan potongan ≠ matan (setelah koreksi sumber/koreksi/) — huruf/tanda baca berubah, terpotong, atau dobel. '
                      f'Beda mulai kata ke-{j + 1}: asli «{" ".join(a[j:j + 6])}» · tulisan «{" ".join(b[j:j + 6])}»')
    if id_len < A['tr'] * len(asli):
        issues.append(f'{uid}.pt: terjemah terlalu pendek ({id_len} huruf < {A["tr"]:.1f} × {len(asli)} huruf matan); terjemahkan utuh')


def check_koreksi(uid, u, issues):
    """Koreksi salah cetak hanya untuk kesalahan yang JELAS (huruf hilang/tertukar, kata tergabung/terpisah)."""
    for e in alat.koreksi().get(uid, []):
        p = f'{uid} [KOREKSI {e["_f"]}]'
        if set(e) - {'id', 'salah', 'benar', 'alasan', '_f'}:
            issues.append(f'{p} field hanya id, salah, benar, alasan')
        s, b = e.get('salah', ''), e.get('benar', '')
        if not s or not b or s == b:
            issues.append(f'{p} "salah" dan "benar" wajib diisi dan berbeda'); continue
        n = u['mt'].count(s)
        if n != 1:
            issues.append(f'{p} "{s}" muncul {n}× di matan; tambahkan kata sekitarnya agar unik'); continue
        if alat.DIAC.search(s + b):
            issues.append(f'{p} tulis tanpa harakat')
        a1, b1 = alat.tanpa_harakat(s), alat.tanpa_harakat(b)
        beda = sum(1 for x in __import__('difflib').ndiff(a1, b1) if x[0] in '+-')
        if beda > 4:
            issues.append(f'{p} perubahan terlalu besar ({beda} huruf) — koreksi hanya untuk salah cetak yang jelas')
        if alat.text_len(e.get('alasan', '')) < 15:
            issues.append(f'{p} "alasan" wajib (≥ 15 huruf), mis. "huruf ha hilang; maknanya \'aku benci\'"')


def svg_count(S):
    return sum(len(re.findall(r'<svg\b', S.get(f, '') or '')) for f in PROSA)


def check_unit(uid, T):
    issues = []
    U = alat.units()
    if uid not in U:
        return [f'{uid}: tidak ada di data.json'], 0
    b, k, u = U[uid]
    f = alat.berkas(uid)
    if not os.path.exists(f):
        return [f'{uid}: berkas {os.path.relpath(f, alat.ROOT)} belum ada'], 0
    try:
        S = json.load(open(f, encoding='utf-8'))
    except Exception as e:
        return [f'{uid}: JSON rusak ({e})'], 0
    A = AMBANG(u['len'])
    muq = k['kn'] == 0
    pertama = u['bag'] in (0, 1)
    terakhir = u['bag'] == u['bagn']

    for fk in S:
        if fk not in UNIT_FIELDS:
            issues.append(f'{uid}: field tidak dikenal "{fk}"')
    if S.get('id') != uid:
        issues.append(f'{uid}: "id" harus "{uid}"')
    if not S.get('title') or not (2 <= len(S['title'].split()) <= 10):
        issues.append(f'{uid}: title wajib 2–10 kata')
    check_koreksi(uid, u, issues)
    check_pt(S, u, issues, uid, A)
    for fk in PROSA:
        if S.get(fk):
            check_prosa(S[fk], issues, f'{uid}.{fk}', T)
            check_svgs(S[fk], issues, f'{uid}.{fk}')

    # Kosakata
    mf = S.get('mf', '')
    if mf:
        if re.search(r'<t(?:head|body)\b', mf, re.I):
            issues.append(f'{uid}.mf: dilarang <thead>/<tbody>')
        if not re.match(r'^<table><tr><th>Lafaz</th><th>Arti</th><th>Keterangan</th></tr>', mf.strip()):
            issues.append(f'{uid}.mf: header harus persis <table><tr><th>Lafaz</th><th>Arti</th><th>Keterangan</th></tr>')
        rows = len(re.findall(r'<tr><td>', mf))
        if rows < A['mf']:
            issues.append(f'{uid}.mf: minimal {A["mf"]} baris (dapat {rows})')
        if rows > A['mf_max']:
            issues.append(f'{uid}.mf: maksimal {A["mf_max"]} baris (dapat {rows})')
        if S.get('mfn') != rows:
            issues.append(f'{uid}.mfn: harus {rows}')
    else:
        issues.append(f'{uid}.mf: tabel kosakata wajib')

    # Inti khuluq (bagian pertama)
    if not muq and pertama and alat.text_len(S.get('ik', '')) < A['ik']:
        issues.append(f'{uid}.ik: bagian pertama khuluq wajib Inti Khuluq ≥ {A["ik"]} huruf (dapat {alat.text_len(S.get("ik", ""))})')
    if not pertama and S.get('ik'):
        issues.append(f'{uid}.ik: Inti Khuluq hanya di bagian pertama')

    # Penjelasan
    ex = S.get('ex', '')
    if alat.text_len(ex) < A['ex']:
        issues.append(f'{uid}.ex: minimal {A["ex"]} huruf (dapat {alat.text_len(ex)})')
    if len(re.findall(r'<h4>\s*\d+\.', ex)) < A['h4']:
        issues.append(f'{uid}.ex: minimal {A["h4"]} subjudul <h4>N. …</h4>')

    if not muq:
        if alat.text_len(S.get('cz', '')) < A['cz']:
            issues.append(f'{uid}.cz: Cermin Zaman minimal {A["cz"]} huruf (dapat {alat.text_len(S.get("cz", ""))})')
        am = S.get('am', '')
        if alat.text_len(am) < A['am']:
            issues.append(f'{uid}.am: Cara Mengamalkan minimal {A["am"]} huruf (dapat {alat.text_len(am)})')
        if am and not re.search(r'class="(?:langkah|kasus|cards)"', am):
            issues.append(f'{uid}.am: wajib memuat <ol class="langkah">, .kasus, atau .cards')

    # Catatan kritis: wajib bila matan memuat hadits / kisah karamah / istilah rawan
    asli = alat.tanpa_harakat(u['mt'])
    kr = S.get('kr', '')
    if HADITS.search(asli):
        if alat.text_len(kr) < A['kr_hadits']:
            issues.append(f'{uid}.kr: matan memuat hadits → Catatan Kritis ≥ {A["kr_hadits"]} huruf tentang derajatnya (dapat {alat.text_len(kr)})')
        elif not DERAJAT_KATA.search(re.sub(r'<[^>]+>', ' ', kr)):
            issues.append(f'{uid}.kr: sebutkan derajat hadits yang dikutip (shahih/hasan/dha\'if/palsu/tidak ditemukan …)')
    elif KARAMAH.search(asli) and alat.text_len(kr) < A['kr_karamah']:
        issues.append(f'{uid}.kr: matan memuat kisah karamah/istilah rawan → Catatan Kritis ≥ {A["kr_karamah"]} huruf')

    # Penutup khuluq: miskonsepsi & muhasabah di bagian terakhir
    nt, mh = S.get('nt', ''), S.get('mh', '')
    if not muq and terakhir:
        if not nt:
            issues.append(f'{uid}.nt: bagian terakhir khuluq wajib Miskonsepsi')
        n_li = len(re.findall(r'<li\b', mh))
        if '<ul class="mhs">' not in mh or n_li < A['mh']:
            issues.append(f'{uid}.mh: bagian terakhir khuluq wajib Muhasabah <ul class="mhs"> ≥ {A["mh"]} butir (dapat {n_li})')
    if nt and ('class="nb nb-k"' not in nt or 'class="kr"' not in nt):
        issues.append(f'{uid}.nt: format <section class="nb nb-k"> berisi .kr (Keliru / Yang benar)')
    if mh and not terakhir:
        issues.append(f'{uid}.mh: Muhasabah hanya di bagian terakhir khuluq')
    return issues, svg_count(S)


def check_khuluq(kn, T, lengkap=True):
    b, k = alat.khuluq(kn)
    if not k:
        return [f'khuluq {kn} tidak ada']
    issues, nsvg, seen = [], 0, {}
    for u in k['u']:
        if not lengkap and not os.path.exists(alat.berkas(u['id'])):
            continue
        ui, n = check_unit(u['id'], T)
        issues += ui; nsvg += n
        if os.path.exists(alat.berkas(u['id'])):
            try:
                S = json.load(open(alat.berkas(u['id']), encoding='utf-8'))
            except Exception:
                continue
            for fk in ('ex', 'cz', 'am', 'kr'):
                for pm in re.findall(r'<p>(.*?)</p>', S.get(fk, ''), re.S):
                    sig = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', pm)).strip().lower()
                    if len(sig) >= 140:
                        if sig in seen and seen[sig] != u['id']:
                            issues.append(f'{u["id"]}.{fk} [BOILERPLATE] paragraf identik dengan {seen[sig]}')
                        seen.setdefault(sig, u['id'])
    if kn and nsvg > SVG_PER_KHULUQ:
        issues.append(f'khuluq {kn} [SVG KUOTA] {nsvg} SVG > {SVG_PER_KHULUQ} per khuluq; pertahankan yang paling menjelaskan')
    return issues


def check_bab(bn, T):
    f = alat.P('syarah', f'{bn:03d}', 'bab.json')
    if not os.path.exists(f):
        return [f'Bab {bn}: {os.path.relpath(f, alat.ROOT)} belum ada']
    try:
        S = json.load(open(f, encoding='utf-8'))
    except Exception as e:
        return [f'Bab {bn}: JSON rusak ({e})']
    issues = []
    for fk in S:
        if fk not in BAB_FIELDS:
            issues.append(f'Bab {bn}: field tidak dikenal "{fk}"')
    if S.get('bn') != bn:
        issues.append(f'Bab {bn}: "bn" harus {bn}')
    if not S.get('id'):
        issues.append(f'Bab {bn}: "id" (judul Indonesia) wajib')
    mi = 400 if bn == 0 else 600
    if alat.text_len(S.get('intro', '')) < mi:
        issues.append(f'Bab {bn}.intro: minimal {mi} huruf')
    if bn > 0 and ('<ol class="ksl">' not in S.get('ks', '') or alat.text_len(S.get('ks', '')) < 400):
        issues.append(f'Bab {bn}.ks: wajib <ol class="ksl"> (pelajaran bab) ≥ 400 huruf')
    for fk in ('intro', 'ks'):
        check_prosa(S.get(fk, ''), issues, f'Bab {bn}.{fk}', T)
        if '<svg' in S.get(fk, ''):
            issues.append(f'Bab {bn}.{fk}: SVG tidak dipakai di pembuka bab')
    return issues


def check_buku(T):
    f = alat.P('syarah', 'buku.json')
    if not os.path.exists(f):
        return ['syarah/buku.json belum ada']
    S = json.load(open(f, encoding='utf-8'))
    issues = [f'buku.json: field tidak dikenal "{x}"' for x in S if x not in BUKU_FIELDS]
    for fk, mn in BUKU_MIN.items():
        if alat.text_len(S.get(fk, '')) < mn:
            issues.append(f'buku.json.{fk}: minimal {mn} huruf (dapat {alat.text_len(S.get(fk, ""))})')
        check_prosa(S.get(fk, ''), issues, f'buku.{fk}', T)
        check_svgs(S.get(fk, ''), issues, f'buku.{fk}')
    return issues


def check_tokoh_semua(T, hanya_dipakai=False):
    issues = []
    dipakai = set()
    for g in glob.glob(alat.P('syarah', '[0-9][0-9][0-9]', '*.json')) + glob.glob(alat.P('syarah', 'buku.json')):
        dipakai |= set(re.findall(r'data-t=\\?"([^"\\]+)', open(g, encoding='utf-8').read()))
    for k, v in T.items():
        if hanya_dipakai and k not in dipakai:
            continue
        issues += check_tokoh_entri(k, v)
    for k in sorted(dipakai - set(T)):
        issues.append(f'tokoh "{k}" dipakai di syarah tetapi belum ada entrinya')
    return issues


def unit_jilid(j):
    J = alat.jilid()[j - 1]
    return [u['id'] for b, k in alat.khuluq_list() if J['dari'] <= b['bn'] <= J['sampai'] for u in k['u']], J


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit()
    T = alat.tokoh()
    issues = []
    lengkap = '--lengkap' in a
    if alat.sumber() != 'ablibrary':
        print('!! data.json masih dari OCR sementara (lihat PROMPT-SUMBER.md)')
    if a[0] == 'buku':
        issues = check_buku(T)
    elif a[0] == 'tokoh':
        issues = check_tokoh_semua(T)
    elif a[0] == 'bab' and len(a) > 1:
        issues = check_bab(int(a[1]), T)
    elif a[0] == '--paket' and len(a) > 2:
        p = json.load(open(alat.P('paket', f'jilid-{a[1]}.json'), encoding='utf-8'))[int(a[2]) - 1]
        for kn in p['khuluq']:
            issues += check_khuluq(kn, T, lengkap)
    elif a[0] in ('--jilid', '--semua'):
        jj = [int(a[1])] if a[0] == '--jilid' else list(range(1, len(alat.jilid()) + 1))
        for j in jj:
            ids, J = unit_jilid(j)
            for bn in range(J['dari'], J['sampai'] + 1):
                issues += check_bab(bn, T)
            kns = sorted({alat.units()[x][1]['kn'] for x in ids})
            for kn in kns:
                issues += check_khuluq(kn, T, True)
        if a[0] == '--semua' or '1' in a[1:2]:
            issues += check_buku(T)
        issues += check_tokoh_semua(T, hanya_dipakai=True)
    elif re.fullmatch(r'k\d+', a[0]):
        issues = check_khuluq(int(a[0][1:]), T, True)
    elif re.fullmatch(r'k\d+[a-z]|m\d+', a[0]):
        issues, _ = check_unit(a[0], T)
        # tokoh baru yang dipakai unit ini juga harus bermutu
        f = alat.berkas(a[0])
        if os.path.exists(f):
            for key in set(re.findall(r'data-t=\\?"([^"\\]+)', open(f, encoding='utf-8').read())):
                if key in T:
                    issues += check_tokoh_entri(key, T[key])
    else:
        print(__doc__); sys.exit(1)
    for e in issues:
        print('  -', e)
    print(f'TOTAL ISSUES: {len(issues)}')
    sys.exit(1 if issues else 0)


if __name__ == '__main__':
    main()
