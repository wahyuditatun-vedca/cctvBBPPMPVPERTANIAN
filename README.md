# MONITORING CCTV BBPPMPV PERTANIAN

Dashboard pemantauan multi-kamera berbasis **Streamlit** untuk
Balai Besar Pengembangan Penjaminan Mutu Pendidikan Vokasi Pertanian
(Kemendikdasmen).

Mendukung tiga jenis sumber per kamera:

| Jenis | Contoh alamat | Akses |
|---|---|---|
| YouTube Live | `https://youtube.com/watch?v=ABC123` atau ID saja | Dari mana saja (internet) |
| HLS `.m3u8` (MediaMTX) | `http://192.168.1.10:8888/cam1/index.m3u8` | Jaringan lokal / VPN |
| Snapshot ISAPI Hikvision | `http://IP_KAMERA/ISAPI/Streaming/channels/101/picture` | Jaringan lokal / VPN |

> Browser tidak dapat memutar RTSP secara langsung. Untuk RTSP Hikvision,
> relay dulu via FFmpeg → YouTube, atau MediaMTX → HLS.

---

## Instalasi

### Linux / Debian / Ubuntu (termasuk server CasaOS)

```bash
unzip BBPPMPV-CCTV-Monitor.zip
cd cctv_monitor
bash install.sh
```

Installer akan membuat virtual environment, memasang dependensi, membuat
`run.sh`, dan **menawarkan pemasangan systemd service** agar aplikasi
berjalan otomatis saat server boot.

Jalankan manual:

```bash
bash run.sh
# akses: http://IP-SERVER:8501
```

### Windows

1. Pasang Python 3.9+ dari python.org (centang **Add Python to PATH**).
2. Ekstrak zip, klik dua kali `install.bat`.
3. Jalankan dengan `run.bat` → buka `http://localhost:8501`.

---

## Konfigurasi awal (WAJIB)

1. **Logo** — ganti `assets/logo.png` dengan logo resmi Kemendikdasmen
   (format PNG, latar transparan, ±512×512 px). File bawaan hanya placeholder.
2. **PIN Admin** — ubah `admin_pin` di `config.json`
   (bawaan: `bbppmpv2026`). PIN dipakai untuk membuka mode admin
   (tambah/ubah/hapus kamera) di panel samping.

## Penggunaan

1. Buka aplikasi → klik ikon `»` kiri atas untuk membuka panel samping.
2. Masukkan PIN admin → **Masuk**.
3. **Tambah Kamera**: isi nama titik, lokasi, jenis sumber, alamat stream.
4. Data kamera tersimpan di `cameras.json` (sisi server) — semua pengguna
   yang membuka dashboard melihat daftar yang sama.
5. Tata letak grid bisa diatur: Auto / 1 / 2 / 3 kolom.

## Struktur paket

```
cctv_monitor/
├── app.py                 # aplikasi utama Streamlit
├── cameras.json           # data kamera (dibuat/diubah dari UI)
├── config.json            # PIN admin
├── requirements.txt
├── install.sh             # installer Linux + opsi systemd
├── install.bat            # installer Windows
├── assets/logo.png        # GANTI dengan logo resmi
└── .streamlit/config.toml # tema gelap ruang kendali
```

## Catatan jaringan

- Sumber **HLS/Snapshot** hanya tampil jika perangkat yang membuka dashboard
  berada satu jaringan (atau VPN) dengan kamera/server MediaMTX.
- Jika dashboard diakses via **HTTPS** (mis. di balik reverse proxy),
  URL HLS/Snapshot juga harus HTTPS (kebijakan mixed-content browser).
- URL snapshot berformat `http://user:pass@...` sering diblokir browser
  modern; lebih aman aktifkan autentikasi *digest* di sisi proxy atau
  gunakan MediaMTX.

## Troubleshooting

| Gejala | Penyebab umum | Solusi |
|---|---|---|
| Tile YouTube hitam | Siaran belum live / video private | Pastikan status live & *Unlisted* |
| NO SIGNAL pada HLS | Beda jaringan, atau mixed-content | Cek URL dari browser langsung |
| Port 8501 bentrok | Aplikasi lain memakai port | Ubah port di `.streamlit/config.toml` |
| Service mati setelah boot | systemd belum di-enable | `sudo systemctl enable --now cctv-monitor` |
