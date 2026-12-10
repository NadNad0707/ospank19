# OSPAN Kelompok 19 — Selat Ombai dan Laut Sawu: "Arlindo berubah di jalan?"

Tugas Besar Oseanografi Pantai, FITB ITB. Wilayah 119–126° BT; 8–11° LS.

- **Pertanyaan pemangku kepentingan (DKP NTT / TNP Laut Sawu):** kapan dan di mana Laut Sawu paling subur, dan apakah tahun IOD mengubahnya?
- **Klaim yang diuji:** "Massa air Arlindo keluar ke Samudra Hindia dengan sifat yang sama seperti saat masuk dari Pasifik."

## Struktur repositori
```
config.yaml            semua parameter (periode, domain, kotak, penampang, ID dataset)
environment.yml        environment Python (conda-forge)
install_env.bat, login_copernicus.bat, jalankan_moke.bat, jalankan_nadila.bat
scripts/common/        fungsi bersama (k19.py) + cek dataset
scripts/moke/          SST & klorofil-a (D4, D5, D10)
scripts/nadila/        GLORYS, Arlindo, T-S, Kz (D6, D9)
data/raw/              data mentah (TIDAK di-commit; dibuat ulang oleh script unduh)
data/derived/<nama>/   data turunan yang dibaca dashboard
data/metadata/         metadata tiap unduhan (produk, ID, versi, domain, periode, tanggal unduh)
figures/<nama>/        gambar
docs/                  panduan tiap script (rumus, asumsi, keterbatasan)
```
Cara menjalankan: lihat `CARA_MENJALANKAN.md`. Prediksi H3 dan perbandingannya: `prediksi/PREDIKSI_H3.md` dan `data/derived/prediksi/tabel_prediksi_vs_data.csv`.

## Data yang dipakai (periode 2005-01-01 s/d 2024-12-31)
| Kode | Data | Produk / dataset ID (yang benar-benar terpakai) | Script |
|---|---|---|---|
| D4 | SST OSTIA L4 harian 0,05° | CMEMS `SST_GLO_SST_L4_REP_OBSERVATIONS_010_011`, dataset `METOFFICE-GLO-SST-L4-REP-OBS-SST` (semua tahun dari seri reprocessed) | moke/01 |
| D5 | Klorofil-a L4 gap-free harian 4 km | CMEMS `OCEANCOLOUR_GLO_BGC_L4_MY_009_104`, dataset `cmems_obs-oc_glo_bgc-plankton_my_l4-gapfree-multi-4km_P1D` (semua tahun seri MY) | moke/02 |
| D10 | DMI (HadISST) dan ONI | NOAA PSL `dmi.had.long.data`, NOAA CPC `oni.ascii.txt` | moke/04 |
| D6 | GLORYS12 bulanan (T,S,u,v; 0–2000 m) dan harian (penampang Ombai) | CMEMS `GLOBAL_MULTIYEAR_PHY_001_030`, dataset `cmems_mod_glo_phy_my_0.083deg_P1M-m` dan `..._P1D-m` (semua tahun seri `my`) | nadila/01–02 |
| D9 | Argo (mode standard) | Argo GDAC via argopy 1.5.0 | nadila/03 |

Versi, domain, periode, dan tanggal unduh setiap file tercatat di `data/metadata/metadata_*.csv`
(versi dataset Copernicus dilengkapi dengan `python scripts/common/lengkapi_metadata_versi.py`).

**Catatan data:**
- SST MUR 0,01° (script moke/03) **tidak dapat diakses dari Indonesia** selama pengerjaan (server ERDDAP NOAA/USF time-out). Semua analisis SST memakai OSTIA.
- Dataset interim (`myint`) dan near-real-time tidak terpakai, karena seri reprocessed/MY sudah mencakup 2005–2024.
- Profil Argo: kotak Pasifik 608 profil (2007–2023), kotak Banda 50 profil (3 float, Sep 2017–Des 2018), kotak Sawu tidak ada profil.
- Data mentah (`data/raw`) tidak di-commit; dapat diunduh ulang dengan script.

## Pembagian kerja
Moke: SST & klorofil · Azka: pasut, batimetri, internal tide · Raza: angin, indeks iklim, Ekman ·
Nadila: GLORYS, Arlindo, massa air · Nadia: integrasi dashboard & laporan.

## Bagian Azka (pasut, batimetri, internal tide)
- Data olahan: `data/derived/azka/` (h/U³ 1/8°, arus pasut HAMTIDE11a, U_eq bulanan 2005–2024, M10, tabel penampang). Grid α internal tide 15″ (27 MB) tidak disertakan; ada di paket asli Azka.
- Sumber: ETOPO 2022 v1 15″ (NOAA NCEI, doi:10.25921/fd45-gt74), HAMTIDE11a (Taguchi dkk., 2014, ICDC Hamburg), World Ocean Atlas 2023 (NOAA NCEI). TPXO9/FES dan GEBCO diganti HAMTIDE11a dan ETOPO 2022 karena bisa diunduh tanpa akun.
- Kode: `scripts/azka/` (notebook + `m10_rasio_U3_purnama_perbani.py`). Laporan: `docs/azka/`. Gambar: `figures/azka/`.

## Bagian Raza (angin ERA5, transpor Ekman, indeks iklim)
- Data olahan: `data/derived/raza/` (Mₙ bulanan per segmen, klimatologi, komposit fase IOD, regresi IOD–ENSO, DMI, Niño3.4) dan `data/derived/raza/era5/` (stres angin dan variabel instan ERA5 bulanan 0,25°, 5–14 °LS, 115–130 °BT).
- Sumber: ERA5 monthly averaged data on single levels (ECMWF/Copernicus CDS); DMI (NOAA PSL), Niño3.4 (NOAA). Metadata: `data/metadata/metadata_*_raza.*`.
- Kode: `scripts/raza/` (notebook Colab). Interpretasi: `docs/raza/`. Gambar: `figures/raza/`. Konvensi: Mₙ > 0 = menjauhi pantai (upwelling).
