# Panduan script Nadila — GLORYS, Arlindo, dan karakter massa air

Tujuan: menguji klaim **"massa air Arlindo keluar dengan sifat yang sama seperti saat masuk dari
Pasifik"** dengan (1) transpor di Selat Ombai, (2) diagram T–S hulu vs hilir, dan (3) Kz yang diperlukan.

## Gambaran fisis (untuk tanya jawab)
- **Arlindo** (Indonesian Throughflow) mengalir dari Pasifik lewat Laut Sulawesi, Selat Makassar,
  dan Lifamatola ke Laut Banda, lalu keluar ke Samudra Hindia lewat Selat Lombok, **Selat Ombai**, dan
  Celah Timor. Penggeraknya adalah beda tinggi muka laut Pasifik–Samudra Hindia.
- **Massa air Pasifik** membawa **salinitas maksimum** di termoklin atas (air subtropis Pasifik Utara, ±100–200 m)
  dan **salinitas minimum** di lapisan menengah (±300–500 m).
- **Mixing kuat** oleh pasut dan internal tide di ambang dan selat Indonesia mengikis kedua ekstrem itu.
  Akibatnya kurva T–S di hilir menjadi lebih "lurus" dan seragam. Jika ekstrem di Laut Sawu jauh lebih kecil daripada di
  Pasifik/Banda, **klaim tersebut salah** (atau benar sebagian, misalnya hanya volumenya yang terus mengalir,
  sedangkan sifatnya berubah).
- **Keterbatasan reanalisis:** GLORYS tidak memodelkan pasut secara eksplisit dan resolusinya 1/12°, sehingga
  internal tide dan mixing-nya diparameterisasi. Kz "efektif" yang dibutuhkan untuk menjelaskan pengikisan
  bisa berbeda dari Kz di model. Ini bahan untuk bagian B4.

## Urutan script
| Script | Isi | Output utama |
|---|---|---|
| 01 | GLORYS bulanan 3D (T,S,u,v; 0–2000 m): kotak utama + kotak Pasifik | `data/raw/glorys` |
| 02 | GLORYS harian, irisan penampang Ombai (semua kedalaman) | `data/raw/glorys_ombai` |
| 03 | Argo per tahun (argopy) | `data/raw/argo` |
| 04 | Transpor Ombai: harian, bulanan, klimatologi, IOD, penampang | gambar 00–03, `transpor_ombai_*.csv` |
| 05 | Profil rata-rata kotak, diagram T–S, ekstrem salinitas | gambar 04–05, `profil_rerata_kotak.csv`, `ekstrem_salinitas.csv` |
| 06 | Estimasi Kz + uji kepekaan | gambar 06, `estimasi_kz.csv`, `kepekaan_kz.csv` |
| 07 | Ringkasan angka otomatis | `ringkasan_angka_nadila.md` |

## Rumus
**Transpor** (script 04):
T = −Σ_z Σ_y u · dz · dy, dengan 1 Sv = 10⁶ m³ s⁻¹.
- u = kecepatan zonal GLORYS (timur positif). Tanda minus membuat aliran **ke barat** (keluar Banda)
  bernilai positif.
- dy = R·(π/180)·Δlat (R = 6.371 km). Penampangnya meridional pada bujur di `config.yaml`.
- dz = tebal sel, dengan batas sel di titik tengah antar-kedalaman pusat sel.
- Kecepatan rata-rata lapisan = |T_lapisan| / luas penampang lapisan (dipakai di Kz).
- Pembanding: pengukuran mooring program INSTANT 2004–2006 (Sprintall dkk., 2009, *JGR*).
  **Ambil angkanya langsung dari paper** sebelum dikutip.

**Pembanding Argo** (script 05–06): profil Argo dirata-ratakan per kotak dalam bin 25 m (minimal 10 titik/bin), lalu ekstrem salinitas & Kz dihitung dengan cara yang sama seperti GLORYS (kolom `sumber`/`sumber_data`). Ini menguji apakah GLORYS terlalu lemah mengaduk (S-maks Banda terlalu asin).

