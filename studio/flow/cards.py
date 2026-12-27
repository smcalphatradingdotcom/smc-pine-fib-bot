import sys,os,base64
from playwright.sync_api import sync_playwright
ep,name,nep,nname=sys.argv[1:5]
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
css=f"""<style>@font-face{{font-family:R;src:url(data:font/ttf;base64,{b('fonts/Ramabhadra.ttf')})}}@font-face{{font-family:B;src:url(data:font/ttf;base64,{b('fonts/bowlby-one-latin-400-normal.ttf')})}}@font-face{{font-family:C;src:url(data:font/ttf;base64,{b('fonts/barlow-latin-700-normal.ttf')})}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;position:relative;text-align:center;color:#fff;background:transparent}}
.g{{font-family:B;background:linear-gradient(#fff6c8,#ffc531 55%,#ff8a1f);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 6px 0 #3a1470) drop-shadow(0 0 26px #000a)}}
.t{{font-family:R;color:#fff;text-shadow:0 5px 0 #3a1470,0 0 30px #000c,0 0 60px #000a}}.c{{font-family:C;letter-spacing:.06em;text-shadow:0 3px 12px #000c}}.a{{position:absolute;left:50px;right:50px}}</style>"""
L=f'data:image/png;base64,{b("logo_round.png")}'
P={'title':f'<div class="a" style="top:215px"><div class="g" style="font-size:66px">VAJRAVERSE</div><div class="c" style="font-size:50px;margin-top:6px">EPISODE {ep}</div><div class="t" style="font-size:92px;line-height:1.25;margin-top:6px">{name}</div></div>',
'end':f'<div class="a" style="top:330px"><img src="{L}" style="width:270px;border-radius:50%;box-shadow:0 0 50px #7d5cff"><div class="c" style="font-size:76px;margin-top:46px">EPISODE {nep}</div><div class="t" style="font-size:104px;line-height:1.25;margin-top:8px">{nname}</div><div class="g" style="font-size:96px;margin-top:26px;font-family:R">రేపు!</div><div class="c" style="display:inline-block;margin-top:64px;font-size:58px;background:#6a3df0;border-radius:60px;padding:20px 60px;text-shadow:none">+ FOLLOW</div><div class="c" style="font-size:54px;margin-top:30px;letter-spacing:.02em">@vajraverse.telugu</div></div>',
'cover':f'<div class="a" style="top:250px"><div class="g" style="font-size:112px;line-height:1">VAJRAVERSE</div></div><div class="a" style="top:1240px"><div class="c" style="display:inline-block;font-size:72px;background:#6a3df0;border-radius:20px;padding:8px 40px;text-shadow:none">EPISODE {ep}</div><div class="t" style="font-size:138px;line-height:1.2;margin-top:18px">{name}</div></div>'}
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':1080,'height':1920})
    for k,h in P.items(): pg.set_content(css+h);pg.wait_for_timeout(300);pg.screenshot(path=k+'.png',omit_background=True)
