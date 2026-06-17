"""
Komponen peta Leaflet untuk ditanam ke Streamlit via st.components.v1.html().

CARA KERJA KOMUNIKASI KLIK -> PYTHON:
1. Peta dirender SATU KALI di dalam iframe (iframe ini persisten,
   tidak ikut rerender saat Streamlit rerun, SELAMA parameter
   widget_code yang dikirim ke html() tidak berubah).
2. Saat marker diklik, JS menjalankan:
       window.parent.postMessage({type: "cctv_click", id: "<id_kamera>"}, "*")
   DAN sebagai fallback yang lebih mudah dibaca Streamlit murni
   (tanpa custom component JS-Python bridge), kita juga update
   query param URL parent:
       window.parent.history.pushState(...) -> tidak reliable di semua versi Streamlit
   sehingga pendekatan yang dipakai di sini: window.parent.location.hash
   diubah ke "#cam=<id_kamera>", lalu di sisi Python kita pakai
   streamlit-javascript untuk membaca window.location.hash secara
   periodik (lihat app.py).
3. Pendekatan ini TIDAK memicu reload iframe peta, karena hash change
   tidak menyebabkan parent reload halaman -- hanya event 'hashchange'.
"""

def build_map_html(cameras, height=520):
    markers_js = []
    for cam in cameras:
        color = "#2ecc71" if cam["status"] == "online" else "#7f8c8d"
        # escape kutip untuk aman disisipkan ke string JS
        name_escaped = cam["name"].replace("'", "\\'")
        markers_js.append(f"""
        L.circleMarker([{cam['lat']}, {cam['lon']}], {{
            radius: 9,
            fillColor: '{color}',
            color: '#1f4e5f',
            weight: 2,
            fillOpacity: 0.9
        }}).addTo(map)
          .bindTooltip('{name_escaped}', {{direction: 'top', offset: [0, -8]}})
          .on('click', function() {{
              window.parent.location.hash = 'cam={cam["id"]}';
              document.querySelectorAll('.cam-active').forEach(function(el) {{
                  el.classList.remove('cam-active');
              }});
              this._path && this._path.classList.add('cam-active');
          }});
        """)

    markers_block = "\n".join(markers_js)

    html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<style>
  html, body {{ margin:0; padding:0; height:100%; }}
  #map {{ width:100%; height:{height}px; border-radius:8px; }}
  .leaflet-tooltip {{ font-family: Arial, sans-serif; font-size:12px; }}
  path.cam-active {{ filter: drop-shadow(0 0 6px #e74c3c); }}
  .legend {{
      position:absolute; bottom:18px; left:18px; z-index:1000;
      background:rgba(255,255,255,0.92); padding:8px 12px; border-radius:6px;
      font-family:Arial, sans-serif; font-size:12px; box-shadow:0 1px 4px rgba(0,0,0,0.3);
  }}
  .legend span {{ display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:6px; }}
</style>
</head>
<body>
<div id="map"></div>
<div class="legend">
  <div><span style="background:#2ecc71;"></span>Online</div>
  <div><span style="background:#7f8c8d;"></span>Offline</div>
</div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
  var map = L.map('map', {{ scrollWheelZoom: true }}).setView([-6.8169, 107.1392], 12);
  L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
      maxZoom: 19,
      attribution: '&copy; OpenStreetMap contributors'
  }}).addTo(map);

  {markers_block}
</script>
</body>
</html>
"""
    return html
