@echo off
REM ===== Prediksi H3 - Kelompok 19 =====
REM   jalankan_prediksi.bat           -> cek prediksi terkunci + bandingkan dengan data
REM   jalankan_prediksi.bat bandingkan-> hanya membandingkan
cd /d "%~dp0"
set PYTHONUTF8=1
call conda activate ospan-k19
if /I "%1"=="bandingkan" goto BANDING
python scripts\prediksi\01_hitung_prediksi.py
if errorlevel 1 goto GAGAL
:BANDING
python scripts\prediksi\02_bandingkan_prediksi.py
if errorlevel 1 goto GAGAL
echo.
echo ===== SELESAI. Tabel: data\derived\prediksi\tabel_prediksi_vs_data.csv =====
pause
exit /b 0
:GAGAL
echo [GAGAL] Salin pesan error di atas dan kirim ke Claude.
pause
exit /b 1
