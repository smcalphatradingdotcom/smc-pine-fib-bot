from film import *
import sys
ep=sys.argv[1]; serve(8455)
with sync_playwright() as p:
    pg=page(p,8455,1,ep+'.html'); open(f'{ep}/cover.png','wb').write(base64.b64decode(pg.evaluate('cover()')))
