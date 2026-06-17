"""
Dashboard CCTV: Peta interaktif (Leaflet) + panel live stream (go2rtc).

CATATAN PENTING SOAL ARSITEKTUR (baca sebelum modifikasi):

1. Peta dirender via st.components.v1.html(). Iframe ini TIDAK akan
   rerender ulang selama string HTML yang dikirim tidak berubah --
   karena itu fungsi build_map_html() dipanggil sekali per run dan
   hasilnya harus deterministik (tidak mengandung nilai acak/timestamp)
   agar Streamlit tidak menganggapnya widget baru.

2. Klik marker mengubah window.parent.location.hash (lihat map_component.py).
   Untuk membaca hash itu balik ke Python, dipakai streamlit_javascript.
   Ini menjalankan st_javascript() yang SECARA INHEREN memicu rerun
   Streamlit setiap kali dipanggil dan mengembalikan nilai berbeda.
   Konsekuensinya: setiap klik marker = 1 rerun Streamlit. Peta itu
   sendiri tidak reload (karena html-nya sama), tapi panel video di
   bawahnya akan re-render dengan stream_id baru.

3. GO2RTC_BASE_URL menentukan dari mana video diambil. Jika server
   go2rtc belum aktif/belum dikonfigurasi, video akan gagal load --
   ini DIDETEKSI secara sederhana (cek status kamera dummy), bukan
   dengan benar-benar mengetes koneksi ke go2rtc (itu akan menambah
   latensi tiap render). Saat go2rtc sudah jalan, ganti
   GO2RTC_BASE_URL ke alamat server kamu yang sebenarnya.
"""

import streamlit as st
from streamlit_javascript import st_javascript
from cameras_data import CAMERAS, GROUPS
from map_component import build_map_html

st.set_page_config(page_title="Dashboard CCTV", layout="wide")

# ---- Konfigurasi yang WAJIB disesuaikan saat go2rtc sudah siap ----
GO2RTC_BASE_URL = "http://192.168.1.50:1984"   # ganti dengan IP server go2rtc kamu
GO2RTC_READY = False  # set True setelah server go2rtc benar-benar aktif dan stream_id terdaftar

# ---- State ----
if "selected_cam" not in st.session_state:
    st.session_state.selected_cam = None

st.title("Dashboard Pemantauan CCTV")
st.caption("Data lokasi: dummy area Cianjur. Ganti cameras_data.py dengan titik kamera asli.")

col_map, col_video = st.columns([3, 2], gap="medium")

with col_map:
    st.subheader("Peta Lokasi Kamera")
    map_html = build_map_html(CAMERAS, height=560)
    st.components.v1.html(map_html, height=570, scrolling=False)

    # Baca hash dari URL parent (di-set oleh JS saat marker diklik)
    current_hash = st_javascript("window.parent.location.hash")
    if current_hash and current_hash.startswith("#cam="):
        clicked_id = current_hash.replace("#cam=", "")
        cam_ids = [c["id"] for c in CAMERAS]
        if clicked_id in cam_ids:
            st.session_state.selected_cam = clicked_id

with col_video:
    st.subheader("Live Stream")

    selected = st.session_state.selected_cam
    cam = next((c for c in CAMERAS if c["id"] == selected), None)

    if cam is None:
        st.info("Klik salah satu titik kamera pada peta untuk menampilkan live stream.")
    else:
        st.markdown(f"**{cam['name']}**")
        st.caption(f"Kelompok: {cam['group']}  |  Status: {cam['status']}")

        if cam["status"] == "offline":
            st.warning("Kamera ini berstatus offline pada data dummy. Stream tidak akan tersedia.")
        elif not GO2RTC_READY:
            st.warning(
                "Server go2rtc belum dikonfigurasi (GO2RTC_READY = False). "
                "Ini placeholder -- video sungguhan akan tampil setelah "
                "go2rtc aktif dan GO2RTC_BASE_URL diarahkan ke server yang benar."
            )
            st.code(
                f"{GO2RTC_BASE_URL}/stream.html?src={cam['stream_id']}&mode=webrtc,mse",
                language="text"
            )
        else:
            stream_url = f"{GO2RTC_BASE_URL}/stream.html?src={cam['stream_id']}&mode=webrtc,mse"
            st.components.v1.iframe(stream_url, height=360)

    st.divider()
    st.subheader("Daftar Kamera")
    for group in GROUPS:
        with st.expander(group, expanded=False):
            group_cams = [c for c in CAMERAS if c["group"] == group]
            for c in group_cams:
                badge = "🟢" if c["status"] == "online" else "⚫"
                if st.button(f"{badge} {c['name']}", key=f"btn_{c['id']}", use_container_width=True):
                    st.session_state.selected_cam = c["id"]
                    st.rerun()
