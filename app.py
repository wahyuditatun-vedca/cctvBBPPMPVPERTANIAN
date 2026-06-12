# -*- coding: utf-8 -*-
"""
MONITORING CCTV BBPPMPV PERTANIAN
Kementerian Pendidikan Dasar dan Menengah (Kemendikdasmen)

Dashboard pemantauan multi-kamera berbasis Streamlit.
Sumber stream yang didukung per kamera:
  1. YouTube Live (link / ID video)
  2. HLS (.m3u8) — misal dari MediaMTX yang me-relay RTSP Hikvision
  3. Snapshot ISAPI / MJPEG (gambar di-refresh berkala)
"""

import base64
import json
import re
import html as html_lib
from datetime import datetime
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

# ----------------------------------------------------------------------------
# Konfigurasi dasar
# ----------------------------------------------------------------------------
BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "cameras.json"
CONFIG_FILE = BASE_DIR / "config.json"
LOGO_FILE = BASE_DIR / "assets" / "logo.png"

DEFAULT_CONFIG = {"admin_pin": "bbppmpv2026", "judul": "MONITORING CCTV BBPPMPV PERTANIAN"}

st.set_page_config(
    page_title="Monitoring CCTV BBPPMPV Pertanian",
    page_icon="📹",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ----------------------------------------------------------------------------
# Util penyimpanan
# ----------------------------------------------------------------------------
def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def save_json(path: Path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_cameras():
    return load_json(DATA_FILE, [])


def save_cameras(cams):
    save_json(DATA_FILE, cams)


def load_config():
    cfg = load_json(CONFIG_FILE, {})
    return {**DEFAULT_CONFIG, **cfg}


# ----------------------------------------------------------------------------
# Util stream
# ----------------------------------------------------------------------------
YT_RE = re.compile(r"(?:youtube\.com/(?:watch\?v=|live/|embed/)|youtu\.be/)([\w-]{6,})")


def parse_youtube(url: str):
    url = url.strip()
    m = YT_RE.search(url)
    if m:
        return m.group(1)
    if re.fullmatch(r"[\w-]{6,}", url):
        return url
    return None


def esc(s: str) -> str:
    return html_lib.escape(s or "")


# ----------------------------------------------------------------------------
# CSS global — tema ruang kendali
# ----------------------------------------------------------------------------
GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Saira+Condensed:wght@500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

:root{
  --bg:#0E1320; --panel:#161D2E; --line:#27304A;
  --text:#E8EDF5; --muted:#6B7689; --amber:#FFB224; --rec:#FF4545; --ok:#3DDC84;
}
.stApp { background: radial-gradient(1200px 500px at 50% -10%, #16203A 0%, #0E1320 55%) !important; }
header[data-testid="stHeader"]{ background:transparent; }
.block-container{ padding-top:1.0rem; padding-bottom:2rem; max-width:1700px; }

/* ===== Header instansi ===== */
.gov-header{
  display:flex; align-items:center; gap:18px;
  background:linear-gradient(180deg,#141B2C,#101627);
  border:1px solid var(--line); border-left:4px solid var(--amber);
  border-radius:8px; padding:14px 20px; margin-bottom:6px;
}
.gov-header img{ height:64px; width:auto; }
.gov-title{ flex:1; }
.gov-title .t1{
  font-family:'Saira Condensed',sans-serif; font-weight:700; font-size:30px;
  letter-spacing:.06em; color:var(--text); line-height:1.1; text-transform:uppercase;
}
.gov-title .t1 .accent{ color:var(--amber); }
.gov-title .t2{
  font-family:'JetBrains Mono',monospace; font-size:11.5px; color:var(--muted);
  letter-spacing:.04em; margin-top:4px;
}
.gov-status{
  text-align:right; font-family:'JetBrains Mono',monospace; font-size:11px; color:var(--muted);
}
.gov-status .clock{ color:var(--amber); font-size:20px; font-weight:700; display:block; }
.gov-status .live{ color:var(--ok); }
.pulse{ display:inline-block; width:8px; height:8px; border-radius:50%; background:var(--ok);
  animation:pul 2s infinite; margin-right:5px; vertical-align:middle;}
@keyframes pul{0%,100%{opacity:1}50%{opacity:.25}}

.statbar{
  display:flex; gap:20px; font-family:'JetBrains Mono',monospace; font-size:11px;
  color:var(--muted); padding:6px 4px 14px 4px; flex-wrap:wrap;
}
.statbar b{ color:var(--text); }

@media(max-width:760px){
  .gov-header{ flex-direction:column; text-align:center; gap:8px; }
  .gov-status{ text-align:center; }
  .gov-title .t1{ font-size:22px; }
}
</style>
"""

# ----------------------------------------------------------------------------
# Pembuat tile kamera (HTML untuk components.html)
# ----------------------------------------------------------------------------
TILE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
body{background:transparent}
.cam{position:relative;background:#000;border:1px solid #27304A;border-radius:8px;
  overflow:hidden;width:100%;aspect-ratio:16/9;}
.cam iframe,.cam video,.cam img.snap{position:absolute;inset:0;width:100%;height:100%;
  border:0;object-fit:cover;background:#000;}
.osd-top{position:absolute;top:0;left:0;right:0;display:flex;justify-content:space-between;
  padding:8px 10px;font-family:'JetBrains Mono',monospace;font-size:11px;
  background:linear-gradient(180deg,rgba(0,0,0,.65),transparent);pointer-events:none;z-index:5;}
.osd-ch{color:#fff;text-shadow:0 1px 2px #000;font-weight:700;letter-spacing:.04em}
.osd-ch .loc{color:#C9D2E3;font-weight:400;display:block;font-size:10px;margin-top:2px}
.osd-rec{display:flex;align-items:flex-start;gap:5px;color:#fff;text-shadow:0 1px 2px #000;font-weight:700}
.recdot{width:8px;height:8px;border-radius:50%;background:#FF4545;animation:blink 1.2s steps(1) infinite;margin-top:2px}
@keyframes blink{0%,60%{opacity:1}61%,100%{opacity:.15}}
.osd-bottom{position:absolute;bottom:0;left:0;right:0;display:flex;justify-content:space-between;
  padding:8px 10px;font-family:'JetBrains Mono',monospace;font-size:11px;color:#fff;
  text-shadow:0 1px 2px #000;background:linear-gradient(0deg,rgba(0,0,0,.6),transparent);z-index:5;pointer-events:none;}
.offline{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;
  justify-content:center;gap:8px;font-family:'JetBrains Mono',monospace;font-size:12px;color:#6B7689;
  background:repeating-linear-gradient(45deg,#0A0E18,#0A0E18 10px,#0D1220 10px,#0D1220 20px);}
.offline b{color:#FF4545;letter-spacing:.2em;font-size:14px}
@media (prefers-reduced-motion:reduce){.recdot{animation:none}}
</style>
"""

CLOCK_JS = """
<script>
function tick(){
  const now=new Date();
  const t=now.toLocaleTimeString('id-ID',{hour12:false});
  const d=now.toLocaleDateString('id-ID',{day:'2-digit',month:'2-digit',year:'numeric'});
  document.querySelectorAll('.osd-clock').forEach(e=>e.textContent=d+' '+t);
}
setInterval(tick,1000);tick();
</script>
"""


def feed_html(cam: dict) -> str:
    """HTML inti pemutar sesuai jenis sumber."""
    t = cam.get("type")
    url = cam.get("url", "").strip()

    if t == "youtube":
        vid = parse_youtube(url)
        if not vid:
            return '<div class="offline"><b>NO SIGNAL</b><span>ID YouTube tidak valid</span></div>'
        return (
            f'<iframe src="https://www.youtube.com/embed/{vid}'
            f'?autoplay=1&mute=1&playsinline=1&rel=0" '
            f'allow="autoplay; encrypted-media; fullscreen" allowfullscreen '
            f'loading="lazy" title="{esc(cam["name"])}"></iframe>'
        )

    if t == "hls":
        u = json.dumps(url)
        return f"""
        <video id="v" muted autoplay playsinline></video>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/hls.js/1.5.13/hls.min.js"></script>
        <script>
        (function(){{
          const v=document.getElementById('v'); const src={u};
          function dead(msg){{
            v.outerHTML='<div class="offline"><b>NO SIGNAL</b><span>'+msg+'</span></div>';
          }}
          if(window.Hls && Hls.isSupported()){{
            const h=new Hls({{liveSyncDuration:3}});
            h.loadSource(src); h.attachMedia(v);
            h.on(Hls.Events.ERROR,(e,d)=>{{ if(d.fatal) dead('Stream HLS tidak terjangkau'); }});
          }} else if(v.canPlayType('application/vnd.apple.mpegurl')){{
            v.src=src; v.onerror=()=>dead('Stream HLS tidak terjangkau');
          }} else dead('Browser tidak mendukung HLS');
        }})();
        </script>"""

    if t == "snapshot":
        u = json.dumps(url)
        return f"""
        <img class="snap" id="s" alt="{esc(cam['name'])}">
        <script>
        (function(){{
          const img=document.getElementById('s'); const base={u};
          img.onerror=()=>{{ img.outerHTML='<div class="offline"><b>NO SIGNAL</b><span>Snapshot tidak terjangkau</span></div>'; }};
          function r(){{ img.src=base+(base.includes('?')?'&':'?')+'t='+Date.now(); }}
          r(); setInterval(r,2000);
        }})();
        </script>"""

    return '<div class="offline"><b>NO SIGNAL</b><span>Jenis sumber tidak dikenal</span></div>'


def tile_html(cam: dict, channel: int) -> str:
    ch = f"{channel:02d}"
    return f"""<!DOCTYPE html><html><head>{TILE_CSS}</head><body>
    <div class="cam">
      {feed_html(cam)}
      <div class="osd-top">
        <div class="osd-ch">CH {ch} · {esc(cam['name'])}<span class="loc">{esc(cam.get('loc',''))}</span></div>
        <div class="osd-rec"><span class="recdot"></span>LIVE</div>
      </div>
      <div class="osd-bottom">
        <span>{esc(cam.get('type','').upper())}</span>
        <span class="osd-clock">--:--:--</span>
      </div>
    </div>{CLOCK_JS}</body></html>"""


# ----------------------------------------------------------------------------
# Header instansi
# ----------------------------------------------------------------------------
def logo_b64():
    if LOGO_FILE.exists():
        return base64.b64encode(LOGO_FILE.read_bytes()).decode()
    return None


def render_header(cfg, n_cam):
    logo = logo_b64()
    img_tag = (
        f'<img src="data:image/png;base64,{logo}" alt="Logo Kemendikdasmen">'
        if logo
        else ""
    )
    now = datetime.now()
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="gov-header">
          {img_tag}
          <div class="gov-title">
            <div class="t1">MONITORING <span class="accent">CCTV</span> BBPPMPV PERTANIAN</div>
            <div class="t2">KEMENTERIAN PENDIDIKAN DASAR DAN MENENGAH · BALAI BESAR PENGEMBANGAN PENJAMINAN MUTU PENDIDIKAN VOKASI PERTANIAN · CIANJUR</div>
          </div>
          <div class="gov-status">
            <span class="clock">{now.strftime('%H:%M:%S')}</span>
            {now.strftime('%d/%m/%Y')}<br>
            <span class="live"><span class="pulse"></span>SISTEM AKTIF</span>
          </div>
        </div>
        <div class="statbar">
          <span>KAMERA TERDAFTAR: <b>{n_cam}</b></span>
          <span>MODE: <b>{'ADMIN' if st.session_state.get('is_admin') else 'PEMANTAUAN'}</b></span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------------
# Sidebar admin
# ----------------------------------------------------------------------------
TYPE_LABELS = {
    "youtube": "YouTube Live (link / ID)",
    "hls": "HLS — URL .m3u8 (MediaMTX)",
    "snapshot": "Snapshot ISAPI / MJPEG",
}
TYPE_HINTS = {
    "youtube": "Contoh: https://youtube.com/watch?v=ABC123xyz — setel siaran *Unlisted*.",
    "hls": "Contoh: http://192.168.1.10:8888/cam1/index.m3u8 (perlu satu jaringan dengan server).",
    "snapshot": "Contoh: http://IP_KAMERA/ISAPI/Streaming/channels/101/picture — di-refresh tiap 2 detik.",
}


def sidebar_admin(cfg, cameras):
    with st.sidebar:
        st.markdown("### ⚙️ Pengaturan")

        # --- Login admin sederhana ---
        if not st.session_state.get("is_admin"):
            pin = st.text_input("PIN Admin", type="password", key="pin_in")
            if st.button("Masuk", use_container_width=True):
                if pin == cfg["admin_pin"]:
                    st.session_state["is_admin"] = True
                    st.rerun()
                else:
                    st.error("PIN salah.")
            st.caption("Masuk sebagai admin untuk menambah / mengubah kamera.")
            st.divider()
            layout_picker()
            return cameras

        if st.button("Keluar dari mode admin", use_container_width=True):
            st.session_state["is_admin"] = False
            st.rerun()

        st.divider()
        layout_picker()
        st.divider()

        # --- Tambah kamera ---
        st.markdown("#### ➕ Tambah Kamera")
        with st.form("add_cam", clear_on_submit=True):
            name = st.text_input("Nama titik", placeholder="Gerbang Utama")
            loc = st.text_input("Lokasi (opsional)", placeholder="Gedung A — Lantai 1")
            type_label = st.selectbox("Jenis sumber", list(TYPE_LABELS.values()))
            t = [k for k, v in TYPE_LABELS.items() if v == type_label][0]
            url = st.text_input("Alamat stream", placeholder="https://...")
            st.caption(TYPE_HINTS[t])
            ok = st.form_submit_button("Simpan kamera", use_container_width=True)
            if ok:
                if not name.strip() or not url.strip():
                    st.error("Nama titik dan alamat stream wajib diisi.")
                elif t == "youtube" and not parse_youtube(url):
                    st.error("Link / ID YouTube tidak dikenali.")
                else:
                    cameras.append(
                        {
                            "id": f"c{int(datetime.now().timestamp()*1000)}",
                            "name": name.strip(),
                            "loc": loc.strip(),
                            "type": t,
                            "url": url.strip(),
                        }
                    )
                    save_cameras(cameras)
                    st.success("Kamera tersimpan.")
                    st.rerun()

        # --- Ubah / hapus kamera ---
        if cameras:
            st.divider()
            st.markdown("#### ✏️ Ubah / Hapus")
            opsi = {f"CH {i+1:02d} · {c['name']}": c["id"] for i, c in enumerate(cameras)}
            pilih = st.selectbox("Pilih kamera", list(opsi.keys()))
            cam = next(c for c in cameras if c["id"] == opsi[pilih])
            with st.form("edit_cam"):
                name = st.text_input("Nama titik", value=cam["name"])
                loc = st.text_input("Lokasi", value=cam.get("loc", ""))
                cur_label = TYPE_LABELS[cam["type"]]
                type_label = st.selectbox(
                    "Jenis sumber",
                    list(TYPE_LABELS.values()),
                    index=list(TYPE_LABELS.values()).index(cur_label),
                )
                t = [k for k, v in TYPE_LABELS.items() if v == type_label][0]
                url = st.text_input("Alamat stream", value=cam["url"])
                c1, c2 = st.columns(2)
                upd = c1.form_submit_button("Perbarui", use_container_width=True)
                dele = c2.form_submit_button("🗑 Hapus", use_container_width=True)
            if upd:
                if not name.strip() or not url.strip():
                    st.error("Nama dan alamat wajib diisi.")
                elif t == "youtube" and not parse_youtube(url):
                    st.error("Link / ID YouTube tidak dikenali.")
                else:
                    cam.update({"name": name.strip(), "loc": loc.strip(), "type": t, "url": url.strip()})
                    save_cameras(cameras)
                    st.success("Diperbarui.")
                    st.rerun()
            if dele:
                cameras[:] = [c for c in cameras if c["id"] != cam["id"]]
                save_cameras(cameras)
                st.warning("Kamera dihapus.")
                st.rerun()

    return cameras


def layout_picker():
    st.markdown("#### 🖥 Tata letak")
    st.session_state["cols"] = st.radio(
        "Jumlah kolom",
        ["Auto", "1", "2", "3"],
        horizontal=True,
        index=["Auto", "1", "2", "3"].index(st.session_state.get("cols", "Auto")),
        label_visibility="collapsed",
    )


# ----------------------------------------------------------------------------
# Halaman utama
# ----------------------------------------------------------------------------
def main():
    cfg = load_config()
    cameras = load_cameras()
    st.session_state.setdefault("cols", "Auto")

    cameras = sidebar_admin(cfg, cameras)
    render_header(cfg, len(cameras))

    if not cameras:
        st.info(
            "Belum ada kamera terdaftar. Buka panel kiri (ikon » di pojok kiri atas), "
            "masuk sebagai admin, lalu tambahkan titik kamera pertama."
        )
        return

    mode = st.session_state["cols"]
    if mode == "Auto":
        n_cols = 1 if len(cameras) == 1 else (2 if len(cameras) <= 4 else 3)
    else:
        n_cols = int(mode)

    # tinggi tile mengikuti lebar kolom (perkiraan rasio 16:9 di layout wide)
    tile_h = {1: 720, 2: 420, 3: 300}[n_cols]

    rows = [cameras[i : i + n_cols] for i in range(0, len(cameras), n_cols)]
    ch = 1
    for row in rows:
        cols = st.columns(n_cols)
        for col, cam in zip(cols, row):
            with col:
                components.html(tile_html(cam, ch), height=tile_h)
            ch += 1

    st.caption(
        "ⓘ Sumber YouTube dapat diakses dari mana saja. Sumber HLS dan Snapshot hanya dapat "
        "ditampilkan jika perangkat ini berada satu jaringan (atau VPN) dengan kamera/server."
    )


if __name__ == "__main__":
    main()
