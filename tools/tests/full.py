import base64,io,json,zipfile,random,re
from PIL import Image
g=page(1360,860)
for s in('round','blocky'):
    u=g.evaluate("""async s=>{const D=await(await fetch('data.json')).json();return Stage.thumb(Plan.make(D,{style:s,ipad:false,base:'shot',top:'',shape:'straight',sides:[],extras:{},devices:[{type:'iphone',model:'iPhone 17',how:'magsafe'},{type:'airpods',model:'AirPods Pro 3',how:'magsafe'},{type:'watch'}]}),400,348)}""",s); Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA').save(f'site/pics/style-{s}.webp',quality=92)
bad=[]
def ck(n,c):
    print('ok ' if c else 'BAD',n); 
    if not c: bad.append(n)
st=lambda g:json.loads(g.evaluate("localStorage.getItem('apple-tree-2')"))
sz=lambda g:g.inner_text('#size') if g.is_visible('#size') else None
def settle(g): g.wait_for_timeout(700)
# every control does what it says
g=page(1360,860); settle(g); a=sz(g); g.click('#s-blocky'); settle(g); ck('blocky',st(g)['style']=='blocky' and sz(g)!=a and g.get_attribute('#s-blocky','aria-pressed')=='true')
g.click('#s-round'); settle(g); ck('round',sz(g)==a); g.click('#next')
for t in('iphone','airpods','watch','ipad'):
    n=g.locator('.dev').count(); bz=sz(g); g.click('#add-'+t); settle(g); ck('add '+t,g.locator('.dev').count()==n+1); 
g.select_option('#d0-model','iPhone 16 Pro Max'); ck('model',st(g)['devices'][0]['model']=='iPhone 16 Pro Max'); g.click('#d0-how-cable'); g.click('#d0-cup-fit'); g.select_option('#d0-case','2'); d=st(g)['devices'][0]; ck('cable, exact fit, case',(d['how'],d['cup'],d['case'])==('cable','fit',2)); settle(g)
g.click('#ipad-x'); ck('remove iPad',not st(g)['ipad']); n=g.locator('.dev').count(); g.click('#d1-x'); ck('remove',g.locator('.dev').count()==n-1)
g.click('#next')
for bb in('roots','sand','shot'): g.click('#b-'+bb); settle(g); ck('base '+bb,st(g)['base']==bb and g.get_attribute('#b-'+bb,'aria-pressed')=='true')
g.click('#next')
for t in('top-pen-cup','top-hooks','top-charging-stand','top-fir','top-stepped-fir','dish'): g.click('#t-'+t); ck('top '+t,g.get_attribute('#t-'+t,'aria-pressed')=='true')
g.click('#h-bend'); settle(g); ck('bend',st(g)['shape']=='bend' and g.locator('#t-dish').count()==0); g.click('#h-straight'); settle(g)
g.click('#side-top-hooks-more'); g.click('#spot-spot-more'); s=st(g); ck('side branch and free spot',s['sides']==['top-hooks'] and s['spots']==1); g.click('#side-top-hooks-less'); g.click('#spot-spot-less'); s=st(g); ck('and off again',s['sides']==[] and s['spots']==0)
g.click('summary'); g.click('#extra-top-fir-more'); ck('spares stay open',g.is_visible('#extra-top-fir-more') and st(g)['extras']['top-fir']==1)
g.click('#next'); settle(g)
for i in range(2):
    with g.expect_download(timeout=60000) as d: g.click('#zip')
    d.value.save_as('full.zip')
z=zipfile.ZipFile('full.zip'); gd=z.read('1 Manual.html').decode(); ck('zip',z.testzip() is None and gd.count('data:image/')>=20 and sum(n.endswith('.3mf') for n in z.namelist())==g.locator('.get').count())
with g.expect_download() as d: g.locator('.get').first.click()
ck('one file',d.value.suggested_filename.endswith('.3mf'))
g.click('#manual'); g.wait_for_selector('#book[open]',timeout=60000); t=g.evaluate("document.querySelector('#book div').shadowRoot.textContent"); ck('manual opens',len(t)>1000 and not re.search('undefined|NaN|\bnull\b|\[object',t)); g.keyboard.press('Escape'); ck('and closes',not g.is_visible('#book')); g.click('#manual'); g.wait_for_selector('#book[open]',timeout=60000); g.click('#book-x'); ck('closes with its button',not g.is_visible('#book'))
for i in range(5): g.click(f'#n{i}'); ck('step tab '+str(i),st(g)['step']==i)
g.click('#n1'); g.click('#apart'); g.wait_for_timeout(500); g.click('#add-watch'); g.wait_for_timeout(2000); g.click('#apart'); g.wait_for_timeout(2000); ck('change while pulling apart',sz(g) is not None)
g.reload(); g.wait_for_selector('#add-watch'); g.wait_for_timeout(1500); ck('choices kept after reload',g.locator('.dev').count()==len(st(g)['devices'])and sz(g) is not None)
# 150 random fast clicks: the picture must match the choices at the end
random.seed(3)
for i in range(150):
    c=g.locator('button:visible:enabled:not(#zip):not(.get)'); c.nth(random.randrange(c.count())).click(timeout=3000,force=True); 
    if i%10==0: g.wait_for_timeout(200)
