"""
Data dummy titik CCTV — area Cianjur.
Struktur ini meniru pola pengelompokan pada web ATCS Cianjur:
setiap "ruas/lokasi" bisa punya beberapa kamera (multi-arah).

PENTING: koordinat di bawah adalah ESTIMASI kasar berdasarkan nama tempat
yang umum dikenal di Cianjur, BUKAN hasil pengukuran GPS aktual.
Sebelum dipakai produksi, ganti dengan koordinat presisi (ambil dari
Google Maps: klik kanan lokasi > klik koordinat untuk copy lat,long).

Field 'stream_id' mengacu ke nama stream yang akan didaftarkan di
go2rtc.yaml (lihat dokumen panduan go2rtc sebelumnya).
Jika go2rtc belum aktif, 'stream_id' boleh dibiarkan apa adanya —
aplikasi akan menampilkan placeholder, bukan error.
"""

CAMERAS = [
    # --- Simpang 4 Bojong ---
    {"id": "bojong_ptz1", "name": "Simpang 4 Bojong PTZ 1", "group": "Ruas Jalan Raya Bandung",
     "lat": -6.8169, "lon": 107.1125, "stream_id": "bojong_ptz1", "status": "online"},
    {"id": "bojong_ptz2", "name": "Simpang 4 Bojong PTZ 2", "group": "Ruas Jalan Raya Bandung",
     "lat": -6.8171, "lon": 107.1129, "stream_id": "bojong_ptz2", "status": "online"},

    # --- SP3 Ciranjang ---
    {"id": "ciranjang_cianjur", "name": "SP3 Ciranjang Arah Cianjur", "group": "Ruas Jalan Raya Bandung",
     "lat": -6.8205, "lon": 107.2350, "stream_id": "ciranjang_cianjur", "status": "online"},
    {"id": "ciranjang_bandung", "name": "SP3 Ciranjang Arah Bandung", "group": "Ruas Jalan Raya Bandung",
     "lat": -6.8208, "lon": 107.2353, "stream_id": "ciranjang_bandung", "status": "offline"},

    # --- Masjid Al-Zabbar ---
    {"id": "alzabbar_masjid", "name": "Ruas Jl Raya Bandung Masjid Al-Zabbar", "group": "Ruas Jalan Raya Bandung",
     "lat": -6.8230, "lon": 107.1980, "stream_id": "alzabbar_masjid", "status": "online"},
    {"id": "alzabbar_restarea", "name": "Rest Area Masjid Al-Zabbar", "group": "Ruas Jalan Raya Bandung",
     "lat": -6.8233, "lon": 107.1984, "stream_id": "alzabbar_restarea", "status": "online"},

    # --- Simpang 4 Pramuka ---
    {"id": "pramuka_ptz2", "name": "Simpang 4 Pramuka PTZ 2", "group": "Simpang 4 Pramuka",
     "lat": -6.8186, "lon": 107.1392, "stream_id": "pramuka_ptz2", "status": "online"},
    {"id": "pramuka_selatan", "name": "Pramuka Arah Lingkar Selatan", "group": "Simpang 4 Pramuka",
     "lat": -6.8188, "lon": 107.1395, "stream_id": "pramuka_selatan", "status": "online"},
    {"id": "pramuka_hafiz", "name": "Pramuka Arah Dr. Hafiz", "group": "Simpang 4 Pramuka",
     "lat": -6.8190, "lon": 107.1398, "stream_id": "pramuka_hafiz", "status": "offline"},

    # --- Simpang 4 Dishub ---
    {"id": "dishub_bandung", "name": "Simpang 4 Dishub Arah Bandung", "group": "Simpang 4 Dishub",
     "lat": -6.8175, "lon": 107.1410, "stream_id": "dishub_bandung", "status": "online"},
    {"id": "dishub_ramayana", "name": "Simpang 4 Dishub Arah Ramayana", "group": "Simpang 4 Dishub",
     "lat": -6.8177, "lon": 107.1413, "stream_id": "dishub_ramayana", "status": "online"},

    # --- Cipanas Puncak ---
    {"id": "pasar_cipanas", "name": "Ruas Jl Pasar Cipanas", "group": "Ruas Jalan Raya Cipanas Puncak",
     "lat": -6.7350, "lon": 107.0285, "stream_id": "pasar_cipanas", "status": "online"},
    {"id": "sp3_cibodas", "name": "SP3 Cibodas", "group": "Ruas Jalan Raya Cipanas Puncak",
     "lat": -6.7400, "lon": 107.0210, "stream_id": "sp3_cibodas", "status": "online"},
    {"id": "botol_kecap", "name": "Botol Kecap Ciloto", "group": "Ruas Jalan Raya Cipanas Puncak",
     "lat": -6.7180, "lon": 107.0150, "stream_id": "botol_kecap", "status": "offline"},

    # --- Bundaran Gentur ---
    {"id": "gentur_muwardi", "name": "Gentur Dari Arah Dr. Muwardi", "group": "Bundaran Lampu Gentur",
     "lat": -6.8160, "lon": 107.1455, "stream_id": "gentur_muwardi", "status": "online"},
    {"id": "gentur_selakopi", "name": "Gentur Dari Arah Selakopi", "group": "Bundaran Lampu Gentur",
     "lat": -6.8163, "lon": 107.1458, "stream_id": "gentur_selakopi", "status": "online"},

    # --- Ruas Sukabumi ---
    {"id": "warungkondang", "name": "Simpang 4 Warungkondang", "group": "Ruas Jalan Raya Sukabumi",
     "lat": -6.8550, "lon": 107.0850, "stream_id": "warungkondang", "status": "online"},

    # --- Tugu Pandan Wangi ---
    {"id": "pandanwangi_sukabumi", "name": "Pandan Wangi Dari Arah Sukabumi", "group": "Tugu Pandan Wangi",
     "lat": -6.8100, "lon": 107.1300, "stream_id": "pandanwangi_sukabumi", "status": "online"},
    {"id": "pandanwangi_cianjur", "name": "Pandan Wangi Dari Arah Cianjur", "group": "Tugu Pandan Wangi",
     "lat": -6.8103, "lon": 107.1303, "stream_id": "pandanwangi_cianjur", "status": "online"},

    # --- Alun-Alun & Pusat Kota ---
    {"id": "alun_alun", "name": "Alun-Alun Cianjur", "group": "Ruas Jalan Raya Siliwangi",
     "lat": -6.8168, "lon": 107.1392, "stream_id": "alun_alun", "status": "online"},
    {"id": "tugu_tauhid", "name": "Tugu Tauhid", "group": "Ruas Jalan Raya Siliwangi",
     "lat": -6.8155, "lon": 107.1380, "stream_id": "tugu_tauhid", "status": "online"},
    {"id": "rsud_sayang", "name": "Simpang 3 RSUD Cianjur", "group": "Simpang 3 RSUD Sayang",
     "lat": -6.8210, "lon": 107.1450, "stream_id": "rsud_sayang", "status": "offline"},
]

GROUPS = sorted(set(c["group"] for c in CAMERAS))
