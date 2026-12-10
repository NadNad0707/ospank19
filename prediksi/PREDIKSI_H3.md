# Prediksi B1 (proposal H3) — Kelompok 19, bagian Moke & Nadila

Dikunci: **2026-12-09 00:34 +07** · SHA-256 masukan: `40f76a0e3b2b3bf6…`

Prediksi dihitung dari teori/analisis skala dengan masukan dari literatur, **sebelum** data kelompok diolah. Data hasil olahan nanti dibandingkan otomatis oleh `scripts/prediksi/02_bandingkan_prediksi.py`.

| ID | Besaran | Rumus | Prediksi | Rentang | Satuan | Sumber |
|---|---|---|---|---|---|---|
| M1 | Bulan SST minimum di kotak pantai selatan | teori Ekman + waktu monsun tenggara | **8** | 7 – 9 | bulan | simanjuntak2022 |
| M2 | Bulan klorofil maksimum di kotak pantai selatan | respons biologis upwelling | **8** | 7 – 9 | bulan | simanjuntak2022 |
| M3 | SST klimatologi minimum di kotak pantai | literatur (satelit 2007-2020) | **26** | 25 – 27 | degC | simanjuntak2022 |
| M4 | Rasio klorofil maksimum/minimum musiman di kotak pantai | chl_Agu / chl_Feb | **8.82** | 4.41 – 17.6 | kali | simanjuntak2022 |
| M5 | Lebar zona dingin upwelling (≈ radius deformasi R) | R = c1/|f|, f = 2Ω sin φ | **94.1** | 82.8 – 113 | km | chelton1998, config |
| M6 | Transpor Ekman lepas pantai (Juli) | M = τ/(ρ|f|) | **3.67** | 2.57 – 4.77 | m2/s | simanjuntak2022 |
| M7 | Kecepatan upwelling pantai | w = M / R | **3.37** | 1.97 – 4.98 | m/hari | simanjuntak2022, chelton1998 |
| M8 | Amplitudo SST siklus purnama-perbani (14,77 hari) di kotak selat | literatur satelit | **0.1** | 0.05 – 0.16 | degC | susanto2022, ray2019 |
| M9 | Hari SST terdingin setelah bulan baru/purnama di selat | jeda arus puncak + jeda respons mixing | **4.2** | 3.7 – 5.7 | hari | ray2019 |
| M10 | Rasio U³ purnama/perbani (dan geseran log10 h/U³ front) | [(M2+S2)/(M2−S2)]³ ; Δlog10(h/U³) = 3 log10[(M2+S2)/(M2−S2)] | **23.7** | — – — | kali | pan2023 |
| M11 | Anomali SST tahun IOD+ di kotak pantai (JJA & SON) | literatur kasus 2015, dilemahkan untuk komposit | **-0.8** | -1.5 – -0.3 | degC | simanjuntak2022 |
| M12 | Anomali log10 klorofil tahun IOD+ di kotak pantai (JJA & SON) | log10((chl_klim + Δchl)/chl_klim) | **0.125** | 0.028 – 0.222 | log10 | simanjuntak2022 |
| M13 | Rasio amplitudo purnama-perbani JJA / DJF di selat | literatur (kualitatif: > 1) | **—** | 1 – ∞ | kali | susanto2022, ray2019 |
| N1 | Transpor rata-rata Selat Ombai (ke barat positif) | observasi INSTANT | **4.9** | 3.4 – 6.4 | Sv | gordon2010 |
| N2 | Bulan transpor Ombai maksimum | observasi INSTANT (siklus musiman) | **1** | — – — | bulan | fritz2023 |
| N3 | Bulan-bulan transpor Ombai minimum (dua minimum) | observasi INSTANT | **4 & 10** | — – — | bulan | fritz2023 |
| N4 | Kecepatan rata-rata aliran di Selat Ombai | U = T / (lebar × kedalaman efektif) | **0.115** | 0.0799 – 0.15 | m/s | gordon2010, fritz2023 |
| N5 | Waktu tempuh Banda -> Sawu | τ = L/U, L = 749 km (jalur config.yaml) | **75.3** | 57.6 – 108 | hari | gordon2010, fritz2023 |
| N6 | Sisa amplitudo salinitas maksimum di Sawu relatif Banda (A_hilir/A_hulu) | A_hilir/A_hulu = exp(−Kz π² τ / h²) | **0.382** | 6.34e-09 – 0.971 | fraksi | kochlarrouy2007, kochlarrouy2015, gordon1994 |
| N7 | Difusivitas vertikal Kz di jalur Arlindo | literatur (parameterisasi & INDOMIX) | **0.00015** | 1e-05 – 0.001 | m2/s | kochlarrouy2007, kochlarrouy2015 |
| N8 | Salinitas maksimum Laut Banda | observasi CTD | **34.5** | 34.4 – 34.5 | psu | gordon1994 |
| N9 | Kedalaman salinitas maksimum Laut Banda | observasi CTD | **150** | 100 – 200 | m | gordon1994 |