g.wait_for_timeout(3000); h=g.evaluate("""async()=>{const D=await(await fetch('data.json')).json(),S=JSON.parse(localStorage.getItem('apple-tree-2'));if(!S.devices.length&&!S.ipad)return null;return Plan.make(D,Object.assign({},S,{devices:S.devices.concat(Array(S.spots).fill({type:'spare'}))})).tall}"""); 
if g.inner_text('#apart')=='Put together': g.click('#apart'); g.wait_for_timeout(2000)
print('   after 150 clicks',h,sz(g)); ck('150 random clicks',h is None or h==int(sz(g).split()[0]))
# graphics card lost, then changes
g=page(1360,860,gl=True); ck('card mode',g.evaluate('Stage.mode')=='gl'); g.evaluate("document.querySelector('#stage canvas').getContext('webgl2')?.getExtension('WEBGL_lose_context')?.loseContext();document.querySelector('#stage canvas').getContext('webgl')?.getExtension('WEBGL_lose_context')?.loseContext()"); g.wait_for_timeout(600); a=sz(g); g.click('#s-blocky'); settle(g); ck('card lost, still works',g.evaluate('Stage.mode')=='soft' and sz(g)!=a); g.screenshot(path='lost.png')
# no 3D at all
g=page(1360,860,init="HTMLCanvasElement.prototype.getContext=(G=>function(t,a){return /webgl/.test(t)?null:G.call(this,t,a)})(HTMLCanvasElement.prototype.getContext)"); ck('no WebGL',sz(g) is not None)
g=page(1360,860,init="localStorage.setItem('apple-tree-2','{\"devices\":[{\"type\":\"iphone\",\"model\":\"nope\"},{\"type\":\"watch\"}],\"step\":\"q\",\"spots\":\"x\",\"sides\":[\"zz\"]}')"); ck('damaged saved choices',g.locator('nav button').count()==5)
g=page(1360,860,init="Object.defineProperty(window,'localStorage',{get(){throw Error('no')}})"); g.click('#s-blocky'); settle(g); ck('no storage',g.get_attribute('#s-blocky','aria-pressed')=='true')
g=page(1360,860,init="const F=fetch;let n=0;window.fetch=(u,o)=>/kit-/.test(u)&&n++<2?Promise.reject(Error('x')):F(u,o)"); g.wait_for_timeout(1500); ck('3D file fails twice, then loads',sz(g) is not None)
g=page(1360,860,init="const F=fetch;window.bad=1;window.fetch=(u,o)=>/kit-/.test(u)&&window.bad?Promise.reject(Error('x')):F(u,o)"); g.wait_for_timeout(1500); g.click('#next'); g.click('#add-iphone'); ck('3D file missing: page still works and says so',g.locator('.dev').count()==4 and 'load' in g.inner_text('#note')); g.wait_for_timeout(1800); g.evaluate('window.bad=0'); g.click('#note button'); settle(g); ck('try again',sz(g) is not None and not g.is_visible('#note'))
# slow computer, small phone
g=page(390,844,dark=True); g.context.new_cdp_session(g).send('Emulation.setCPUThrottlingRate',{'rate':6}); a=sz(g); t=g.evaluate("async()=>{const t=performance.now();document.querySelector('#s-blocky').click();const a=performance.now()-t;await new Promise(r=>requestAnimationFrame(()=>setTimeout(r)));return [a,performance.now()-t]}"); g.wait_for_timeout(2500); print('   6x slower computer: click handled in',[round(x) for x in t],'ms'); ck('slow phone',sz(g)!=a and g.evaluate('document.documentElement.scrollWidth')==390); g.screenshot(path='ph.png')
print('BAD:',bad)
