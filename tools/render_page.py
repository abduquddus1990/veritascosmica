"""Istalgan deterministik sahifani (window.DUR + window.render(t)) videoga render qilish.
  python tools/render_page.py <sahifa yo'li?query> <out.mp4> [--fps 30] [--cpu] [--music cc0.mp3] [--preview 1,2.5]
Misol: python tools/render_page.py "templates/planet/venus.html?lang=uz" build/venus_uz.mp4 --music music.mp3
"""
import argparse, http.server, socketserver, subprocess, threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True
    request_queue_size = 64


class Hh(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **kw): super().__init__(*a, directory=str(ROOT), **kw)
    def log_message(s, *a): pass


def render(page, out, fps=30, cpu=False, preview=None, w=1080, h=1920):
    from playwright.sync_api import sync_playwright
    srv = Srv(("127.0.0.1", 0), Hh)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    args = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] if cpu else \
           ["--use-angle=d3d11", "--ignore-gpu-blocklist"]
    with sync_playwright() as p:
        b = p.chromium.launch(args=args)
        pg = b.new_page(viewport={"width": w, "height": h})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/{page}")
        try:
            pg.wait_for_function("window.ready===true", timeout=180000)
        except Exception:
            raise SystemExit("Sahifa tayyor bo'lmadi: " + " | ".join(errs[:5]))
        if preview:
            for t in preview:
                pg.evaluate(f"window.render({t})")
                pg.screenshot(path=str(Path(out).with_name(f"{Path(out).stem}_{t:05.2f}.jpg")), type="jpeg", quality=85)
        else:
            n = int(pg.evaluate("window.DUR") * fps)
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
            t0 = time.time()
            for i in range(n):
                pg.evaluate(f"window.render({i / fps})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=94))
            ff.stdin.close(); ff.wait()
            print(f"render {n} kadr, {time.time() - t0:.0f}s")
        b.close()
        if errs:
            print("⚠️ sahifa xatolari:", errs[:3])
    srv.shutdown()
    return errs


def mux(video, music, out, dur, fade_out=1.5):
    af = f"afade=t=in:d=0.5,afade=t=out:st={max(dur - fade_out, 0):.2f}:d={fade_out},loudnorm=I=-14:TP=-1.5:LRA=11"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-stream_loop", "-1", "-i", music, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", out], check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("page"); ap.add_argument("out")
    ap.add_argument("--fps", type=int, default=30); ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--music"); ap.add_argument("--preview")
    a = ap.parse_args()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    pv = [float(x) for x in a.preview.split(",")] if a.preview else None
    if a.music and not pv:
        raw = str(Path(a.out).with_name(Path(a.out).stem + "_raw.mp4"))
        render(a.page, raw, a.fps, a.cpu)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw]))
        mux(raw, a.music, a.out, dur)
    else:
        render(a.page, a.out, a.fps, a.cpu, pv)
