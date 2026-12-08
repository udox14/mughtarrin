# Pedoman SVG *Tanbihul Mughtarrin* (versi ringan)

> SVG di proyek ini **opsional** dan dibuat **sekali jalan** bersama tulisan bahasan. Tidak ada uji render oleh agen penulis, tidak ada putaran perbaikan per gambar. Uji render (`cek_svg.py`) dan perbaikan dilakukan **sekali di audit akhir jilid**. Claude berwenang mengganti total, menggambar ulang, atau menghapus SVG mana pun saat audit.

## 1. Kapan menggambar

Gambar hanya bila lolos **uji 3 kalimat**: pembaca menangkap maksudnya lebih cepat dari gambar daripada dari tiga kalimat prosa yang baik. Sebagian besar khuluq cukup prosa. **Kuota: maksimal 1 SVG per khuluq** (semua bagiannya dihitung bersama). Sasaran kasar: hanya ±20–30% khuluq yang bergambar.

Layak digambar (maknanya berbentuk ruang, urutan, perbandingan, proporsi):
- **perbandingan salaf vs yang tertipu / dulu vs kini** → `cermin` (contoh 07)
- **tahapan/maqam** (taubat → wara' → zuhud …) → `tangga` (contoh 01)
- **menimbang** dua sikap / amal → `timbangan` (contoh 02)
- **perjalanan** (dari ghaflah sampai husnul khatimah) → `sungai` (contoh 03)
- **lapisan** (lingkaran pergaulan, lapisan hati) → `radial` (contoh 04)
- **rentang** (dari ringan sampai berat, dari riya' sampai ikhlas) → `spektrum` (contoh 05)
- **irisan** (ilmu–amal–ikhlas) → `venn` (contoh 06)

Tidak layak: daftar poin dimasukkan kotak, satu kutipan tunggal, kisah yang alurnya sudah jelas dibaca.

## 2. Cara cepat: salin kerangka, jangan desain dari nol

1. Pilih contoh di `contoh-svg/` yang bentuknya paling cocok.
2. **Salin SVG-nya, ganti teks dan jumlah butirnya**, sesuaikan koordinat seperlunya. Jangan ubah sistem warna dan ukurannya.
3. Ganti awalan `id` di `<defs>` menjadi id unit (mis. `k12b-g`).
4. Jalankan `python3 cek_mutu.py <id>` (pemeriksaan statis: kelas warna, viewBox, kepadatan). Selesai — lanjut kerja.

Hitung lebar teks sebelum menaruh label: `sv-s` ≈ 6,3 px/huruf, `sv-t` ≈ 7,8 px/huruf, `sv-h` ≈ 9 px/huruf. Maks. ±34 huruf per baris, maks. 3 baris per label, maks. 34 elemen teks per gambar. Jarak teks dari garis/tepi bentuk ≥ 8 px.

## 3. Warna (hanya kelas `sv-*`; tanpa `#hex`, tanpa `fill="…"` warna, tanpa `style=`)

| Makna | Kelas |
|---|---|
| **Biru (acc)**: jalan yang benar, titik fokus, Al-Qur'an & Sunnah | `sv-acc`, `sv-acc-2`, `sv-acc-f`, `sv-ln-acc`, `sv-acc-t` |
| **Emas (gold)**: salaf, keteladanan, ganjaran | `sv-gold`, `sv-gold-2`, `sv-gold-f`, `sv-ln-gold`, `sv-gold-t` |
| **Ungu (q)**: hati/batin, zaman kini, orang yang tertipu | `sv-q`, `sv-q-2`, `sv-q-f`, `sv-ln-q`, `sv-q-t` |
| **Merah (bad)**: dosa, bahaya, kebinasaan — bukan hiasan | `sv-bad`, `sv-bad-2`, `sv-bad-f`, `sv-ln-bad`, `sv-bad-t` |
| Latar kanvas, netral | `sv-bg`, `sv-box`, `sv-ln`, `sv-arw` |
| Teks | `sv-h` judul 16 · `sv-t` label 14 · `sv-lb` 12,5 · `sv-s` keterangan 12 · `sv-n` KAPITAL 11 · `sv-big` 26 · `sv-ar` Arab 22 · `sv-on` teks di atas isi solid · `sv-mid`/`sv-end` perataan |
| Garis | `sv-tk` tebal, `sv-tp` tipis, `sv-dash`, `sv-dot`, `sv-rd`; transparansi `sv-o3`, `sv-o6`; gradasi `<stop class="sv-st-acc">` dst. |

Setiap gambar wajib memakai minimal satu warna kuat (`*-f`, `*-2`, `sv-ln-*`, atau gradasi). Satu titik fokus per gambar (paling besar/paling pekat).

## 4. Format wajib

```html
<figure class="viz"><p class="vt">Judul singkat gambar</p>
<svg viewBox="0 0 720 300" data-bentuk="cermin" role="img" aria-label="Keterangan untuk pembaca layar">
  <defs>…id berawalan unik: k12b-g…</defs>
  <rect x="0" y="0" width="720" height="300" rx="14" class="sv-bg"/>
  …
</svg><figcaption>Satu-dua kalimat (≥ 40 huruf) cara membaca gambar.</figcaption></figure>
```

`data-bentuk` dari katalog: `cermin`, `tangga`, `timbangan`, `sungai`, `radial`, `spektrum`, `venn`, `siklus`, `gunung`, `jembatan`, `perisai`, `piramida`, `timeline`, `pohon`, `peta`, `lingkaran`, `gelombang`, `simpul`, `kosmos`, `naskah`, `matriks`, `kartu`, `alur`.

## 5. Larangan

Flowchart kotak-panah sebagai pilihan bawaan (kotak ≥ 60% ditolak) · `font-size` < 11 · `<image>`/`<foreignObject>`/`<script>` · ﷺ di dalam SVG (tulis "Nabi") · penggambaran figuratif nabi, malaikat, jin · isi yang tidak ada dasarnya di matan.
