import sys,threading,http.server,base64,io,json,os
from playwright.sync_api import sync_playwright
from PIL import Image
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude',**k)
    def log_message(s,*a): pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8155),Q); threading.Thread(target=sv.serve_forever,daemon=True).start()
only=sys.argv[1] if len(sys.argv)>1 else ''; O='/home/claude/manual/out'; os.makedirs(O,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:print('LOG',m.text[:300]) if m.type=='error' else None)
    g.goto('http://127.0.0.1:8155/site/index.html'); g.wait_for_selector('#s-round'); g.wait_for_timeout(800)
    g.add_script_tag(url='/site/manual.js'); g.add_script_tag(url='/manual/bake.js')
    r=g.evaluate("async o=>bake(await(await fetch('/manual/mkit.json')).json(),o)",only)
    for k,v in r.items(): Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))).convert('RGB').save(f'{O}/{k}.png')
names=sorted(r); n=5; w,h=380,320; S=Image.new('RGB',(n*w,((len(names)+n-1)//n)*(h+18)),'#888')
from PIL import ImageDraw
d=ImageDraw.Draw(S)
for i,k in enumerate(names):
    im=Image.open(f'{O}/{k}.png'); im.thumbnail((w-4,h-4)); x,y=i%n*w,i//n*(h+18); S.paste(im,(x+2,y+18)); d.text((x+4,y+3),k,fill='white')
S.save('/home/claude/manual/sheet.png'); print(len(names),S.size)
