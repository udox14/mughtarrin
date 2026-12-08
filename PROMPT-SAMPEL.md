Kerjakan **sampel kalibrasi** *Tanbihul Mughtarrin* di repo `udox14/mughtarrin` (branch `main`). Sampel ini menjadi **acuan emas** seluruh kitab: kualitas di atas kecepatan.

Prasyarat: `python3 ambil.py --daftar` tidak menampilkan peringatan OCR (bila masih, jalankan `PROMPT-SUMBER.md` dulu).

1. Baca `AGENTS.md`, `PANDUAN.md`, `PROGRES.md`, `SVG.md`; lihat `contoh-svg/` (`python3 contoh-svg/pratinjau.py` → `contoh-svg/index.html`).
2. Bahan bersama versi sampel (boleh paralel):
   - `syarah/buku.json` → `python3 cek_mutu.py buku` = 0
   - `syarah/001/bab.json` → `python3 cek_mutu.py bab 1` = 0
   - `syarah/tokoh.json`: entri lengkap untuk tokoh yang muncul di khuluq sampel → `python3 cek_mutu.py tokoh` = 0
3. **Khuluq sampel** (ditetapkan di `PROGRES.md` → *Sampel*): pilih satu khuluq Bab 1 yang dipecah 2–3 bagian, memuat hadits, atsar banyak tokoh, dan minimal satu hal yang rawan (karamah/ungkapan sufi). `python3 ambil.py kN` → tulis semua bagiannya → `python3 cek_mutu.py <id>` = 0 tiap bagian → `python3 cek_mutu.py kN` = 0. Satu SVG bila memang lolos uji 3 kalimat.
4. Muqaddimah bagian pertama (`m1`) → `python3 cek_mutu.py m1` = 0.
5. `python3 build.py 1` → buka `dist/Tanbihul-Mughtarrin-1.html`, periksa pengantar, Bab 1, khuluq sampel, dan `m1` (terang & gelap, layar HP). Bila ada SVG: `python3 cek_svg.py kN --foto` dan lihat fotonya.
6. Audit silang oleh pihak yang tidak menulis: terjemah setia & utuh, derajat hadits jujur, tidak ada matan terlewat, bahasa hangat dan baku.
7. Perbarui `PROGRES.md` (posisi: **sampel siap ditinjau Udox**), commit & push. **Jangan** mengunci PANDUAN dan jangan lanjut ke khuluq lain sebelum Udox setuju.
