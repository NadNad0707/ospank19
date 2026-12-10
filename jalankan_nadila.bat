@echo off
REM ===== Pipeline NADILA - Kelompok 19 OSPAN =====
REM Pemakaian:  jalankan_nadila.bat          (semua langkah)
REM             jalankan_nadila.bat unduh    (hanya unduh)
REM             jalankan_nadila.bat olah     (hanya olah, setelah unduhan selesai)
cd /d "%~dp0"
set PYTHONUTF8=1
call conda activate ospan-k19
if errorlevel 1 ( echo [GAGAL] environment belum ada, jalankan install_env.bat & pause & exit /b 1 )
if /I "%1"=="olah" goto OLAH

:UNDUH
python scripts\common\cek_dataset.py nadila
if errorlevel 1 goto GAGAL
python scripts\nadila\01_unduh_glorys_bulanan.py
if errorlevel 1 goto GAGAL
python scripts\nadila\02_unduh_glorys_harian_ombai.py
if errorlevel 1 goto GAGAL
python scripts\nadila\03_unduh_argo.py
if errorlevel 1 goto GAGAL
if /I "%1"=="unduh" goto SELESAI

:OLAH
python scripts\nadila\04_transpor_ombai.py
if errorlevel 1 goto GAGAL
python scripts\nadila\05_diagram_ts.py
if errorlevel 1 goto GAGAL
python scripts\nadila\06_estimasi_kz.py
if errorlevel 1 goto GAGAL
python scripts\nadila\07_ringkasan_angka.py
if errorlevel 1 goto GAGAL

:SELESAI
echo.
echo ===== SELESAI. Hasil: data\derived\nadila dan figures\nadila =====
pause
exit /b 0

:GAGAL
echo.
echo [GAGAL] Ada langkah yang error. Salin pesan error di atas dan kirim ke Claude.
echo Langkah unduh yang terputus aman dijalankan ulang (file yang sudah lengkap dilewati).
pause
exit /b 1
