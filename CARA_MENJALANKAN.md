# Cara menjalankan (Windows + Anaconda) — Moke & Nadila

Semua perintah diketik di **Anaconda Prompt** (Start menu → ketik "Anaconda Prompt").
Ketik perintah persis seperti tertulis, lalu tekan **Enter**.

## 0. Persiapan (sekali saja)
1. Buat akun gratis di **https://data.marine.copernicus.eu** (Register). Catat username & password.
2. Ekstrak zip ke folder yang **jalurnya tanpa spasi**, misalnya `D:\ospan-k19`
   (klik kanan zip → *Extract All* → pilih `D:\` → hasilnya `D:\ospan-k19`).
   Kelompok 19 memakai `C:\ospan-k19`; ganti `D:` dengan `C:` di semua perintah di bawah bila perlu.
   Hindari folder OneDrive/Desktop yang tersinkron karena data besar.

## 1. Masuk ke folder proyek
```
D:
cd \ospan-k19
dir
```
`dir` harus menampilkan `environment.yml`, `config.yaml`, `jalankan_moke.bat`, dst.

## 2. Pasang environment (sekali, 5–20 menit)
```
install_env.bat
```
Tunggu sampai muncul `CEK PAKET OK`, lalu tekan tombol apa saja.

## 3. Login Copernicus Marine (sekali per laptop)
```
login_copernicus.bat
```
Ketik username → Enter, password → Enter (password memang tidak terlihat saat diketik).

## 4. Unduh data — bisa bersamaan di DUA jendela Anaconda Prompt
Jendela 1 (Moke):
```
cd /d D:\ospan-k19
jalankan_moke.bat unduh
```
Jendela 2 (Nadila):
```
cd /d D:\ospan-k19
jalankan_nadila.bat unduh
```
- Bisa berjam-jam. Laptop jangan tidur (Settings → Power → Sleep: Never sementara).
- Kalau terputus / muncul `*** PERHATIAN ... GAGAL diunduh`, **jalankan perintah yang sama lagi**.
  File yang sudah lengkap otomatis dilewati.

## 5. Olah data (setelah unduhan lengkap)
```
jalankan_moke.bat olah
jalankan_nadila.bat olah
```
Catatan: jalankan `jalankan_moke.bat olah` lebih dulu, karena Nadila memakai `iod_years.csv`
dari Moke untuk komposit IOD transpor. (Kalau terbalik, cukup ulangi `jalankan_nadila.bat olah`.)

## 6. Periksa 3 gambar CEK dulu
- `figures\moke\00_peta_lokasi_kotak.png` → kotak analisis tidak boleh jatuh di daratan (abu-abu).
- `figures\nadila\00_cek_penampang_ombai.png` → garis merah tebal harus melintang selat Alor–Timor.
- Kalau perlu digeser: buka `config.yaml` dengan Notepad, ubah angka, simpan, lalu ulangi langkah 5.
  (Penampang Ombai yang digeser = unduh ulang: hapus folder `data\raw\glorys_ombai` lalu `jalankan_nadila.bat unduh`.)

## 7. Menjalankan satu langkah saja (misalnya saat dosen minta satu gambar diulang)
```
conda activate ospan-k19
python scripts\moke\08_analisis_selat_purnama_perbani.py
```

## Hasil
| Folder | Isi | Ke GitHub? |
|---|---|---|
| `data\raw` | data mentah unduhan (besar) | tidak |
| `data\antara` | data antara | tidak |
| `data\derived\moke`, `data\derived\nadila` | NetCDF kecil + CSV untuk dashboard | **ya** |
| `data\metadata` | produk, ID, versi, domain, periode, tanggal unduh | **ya** |
| `figures\moke`, `figures\nadila` | gambar PNG | **ya** |
| `data\derived\*\ringkasan_angka_*.md` | angka utama + kerangka interpretasi | **ya** |

Kalau ada error: salin/foto seluruh pesan merah/terakhir di layar dan kirim ke Claude.
