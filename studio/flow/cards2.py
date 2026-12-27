"""cards2.py EP NAME NEXTEP NEXTNAME: gold text for the title card, end card and cover on the VAJRAVERSE title picture"""
import sys,base64,cv2
from playwright.sync_api import sync_playwright
ep,name,nep,nname=sys.argv[1:5]
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
i=cv2.resize(cv2.imread('tl.png'),(1080,1920),interpolation=cv2.INTER_LANCZOS4);cv2.imwrite('tb.jpg',i,[1,96])
css=f"""<style>@font-face{{font-family:R;src:url(data:font/ttf;base64,{b('fonts/Ramabhadra.ttf')})}}@font-face{{font-family:C;src:url(data:font/ttf;base64,{b('fonts/barlow-latin-700-normal.ttf')})}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;position:relative;text-align:center;color:#fff;background:transparent}}.a{{position:absolute;left:40px;right:40px}}
.g{{font-family:R;background:linear-gradient(#fff3c4,#f0c060 45%,#a86a1e 60%,#f6d88a);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 3px 2px #000) drop-shadow(0 0 22px #19c8ff66)}}
.e{{font-family:C;letter-spacing:.42em;margin-right:-.42em;color:#dff8ff;text-shadow:0 0 18px #22d0ff,0 2px 6px #000}}
.l{{height:3px;margin:18px auto;width:560px;background:linear-gradient(90deg,#0000,#5fe4ff,#0000)}}</style>"""
T=lambda n,nm,s:f'<div class="e" style="font-size:{s}px">EPISODE {n}</div><div class="l"></div><div class="g" style="font-size:{int(s*2.05)}px;line-height:1.45;margin-top:-10px">{nm}</div>'
P={'title':f'<div class="a" style="top:1330px">{T(ep,name,56)}</div>',
'cover':f'<img src="data:image/jpeg;base64,{b("tb.jpg")}" style="position:absolute;left:0;top:0"><div class="a" style="top:1300px">{T(ep,name,62)}</div>',
'end':f'<div class="a" style="top:1310px">{T(nep,nname,52)}<div class="g" style="font-size:66px;line-height:1.45;margin-top:-10px">త్వరలో</div><div class="e" style="font-size:40px;letter-spacing:.06em;margin-top:26px">FOLLOW @vajraverse.telugu</div></div>'}
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':1080,'height':1920})
    for k,h in P.items(): pg.set_content(css+h);pg.wait_for_timeout(400);pg.screenshot(path=k+'2.png',omit_background=True)
