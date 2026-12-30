import sys,threading,http.server,functools,time
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/site'); H.log_message=lambda *a:None
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/site',**k)
    def log_message(s,*a): pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),Q); threading.Thread(target=sv.serve_forever,daemon=True).start()
lib={u:open(f'/home/claude/{f}').read() for u,f in(('three.min.js','three.min.js'),('jszip.min.js','jszip.min.js'))}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    def page(w,h,dark=False,gl=False,init=None):
        c=b.new_context(viewport={'width':w,'height':h},color_scheme='dark' if dark else 'light',accept_downloads=True); g=c.new_page(); g.add_init_script('''const G=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,a){if(a)delete a.failIfMajorPerformanceCaveat;const c=G.call(this,t,a);if(c&&/webgl/.test(t)){const e=c.getExtension.bind(c);c.getExtension=n=>n==='WEBGL_debug_renderer_info'?null:e(n)}return c}''') if gl else None; g.add_init_script(init) if init else None; g.on('console',lambda m:print('LOG',m.type,m.text[:300]) if m.type in('error','warning') and 'GL Driver' not in m.text else None); g.on('pageerror',lambda e:print('ERR',e))
        
        def rt(r):
            u=r.request.url
            for k,t in lib.items():
                if k in u: return r.fulfill(body=t,content_type='text/javascript')
            if '127.0.0.1' in u: return r.continue_()
            r.fulfill(body='',content_type='text/css')
        g.route('**/*',rt)
        g.goto('http://127.0.0.1:8123/'); g.wait_for_selector('#s-round'); g.wait_for_timeout(2500); return g
    exec(open(sys.argv[1]).read())
