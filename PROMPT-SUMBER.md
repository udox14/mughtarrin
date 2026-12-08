Siapkan **teks sumber** *Tanbihul Mughtarrin* di repo `udox14/mughtarrin` (branch `main`). Tugas ini butuh internet terbuka ke `ablibrary.net`, jadi dijalankan di laptop Udox / Antigravity, bukan di sandbox Claude.

1. `git pull`
2. `python3 sumber/ambil_ablibrary.py` (± 5–8 menit; aman dihentikan dan diulang, halaman yang sudah ada dilewati).
   - Bila hampir semua halaman tercatat "penanda halaman tidak ditemukan" di `sumber/ablibrary-laporan.txt`, situsnya merender teks dengan JavaScript: `pip install playwright && python3 -m playwright install chromium`, lalu `python3 sumber/ambil_ablibrary.py --render`.
3. Periksa hasil ekstraksi: buka `sumber/ablibrary.txt`, cocokkan 3 halaman acak dengan halaman aslinya di browser (`https://ablibrary.net/book_content/b/9659/<n>`). Pastikan: (a) isi halaman lengkap dari awal sampai akhir, (b) tidak ada sisa menu/navigasi situs, (c) **catatan kaki pentahqiq** (biasanya diawali `(1)` atau dipisah garis) bisa dikenali. Bila ada yang meleset, perbaiki fungsi `isi_halaman()` di `ambil_ablibrary.py` lalu `python3 sumber/ambil_ablibrary.py --ekstrak`.
4. `python3 sumber/parse.py` → baca `sumber/laporan-parse.txt`:
   - harus ada **Bab 1–4** + Muqaddimah; Bab 2–4 punya subjudul "في جملة أخرى من الأخلاق";
   - khuluq pertama Bab 1 = "ملازمة الكتاب والسنة";
   - khuluq dengan > 4.000 kata **mencurigakan** (judul khuluq berikutnya tidak terdeteksi) → periksa dan perbaiki `awal_khuluq()` / `baca_ablibrary()` di `parse.py`;
   - pastikan catatan kaki tahqiq tidak masuk matan: `python3 cari.py kitab "إسناد ضعيف"`, `python3 cari.py kitab "أخرجه"`, `python3 cari.py kitab "انظر"` seharusnya kosong atau hanya ucapan pengarang sendiri.
5. Simpan HTML mentah sebagai arsip kecil: `python3 -m zipfile -c sumber/ablibrary-raw.zip sumber/ablibrary/raw` (folder `raw/` sendiri tidak di-commit).
6. Catat ringkasan (jumlah halaman, bab, khuluq, unit, perbaikan yang dibuat) di `PROGRES.md` → *Catatan Sumber*.
7. `git add -A && git commit -m "Sumber: teks ablibrary + data.json" && git push`
8. Kabari Udox: sumber siap, Claude bisa mulai sampel.
