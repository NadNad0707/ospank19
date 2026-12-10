# Metadata data (dihasilkan otomatis oleh skrip)

Dibuat (UTC): 2026-12-09T09:18:15+00:00

Domain konfigurasi AREA [N, W, S, E]: [-5, 115, -14, 130]
Periode konfigurasi: 2005-2024

## Berkas ERA5 (monthly means)

### inst_2005-2024.nc

- Ukuran: 3.915 MB; diubah (UTC): 2026-12-07T03:16:07+00:00
- SHA-256: `e5768bd025bed68ee0254a71b78ad1a71775ba47a81f2d0b208918bfb5155148`
- Dimensi: {'valid_time': 240, 'latitude': 37, 'longitude': 61}
- Waktu: 240 langkah (240 unik), 2005-01-01 s.d. 2024-12-01; jam stempel asli ['00:00']
- Lintang: -14.0 s.d. -5.0 (37 titik, resolusi 0.25°, urutan menurun)
- Bujur: 115.0 s.d. 130.0 (61 titik, resolusi 0.25°, urutan menaik)
- Domain sesuai konfigurasi AREA: ya
- Atribut global `history`: 2026-12-07T02:12 GRIB to CDM+CF via cfgrib-0.9.15.1/ecCodes-2.48.2 with {"source": "tmpdnzufu4d/data.grib", "filter_by_keys": {"stream": ["moda"], "stepType": ["avgua"]}, "encode_cf": ["parameter", "time", "geography", "vertical"]}
- Atribut global `Conventions`: CF-1.7
- Atribut global `institution`: European Centre for Medium-Range Weather Forecasts

| variabel | nama panjang | satuan | min | maks | rata-rata | % hilang |
|---|---|---|---|---|---|---|
| u10 | 10 metre U wind component | m s**-1 | -9.042 | 9.003 | -1.003 | 0.0 |
| v10 | 10 metre V wind component | m s**-1 | -4.916 | 7.515 | 1.008 | 0.0 |
| msl | Mean sea level pressure | Pa | 1.004e+05 | 1.016e+05 | 1.01e+05 | 0.0 |
| t2m | 2 metre temperature | K | 292.2 | 304.6 | 300.4 | 0.0 |

### stres_2005-2024.nc

- Ukuran: 1.754 MB; diubah (UTC): 2026-12-07T08:14:30+00:00
- SHA-256: `1cc3264727a1a7c0f5163866ad21e4b310d21bb55402101309a44a1d18e5a72b`
- Dimensi: {'valid_time': 240, 'latitude': 37, 'longitude': 61}
- Waktu: 240 langkah (240 unik), 2005-01-01 s.d. 2024-12-01; jam stempel asli ['06:00']
- Lintang: -14.0 s.d. -5.0 (37 titik, resolusi 0.25°, urutan menurun)
- Bujur: 115.0 s.d. 130.0 (61 titik, resolusi 0.25°, urutan menaik)
- Domain sesuai konfigurasi AREA: ya
- Atribut global `history`: 2026-12-07T08:15 GRIB to CDM+CF via cfgrib-0.9.15.1/ecCodes-2.48.2 with {"source": "tmptjihtynd/data.grib", "filter_by_keys": {"stream": ["moda"], "stepType": ["avgad"]}, "encode_cf": ["parameter", "time", "geography", "vertical"]}
- Atribut global `Conventions`: CF-1.7
- Atribut global `institution`: European Centre for Medium-Range Weather Forecasts

| variabel | nama panjang | satuan | min | maks | rata-rata | % hilang |
|---|---|---|---|---|---|---|
| avg_iews | Time-mean eastward turbulent surface stress | N m**-2 | -0.9771 | 0.8798 | -0.0133 | 0.0 |
| avg_inss | Time-mean northward turbulent surface stress | N m**-2 | -0.5199 | 0.5847 | 0.01096 | 0.0 |

## Indeks iklim

### dmi_2005_2024.csv

- Ukuran: 0.006 MB; diubah (UTC): 2026-12-07T02:33:50+00:00
- SHA-256: `9f992993113b4cecf6988d7820dad7bfe2ad564ff999af2ae75b0e9504a673f6`
- Baris: 240; kolom: ['tahun', 'bulan', 'DMI', 'waktu']
- Tahun: 2005-2024
- DMI: min -0.757, maks 0.964, rata-rata 0.0791, hilang 0

### iod_years.csv

- Ukuran: 0.001 MB; diubah (UTC): 2026-12-08T19:12:45+00:00
- SHA-256: `99dd54594a062382093d756f994fbb741268e1b74e4d3a50c3dc7700b2dda6cd`
- Baris: 20; kolom: ['tahun', 'dmi_son', 'kelas_iod', 'oni_son', 'kelas_enso']
- Tahun: 2005-2024
- dmi_son: min -0.427, maks 0.897, rata-rata 0.0955, hilang 0
- oni_son: min -1.54, maks 2.28, rata-rata -0.033, hilang 0
- kelas_iod: {'netral': 14, 'IOD+': 4, 'IOD-': 2}
- kelas_enso: {'El Nino': 7, 'La Nina': 7, 'netral': 6}

### klasifikasi_iod_dipakai_2005_2024.csv

- Ukuran: 0.001 MB; diubah (UTC): 2026-12-09T05:51:41+00:00
- SHA-256: `81e802866187406827241f21663681ffa14f2a35be3ad4cdcc20b0eb890e2d23`
- Baris: 20; kolom: ['tahun', 'DMI_SON', 'Nino34_SON', 'fase_IOD', 'kelas_ENSO', 'kategori']
- Tahun: 2005-2024
- DMI_SON: min -0.427, maks 0.897, rata-rata 0.0955, hilang 0
- Nino34_SON: min -1.54, maks 2.28, rata-rata -0.033, hilang 0
- fase_IOD: {'netral': 14, 'positif': 4, 'negatif': 2}
- kelas_ENSO: {'El Nino': 7, 'La Nina': 7, 'netral': 6}
- kategori: {'netral': 14, 'IOD_bersama_ENSO': 5, 'IOD_murni': 1}

### nino34_2005_2024.csv

- Ukuran: 0.006 MB; diubah (UTC): 2026-12-07T02:33:52+00:00
- SHA-256: `4497cd10427e688c1533ea072bc48d5c7540968e10e2ea8d16194ab37e07e229`
- Baris: 240; kolom: ['tahun', 'bulan', 'Nino34', 'waktu']
- Tahun: 2005-2024
- Nino34: min -1.79, maks 2.57, rata-rata -0.0127, hilang 0

## Catatan

- Jam stempel waktu asli berbeda antarberkas {'inst_2005-2024.nc': ['00:00'], 'stres_2005-2024.nc': ['06:00']}; diseragamkan ke tanggal 1 pukul 00:00 saat pengolahan.
- ID dataset tidak tertulis di berkas NetCDF. Nilai berikut berasal dari konfigurasi unduhan: reanalysis-era5-single-levels-monthly-means (ERA5 monthly averaged data on single levels).
- Tanggal unduh tidak tersimpan di berkas. Kolom diubah_utc (waktu berkas ditulis/disalin) hanya perkiraan, dan atribut global "history" berisi cap waktu konversi di CDS bila ada.