## Penjelasan singkat tiap prediksi

- **M1 – Bulan SST minimum di kotak pantai selatan.** Angin tenggara JJA -> transpor Ekman menjauhi pantai (BBS: ke kiri angin) -> upwelling; puncak akhir musim timur. *Dibandingkan dengan:* tabel_puncak_musiman.csv: bulan_sst_min (kotak pantai).
- **M2 – Bulan klorofil maksimum di kotak pantai selatan.** Nutrien yang terangkat upwelling memicu fitoplankton; klorofil memuncak bersamaan/sesudah SST minimum. *Dibandingkan dengan:* tabel_puncak_musiman.csv: bulan_chl_maks (kotak pantai).
- **M3 – SST klimatologi minimum di kotak pantai.** Besar pendinginan upwelling musiman. *Dibandingkan dengan:* tabel_puncak_musiman.csv: sst_min_C (kotak pantai).
- **M4 – Rasio klorofil maksimum/minimum musiman di kotak pantai.** Kontras kesuburan musim timur vs musim barat. *Dibandingkan dengan:* tabel_puncak_musiman.csv: rasio_chl_maks_min (kotak pantai).
- **M5 – Lebar zona dingin upwelling (≈ radius deformasi R).** Upwelling pantai terperangkap dalam jarak orde R dari pantai; di luar itu rotasi menahan respons. *Dibandingkan dengan:* lebar e-folding pendinginan dari pantai (dihitung script 02 dari ostia_klimatologi.nc, Agustus).
- **M6 – Transpor Ekman lepas pantai (Juli).** Volume air per meter garis pantai yang didorong menjauhi pantai. *Dibandingkan dengan:* MANUAL: hasil transpor Ekman Raza (isi prediksi/data_manual.yaml).
- **M7 – Kecepatan upwelling pantai.** Kontinuitas: air yang pergi lepas pantai diganti dari bawah dalam pita selebar R. *Dibandingkan dengan:* MANUAL: w dari hasil Raza (M) / lebar zona dingin.
- **M8 – Amplitudo SST siklus purnama-perbani (14,77 hari) di kotak selat.** Mixing ∝ U³: purnama mengaduk lebih kuat -> SST selat lebih dingin; laut terbuka/pantai tanpa sinyal kuat. *Dibandingkan dengan:* tabel_purnama_perbani.csv: amplitudo_MSf_C (kotak selat, MUR; cadangan OSTIA).
- **M9 – Hari SST terdingin setelah bulan baru/purnama di selat.** Arus pasut paling kuat ~2,7 hari setelah syzygy (umur pasut), lalu SST perlu waktu untuk merespons. *Dibandingkan dengan:* tabel_purnama_perbani.csv: hari_terdingin_relatif_purnama (kotak selat).
- **M10 – Rasio U³ purnama/perbani (dan geseran log10 h/U³ front).** Siklus purnama-perbani mengubah energi pengadukan ~puluhan kali -> posisi front h/U³ bergeser. *Dibandingkan dengan:* MANUAL: rasio dari arus pasut model Azka (TPXO/FES). Geseran front prediksi = 1.38 satuan log10.
- **M11 – Anomali SST tahun IOD+ di kotak pantai (JJA & SON).** IOD+ memperkuat angin tenggara & mendangkalkan termoklin -> upwelling lebih kuat -> SST lebih dingin. *Dibandingkan dengan:* tabel_komposit_iod_kotak.csv: anom_IODpos, variabel sst (kotak pantai).
- **M12 – Anomali log10 klorofil tahun IOD+ di kotak pantai (JJA & SON).** Upwelling lebih kuat -> nutrien lebih banyak -> klorofil lebih tinggi (anomali positif). *Dibandingkan dengan:* tabel_komposit_iod_kotak.csv: anom_IODpos, variabel chl (kotak pantai).
- **M13 – Rasio amplitudo purnama-perbani JJA / DJF di selat.** Musim timur: stratifikasi di selat keluar Arlindo lebih kuat & termoklin dangkal -> jejak mixing lebih besar. *Dibandingkan dengan:* tabel_purnama_perbani.csv: amplitudo JJA dibagi DJF (kotak selat).
- **N1 – Transpor rata-rata Selat Ombai (ke barat positif).** Arlindo keluar ke Samudra Hindia; Ombai salah satu dari tiga pintu keluar utama. *Dibandingkan dengan:* transpor_ombai_statistik.csv: total_Sv rata2_Sv.
- **N2 – Bulan transpor Ombai maksimum.** Variasi musiman monsun dan gelombang Kelvin dari Samudra Hindia. *Dibandingkan dengan:* transpor_ombai_klimatologi.csv: bulan dengan total_Sv_mean terbesar.
- **N3 – Bulan-bulan transpor Ombai minimum (dua minimum).** Minimum pada masa peralihan monsun (gelombang Kelvin semi-tahunan). *Dibandingkan dengan:* transpor_ombai_klimatologi.csv: minimum lokal Jan-Jun dan Jul-Des.
- **N4 – Kecepatan rata-rata aliran di Selat Ombai.** Kecepatan rata-rata penampang; menentukan waktu tempuh massa air. *Dibandingkan dengan:* transpor_ombai_statistik.csv: kecepatan_rata2_m_per_s (total).
- **N5 – Waktu tempuh Banda -> Sawu.** Selama perjalanan ini massa air diaduk; makin lama, makin banyak sifatnya berubah. *Dibandingkan dengan:* estimasi_kz.csv: tau_hari (banda->sawu, S_maks).
- **N6 – Sisa amplitudo salinitas maksimum di Sawu relatif Banda (A_hilir/A_hulu).** Jika < 1 jelas, sifat massa air BERUBAH di jalan -> klaim 'sifat sama' dibantah. *Dibandingkan dengan:* estimasi_kz.csv: A_hilir_psu / A_hulu_psu (banda->sawu, S_maks).
- **N7 – Difusivitas vertikal Kz di jalur Arlindo.** Kz besar (>> 1e-5 laut terbuka) = mixing pasut/internal tide kuat di laut Indonesia. *Dibandingkan dengan:* estimasi_kz.csv: Kz_m2_per_s (banda->sawu, S_maks).
- **N8 – Salinitas maksimum Laut Banda.** S-maks Pasifik (>~34,8-35) sudah terkikis saat tiba di Banda. *Dibandingkan dengan:* ekstrem_salinitas.csv: salinitas (banda, semua, S_maks).
- **N9 – Kedalaman salinitas maksimum Laut Banda.** Inti air subtropis Pasifik di termoklin atas. *Dibandingkan dengan:* ekstrem_salinitas.csv: kedalaman_m (banda, semua, S_maks).

