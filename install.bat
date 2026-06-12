@echo off
REM ============================================================
REM  INSTALLER - MONITORING CCTV BBPPMPV PERTANIAN (Windows)
REM  Syarat: Python 3.9+ sudah terpasang (python.org, centang
REM  "Add Python to PATH" saat instalasi)
REM ============================================================
cd /d "%~dp0"
echo ==============================================
echo  Instalasi Monitoring CCTV BBPPMPV Pertanian
echo ==============================================

python --version >nul 2>&1
if errorlevel 1 (
  echo [X] Python tidak ditemukan. Pasang dari https://www.python.org/downloads/
  echo     dan centang "Add Python to PATH", lalu jalankan ulang installer ini.
  pause
  exit /b 1
)

if not exist venv (
  echo [*] Membuat virtual environment...
  python -m venv venv
)

echo [*] Memasang dependensi...
venv\Scripts\pip install --upgrade pip -q
venv\Scripts\pip install -r requirements.txt -q

echo @echo off> run.bat
echo cd /d "%%~dp0">> run.bat
echo venv\Scripts\streamlit run app.py --server.port 8501>> run.bat

echo.
echo [OK] Instalasi selesai.
echo      Jalankan: klik dua kali run.bat
echo      Akses di: http://localhost:8501
echo.
echo CATATAN: ganti assets\logo.png dengan logo resmi Kemendikdasmen,
echo          dan ganti PIN admin di config.json (bawaan: bbppmpv2026).
pause
