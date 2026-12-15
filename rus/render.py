"""render.py PAGE stills t1,t2  |  render.py PAGE video out.mp4 fps [i/n] ; PAGE e.g. samsung.html?dur=21"""
import sys,os,subprocess,threading,http.server,socketserver
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=ROOT,**k)
    def log_message(s,*a):pass
srv=socketserver.TCPServer(('127.0.0.1',0),H);port=srv.server_address[1];threading.Thread(target=srv.serve_forever,daemon=True).start()
page,mode=sys.argv[1],sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.on('pageerror',lambda e:print('ERR',e,flush=True));pg.on('console',lambda m:print('JS',m.text) if m.type=='error' else None)
    pg.goto(f'http://127.0.0.1:{port}/rus/{page}');pg.wait_for_function('window.ready===true',timeout=60000)
    if mode=='stills':
        os.makedirs('st',exist_ok=True)
        for t in sys.argv[3].split(','):
            pg.evaluate(f'window.render({t})');pg.screenshot(path=f'st/{t}.jpg',quality=85)
    else:
        out=sys.argv[3];fps=int(sys.argv[4]);dur=pg.evaluate('window.DUR');n=int(dur*fps);i0,i1=0,n
        if len(sys.argv)>5:k,m=map(int,sys.argv[5].split('/'));i0,i1=n*k//m,n*(k+1)//m
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(fps),'-c:v','mjpeg','-i','-',
            '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(i0,i1):
            pg.evaluate(f'window.render({i/fps})');ff.stdin.write(pg.screenshot(type='jpeg',quality=90))
        ff.stdin.close();ff.wait();print('done',out,flush=True)
    b.close()
