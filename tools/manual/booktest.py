import re,json
TT=dict(a=dict(style='round',ipad=True,base='shot',devices=['ip','ap','wa']),b=dict(style='blocky',ipad=False,base='roots',shape='bend',devices=['ic','ac','wa','ip']),c=dict(style='blocky',ipad=True,base='sand',top='top-charging-stand',sides=['top-hooks'],spots=1,extras={'top-fir':1},devices=['ip','ip','ap','wa','ac','if']),d=dict(style='round',ipad=False,base='roots',devices=['ac']),e=dict(style='round',ipad=True,base='sand',devices=[]))
DV=dict(ip=dict(type='iphone',model='iPhone 17',how='magsafe'),ic=dict(type='iphone',model='iPhone 17 Pro',how='cable',cup='any',case=0),ap=dict(type='airpods',model='AirPods Pro 3',how='magsafe'),ac=dict(type='airpods',model='AirPods Pro 1',how='cable',case=0),wa=dict(type='watch'))
DV['if']=dict(type='iphone',model='iPhone 16',how='cable',cup='fit',case=2)
import os; os.makedirs('/home/claude/manual/books',exist_ok=True)
for k,t in TT.items():
    st=dict(dict(top='',shape='straight',sides=[],extras={},spots=0,step=0),**t); st['devices']=[DV[x] for x in t['devices']]
    g=page(1360,860,init="if(!localStorage.getItem('apple-tree-2'))localStorage.setItem('apple-tree-2',"+json.dumps(json.dumps(st))+")"); 
    import time; g.click('#n4'); t0=time.time(); g.click('#manual'); g.wait_for_selector('#book[open]',timeout=60000); print(k,'opened in',round(time.time()-t0,1),'s'); 
    if k=='a': g.wait_for_timeout(400); g.screenshot(path='/home/claude/manual/books/dialog.png')
    g.click('#book-x')
    html=g.evaluate("""async()=>{const r=document.querySelector('#book div').shadowRoot;return Manual.file(r.querySelector('main').innerHTML)}"""); open(f'/home/claude/manual/books/{k}.html','w').write(html); print('  ',len(html)//1000,'kB, steps',html.count('class="no"'),'undefined' in re.sub('data:[^"]*','',html))
    q=b.new_page(viewport=dict(width=1000,height=1200)); q.goto('file:///home/claude/manual/books/'+k+'.html'); q.wait_for_timeout(300); q.screenshot(path=f'/home/claude/manual/books/{k}.png',full_page=True); q.pdf(path=f'/home/claude/manual/books/{k}.pdf',format='A4',print_background=True,prefer_css_page_size=False); 
    if k=='a': q.set_viewport_size(dict(width=390,height=800)); q.wait_for_timeout(200); print('   phone width',q.evaluate('document.documentElement.scrollWidth')); q.screenshot(path='/home/claude/manual/books/phone.png',full_page=True)
