# pictures for the website. argv: choices | trees STYLE
import os,sys; ARG=sys.argv[1:]; sys.argv=['x']
exec(open('/home/claude/lib5.py').read()); exec(open('/home/claude/lib6.py').read()); A6=globals()['A']
import sitegen_names as sn, math
C2=json.load(open('/home/claude/cat.json')); C2B={b['id'].split('#')[1]:b for b in C2['bodies']}; IDX={q[0]:i for i,q in enumerate(sn.pieces('base'))}
C2S={k:(b64(s['positions'],'<f4').reshape(-1,3).astype(float),b64(s['normals'],'<f4').reshape(-1,3).astype(float),b64(s['indices'],'<u4').reshape(-1,3).astype(np.int64)) for k,s in C2['shapes'].items()}
class CI(Item):
    def __init__(s,stem,m=np.eye(4),color=None):
        b=C2B[f'p{IDX[stem]}']; P,N,I=C2S[b['shape']]; s.P=P@m[:3,:3].T+m[:3,3]; s.N=N@m[:3,:3].T; s.I=I.copy(); s.c=color or b['color']; s.metal=False
        if np.linalg.det(m[:3,:3])<0: s.I=s.I[:,::-1]
S={'round':'round','block':'blocky'}; TREE={'round':('round','plugs'),'block':('blocky','short')}
MODF={'m75':'single-level-75mm','m120':'single-level-120mm','t75':'double-level-75mm','t120':'double-level-120mm'}; H={'m75':75,'t75':75,'m120':120,'t120':120}; ROOT={75:45,120:90}
ZB={('round','big'):70,('block','big'):54,('round','roots'):35,('block','roots'):35}
def mat(z=0,t=0,flip=False,x=0,y=0):
    c,s_=math.cos(math.radians(t)),math.sin(math.radians(t)); m=np.eye(4); m[:2,:2]=[[c,-s_],[s_,c]]; m[:3,3]=(x,y,z); return m@np.diag([-1,1,1,1]) if flip else m
def rel(a,b): 
    q=np.linalg.inv(M0(B[a]))@M0(B[b])
    if SH[B[a]['shape']][0][:,0].mean()<0: q=np.diag([-1,1,1,1.])@q
    return q
def tm(mesh,m):
    q=mesh.copy().extract_surface().triangulate().clean(); q.points=q.points@m[:3,:3].T+m[:3,3]
    if np.linalg.det(m[:3,:3])<0: q=q.flip_faces() if hasattr(q,'flip_faces') else q
    return q.compute_normals(feature_angle=40,split_vertices=True,auto_orient_normals=False,consistent_normals=False)
REST=json.load(open('/home/claude/rest.json'))
def upright(name,col,RZ):
    w,h,th,pb,px,k,*_=A6[name]; P=smooth([(x-w/2,q) for x,q in poly(w,h,k,None)]); L=lambda e,zz:np.c_[np.array(P.buffer(-e).exterior.coords),np.full(len(P.buffer(-e).exterior.coords),zz)]; o=[]
    for hh,c in((hullmesh([L(1.4,0),L(.4,.5),L(0,1.6),L(0,th-1.6),L(.4,th-.5),L(1.4,th)]),col),(hullmesh([L(2.5,th-.6),L(2.5,th+.08)]),'#1f252c')):
        V=np.asarray(hh.vertices); V=np.c_[V[:,0]+90,-5.12-V[:,2],V[:,1]+RZ-h/2]; o.append((pv.PolyData(V,np.hstack([np.full((len(hh.faces),1),3),hh.faces]).ravel()).compute_normals(feature_angle=40,split_vertices=True,consistent_normals=True,auto_orient_normals=True),c))
    return o
def anyphone(name,col='#59707f'):
    """drawn at the lean at which it comes to rest in the cup for any iPhone"""
    t,y,z=REST[name]; w,h,th,pb,px,k,*_=A6[name]; px=px or w/2; U=np.array([0,math.sin(t),math.cos(t)]); N_=np.array([0,-math.cos(t),math.sin(t)])
    L_=[(0,3.72),(.26,2.0),(.92,1.36),(1.82,.67),(3.03,0)] if w>80 else None; P=smooth([(x-px,q) for x,q in poly(w,h,k,L_)]); L=lambda e,zz:np.c_[np.array(P.buffer(-e).exterior.coords),np.full(len(P.buffer(-e).exterior.coords),zz)]; f=th-pb
    o=[]
    for hh,c in((hullmesh([L(1.4,-pb),L(.4,-pb+.5),L(0,-pb+1.6),L(0,f-1.6),L(.4,f-.5),L(1.4,f)]),col),(hullmesh([L(2.5,f-.6),L(2.5,f+.08)]),'#1f252c')):
        V=np.asarray(hh.vertices); V=np.outer(V[:,0],[1,0,0])+np.outer(V[:,1],U)+np.outer(V[:,2],N_)+[89.5,y,z]; o.append((pv.PolyData(V,np.hstack([np.full((len(hh.faces),1),3),hh.faces]).ravel()).compute_normals(feature_angle=40,split_vertices=True),c))
    return o
