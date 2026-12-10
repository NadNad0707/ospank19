# Panduan prediksi H3 (B1) — apa, mengapa, dan bagaimana membandingkan

## Apa itu prediksi di tugas ini?
Prediksi adalah **angka yang dihitung dari teori atau analisis skala dengan masukan dari literatur, sebelum
melihat hasil data kalian sendiri**. Prediksi ditulis di proposal H3 lalu **dikunci** (tidak boleh diubah).
Di dashboard akhir (panel 4), prediksi dibandingkan dengan nilai dari data: *prediksi | data | selisih | penjelasan*.

Prediksi tidak wajib benar. Nilainya ada di **penjelasan**:
- Cocok berarti fisika sederhana yang kalian pakai sudah menjelaskan fenomenanya.
- Meleset berarti ada proses lain yang belum diperhitungkan. Inilah bahan B4(d): "satu tempat teori sederhana gagal".

## Alur di repositori
```
prediksi/masukan_prediksi.yaml     angka literatur + sumber (masukan)
        │  scripts/prediksi/01_hitung_prediksi.py   (sudah dijalankan & DIKUNCI)
        ▼
prediksi/prediksi_terkunci.csv     tabel prediksi       prediksi/PREDIKSI_H3.md  (bahan proposal)
prediksi/kunci.txt                 tanggal kunci + sidik SHA-256 masukan
        │  setelah jalankan_moke.bat olah & jalankan_nadila.bat olah:
        │  scripts/prediksi/02_bandingkan_prediksi.py  (jalankan_prediksi.bat)
        ▼
data/derived/prediksi/tabel_prediksi_vs_data.csv   -> dibaca dashboard (panel 4)
data/derived/prediksi/tabel_prediksi_vs_data.md
figures/prediksi/01_prediksi_vs_data.png
data/derived/prediksi/penjelasan.yaml              -> DIISI kelompok, lalu jalankan ulang 02
prediksi/data_manual.yaml                          -> nilai dari Raza (M6, M7) & Azka (M10)
```
Sidik SHA-256 membuktikan bahwa masukan tidak diubah setelah dikunci. Jika file masukan diubah, script 02
akan memberi peringatan.

## Daftar prediksi dan logika fisisnya
| ID | Prediksi | Logika singkat |
|---|---|---|
| M1–M2 | SST minimum & klorofil maksimum di pantai selatan pada **Agustus** (Jul–Sep) | Angin tenggara JJA menghasilkan transpor Ekman yang menjauhi pantai (BBS: ke kiri angin), sehingga terjadi upwelling |
| M3 | SST minimum ±26 °C (25–27) | Besar pendinginan dari literatur satelit |
| M4 | Klorofil maks/min ±9 kali | 1,5 / 0,17 mg m⁻³ |
| M5 | Lebar zona dingin ≈ **R = c₁/\|f\| ≈ 94 km** | Upwelling pantai terperangkap dalam jarak orde radius deformasi |
| M6 | M = τ/(ρ\|f\|) ≈ 3,7 m² s⁻¹ | Teori Ekman (dibandingkan dengan hasil Raza) |
| M7 | w = M/R ≈ 3,4 m/hari | Kontinuitas massa |
| M8 | Amplitudo SST 14,77 hari di selat ≈ **0,1 °C** | Mixing ∝ U³, sehingga purnama lebih dingin |
| M9 | Paling dingin ±4 hari setelah bulan baru/purnama | Umur pasut ±2,7 hari ditambah respons mixing 1–3 hari |
| M10 | U³ purnama/perbani ≈ 24× (front h/U³ bergeser ±1,4 satuan log10) | (M2+S2)/(M2−S2) dengan S2/M2 ≈ 0,48 (dibandingkan dengan Azka) |
| M11–M12 | IOD+: SST pantai −0,8 °C (−1,5…−0,3), klorofil naik | IOD+ memperkuat angin tenggara dan mendangkalkan termoklin |
| M13 | Sinyal purnama–perbani JJA > DJF | Stratifikasi selat lebih kuat saat musim timur |
| N1 | Transpor Ombai **4,9 Sv** (3,4–6,4), ke barat | Pengukuran mooring INSTANT |
| N2–N3 | Maksimum Januari; minimum April & Oktober | Siklus musiman hasil observasi |
| N4 | U = T/(W·H) ≈ 0,12 m/s | Transpor dibagi luas penampang (lebar 37 km × 1150 m) |
| N5 | τ = L/U ≈ 75 hari | Jalur Banda → Ombai → Sawu sepanjang ±750 km |
| N6 | A_Sawu/A_Banda ≈ **0,38** | exp(−Kz π² τ/h²) dengan Kz = 1,5×10⁻⁴, h = 100 m. **Inti uji klaim** |
| N7 | Kz ≈ 1,5×10⁻⁴ m² s⁻¹ (10⁻⁵–10⁻³) | Parameterisasi mixing pasut dan pengukuran INDOMIX |
| N8–N9 | S-maks Banda ±34,5 psu pada ±150 m | Observasi CTD Laut Banda |

## Contoh cara menulis penjelasan (setelah data keluar)
- *Cocok:* "Data transpor Ombai 5,1 Sv berada di dalam rentang INSTANT 3,4–6,4 Sv. GLORYS12 mampu
  merepresentasikan Arlindo di Ombai, sesuai dengan Fritz dkk. (2023)."
- *Meleset:* "Zona dingin data ±150 km, lebih lebar dari R = 94 km. Kemungkinan penyebabnya: (1) OSTIA menghaluskan
  gradien, (2) dingin juga dibawa adveksi atau gelombang Kelvin dari barat, dan (3) R dari Chelton adalah nilai
  rata-rata tahunan, padahal termoklin saat musim timur lebih dangkal sehingga c₁ dan R lebih kecil."

## Hal yang harus diingat
- **Prediksi sudah dikunci 9 Desember 2026.** Jangan ubah `masukan_prediksi.yaml`. Kalau kelompok
  memutuskan merevisi, jalankan `01_hitung_prediksi.py --ulang` dan tulis alasannya di proposal.
- Semua sumber bisa dibuka (tautan ada di `PREDIKSI_H3.md`). Sebelum mengutip, **buka paper-nya dan cek angkanya**,
  karena referensi yang salah kutip dikenai −10 poin.
- Beberapa masukan adalah **proksi**, dan hal ini perlu disebut terus terang di laporan:
  - rasio S2/M2 diambil dari mooring di Celah Timor (bukan Ombai);
  - jeda respons SST diambil dari Selat Lombok;
  - amplitudo SST 14,8 hari diambil dari sinyal selat-selat Nusa Tenggara secara umum.
