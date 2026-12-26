import sys,http.server,threading,functools,base64,time,subprocess,os
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
HERE=os.path.dirname(os.path.abspath(__file__))
def serve(port):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(H,directory=HERE)); threading.Thread(target=s.serve_forever,daemon=True).start()
def page(p,port,q,html):
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page()
    pg.on('console',lambda m:print(m.type,m.text) if m.type in('error','warning') and 'GPU stall' not in m.text else 0); pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto(f'http://127.0.0.1:{port}/{html}?q={q}'); pg.wait_for_function('window.READY',timeout=180000); return pg
if __name__=='__main__':  # film.py page.html scale out.jpg cols t t t ...
    from PIL import Image; import io
    html,q,out,cols=sys.argv[1],float(sys.argv[2]),sys.argv[3],int(sys.argv[4]); port=8200+os.getpid()%700; serve(port)
    with sync_playwright() as p:
        pg=page(p,port,q,html); I=pg.evaluate('INFO')
        if len(sys.argv)<6: print(I); sys.exit()
        a=time.time(); im=[Image.open(io.BytesIO(base64.b64decode(pg.evaluate(f'grab({t})')))) for t in sys.argv[5:]]; print(round(time.time()-a,1),'s')
        w,h=im[0].size; S=Image.new('RGB',(w*cols,h*-(-len(im)//cols)))
        for i,m in enumerate(im): S.paste(m,(i%cols*w,i//cols*h))
        S.save(out,quality=90)
