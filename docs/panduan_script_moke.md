# Panduan script Moke — SST & klorofil-a

Tujuan: menjawab **kapan dan di mana Laut Sawu paling dingin/subur**, **apakah IOD mengubahnya**, dan
menyediakan bukti untuk **memisahkan upwelling musiman dari mixing pasut di selat** (B4).

## Gambaran fisis (untuk tanya jawab)
- **Upwelling Ekman pantai.** Musim timur (±Jun–Okt) angin tenggara bertiup ke barat laut, kira-kira
  sejajar pantai selatan Sumba, Sawu, dan Timor. Di belahan bumi selatan (f < 0) transpor Ekman
  mengarah **ke kiri** arah angin, yaitu menjauhi pantai ke selatan. Air permukaan didorong ke lepas pantai, lalu
  air dingin kaya nutrien naik. Tandanya: dingin dan subur **menempel pantai selatan** dengan lebar orde
  radius deformasi R, serta bersifat **musiman**.
- **IOD positif.** Angin tenggara di timur Samudra Hindia menguat dan termoklin di selatan Jawa–Nusa Tenggara
  dangkal (gelombang Kelvin upwelling). Upwelling jadi lebih kuat dan berlangsung lebih lama, biasanya
  SON lebih dingin dan lebih subur.
- **Mixing pasut di selat.** Energi pengadukan sebanding dengan U³. Arus pasut kuat di selat sempit
  (Ombai, Sumba) mengaduk termoklin sampai ke permukaan, sehingga terjadi pendinginan **sepanjang tahun** yang
  berfluktuasi mengikuti siklus **purnama–perbani (14,77 hari)**. Paling dingin biasanya 1–3 hari setelah
  pasang purnama.
- **Logika B4:** pendinginan yang (a) musiman, di pantai selatan, dan ikut IOD → upwelling;
  (b) ada di selat dan memiliki puncak 14,8 hari → mixing pasut. Gabungkan dengan h/U³ (Azka) dan
  transpor Ekman (Raza).

## Urutan script
| Script | Isi | Output utama |
|---|---|---|
| 01 | Unduh OSTIA harian (REP lalu NRT) | `data/raw/ostia` |
| 02 | Unduh klorofil L4 gap-free harian 4 km | `data/raw/klorofil` |
| 03 | Unduh MUR 0,01° (2015–2024) lewat ERDDAP, per bulan. **Tidak dapat diakses dari Indonesia selama pengerjaan, sehingga tidak dipakai** | `data/raw/mur` (kosong) |
| 04 | DMI & ONI, klasifikasi tahun IOD/ENSO | `iod_years.csv` (kirim ke Raza) |
| 05 | QC + rata-rata bulanan + deret harian per kotak | `*_bulanan.nc`, `harian_kotak_*.csv`, `qc_laporan.csv`, gambar 00 |
| 06 | Klimatologi, anomali, bulan puncak | gambar 01–05, `tabel_puncak_musiman.csv` |
| 07 | Komposit IOD+, IOD−, netral | gambar 06–07, `komposit_iod_sst.nc`, `komposit_iod_chl.nc`, `tabel_komposit_iod_kotak.csv`, `korelasi_dmi_kotak.csv` |
| 08 | Spektrum & komposit purnama–perbani (OSTIA; MUR jika tersedia) | gambar 08–09, `tabel_purnama_perbani.csv` |
| 09 | Ringkasan angka otomatis | `ringkasan_angka_moke.md` |

## Pilihan parameter dan alasannya (B2: "jelaskan pilihan parameter")
- **Kotak analisis** (`config.yaml → kotak`): 2 selat (Ombai, Sumba), 3 pantai selatan (Sumba, P. Sawu,
  Timor), 1 laut terbuka (Sawu tengah) sebagai pembanding. Rata-rata kotak memakai bobot cos(lintang).
- **QC:** rentang wajar SST 15–35 °C dan klorofil 0,01–50 mg m⁻³. Spike didefinisikan sebagai
  |x − median 7 hari| > K × 1,4826 × MAD (MAD = median deviasi absolut). K = 10 (config.yaml → qc.ambang_spike_mad). Ambang 5 sempat dicoba dan membuang ±10–16 % hari (termasuk puncak bloom yang nyata), sehingga dinaikkan; produk L4 sudah di-QC oleh penyedianya.
- **Klorofil memakai log10** karena sebarannya lognormal. Anomali +0,3 berarti ±2× normal.
- **Tahun IOD:** rata-rata DMI Sep–Nov (puncak IOD), dengan ambang ±0,4 °C. Uji-t Welch dilakukan per **tahun** (bukan per bulan)
  supaya sampelnya independen.
- **High-pass 31 hari:** membuang musim dan IOD tetapi menyisakan periode 14,8 hari. Spektrum dihitung dengan metode Welch
  (segmen 512 hari).
- **Regresi fase MSf:** SST' = a·cos φ + b·sin φ, dengan φ = fase purnama–perbani dari fase bulan.
  Amplitudo = √(a²+b²). Derajat kebebasan efektif diambil 1 per 7 hari karena data harian saling berkorelasi.
- **OSTIA (dan MUR):** OSTIA dipakai untuk semua analisis (20 tahun). MUR 0,01° semula direncanakan untuk selat, tetapi servernya tidak dapat diakses dari Indonesia. OSTIA hasil interpolasi optimal sehingga lebih halus, dan sinyal kecil di selat bisa teredam (ditulis sebagai keterbatasan).

## Cara membaca hasil
- `tabel_puncak_musiman.csv`: bulan terdingin dan tersubur per kotak. Jika kotak pantai minimum di
  Agu–Sep dan klorofilnya naik beberapa kali lipat, itu tanda upwelling.
- `tabel_purnama_perbani.csv`: kotak selat dengan p < 0,05, rasio puncak spektrum > ~1,5, dan
  amplitudo jelas lebih besar dari kotak pantai/terbuka menunjukkan mixing pasut. Kolom
  `hari_terdingin_relatif_purnama` bernilai positif jika paling dingin terjadi setelah bulan baru/purnama.
- Komposit IOD: anomali SON kotak pantai negatif (dingin) dan klorofil positif saat IOD+ mendukung
  "IOD mengubah kesuburan".

## Keterbatasan (masukkan ke B5)
Klorofil gap-free adalah hasil interpolasi saat berawan. OSTIA meredam front kecil. Komposit IOD tercampur
ENSO (lihat kolom `kelas_enso`) dan jumlah tahunnya sedikit. SST hanya menggambarkan permukaan, sehingga upwelling
yang tertutup lapisan tipis hangat bisa tidak terlihat. Kotak dekat pantai dapat terkena kontaminasi daratan.

## Pertanyaan yang mungkin muncul saat tanya jawab
- Mengapa transpor Ekman di pantai selatan Sumba menjauhi pantai pada musim timur? (aturan kiri di BBS)
- Mengapa log10 untuk klorofil? Mengapa high-pass 31 hari? Apa akibatnya memakai OSTIA (bukan MUR) untuk selat?
- Apa yang terjadi pada sinyal 14,8 hari jika termoklin lebih dalam/dangkal? (dangkal berarti lebih mudah teraduk,
  sehingga amplitudo lebih besar)
- Bagaimana jika angin tenggara melemah atau berbalik? (transpor Ekman ke arah pantai, upwelling berhenti, SST naik)