COLP=['#59707f','#b7a58c','#7a5c5c']
def hung(st,k,i=0,device=True):
    """holder with what sits in it, in its own axes: [(item maker)], extras"""
    tr,pl=TREE[st]; RZ={'round':24,'block':19.6}[st]; ch=lambda a,b,r:(b,rel(a,r))
    if k=='phone_mag': h=S[st]+'-magsafe-holder'; add=[(tr+'.phone_charger',rel(tr+'.phone',tr+'.phone_charger'))]; d=upright('iPhone 17',COLP[i%3],RZ)
    if k=='airpods_mag': h=S[st]+'-magsafe-holder'; add=[(tr+'.phone_charger',rel(tr+'.phone',tr+'.phone_charger'))]; d=devs(ap=[(90,RZ)])
    if k=='watch': h=S[st]+'-watch-holder'; add=[(tr+'.watch_charger',rel(tr+'.watch',tr+'.watch_charger'))]; d=devs(wa=[(94,50)])
    if k=='phone_cable': h=S[st]+'-iphone-cup-any-model'; add=[(pl+'.rocker',rel(pl+'.phone',pl+'.rocker')),(pl+'.phone_plug',rel(pl+'.phone',pl+'.phone_plug'))]; d=anyphone('iPhone 17',COLP[i%3])
    if k=='airpods_cable': h=None; add=[(pl+'.airpods',np.diag([-1,1,1,1.]) if SH[B[pl+'.airpods']['shape']][0][:,0].mean()<0 else np.eye(4)),(pl+'.airpods_plug',rel(pl+'.airpods',pl+'.airpods_plug'))]; d=case(62.22,47.22,21.84,80,0)
    return h,add,(d if device else [])
def hang(st,k,m,i=0,device=True):
    h,add,d=hung(st,k,i,device); it=[CI(h,m)] if h else []
    for n,r in add:
        q=Item(n,mat=m@r); 
        if n.endswith('_plug'): q.c='#ffffff'
        it.append(q)
    return it,[(tm(a,m),c) for a,c in d]
def feet_(st,foot):
    if foot=='big': return [CI(S[st]+'-base')]
    n,a0=(5,-90) if st=='round' else (4,45); return [CI(S[st]+'-root-hub',mat(1))]+[CI(S[st]+'-root',mat(0,a0+i*360/n)) for i in range(n)]
SEATB=np.eye(4); _s,_c=math.sin(math.radians(20)),math.cos(math.radians(20)); SEATB[:3,:]=[[_c,0,_s,30*_s],[0,1,0,0],[-_s,0,_c,38+30*_c]]
def tree(st,foot,ipad,levels,top=None,device=True,bend=None,bough=None):
    it=feet_(st,foot); ex=[]; z=ZB[st,foot]; dish=top or {'round':'round-key-dish','block':'blocky-key-dish-narrow'}[st]; i=0
    if ipad:
        it.append(CI(S[st]+'-ipad-level',mat(z,90)))
        if device: ex+=[(tm(a,mat(z)),c) for a,c in devs(ip=[(0,53,114,18)])]
        z+=36
    for m,t,r,l in levels:
        it.append(CI(S[st]+'-'+MODF[m],mat(z,t)))
        for k,f in((r,False),(l,True)):
            if k:
                a,b=hang(st,k,mat(z+ROOT[H[m]],t,f),i if 'phone' in k else 0,device); i+='phone' in k; it+=a; ex+=b
        z+=H[m]
    if bough:
        t,f=bough['turn'],bough['side']=='left'; it+=[CI(S[st]+'-single-level-75mm',mat(z,t+(180 if f else 0))),CI(S[st]+'-bough',mat(z+45,t,f)),CI(dish,mat(z+45,t,f)@mat(66,0,f,74))]; z+=75
    if bend is not None: it+=[CI(S[st]+'-bend',mat(z,bend)),CI(dish,mat(z,bend)@SEATB)]
    else: it.append(CI(dish,mat(z)))
    return it,ex
from PIL import Image
DIR=(.42,-1,.36); WEB='/home/claude/site-files/pictures/'
def pic(name,it,ex=(),w=1000,h=1000,dirn=DIR,pad=.04):
    """two renders, on white and on black, give a picture with a clear background"""
    global BG; q=[]; al=np.vstack([i.P for i in it]+[np.asarray(m.points) for m,_ in ex]); d=np.array(dirn,float); d/=np.linalg.norm(d); r=np.cross((0,0,1),d); r/=np.linalg.norm(r); u=np.cross(d,r)
    a,b=al@r,al@u; f=al@d; cen=r*(a.min()+a.max())/2+u*(b.min()+b.max())/2+d*(f.min()+f.max())/2; sp=max(np.ptp(a),np.ptp(b))*1.12+np.ptp(f)*.12
    for bg in('#ffffff','#000000'):
        BG=bg; globals()['BG']=bg; _r('_'+os.getpid().__str__(),it,dirn,size=(1500,1500),extra=list(ex),center=cen,span=sp); q.append(np.asarray(Image.open(OUT+f'_{os.getpid()}.png').convert('RGB')).astype(float))
    a=np.clip(1-(q[0]-q[1]).mean(2)/255,0,1); c=np.where(a[...,None]>.004,q[1]/np.maximum(a[...,None],.004),255); im=Image.fromarray(np.dstack([np.clip(c,0,255),a*255]).round().astype(np.uint8),'RGBA')
    ys,xs=np.where(a>.02); im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); k=min(w*(1-2*pad)/im.width,h*(1-2*pad)/im.height); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS); o=Image.new('RGBA',(w,h),(255,255,255,0)); o.paste(im,((w-im.width)//2,(h-im.height)//2)); o.save(WEB+name+'.webp',quality=90,method=5); print(name,flush=True)
