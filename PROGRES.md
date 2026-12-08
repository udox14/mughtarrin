# PROGRES Proyek Syarah *Tanbihul Mughtarrin*

## Ringkasan Otomatis
<!-- OTOMATIS:MULAI -->
_Diperbarui build.py, 2026-12-08 17:15 WIB · sumber: ablibrary_

- **Total: 3 / 269 unit** · buku.json: ✓ · tokoh: 27
- Bab 0: 1 / 7 unit · bab.json ✓
- Bab 1: 2 / 55 unit · bab.json ✓
- Bab 2: 0 / 79 unit
- Bab 3: 0 / 60 unit
- Bab 4: 0 / 68 unit

Status per agen:
- (belum ada)
<!-- OTOMATIS:SELESAI -->

## Posisi Terakhir
- **2026-12-08** — Fondasi repo dibuat Claude: perkakas, template tema Biru Samudra + Emas, aturan, prompt. `data.json` sementara dari **OCR OpenITI** (hanya untuk uji alat).
- **2026-12-08** — Teks sumber `ablibrary.net` (kitab no. 9659, tahqiq Ahmad 'Abdurrahim as-Sayih) selesai diunduh (278 halaman), diekstrak ke `sumber/ablibrary.txt`, diarsipkan ke `sumber/ablibrary-raw.zip`, dan diparse ulang ke `data.json` (`SUMBER: ablibrary`).
- **Berikutnya**: sampel oleh Claude (`PROMPT-SAMPEL.md`).

## Keputusan Udox (2026-12-08)
- Unit = **per khuluq** mengikuti kitab; khuluq panjang **dipecah menjadi beberapa bagian** supaya satu bahasan tidak kepanjangan.
- **Popup tokoh** dipakai, isinya **tidak boleh terlalu singkat** (`ket` ≥ 350 huruf + `kt`).
- Tema **biru**.
- **2 jilid**: Jilid 1 = Muqaddimah + Bab 1–2, Jilid 2 = Bab 3–4.
- SVG tetap boleh dibuat Gemini, tetapi **tidak mengikuti alur Ghafilin** (yang memakan ±7 jam): SVG opsional maks. 1 per khuluq, salin kerangka, **tanpa uji render saat menulis**; audit hanya di akhir.
- Sub-agen **tidak boleh saling menunggu**; **kualitas tetap dijaga** (ambang terukur, cek mandiri, audit isi di akhir, paket di bawah standar dikerjakan ulang).

## Sampel (ditulis Claude, 2026-12-08) — **DISETUJUI UDOX**
- `syarah/buku.json` (pengantar, biografi asy-Sya'rani, cara membaca & kaidah sikap, kamus istilah tasawuf, peta kitab)
- `syarah/000/bab.json` + `syarah/000/m1.json` (Muqaddimah bagian 1)
- `syarah/001/bab.json` (Bab 1)
- **Khuluq 6** (meninggalkan nifaq, lahir = batin): `syarah/001/k6a.json` (+ 1 SVG timbangan fadhl/'adl/jaur) dan `syarah/001/k6b.json`
- `syarah/tokoh.json`: 27 tokoh (semua tokoh khuluq 6, m1, dan buku.json)
- Semua lulus `cek_mutu.py` = 0; SVG lulus `cek_svg.py` (terang & gelap).
- Ukuran hasil sampel: ±69 byte per kata matan → perkiraan seluruh kitab ±7–8 MB (Jilid 1 ±3,7 MB, Jilid 2 ±3,5 MB) bila kedalaman setara sampel.

## Acuan Emas
Disetujui Udox pada **2026-12-08** (`PANDUAN.md` DIKUNCI v1.0). Setiap agen wajib membaca berkas acuan emas berikut sebelum menulis:
- `syarah/buku.json`
- `syarah/000/m1.json`
- `syarah/001/bab.json`
- `syarah/001/k6a.json`
- `syarah/001/k6b.json`
- `syarah/tokoh.json`
- `sumber/koreksi/sampel.json`

## Catatan Sumber
- **ablibrary.net (UTAMA, aktif di `data.json`)**: 278 halaman situs (halaman 1–4 sampul/identitas terbitan, 5–6 pengantar pentahqiq hlm cetak 1–2, 7–14 Muqaddimah Pengarang hlm cetak 3–10, 15–266 matan Bab 1–4 hlm cetak 11–262, 267–278 Fihris hlm cetak 263–274; halaman 2 kosong/balik sampul). HTML statis (Next.js SSR), tidak perlu Playwright.
  - **Hasil parse (`data.json`)**: **4 Bab + Muqaddimah · 148 khuluq · 269 unit bahasan · 96.991 kata**:
    - Bab 0 (Muqaddimah, hlm 3–10): 7 unit · 2.768 kata
    - Bab 1 (`من أخلاق السلف الصالح رضي اللّه عنهم`, hlm 12–67): 27 khuluq · 55 unit · 21.471 kata (khuluq pertama: *ملازمة الكتاب والسنة*)
    - Bab 2 (`في جملة أخرى من الأخلاق`, hlm 69–136): 61 khuluq · 79 unit · 25.237 kata
    - Bab 3 (`في جملة أخرى من الأخلاق`, hlm 138–196): 36 khuluq · 60 unit · 22.222 kata
    - Bab 4 (`في جملة أخرى من الأخلاق`, hlm 198–262): 24 khuluq · 68 unit · 25.293 kata
  - **Verifikasi**:
    - 3 halaman acak (situs 42/cetak 38, 137/cetak 133, 215/cetak 211) dicocokkan langsung di browser: teks awal–akhir cocok penuh, bebas menu/navigasi.
    - Khuluq panjang diperiksa terhadap Fihris & matan: `k4` (4.013 kata, hlm 15–25, *كثرة إخلاصهم*) dan `k133` (3.941 kata, hlm 222–232, *شدة اجتهادهم في العبادة*) keduanya memang satu khuluq utuh tanpa khuluq terlewat. Total 148 khuluq cocok dengan Fihris (147 baris Fihris karena *ترك طلب الرياسة* dan *نصح بعضهم بعضا* digabung di 1 baris Fihris hlm 56).
    - Cek kebocoran catatan kaki tahqiq: `cari.py kitab "إسناد ضعيف"` kosong; `"أخرجه"` (2 temuan) dan `"انظر"` seluruhnya bagian dari matan pengarang sendiri.
    - Catatan salah cetak edisi sumber: pada kolofon hlm cetak 262 (`k148d`) tertulis `سنة أحدى وستين وسبعمائة` (761 H, seharusnya 961 H mengingat Sya'rani wafat 973 H) — dibiarkan apa adanya di `data.json`, cukup diberi catatan saat menyusun syarah `k148d`.
  - **Perbaikan perkakas**:
    - `sumber/ambil_ablibrary.py`: perbaiki deteksi halaman valid (`itemProp="articleBody"` + angka Arab/Persia) dan `isi_halaman()` agar mengekstrak murni isi `itemProp="articleBody"` (tanpa header metadata/navigasi), membaca nomor halaman cetak dari `<meta itemProp="headline">`, serta memisahkan `<section data-abl-content="footnote">` dengan garis `-----`.
    - `sumber/parse.py`: lewati sampul & pengantar pentahqiq sebelum `### مقدمة المؤلف` (tetap menyertakan basmalah hlm cetak 3) dan berhenti sebelum `### فهرس`; buang subjudul editorial `### ...` non-bab; gabung paragraf terpotong di batas halaman; bersihkan penanda rujukan `« N »` dan nomor ayat editorial `( N )`; kenali pembuka khuluq bertanda kurung `( ومن أخلاقهم ... )`, `( أخذ علينا العهود في أخلاقهم )`, serta khuluq pertama Bab 1 (*ملازمة الكتاب والسنة*); cegah pemecahan unit tepat setelah paragraf berakhiran titik dua (`:`).
- OCR OpenITI (cadangan lama): parse lama hanya menemukan ±89 khuluq dengan banyak salah OCR & catatan kaki ikut masuk. **Tidak dipakai** untuk menulis syarah (hanya pembanding kata meragukan).

## Koreksi Naskah
- Keputusan Udox (2026-12-08): salah cetak yang jelas **dikoreksi** di matan (lapisan `sumber/koreksi/*.json`; `data.json` tetap sama dengan sumber), ditampilkan ke pembaca sebagai catatan "Koreksi salah cetak".
- Sampel: 6 koreksi di `sumber/koreksi/sampel.json` (m1: 2, k6a: 4).
- Untuk agen `k148d`: tahun penulisan di kolofon tercetak 761 H; koreksi menjadi 961 H (pengarang wafat 973 H).

## Catatan Kalibrasi Ambang
- (diisi bila Udox mengizinkan perubahan `AMBANG`)
