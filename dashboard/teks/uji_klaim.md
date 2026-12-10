### Bukti-bukti

1. **Salinitas maksimum air Pasifik terkikis di sepanjang jalan.** Menurut Argo, amplitudo punuk salinitas maksimum turun dari 0,35 (Pasifik) ke 0,20 psu (Laut Banda); punuk salinitas minimum turun dari 0,034 ke 0,006 psu. Menurut GLORYS, dari Banda ke Sawu amplitudo turun lagi dari 0,54 ke 0,43 psu (lihat diagram T–S di bawah dan `ekstrem_salinitas.csv`).
2. **Pengikisan ini membutuhkan mixing kuat**: Kz ≈ 2,4 × 10⁻⁴ m²/s, setara mixing pasut/internal tide (lihat panel Kalkulator dan `estimasi_kz.csv`).
3. **Volume air tetap mengalir** (±5,5 Sv ke barat di Selat Ombai), jadi yang berubah adalah sifatnya, bukan alirannya (lihat panel Deret waktu).
4. **Dasar laut dan arus pasut di selat mendukung pembangkitan internal tide .** Rasio U³ purnama/perbani di Selat Ombai 15–38 kali (Sumba 10–12 kali). Di ambang Alor–Atauro, 28 % dasar laut hampir kritis dan 55 % superkritis terhadap internal tide M2 (α median 1,27), sehingga energi pasut mudah berubah menjadi gelombang internal yang mengaduk (lihat peta α dan tabel di bawah). Ini bukti potensi, bukan pengukuran Kz langsung.

**Catatan kehati-hatian:**
- Kz ≈ 2,4 × 10⁻⁴ m²/s berasal dari ruas Banda→Sawu (GLORYS) dengan waktu tempuh 26 hari. Prediksi waktu tempuh 75 hari, dan dengan waktu itu Kz ≈ 0,8 × 10⁻⁴ m²/s. Ordenya tetap 10⁻⁴, dan uji kepekaan ada di `kepekaan_kz.csv`.
- Argo di Laut Banda hanya 50 profil dari 3 float (2017–2018), dan di Laut Sawu tidak ada profil.
- Kriteria h/U³ (tidal front) **tidak** terpenuhi di kedua selat: nilai minimum log₁₀(h/U³) sekitar 4,7 di Selat Ombai dan 5,7 di Selat Sumba (median 5,4–6,2), jauh di atas ambang ≈ 2. Sebagai pembanding, Selat Sape–Komodo, yang memang berfront pasut, minimumnya hanya 1,6. Jadi gesekan dasar tidak mengaduk seluruh kolom air; pengadukan yang dibutuhkan lebih masuk akal berasal dari internal tide .
- GLORYS terlalu asin ±0,3 psu di Banda dibanding Argo, tanda model mengaduk terlalu lemah, sehingga perubahan nyata kemungkinan lebih besar.
