#!/usr/bin/env bash
# ============================================================
#  INSTALLER — MONITORING CCTV BBPPMPV PERTANIAN (Streamlit)
#  Target: Debian / Ubuntu (termasuk server CasaOS)
#  Jalankan:  bash install.sh
# ============================================================
set -e

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
PORT=8501

echo "=============================================="
echo " Instalasi Monitoring CCTV BBPPMPV Pertanian"
echo " Direktori: $APP_DIR"
echo "=============================================="

# 1. Cek Python 3
if ! command -v python3 >/dev/null 2>&1; then
  echo "[!] Python 3 tidak ditemukan. Memasang..."
  sudo apt-get update && sudo apt-get install -y python3 python3-venv python3-pip
fi
python3 -c 'import sys; assert sys.version_info >= (3,9), "Butuh Python >= 3.9"' \
  || { echo "[X] Versi Python terlalu lama (butuh >= 3.9)."; exit 1; }

# 2. Pastikan modul venv tersedia
python3 -m venv --help >/dev/null 2>&1 || sudo apt-get install -y python3-venv

# 3. Buat virtual environment
if [ ! -d "$APP_DIR/venv" ]; then
  echo "[*] Membuat virtual environment..."
  python3 -m venv "$APP_DIR/venv"
fi

# 4. Install dependensi
echo "[*] Memasang dependensi..."
"$APP_DIR/venv/bin/pip" install --upgrade pip -q
"$APP_DIR/venv/bin/pip" install -r "$APP_DIR/requirements.txt" -q

# 5. Skrip jalankan manual
cat > "$APP_DIR/run.sh" <<EOF
#!/usr/bin/env bash
cd "$APP_DIR"
exec "$APP_DIR/venv/bin/streamlit" run app.py --server.port $PORT
EOF
chmod +x "$APP_DIR/run.sh"

echo ""
echo "[OK] Instalasi selesai."
echo "     Jalankan manual : bash $APP_DIR/run.sh"
echo "     Akses di        : http://IP-SERVER:$PORT"
echo ""

# 6. Tawarkan systemd service (auto-start saat boot)
read -r -p "Pasang sebagai service systemd (jalan otomatis saat boot)? [y/N] " yn
if [[ "$yn" =~ ^[Yy]$ ]]; then
  SVC=/etc/systemd/system/cctv-monitor.service
  sudo tee "$SVC" >/dev/null <<EOF
[Unit]
Description=Monitoring CCTV BBPPMPV Pertanian (Streamlit)
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$APP_DIR
ExecStart=$APP_DIR/venv/bin/streamlit run $APP_DIR/app.py --server.port $PORT
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
  sudo systemctl daemon-reload
  sudo systemctl enable --now cctv-monitor.service
  echo "[OK] Service aktif. Cek: sudo systemctl status cctv-monitor"
fi

echo ""
echo "CATATAN PENTING:"
echo " 1. Ganti assets/logo.png dengan logo resmi Kemendikdasmen."
echo " 2. Ganti PIN admin di config.json (bawaan: bbppmpv2026)."
