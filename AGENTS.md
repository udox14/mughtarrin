# Aturan Wajib Proyek Syarah *Tanbihul Mughtarrin* (`udox14/mughtarrin`)

**Perintah singkat Udox:**
- "ambil sumber" / sumber belum ada (`ambil.py` menampilkan peringatan OCR) → jalankan `PROMPT-SUMBER.md`.
- sampel belum ada → `PROMPT-SAMPEL.md`, lalu berhenti untuk ditinjau.
- setelah sampel disetujui, "gas lanjut sampai kelar" → `PROMPT-PENUH.md` seluruhnya.

Wajib dibaca di awal sesi: `PANDUAN.md`, `PROGRES.md`, `SVG.md` (bila akan menggambar). Jangan membaca `data.json`, `sumber/*.txt`, atau `dist/*.html` utuh; pakai `ambil.py` dan `cari.py`.

## 1. Gerbang Mutu (mandiri, tidak menunggu siapa pun)
- Setiap unit yang ditulis/diubah **wajib** `python3 cek_mutu.py <id>` → `TOTAL ISSUES: 0`, dijalankan sendiri oleh agen penulisnya, lalu `python3 cek_mutu.py kN` = 0 setelah semua bagian khuluq selesai.
- Ambang (`AMBANG` di `cek_mutu.py`), `SVG.md`, `contoh-svg/`, `data.json`, `jilid.json` hanya diubah atas izin Udox.

## 2. Matan
- `pt` = potongan `{"ar","id"}` berpasangan. **Gabungan `ar` tanpa harakat = matan `data.json` persis** (huruf & tanda baca tidak boleh berubah satu pun, tidak boleh terlewat/dobel). Harakat **lengkap**.
- Terjemah utuh dan setia, tidak diringkas. Isi kitab tidak dikurangi.
- **Salah cetak yang jelas wajib dikoreksi** lewat `sumber/koreksi/<agen>.json` (`id`, `salah`, `benar`, `alasan`), lalu `pt` ditulis dengan teks yang benar (PANDUAN §2). Yang tidak pasti → bahas di `kr`, jangan diubah. Jangan pernah mengubah `data.json`; salah pemecahan unit dicatat di `PROGRES.md` → *Catatan Sumber*.

## 3. Isi
- Satu khuluq dikerjakan utuh oleh satu agen. `ik` hanya di bagian pertama; `nt` & `mh` wajib di bagian terakhir.
- Hadits dalam matan → `kr` jujur tentang derajatnya. **Dilarang mengarang** kutipan Arab, nama kitab, nomor hadits, atau halaman. Amalan (`am`) hanya dari dalil yang sah.
- Kisah karamah, *syathahat*, kutipan Ibnu 'Arabi, zuhud ekstrem → diluruskan di `kr` sesuai kaidah di `buku.json` (dirujuk, tidak diulang panjang).
- Bahasa Indonesia hangat & baku; tanpa jargon Barat; tanpa kata internal (`unit`, `k12b`, `halaman ini`); **Al-Qur'an**, **taubat**.

## 4. Kerja Paralel
- Agen hanya menyentuh berkas unit paketnya + `syarah/tokoh-tambahan/<agen>.json` + `sumber/koreksi/<agen>.json` + `status/<agen>.json`.
- Tokoh: `<b class="tkh" data-t="Kunci">` pada penyebutan pertama per bahasan; entri lengkap (`ar`, `w`, `ket` ≥ 350, `kt` ≥ 40). Tokoh baru → `tokoh-tambahan/<agen>.json` sendiri. **Jangan** menjalankan `gabung.py` saat kerja paralel.
- Dilarang: menunggu agen lain, mengedit `PROGRES.md` bersamaan (orkestrator saja), uji render SVG saat menulis (itu tugas audit akhir).

## 5. SVG
- Opsional, maks. 1 per khuluq, salin kerangka `contoh-svg/`, cek statis lewat `cek_mutu.py`. Claude/auditor berwenang mengganti total atau menghapus saat audit akhir; hasil audit final.

## 6. Larangan keras
`<a href="#…">`, mengubah `data.json` dengan tangan, memasukkan catatan kaki pentahqiq ke matan, mengurangi isi matan, menurunkan standar demi lolos ambang (mengisi dengan pengulangan/parafrase kosong).
