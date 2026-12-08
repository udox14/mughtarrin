Sampel *Tanbihul Mughtarrin* sudah **disetujui Udox**. Kerjakan **seluruh kitab sampai kelar** di repo `udox14/mughtarrin` (branch `main`) dengan **banyak sub-agen paralel yang tidak saling menunggu** (PANDUAN §7). Kualitas tetap setara acuan emas; kecepatan datang dari alur, bukan dari menurunkan standar.

## 0. Sekali di awal (orkestrator)
1. Ubah kepala `PANDUAN.md` menjadi **DIKUNCI v1.0** + tanggal; catat berkas acuan emas di `PROGRES.md`. Commit & push.
2. Baca `AGENTS.md`, `PANDUAN.md`, `PROGRES.md`, `SVG.md`, acuan emas. Setiap sub-agen wajib membaca keempat berkas aturan + acuan emas sebelum menulis.

## 1. Tahap 0 — bahan bersama (paralel satu sama lain; selesai sebelum fan-out)
- `syarah/000/bab.json`, `002`–`004/bab.json` yang belum ada → `cek_mutu.py bab N` = 0.
- Tokoh: `python3 cari.py nama` → bagi ±150 tokoh teratas yang belum ada ke 3–5 agen, masing-masing menulis `syarah/tokoh-tambahan/tahap0-N.json` → `python3 gabung.py` → `python3 cek_mutu.py tokoh` = 0.

## 2. Tahap 1 — fan-out Jilid 1, lalu Jilid 2
1. `python3 ambil.py --bagi 1 N` (N = jumlah agen yang tersedia, mis. 12–16) → `paket/jilid-1.json`. Commit.
2. Jalankan **semua** sub-agen sekaligus, satu paket per agen. Isi perintah untuk tiap agen:
   > Kamu agen `j1-pP`. Baca `AGENTS.md`, `PANDUAN.md`, `SVG.md`, dan acuan emas di `PROGRES.md`. Kerjakan paket P Jilid 1 (`python3 ambil.py --paket 1 P`). Untuk tiap khuluq berurutan: `python3 ambil.py kN` → tulis semua bagiannya → `python3 cek_mutu.py <id>` = 0 tiap bagian (perbaiki sendiri sampai 0) → `python3 cek_mutu.py kN` = 0 → perbarui `status/j1-pP.json`. Tokoh baru hanya ke `syarah/tokoh-tambahan/j1-pP.json`; koreksi salah cetak yang jelas hanya ke `sumber/koreksi/j1-pP.json` (PANDUAN §2). Jangan menyentuh berkas lain, jangan menunggu agen lain, jangan menjalankan `gabung.py`, `build.py`, atau `cek_svg.py`.
3. Orkestrator: commit & push berkala (tiap 20–30 menit) tanpa menghentikan agen. Agen yang macet/gagal → paketnya diberikan ke agen baru (berkas yang sudah lulus tidak ditulis ulang).
4. Begitu semua paket Jilid 1 selesai, **langsung** bagi & jalankan Jilid 2 (`--bagi 2 N`), sambil Tahap 2 Jilid 1 berjalan oleh agen lain.

## 3. Tahap 2 — akhir tiap jilid (orkestrator + auditor yang tidak ikut menulis)
1. `python3 gabung.py` → `python3 cek_mutu.py --jilid J` = 0 → `python3 build.py J` (tanpa GALAT, < 10 MB).
2. `python3 audit.py J` → auditor memeriksa isi daftar di `audit/jilid-J.md`. Paket yang umumnya di bawah standar → dikerjakan ulang utuh oleh agen baru.
3. `python3 cek_svg.py jilid-J --foto` → lihat foto → perbaiki/hapus SVG yang tidak enak dipandang.
4. Perbarui `PROGRES.md` (ringkasan jilid), commit & push.

## 4. Selesai
`python3 cek_mutu.py --semua` = 0, `python3 build.py` bersih, kedua HTML < 10 MB, `PROGRES.md` mencatat **PROYEK TUNTAS** + statistik (khuluq, unit, SVG, tokoh). Push ke `main`. Claude dapat mengaudit SVG lagi sesudahnya dengan wewenang mengganti total — jangan menunggu itu.

## Bila sesi terputus
Semua kemajuan sudah ter-push berkala. Sesi berikutnya: baca `PROGRES.md` + `python3 ambil.py --daftar`, lanjutkan dari paket/khuluq yang belum selesai.
