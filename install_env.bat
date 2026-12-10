@echo off
REM ===== Membuat environment Python "ospan-k19" (cukup sekali) =====
cd /d "%~dp0"
call conda env list | findstr /B /C:"ospan-k19 " >nul
if %errorlevel%==0 (
    echo Environment sudah ada, memperbarui...
    call conda env update -n ospan-k19 -f environment.yml --prune
) else (
    echo Membuat environment baru, bisa 5-20 menit...
    call conda env create -f environment.yml
)
if errorlevel 1 (
    echo.
    echo [GAGAL] Pembuatan environment gagal. Foto/salin pesan di atas dan kirim ke Claude.
    pause
    exit /b 1
)
call conda activate ospan-k19
python -c "import xarray, copernicusmarine, argopy, gsw; print('CEK PAKET OK')"
echo.
echo Selesai. Lanjut: login_copernicus.bat
pause