## Contoh perhitungan (untuk tanya jawab)

- f di 10.5° LS = 2Ω sin φ = 2.658e-05 s⁻¹ (nilai mutlak; di BBS f negatif).
- R = c₁/|f| = 2.5 / 2.658e-05 = 94 km (rentang 83–113 km untuk c₁ 2.2–3.0 m/s).
- M = τ/(ρ|f|) = 0.1 / (1025 × 2.658e-05) = 3.67 m² s⁻¹.
- w = M/R = 3.67 / 94064 = 3.90e-05 m s⁻¹ ≈ 3.4 m/hari.
- Rasio arus purnama/perbani = (M2+S2)/(M2−S2) = (9.0524+4.3787)/(9.0524−4.3787) = 2.87; U³ → ×23.7; Δlog10(h/U³) = 1.38.
- U Ombai = T/(W·H) = 4.9×10⁶ / (37000 × 1150) = 0.115 m/s.
- τ = L/U = 749 km / 0.115 m/s = 75 hari.
- A_hilir/A_hulu = exp(−Kz π² τ/h²) = exp(−0.00015 × 9,87 × 6.50e+06 / 100²) = 0.38.

## Sumber

- **chelton1998** — Chelton, D.B., deSzoeke, R.A., Schlax, M.G., El Naggar, K., Siwertz, N. (1998). Geographical variability of the first baroclinic Rossby radius of deformation. J. Phys. Oceanogr., 28(3), 433-460. https://doi.org/10.1175/1520-0485(1998)028<0433:GVOTFB>2.0.CO;2 | PDF: https://data-ww3.ifremer.fr/BIB/Chelton_etal_JPO1998.pdf
- **config** — config.yaml kelompok (definisi kotak analisis)
- **fritz2023** — Fritz, M., Mayer, M., Haimberger, L., Winkelbauer, S. (2023). Assessment of Indonesian Throughflow transports from ocean reanalyses with mooring-based observations. Ocean Science, 19, 1203-1223. https://doi.org/10.5194/os-19-1203-2023 (akses terbuka)
- **gordon1994** — Gordon, A.L., Ffield, A., Ilahude, A.G. (1994). Thermocline of the Flores and Banda Seas. J. Geophys. Res., 99(C9), 18235-18242. | PDF: https://www.ldeo.columbia.edu/~agordon/publications/Gordon_etal_Flores_Banda_JGR94.pdf
- **gordon2010** — Gordon, A.L., Sprintall, J., Van Aken, H.M., Susanto, D., Wijffels, S., Molcard, R., Ffield, A., Pranowo, W., Wirasantosa, S. (2010). The Indonesian throughflow during 2004-2006 as observed by the INSTANT program. Dynamics of Atmospheres and Oceans, 50(2), 115-128. https://doi.org/10.1016/j.dynatmoce.2009.12.002 | PDF: https://www2.atmos.umd.edu/~dwi/papers/gordon_dao2010.pdf (angka Ombai di Tabel 1)
- **kochlarrouy2007** — Koch-Larrouy, A., Madec, G., Bouruet-Aubertot, P., Gerkema, T., Bessieres, L., Molcard, R. (2007). On the transformation of Pacific Water into Indonesian Throughflow Water by internal tidal mixing. Geophys. Res. Lett., 34, L04604. https://doi.org/10.1029/2006GL028405 | terbuka: https://hal.science/hal-00154233
- **kochlarrouy2015** — Koch-Larrouy, A., Atmadipoera, A., van Beek, P., Madec, G., Aucan, J., Lyard, F., Grelet, J., Souhaut, M. (2015). Estimates of tidal mixing in the Indonesian archipelago from multidisciplinary INDOMIX in-situ data. Deep-Sea Research Part I, 106, 136-153. | ringkasan: https://repository.ipb.ac.id/handle/123456789/79055
- **pan2023** — Pan, H., Sun, J., Xu, T., Teng, F., Wei, Z. (2023). Seasonal variations of tidal currents in the deep Timor Passage. Frontiers in Marine Science, 10, 1135911. https://doi.org/10.3389/fmars.2023.1135911 (akses terbuka)
- **ray2019** — Ray, R.D., Susanto, R.D. (2019). A fortnightly atmospheric 'tide' at Bali caused by oceanic tidal mixing in Lombok Strait. Geoscience Letters, 6, 6. https://doi.org/10.1186/s40562-019-0135-1 (akses terbuka)
- **simanjuntak2022** — Simanjuntak, F., Lin, T.-H. (2022). Monsoon effects on chlorophyll-a, sea surface temperature, and Ekman dynamics variability along the southern coast of Lesser Sunda Islands and its relation to ENSO and IOD based on satellite observations. Remote Sensing, 14(7), 1682. https://doi.org/10.3390/rs14071682 (akses terbuka)
- **susanto2022** — Susanto, R.D., Ray, R.D. (2022). Seasonal and interannual variability of tidal mixing signatures in Indonesian seas from high-resolution sea surface temperature. Remote Sensing, 14(8), 1934. https://doi.org/10.3390/rs14081934 (akses terbuka)