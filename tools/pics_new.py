import base64,io
from PIL import Image
g=page(1360,860); g.wait_for_timeout(5000)
def fit(im,name,W=440,H=383,pad=26):
    im=im.crop(im.getbbox()); k=min((W-2*pad)/im.width,(H-2*pad)/im.height); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS); o=Image.new('RGBA',(W,H),(255,255,255,0)); o.paste(im,((W-im.width)//2,(H-im.height)//2)); o.save(f'site/pics/{name}.webp',quality=90)
def sv(name,style,lst,**k):
    u=g.evaluate("([s,l,y,x])=>Stage.part(s,l,1100,957,y,x)",[style,lst,k.get('y',.42),k.get('x',.34)]); im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA'); fit(im,name)
Z={'round':(70,35),'blocky':(54,35)}
for s in('round','blocky'):
    dish='round-key-dish' if s=='round' else 'blocky-key-dish-narrow'
    sv(f'base-{s}-weighted',s,[['base']]); k,a=(5,-90) if s=='round' else (4,45)
    sv(f'base-{s}-roots',s,[['hub',1]]+[['root',0,a+i*360/k] for i in range(k)])
    sv(f'top-{dish}',s,[[dish]]); sv(f'spot-{s}',s,[['single-level-120mm']]); sv(f'part-{s}-magsafe-holder-right',s,[['iphone_magsafe']]); sv(f'part-{s}-watch-holder-right',s,[['watch']]); sv(f'part-{s}-double-level-75mm',s,[['double-level-75mm']]); sv(f'part-{s}-bend',s,[['bend']])
for t in('top-pen-cup','top-hooks','top-charging-stand','top-fir','top-stepped-fir'): sv(t,'round',[[t]])

for s in('round','blocky'):
    u=g.evaluate("""async s=>{const D=await(await fetch('data.json')).json();const p=Plan.make(D,{style:s,ipad:false,base:'shot',top:'',shape:'straight',sides:[],extras:{},devices:[{type:'iphone',model:'iPhone 17',how:'magsafe'},{type:'airpods',model:'AirPods Pro 3',how:'magsafe'},{type:'watch'}]});return Stage.thumb(p,520,452)}""",s)
    Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA').save(f'site/pics/style-{s}.webp',quality=90)
