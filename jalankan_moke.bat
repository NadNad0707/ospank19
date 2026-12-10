@echo off
REM ===== Pipeline MOKE - Kelompok 19 OSPAN =====
REM Pemakaian:  jalankan_moke.bat          (semua langkah)
REM             jalankan_moke.bat unduh    (hanya unduh)
REM             jalankan_moke.bat olah     (hanya olah, setelah unduhan selesai)
cd /d "%~dp0"
set PYTHONUTF8=1
call conda activate ospan-k19
if errorlevel 1 ( echo [GAGAL] environment belum ada, jalankan install_env.bat & pause & exit /b 1 )
if /I "%1"=="olah" goto OLAH

:UNDUH
python scripts\common\cek_dataset.py moke
if errorlevel 1 goto GAGAL
python scripts\moke\01_unduh_ostia.py
if errorlevel 1 goto GAGAL
python scripts\moke\02_unduh_klorofil.py
if errorlevel 1 goto GAGAL
python scripts\moke\03_unduh_mur.py
if errorlevel 1 goto GAGAL
python scripts\moke\04_unduh_indeks_iklim.py
if errorlevel 1 goto GAGAL
if /I "%1"=="unduh" goto SELESAI

:OLAH
python scripts\moke\05_qc_dan_bulanan.py
if errorlevel 1 goto GAGAL
python scripts\moke\06_klimatologi_anomali.py
if errorlevel 1 goto GAGAL
python scripts\moke\07_komposit_iod.py
if errorlevel 1 goto GAGAL
python scripts\moke\08_analisis_selat_purnama_perbani.py
if errorlevel 1 goto GAGAL
python scripts\moke\09_ringkasan_angka.py
if errorlevel 1 goto GAGAL

:SELESAI
echo.
echo ===== SELESAI. Hasil: data\derived\moke dan figures\moke =====
pause
exit /b 0

:GAGAL
echo.
echo [GAGAL] Ada langkah yang error. Salin pesan error di atas dan kirim ke Claude.
echo Langkah unduh yang terputus aman dijalankan ulang (file yang sudah lengkap dilewati).
pause
exit /b 1
