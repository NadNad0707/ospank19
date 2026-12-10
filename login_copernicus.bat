@echo off
REM ===== Login Copernicus Marine (cukup sekali per laptop) =====
cd /d "%~dp0"
call conda activate ospan-k19
echo Masukkan username dan password akun Copernicus Marine.
echo (Saat mengetik password, layar memang tidak menampilkan apa-apa. Ketik saja lalu Enter.)
copernicusmarine login
pause
