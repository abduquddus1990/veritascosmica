"""3D sahna sahifasini kadrma-kadr render qilish (bo'lak bilan).
  python tools/render3d.py <stem> <W> <H> <k> <m> <out.mp4>
  stem: <seriya>__<qism>  →  episodes/<seriya>/<stem>.json + output/long/<stem>/timeline.json (+ episodes/<seriya>/scenes.js)
  k/m: bo'lak raqami / jami bo'laklar
"""
import sys, os, subprocess, threading, http.server, socketserver, time
from playwright.sync_api import sync_playwright
ep, W, H, k, m, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
series = ep.split("__")[0]
q = f"ep={ep}&json=episodes/{series}/{ep}.json"
if os.path.exists(os.path.join(ROOT, "episodes", series, "scenes.js")):
    q += f"&scenes=episodes/{series}/scenes.js"
FPS = 30


class Hh(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **kw): super().__init__(*a, directory=ROOT, **kw)
    def log_message(s, *a): pass


srv = socketserver.TCPServer(("127.0.0.1", 0), Hh)
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": W, "height": H})
    pg.on("pageerror", lambda e: print("ERR", e, flush=True))
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/solar/space.html?{q}")
    pg.wait_for_function("window.ready===true", timeout=300000)
    n = int(pg.evaluate("window.DUR") * FPS)
    i0, i1 = n * k // m, n * (k + 1) // m
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(i0, i1):
        pg.evaluate(f"window.render({i / FPS})")
        ff.stdin.write(pg.screenshot(type="jpeg", quality=93))
        if (i - i0) % 300 == 0:
            print(f"{ep} [{k}/{m}] {i - i0}/{i1 - i0}  {time.time() - t0:.0f}s", flush=True)
    ff.stdin.close(); ff.wait(); b.close()
    print(f"done {out} frames {i0}-{i1} in {time.time() - t0:.0f}s", flush=True)
