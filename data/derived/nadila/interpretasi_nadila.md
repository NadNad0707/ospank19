# Interpretasi Arlindo & massa air Selat Ombai–Laut Sawu (Nadila)
*DRAF. Baca, pahami, dan sesuaikan sebelum dikumpulkan. Angka diambil dari `ringkasan_angka_nadila.md` (GLORYS12 2005–2024 dan Argo).*

## 1. Besar dan variasi musiman transpor Ombai
Transpor rata-rata di penampang 125° BT adalah **5,5 Sv ke barat** (keluar Laut Banda), dengan simpangan baku harian 3,3 Sv dan rentang −4,0 s/d 16,0 Sv. Nilai ini berada di dalam rentang pengamatan mooring INSTANT (4,9 Sv ± 30 %). Siklus musimannya memiliki **dua puncak**, yaitu Desember–Januari (±8 Sv) dan Juni (±7,3 Sv), serta **dua minimum pada April dan Oktober** (3,3 dan 4,0 Sv). Minimum ini bertepatan dengan masa peralihan monsun, sama seperti pada pengamatan.

Minimum pada masa peralihan sesuai dengan pengamatan mooring yang dirangkum Fritz dkk. (2023), yang juga mencatat bahwa reanalisis cenderung meremehkan efek gelombang Kelvin musiman. Struktur vertikalnya berubah menurut musim. Lapisan **0–150 m** membawa hampir separuh transpor, terkuat pada Agustus (4,1 Sv) dan terlemah pada Januari (0,5 Sv). Sebaliknya, lapisan **150–700 m** terkuat pada Desember–Januari (4,5–5,4 Sv). Jadi saat monsun barat aliran keluar berpindah ke bawah permukaan. Pada SON tahun IOD+, transpor lebih kecil sekitar 1,1 Sv, sedangkan pada IOD− lebih besar sekitar 1,5 Sv. Sampelnya hanya 4 dan 2 tahun, dan semua tahun IOD+ juga tahun El Niño.

## 2. Perubahan sifat massa air Pasifik → Banda → Sawu (uji klaim)
Ukuran yang dipakai adalah **amplitudo punuk salinitas maksimum** (inti air termoklin Pasifik, sekitar 110–190 m):

| | Pasifik | Banda | Sawu |
|---|---|---|---|
| GLORYS | 0,57 | 0,54 | 0,43 |
| Argo | 0,35 | 0,20 | — (tidak ada profil) |

- Menurut **Argo**, dari Pasifik ke Banda punuk salinitas maksimum tersisa **58 %**, dan punuk salinitas minimum (air menengah, sekitar 300–360 m) tersisa hanya **18 %**. Profil Argo di Banda hampir seragam antara 150–350 m (34,55 vs 34,54), tanda bahwa kedua ekstrem sudah hampir hilang.
- Menurut **GLORYS**, punuk salinitas maksimum tersisa 79 % dari Banda ke Sawu, dan punuk salinitas minimum Banda tidak lagi terdeteksi di Sawu.
- Kesimpulan: **klaim "Arlindo keluar dengan sifat yang sama seperti saat masuk dari Pasifik" SALAH.** Volume air memang terus mengalir keluar (±5,5 Sv di Ombai), tetapi ekstrem salinitas khas Pasifik terkikis di sepanjang jalan. Massa air yang keluar adalah air yang sudah diubah di laut Indonesia.

## 3. Kz yang diperlukan dan artinya
Dengan model difusi 1-D, pengikisan dari Banda ke Sawu dalam GLORYS memerlukan **Kz ≈ 2,4 × 10⁻⁴ m² s⁻¹**. Nilai ini berorde sama dengan rata-rata hasil parameterisasi mixing pasut (1,5 × 10⁻⁴; Koch-Larrouy dkk., 2007). Pengukuran INDOMIX memberi 5 × 10⁻⁴ sampai 5 × 10⁻¹ di selat/ambang, sedangkan di Laut Banda hanya ±10⁻⁶ seperti laut terbuka (Koch-Larrouy dkk., 2015). Artinya **mixing di jalur Arlindo sangat kuat dan terpusat di selat dan ambang**, bukan merata di cekungan, sesuai dengan pengadukan oleh pasut dan internal tide. Energi pengadukan di Ombai saat purnama sekitar 23 kali lebih besar daripada saat perbani (hasil model pasut Azka).

Ada dua hal yang perlu diperhatikan pada angka ini:
1. Waktu tempuh 26 hari memakai kecepatan lapisan atas di dalam selat (0,33 m/s) untuk seluruh jalur, sehingga terlalu pendek. Akibatnya Kz bisa terlalu besar.
2. Untuk leg Pasifik–Banda dengan asumsi waktu tempuh yang sama, **Kz dari Argo 4–6 kali lebih besar daripada dari GLORYS**. Rasio ini tidak bergantung pada asumsi kecepatan.

## 4. Keterbatasan reanalisis (B4)
Di pintu masuk Pasifik, salinitas maksimum GLORYS (34,84) berada di antara nilai Argo (34,77 dari profil rata-rata; 34,88 dari rata-rata maksimum per profil), jadi model cocok. Di **Laut Banda, GLORYS terlalu asin sekitar 0,3 psu** (34,88; Argo 34,55–34,57; pengamatan CTD juga di bawah 34,55). Artinya model **mengaduk terlalu lemah**. Hal ini wajar karena reanalisis tidak memodelkan pasut dan internal tide secara eksplisit, dan grid 1/12° hanya memberi ±8 titik melintang Selat Ombai. Hal ini sesuai dengan Koch-Larrouy dkk. (2007): dengan pengadukan pasut, salinitas maksimum terkikis di sepanjang jalur masuk (terutama di ambang Dewakang, serta di Laut Halmahera dan Seram), sehingga air asin tidak sampai ke Laut Banda. Konsekuensinya, GLORYS **meremehkan** perubahan massa air, sehingga perubahan yang sebenarnya lebih besar daripada yang ditunjukkan model.

Keterbatasan lain:
- Model Kz 1-D mengabaikan adveksi vertikal, percampuran lateral, dan air dari jalur lain, serta menganggap Kz merata sepanjang jalur. Padahal mixing terpusat di selat dan ambang.
- Laut Sawu tidak memiliki profil Argo. Kotak Banda hanya memiliki 50 profil dari 3 float pada September 2017 – Desember 2018, sehingga perbandingan Argo vs GLORYS di Banda mewakili periode itu saja, bukan rata-rata 2005–2024. Kotak Pasifik lebih baik (608 profil, 2007–2023).
- Kecepatan leg Pasifik–Banda adalah asumsi (0,2 m/s), sehingga nilai Kz mutlak leg itu tidak pasti, tetapi perbandingan Argo vs GLORYS tetap berlaku.
- Periode GLORYS (2005–2024) berbeda dengan periode INSTANT (2004–2006).

**Sumber yang dikutip:** Gordon dkk. (2010), Dyn. Atmos. Oceans 50(2):115–128; Fritz dkk. (2023), Ocean Sci. 19:1203–1223; Koch-Larrouy dkk. (2007), Geophys. Res. Lett. 34:L04604; Koch-Larrouy dkk. (2015), Deep-Sea Res. I 106:136–153; Gordon, Ffield & Ilahude (1994), J. Geophys. Res. 99(C9):18235–18242.
