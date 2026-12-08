#!/usr/bin/env python3
"""Unduh teks digital *Tanbih al-Mughtarrin* dari ablibrary.net (Maktabah Ahl al-Bayt, kitab no. 9659,
edisi tahqiq Ahmad 'Abdurrahim as-Sayih) lalu ekstrak teksnya per halaman.

JALANKAN DI KOMPUTER/LINGKUNGAN YANG BISA MEMBUKA ablibrary.net (laptop Udox atau Antigravity),
bukan di sandbox Claude (internetnya dibatasi).

  python3 sumber/ambil_ablibrary.py                 -> unduh semua halaman (lanjut otomatis bila terputus) + ekstrak
  python3 sumber/ambil_ablibrary.py --ekstrak       -> ekstrak ulang dari HTML mentah yang sudah ada saja
  python3 sumber/ambil_ablibrary.py --render        -> pakai Chromium (playwright) bila HTML biasa ternyata kosong

Hasil:
  sumber/ablibrary/raw/NNNN.html        HTML mentah per halaman situs (disimpan, untuk ekstrak ulang)
  sumber/ablibrary.txt                  teks bersih: penanda '@@HLM <no situs> | <no cetak>' lalu isi halaman;
                                        judul/subjudul di dalam isi ditulis '### judul'
  sumber/ablibrary-laporan.txt          halaman kosong/aneh untuk diperiksa

Setelah selesai: commit sumber/ablibrary.txt, sumber/ablibrary-laporan.txt, dan folder raw/, push, lalu kabari Claude.
Hanya pakai pustaka standar Python (kecuali --render).
"""
import html, html.parser, os, re, sys, time, urllib.error, urllib.request

D = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(D, 'ablibrary', 'raw')
URL = 'https://ablibrary.net/book_content/b/9659/{}'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
MAKS = 420          # batas atas nomor halaman situs (berhenti lebih awal bila 5 halaman berturut-turut kosong)
JEDA = 0.8          # detik antar-permintaan, jangan membebani situs

AR_DIGIT = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')


def unduh(n):
    req = urllib.request.Request(URL.format(n), headers={'User-Agent': UA, 'Accept-Language': 'ar,id;q=0.8,en;q=0.5'})
    for coba in range(4):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.status, r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 404, ''
            time.sleep(3 * (coba + 1))
        except Exception:
            time.sleep(3 * (coba + 1))
    return 0, ''


def unduh_render(ns):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(user_agent=UA)
        for n in ns:
            pg.goto(URL.format(n), wait_until='networkidle', timeout=60000)
            open(os.path.join(RAW, f'{n:04d}.html'), 'w', encoding='utf-8').write(pg.content())
            print('render', n)
            time.sleep(JEDA)
        b.close()