**T–S** (script 05): θ = suhu potensial (GLORYS `thetao`; Argo dikonversi dengan TEOS-10 `gsw.pt0_from_t`),
S = salinitas praktis, dan kontur σ₀ = densitas potensial − 1000 kg m⁻³.

**Kz** (script 06), dengan model difusi 1-D pada punuk ekstrem salinitas yang terbawa arus:
A_hilir = A_hulu · exp(−Kz m² τ), m = π/h
→ **Kz = ln(A_hulu/A_hilir) · h² / (π² τ)**, τ = L/U
- A = amplitudo ekstrem terhadap garis latar linier di jendela kedalaman (`config.yaml → kz`)
- h = lebar punuk pada setengah amplitudo di hulu
- L = panjang jalur Banda → Ombai → Sawu (titik-titik di config), U = kecepatan lapisan dari script 04
- Skala kasar pembanding: Kz ~ h²/τ. Uji kepekaan: U ±50 %, h ±30 %.
- Leg Pasifik → Banda memakai **kecepatan asumsi** (config) karena Selat Makassar tidak diunduh. Ganti nilainya dengan
  angka dari literatur yang benar-benar dibaca, atau laporkan sebagai asumsi.

## Pilihan parameter dan alasannya
- **GLORYS bulanan** untuk T–S dan klimatologi, karena variasi harian tidak diperlukan dan ukurannya ±1/30 data harian.
  **Harian hanya di penampang**, supaya variabilitas transpor (termasuk intramusiman) tetap terlihat.
- **Kotak hulu Banda** 126–130° BT; 5–7° LS: di tengah Laut Banda, jauh dari pantai.
  **Kotak hilir Sawu** 121–124° BT; 9–10,5° LS. **Kotak Pasifik** 124–127° BT; 3–6° LU (Laut Sulawesi timur,
  dekat pintu masuk) dipakai sebagai acuan "sifat saat masuk".
- **Jendela S-maks 40–350 m, S-min 250–900 m**: mencakup kedalaman tipikal kedua ekstrem. Periksa gambar 05
  dan geser jika ekstremnya berada di tepi jendela.
- **Seri `my` + `myint`:** reanalisis utama berakhir sekitar 2021, sisanya diambil dari seri interim (dicatat di metadata).

## Cek setelah dijalankan
1. `figures/nadila/00_cek_penampang_ombai.png`: garis merah tebal harus menutup selat dari Alor ke Timor.
   Jika ada peringatan "penampang tidak diapit daratan", perlebar `lintang_min/maks`.
2. Tanda transpor: rata-rata harus **positif** (ke barat). Jika negatif, cek bujur penampang.
3. Gambar 05: ekstrem tidak berada tepat di tepi jendela.

## Keterbatasan (masukkan ke B5)
Resolusi 1/12° hanya memberi beberapa titik melintang selat. Mixing internal tide diparameterisasi.
Sel dasar parsial tidak dihitung persis. Model Kz 1-D mengabaikan adveksi vertikal, percampuran lateral, dan
masuknya air dari jalur lain (misalnya Laut Flores, Lifamatola). Sebaran profil Argo sebelum ±2008 sedikit.

## Pertanyaan yang mungkin muncul saat tanya jawab
- Mengapa transpor di Ombai bervariasi musiman? (monsun, gelombang Kelvin dari Samudra Hindia)
- Apa yang terjadi pada Kz yang diperlukan jika U dua kali lebih besar? (τ setengahnya, sehingga Kz dua kali)
- Mengapa salinitas maksimum lebih cepat hilang daripada minimum (atau sebaliknya)? (kaitkan dengan h dan kedalaman)
- Bagaimana jika termoklin dangkal 30 m? (stratifikasi atas lebih kuat, mixing di permukaan lebih efektif mendinginkan SST)
