@echo off
REM Mulakan pelayan FAMA dan buka borang anggaran dalam pelayar.
REM Jangan tutup tetingkap ini selagi aplikasi digunakan.
cd /d "%~dp0"
start "" http://127.0.0.1:5000/anggaran
python app.py
pause