BLOK = {'p', 'div', 'br', 'li', 'section', 'article', 'tr', 'blockquote', 'ul', 'ol', 'table', 'main', 'header', 'footer', 'nav'}
JUDUL = {'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}
BUANG = {'script', 'style', 'noscript', 'svg', 'template', 'head'}


class Teks(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.h = [], 0, 0
    def handle_starttag(self, t, a):
        attrs = dict(a)
        if t in BUANG:
            self.skip += 1
        elif t == 'section' and attrs.get('data-abl-content') == 'footnote':
            self.out.append('\n-----\n')
        elif t in JUDUL:
            self.out.append('\n### '); self.h += 1
        elif t in BLOK:
            self.out.append('\n')
    def handle_endtag(self, t):
        if t in BUANG:
            self.skip = max(0, self.skip - 1)
        elif t in JUDUL:
            self.out.append('\n'); self.h = max(0, self.h - 1)
        elif t in BLOK:
            self.out.append('\n')
    def handle_data(self, d):
        if not self.skip:
            self.out.append(d)


def baris(h):
    p = Teks(); p.feed(h)
    t = ''.join(p.out)
    L = []
    for l in t.split('\n'):
        l = re.sub(r'[ \t\u00a0]+', ' ', l).strip()
        if l and l != '###':
            L.append(l)
    return L


def isi_halaman(h):
    """Ambil nomor halaman cetak dan isi kitab murni dari itemProp='articleBody' (tanpa header/navigasi).
    Catatan kaki (<section data-abl-content='footnote'>) dipisah garis '-----' agar dikenali parse.py."""
    m_body = re.search(r'<div[^>]*itemProp="articleBody"[^>]*>(.*?)(?:<nav\b[^>]*aria-label="صفحات الكتاب"|</article>)', h, re.S)
    if not m_body:
        return None, []
    cetak = ''
    m_hl = re.search(r'<meta\s+itemProp="headline"\s+content="([^"]+)"', h)
    if m_hl:
        hl = m_hl.group(1).translate(AR_DIGIT)
        m_pg = re.search(r'صفحة\s+(.+)$', hl)
        if m_pg:
            cetak = re.sub(r'\s+', '-', m_pg.group(1).strip())
    if not cetak:
        L_all = baris(h)
        m_sad = next((l for l in L_all if re.fullmatch(r'ص\s*[٠-٩۰-۹0-9]+', l)), None)
        if m_sad:
            cetak = m_sad.translate(AR_DIGIT).replace('ص', '').strip()
    if not cetak:
        return None, []
    L = baris(m_body.group(1))
    # Buang label UI 'هامش' tepat setelah garis pemisah '-----'
    out = []
    for l in L:
        if l == 'هامش' and out and out[-1] == '-----':
            continue
        out.append(l)
    return cetak, out


def ekstrak():
    files = sorted(f for f in os.listdir(RAW) if f.endswith('.html'))
    out, lap = [], []
    for f in files:
        n = int(f[:-5])
        h = open(os.path.join(RAW, f), encoding='utf-8').read()
        cetak, isi = isi_halaman(h)
        if cetak is None:
            lap.append(f'{n}: penanda halaman / articleBody tidak ditemukan')
            continue
        isi = [l for l in isi if re.search(r'[؀-ۿ]', l) or l.startswith('### ') or l == '-----']
        if not isi:
            lap.append(f'{n} (cetak {cetak}): isi kosong')
        out.append(f'@@HLM {n} | {cetak}')
        out.extend(isi)
    open(os.path.join(D, 'ablibrary.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    lap.insert(0, f'{len(files)} berkas mentah, {sum(1 for l in out if l.startswith("@@HLM"))} halaman berisi, '
                  f'{sum(len(l) for l in out if not l.startswith("@@"))} huruf')
    open(os.path.join(D, 'ablibrary-laporan.txt'), 'w', encoding='utf-8').write('\n'.join(lap) + '\n')
    print('\n'.join(lap[:40]))
    print('tulis sumber/ablibrary.txt dan sumber/ablibrary-laporan.txt')
    return lap


def main():
    os.makedirs(RAW, exist_ok=True)
    if '--ekstrak' not in sys.argv:
        kosong = 0
        for n in range(1, MAKS + 1):
            f = os.path.join(RAW, f'{n:04d}.html')
            if os.path.exists(f) and os.path.getsize(f) > 2000:
                kosong = 0; continue
            st, h = unduh(n)
            if st == 200 and ('itemProp="articleBody"' in h or re.search(r'ص\s*[٠-٩۰-۹0-9]+', h)):
                open(f, 'w', encoding='utf-8').write(h)
                kosong = 0
                print(f'{n:4d} ok ({len(h) // 1024} KB)')
            else:
                kosong += 1
                print(f'{n:4d} kosong/gagal (status {st})')
                if st == 200 and h:
                    open(f, 'w', encoding='utf-8').write(h)   # simpan juga, siapa tahu teksnya dirender JS
                if kosong >= 5 and n > 50:
                    print('5 halaman berturut-turut kosong: dianggap akhir kitab.'); break
            time.sleep(JEDA)
    if '--render' in sys.argv:
        perlu = []
        for f in sorted(os.listdir(RAW)):
            h = open(os.path.join(RAW, f), encoding='utf-8').read()
            if isi_halaman(h)[0] is None:
                perlu.append(int(f[:-5]))
        if perlu:
            print('render ulang dengan Chromium:', len(perlu), 'halaman')
            unduh_render(perlu)
    ekstrak()


if __name__ == '__main__':
    main()
