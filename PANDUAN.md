# PANDUAN Syarah *Tanbihul Mughtarrin*

> **Status: DRAF v0.1 (2026-12-08)** — belum dikunci. Dikunci setelah Udox menyetujui sampel (`PROMPT-SAMPEL.md`). Diadaptasi dari proyek `udox14/ghafilin` dan `udox14/bulugh`, dengan alur kerja paralel yang **tidak saling menunggu**.

## 1. Tujuan & Sikap Ilmiah

Buku digital *Tanbih al-Mughtarrin awakhir al-qarn al-'asyir 'ala ma khalafu fihi salafahum ath-thahir* karya al-Imam 'Abdul Wahhab bin Ahmad asy-Sya'rani (w. 973 H) untuk pembaca web Maktabah (Kitabuna): **matan berharakat lengkap yang dipotong-potong dan dipasangkan langsung dengan terjemahnya**, inti khuluq, kosakata, penjelasan mendalam, cermin zaman, cara mengamalkan, catatan kritis, miskonsepsi, dan muhasabah diri.

Watak kitab: **kitab akhlak tasawuf**, bukan kitab hadits atau fikih. Isinya akhlak para salaf (sahabat, tabi'in, zuhhad, para sufi besar) yang disusun per *khuluq* ("ومن أخلاقهم رضي الله عنهم: …"). Tiap khuluq berisi penegasan akhlak itu, tumpukan atsar salaf ("وكان فلان يقول …"), ayat dan hadits, komentar pengarang (*qultu*), kritik tajam terhadap para "fuqara'" dan ulama di zamannya, dan nasihat *fa'lam dzalika ya akhi*. Pengarang menegaskan ia hanya menulis akhlak yang sudah ia amalkan sendiri.

Sikap proyek:
- **Isi kitab tidak dikurangi.** Seluruh matan tampil utuh. Yang ditambahkan adalah penjelasan dan catatan.
- **Adil dan hormat kepada pengarang**, ulama besar Syafi'i dan sufi yang sangat berpegang pada Al-Qur'an dan Sunnah (ia sendiri menegaskan jalan kaum sufi "terikat dengan Kitab dan Sunnah").
- **Jujur tentang hadits.** Banyak hadits dikutip tanpa sanad, sebagian lemah atau tidak dikenal asalnya. Derajatnya disebutkan apa adanya di Catatan Kritis; amalan hanya dibangun di atas dalil yang sah.
- **Meluruskan yang rawan disalahpahami**: kisah karamah dan kasyf, ungkapan *syathahat*, kutipan Ibnu 'Arabi, praktik zuhud yang ekstrem, celaan keras kepada golongan tertentu. Dijelaskan maksudnya menurut ulama yang mu'tabar, tanpa merendahkan pengarang dan tanpa membenarkan yang menyelisihi dalil. Kaidah umumnya dijelaskan **sekali** di `buku.json` (bagian Cara Membaca), lalu cukup dirujuk dan diterapkan.
- **Membumi.** Kritik Sya'rani kepada orang-orang abad ke-10 H dibawa ke cermin zaman sekarang: santri, guru, ustadz, pengurus pesantren dan madrasah, pegiat dakwah, pengguna media sosial.

## 2. Sumber Teks

- **Utama**: edisi digital Maktabah Ahl al-Bayt (ablibrary.net, kitab no. 9659; tahqiq Ahmad 'Abdurrahim as-Sayih), diunduh dengan `sumber/ambil_ablibrary.py` → `sumber/ablibrary.txt`. Catatan kaki pentahqiq **dibuang**; hanya matan Sya'rani yang dipakai (pengarang wafat 973 H, matan domain publik).
- **Cadangan/pembanding**: OCR OpenITI `0973CabdWahhabShacrani.Tanbih.Kraken21040812-ara1` (`sumber/openiti-ocr.txt`), belum dikoreksi dan banyak salah huruf. **Hanya untuk mengecek kata yang meragukan**, tidak boleh jadi dasar matan.
- `data.json` dibuat oleh `sumber/parse.py`, sama persis dengan sumber, dan **tidak boleh diubah dengan tangan**. Salah pemecahan unit dicatat di `PROGRES.md` → *Catatan Sumber* untuk diperbaiki di `parse.py`.

### Koreksi salah cetak (seperti kerja pentahqiq)
Salah cetak yang **jelas** di matan **dikoreksi**, bukan dibiarkan. Caranya:
1. Tulis koreksinya di berkas milik agen sendiri, `sumber/koreksi/<agen>.json` (daftar JSON):
   ```json
   [{"id": "k6a", "salah": "لأكر", "benar": "لأكره", "alasan": "huruf ha di akhir hilang; maknanya la-akrahu, sungguh aku benci"}]
   ```
   `salah` harus muncul **tepat sekali** di matan unit itu (tambahkan kata sekitarnya bila perlu), tanpa harakat.
2. Tulis `pt` dengan teks yang **sudah benar**. `cek_mutu.py` membandingkan `pt` dengan matan yang sudah dikoreksi.
3. Pembaca otomatis melihat catatan "Koreksi salah cetak" di bawah matan (kata yang benar + tulisan cetakannya dicoret).

Yang boleh dikoreksi: huruf hilang/berlebih/tertukar, titik tertukar, kata tergabung atau terpisah, angka tahun yang mustahil (mis. 761 H untuk pengarang yang wafat 973 H). Paling banyak ±4 huruf per koreksi.
Yang **tidak** dikoreksi: i'rab/gaya bahasa pengarang yang masih bisa dibaca benar, nama tokoh yang **tidak pasti** salahnya (cukup dibahas di Catatan Kritis), dan perbedaan lafaz dengan riwayat di kitab lain (sebutkan di Catatan Kritis, bukan diubah).

## 3. Struktur Kitab & Id

| Tingkat | Keterangan | Id |
|---|---|---|
| Muqaddimah | pengantar pengarang (metode, pembelaan atas fitnah yang disisipkan ke kitab-kitabnya) | `m1`, `m2`, … |
| Bab 1–4 | "fi jumlah ukhra min al-akhlaq"; babnya tidak bertema | `syarah/001/bab.json` … |
| Khuluq | satu akhlak salaf, nomor urut **seluruh kitab** | `k1`, `k2`, … |
| Bagian | khuluq panjang dipecah per paragraf (±380 kata Arab per bagian) | `k12a`, `k12b`, … |

**Satu khuluq selalu dikerjakan utuh oleh satu agen** (semua bagiannya, berurutan), supaya alur penjelasan antarbagian menyambung dan tidak ada agen yang menunggu agen lain.

Jilid (`jilid.json`, ≤ 10 MB per berkas): **Jilid 1** = Muqaddimah + Bab 1–2 · **Jilid 2** = Bab 3–4.

## 4. Format Berkas

### `syarah/NNN/<id>.json` (satu bahasan)
```json
{
  "id": "k12b",
  "title": "Hati yang Takut Amalnya Tertolak",
  "pt": [
    {"ar": "وَمِنْ أَخْلَاقِهِمْ رَضِيَ اللهُ تَعَالَى عَنْهُمْ: …", "id": "Di antara akhlak mereka, semoga Allah meridai mereka: …"},
    {"ar": "وَكَانَ <b class=\"tkh\" data-t=\"Hasan al-Bashri\">الْحَسَنُ الْبَصْرِيُّ</b> … يَقُولُ: <span class=\"qw\">…</span>", "id": "<b class=\"tkh\" data-t=\"Hasan al-Bashri\">Hasan al-Bashri</b> rahimahullah berkata: \"…\""}
  ],
  "ik": "<p>…</p>",
  "mf": "<table><tr><th>Lafaz</th><th>Arti</th><th>Keterangan</th></tr><tr><td><span class=\"lf\">…</span></td><td>…</td><td>…</td></tr></table>",
  "mfn": 5,
  "ex": "<h4>1. …</h4><p>…</p><h4>2. …</h4><p>…</p>",
  "cz": "<p>…</p><div class=\"banding\"><div><span class=\"dulu\">Salaf</span><p>…</p></div><div><span class=\"kini\">Hari ini</span><p>…</p></div></div>",
  "am": "<ol class=\"langkah\"><li><b>…</b>…</li></ol>",
  "kr": "<p>…</p>",
  "nt": "<section class=\"nb nb-k\"><h5>Kekeliruan yang sering terjadi</h5><div class=\"kr\"><div class=\"k-x\"><span class=\"tag\">Keliru</span><p>…</p></div><div class=\"k-b\"><span class=\"tag\">Yang benar</span><p>…</p></div></div></section>",
  "mh": "<ul class=\"mhs\"><li>…</li><li>…</li><li>…</li><li>…</li></ul>",
  "catatan": "opsional, tidak tampil ke pembaca"
}
```

| Field | Tampil sebagai | Aturan |
|---|---|---|
| `title` | Judul bahasan | 2–10 kata, menggambarkan isi **bagian ini** (bukan judul khuluq diulang) |
| `pt` | **Matan & Terjemah** berpasangan | Daftar potongan `{"ar","id"}`. **Gabungan semua `ar` (tanpa harakat & tag) harus sama persis dengan matan** di `data.json` setelah koreksi salah cetak (§2): tidak boleh ada huruf/tanda baca lain yang berubah, terlewat, atau dobel. Potongan ±1–3 kalimat (maks. 70 kata), dipotong di batas makna. **Harakat lengkap** (bukan Opsi B). Tag yang boleh di `ar`: `<span class="hd">` untuk sabda Nabi, `<span class="qw">` untuk kalam tokoh, `<b class="tkh" data-t="…">` untuk nama tokoh. Terjemah `id` utuh, natural, setia; tidak meringkas |
| `ik` | **Inti Khuluq** | **Hanya di bagian pertama** (atau satu-satunya bagian) khuluq. ≥ 450 huruf: apa akhlak ini, mengapa salaf memegangnya, peta isi khuluq (bila dipecah: bagian 1 membahas…, bagian 2…) |
| `mf` + `mfn` | Kosakata | Tabel `Lafaz \| Arti \| Keterangan` tanpa `<thead>`/`<tbody>`; lafaz dalam `<span class="lf">`; utamakan istilah tasawuf dan kata sulit. Jumlah baris mengikuti panjang matan (min. 3–8, maks. 16) |
| `ex` | Penjelasan | `<h4>N. …</h4>` bernomor (min. 2–4 sesuai panjang matan). Makna global, bedah ungkapan kunci, siapa tokoh yang dikutip dan mengapa ucapannya penting, ayat/hadits penguat yang shahih, hubungan dengan khuluq lain (sebut "khuluq ke-12", bukan id) |
| `cz` | **Cermin Zaman** | Kritik Sya'rani kepada orang di zamannya, lalu wujudnya hari ini. Konkret: pesantren, madrasah, majelis taklim, kantor, media sosial. Boleh `.banding` (Salaf / Hari ini). Bukan sindiran kepada kelompok tertentu yang dinamai |
| `am` | **Cara Mengamalkan** | Langkah realistis dalam `<ol class="langkah">`, dan/atau `.kasus` (contoh situasi) / `.cards`. Hanya dari dalil yang sah dan sesuai syariat |
| `kr` | Catatan Kritis | **Wajib** bila matan memuat hadits (sebutkan derajatnya dengan jujur: shahih/hasan/dha'if/palsu/tidak ditemukan asalnya, beserta ulama yang menilainya bila diketahui) atau kisah karamah/istilah rawan. Selain itu opsional. **Dilarang mengarang** nama kitab, nomor hadits, atau halaman; bila tidak yakin, katakan "tidak ditemukan dalam kitab-kitab hadits yang masyhur" atau "perlu dicek" |
| `nt` | Miskonsepsi | **Wajib di bagian terakhir** khuluq; format `.nb.nb-k` > `.kr` (Keliru / Yang benar) |
| `mh` | **Muhasabah Diri** | **Hanya & wajib di bagian terakhir** khuluq: `<ul class="mhs">` ≥ 4 butir pertanyaan/pernyataan muhasabah orang pertama ("Apakah aku…", "Aku sudah…"). Pembaca bisa mencentangnya |

Ambang panjang menyesuaikan panjang matan bahasan (lihat `cek_mutu.py` → `AMBANG`): makin panjang matannya, makin panjang penjelasan dan cermin zamannya. Ambang hanya diubah atas izin Udox.

Muqaddimah (`m1`, …): `title`, `pt`, `mf`, `ex` wajib; `kr` bila ada hadits; `ik`, `cz`, `am`, `nt`, `mh` tidak dipakai.

### `syarah/NNN/bab.json`
`bn`, `id` (judul Indonesia, mis. "Bab Pertama: Akhlak-Akhlak Salaf (1)"), `intro` (≥ 600 huruf; Bab 0 ≥ 400: gambaran bab, akhlak-akhlak pokok di dalamnya, benang merahnya), `ks` (`<ol class="ksl">` pelajaran bab ≥ 400 huruf; tidak untuk Bab 0). Daftar khuluq tampil otomatis. Tanpa SVG.

### `syarah/buku.json`
`pengantar` (≥ 1.000: kitab, latar abad ke-10 H, tujuan pengarang, susunan), `biografi` (≥ 1.800: asy-Sya'rani, guru-gurunya seperti Zakariya al-Anshari, as-Suyuthi, 'Ali al-Khawwash; karya; fitnah penyisipan kitab-kitabnya), `metode` (≥ 1.400: cara membaca buku digital ini **dan kaidah sikap** terhadap hadits lemah dalam *fadha'il*, kisah karamah, *syathahat*, kutipan Ibnu 'Arabi, zuhud ekstrem, celaan keras pengarang — dijelaskan tuntas di sini sekali), `istilah` (≥ 1.400: kamus istilah tasawuf dalam `<dl class="ist">`: *faqir, murid, syaikh, maqam, hal, wara', zuhd, khumul, fana', kasyf, qutb* …), `peta` (≥ 400: peta 4 bab).

### `syarah/tokoh.json` (popup tokoh)
```json
"Fudhail bin 'Iyadh": {
  "ar": "الْفُضَيْلُ بْنُ عِيَاضٍ",
  "w": "w. 187 H",
  "ket": "≥ 350 huruf: nama lengkap & kunyah, asal, guru & murid utama, kedudukannya, kisah taubatnya/ciri hidupnya, mengapa Sya'rani sering mengutipnya…",
  "kt": "≥ 40 huruf: satu kata hikmah masyhurnya atau ciri khasnya, dalam bahasa Indonesia"
}
```
Pemakaian: `<b class="tkh" data-t="Fudhail bin 'Iyadh">…</b>` pada penyebutan pertama tokoh di setiap bahasan (di `pt` maupun prosa). Kunci memakai ejaan Indonesia seri ini (Hasan al-Bashri, Sufyan ats-Tsauri, Malik bin Dinar, Ibrahim bin Adham, Bisyr al-Hafi, al-Junaid, 'Ali al-Khawwash).
- `syarah/tokoh.json` disiapkan **sebelum** kerja paralel (Tahap 0) untuk tokoh yang sering disebut (`python3 cari.py nama`).
- Tokoh baru saat kerja paralel ditulis agen ke **`syarah/tokoh-tambahan/<nama-agen>.json`** miliknya sendiri, dengan mutu yang sama. Tidak ada yang menunggu; `gabung.py` menyatukannya di akhir.
- `sumber/tokoh-warisan.json` (dari Ghafilin) boleh jadi bahan, tetapi isinya ringkas: **tulis ulang lebih lengkap**.

## 5. Gaya Bahasa

- Bahasa Indonesia baku yang hangat, jernih, mengalir seperti guru pesantren menasihati santrinya; menyentuh tanpa berlebihan; tegas tanpa merendahkan.
- Dilarang jargon akademis Barat (*epistemologis, eksistensial, paradigma, spiritualitas, diskursus*, dll.).
- Dilarang kata internal: `unit`, `field`, `halaman ini`, id mentah (`k12b`). Pakai "bahasan ini", "bagian sebelumnya", "khuluq ke-12".
- Ejaan: **Al-Qur'an**, **taubat**, *radhiyallahu 'anhu*, *rahimahullah*, ﷺ. Transliterasi miring `<em>` gaya seri: *'ain* = ', *al-* bersambung, tanpa diakritik. Pengarang: **al-Imam asy-Sya'rani** / **Sayyidi 'Abdul Wahhab asy-Sya'rani**.
- Ayat: `python3 cari.py ayat s:a` → `<span class="ay" data-r="s:a">﴿…﴾</span>`; ayat ≥ 5 kata dalam `<p class="ayb">…</p>` (terjemah ditambahkan otomatis saat build). Ayat yang dikutip pengarang di dalam matan tetap di `pt` apa adanya (jangan diganti rasm Utsmani).

## 6. SVG — lihat `SVG.md`

Opsional, maks. **1 per khuluq**, dibuat sekali jalan dengan menyalin kerangka `contoh-svg/`. Hanya cek statis di `cek_mutu.py`. Uji render & perbaikan hanya di **audit akhir jilid**, oleh Claude/auditor, dengan wewenang mengganti total atau menghapus.

## 7. Alur Kerja Paralel (tanpa saling menunggu)

### Tahap 0 — bahan bersama (sekali, sebelum fan-out; tugas-tugas ini paralel satu sama lain)
- **A**: `syarah/buku.json` → `python3 cek_mutu.py buku` = 0.
- **B**: `syarah/000/bab.json` s.d. `syarah/004/bab.json` → `python3 cek_mutu.py bab N` = 0.
- **C**: `syarah/tokoh.json` untuk ±80–150 tokoh teratas dari `python3 cari.py nama` → `python3 cek_mutu.py tokoh` = 0. Boleh dibagi ke beberapa agen yang masing-masing menulis `syarah/tokoh-tambahan/tahap0-N.json`, lalu orkestrator menjalankan `python3 gabung.py` sekali.

### Tahap 1 — fan-out per jilid
1. Orkestrator: `python3 ambil.py --bagi J N` (N = jumlah agen, mis. 10–16) → `paket/jilid-J.json`. Khuluq utuh per paket, beban seimbang.
2. Tiap agen menerima satu paket dan **hanya menyentuh**: berkas unit paketnya, `syarah/tokoh-tambahan/<agen>.json`, `sumber/koreksi/<agen>.json`, dan `status/<agen>.json`.
3. Untuk tiap khuluq di paketnya, berurutan: `python3 ambil.py kN` (baca seluruh khuluq) → tulis tiap bagian → **`python3 cek_mutu.py <id>` sampai `TOTAL ISSUES: 0`** (cek mandiri, langsung diperbaiki) → setelah semua bagian: `python3 cek_mutu.py kN` = 0 → perbarui `status/<agen>.json` (`{"selesai": [...], "catatan": "…"}`) → lanjut khuluq berikutnya.
4. **Tidak ada** gerbang review per unit, tidak ada berkas progres bersama yang diedit ramai-ramai, tidak ada menunggu tokoh digabung, tidak ada uji render SVG. Bila satu agen macet, agen lain tetap jalan; paketnya dilempar ulang.
5. Orkestrator boleh commit & push berkala (mis. tiap 20–30 menit) **tanpa menghentikan agen**.

### Tahap 2 — akhir jilid (orkestrator + auditor yang tidak ikut menulis)
1. `python3 gabung.py` → `python3 cek_mutu.py --jilid J` = 0 → `python3 build.py J` tanpa GALAT, ukuran < 10 MB.
2. `python3 audit.py J` → `audit/jilid-J.md`: auditor memeriksa **isi** semua unit bertanda + sampel acak per paket (terjemah setia & utuh, penjelasan dalam, cermin zaman konkret, catatan kritis jujur, tidak ada matan terlewat). Hasil satu paket yang umumnya di bawah standar → **seluruh paket dikerjakan ulang**, bukan ditambal.
3. SVG: `python3 cek_svg.py jilid-J --foto` → lihat fotonya → perbaiki/ganti/hapus.
4. Perbarui `PROGRES.md`, commit & push.

## 8. Acuan Emas

Setelah sampel disetujui Udox, berkas sampel menjadi acuan emas seluruh kitab (dicatat di `PROGRES.md`). Setiap agen wajib membaca acuan emas sebelum menulis.
