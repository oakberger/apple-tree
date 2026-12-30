# A slicer's-eye check of every print file: closed solid, on the bed, overhangs, islands, bridges, thin walls, loose bodies
import sys,json,zipfile,re,math,time
import numpy as np, manifold3d as mf
from multiprocessing import Pool
LH=0.2; D=0.26   # layer height; how far a layer may step out over the one below (about 52 degrees from upright)
R=mf.JoinType.Round
def load(p):
    x=zipfile.ZipFile(p).read('3D/3dmodel.model').decode()
    V=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',x),float); F=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',x),int); return x,V,F
def cen(c):
    b=c.bounds(); return np.array([(b[0]+b[2])/2,(b[1]+b[3])/2])
def audit(pid):
    t0=time.time(); x,V,F=load(f'/home/claude/site-files/3mf/{pid}.3mf'); o=dict(id=pid,tris=len(F),unit=re.search(r'unit="(\w+)"',x)[1])
    m=mf.Mesh(V.astype(np.float32),F.astype(np.uint32)); m.merge(); M=mf.Manifold(m); o['solid']=str(M.status()).split('.')[-1]; 
    if M.is_empty(): return o
    bb=M.bounding_box(); o['box']=[round(bb[3]-bb[0],1),round(bb[4]-bb[1],1),round(bb[5]-bb[2],1)]; o['zmin']=round(bb[2],3); o['vol']=round(M.volume()/1000,1)
    B=M.decompose(); o['bodies']=len(B)
    if len(B)>1: o['gap']=round(min(B[i].min_gap(B[j],3) for i in range(len(B)) for j in range(i)),3)
    M=M.translate([0,0,-bb[2]]); H=bb[5]-bb[2]; prev=None; isl=[]; can=[]; bri=[]; thin=0; lost=0; zthin=None
    for k,z in enumerate(np.arange(LH/2,H,LH)):
        cs=M.slice(float(z))
        if prev is None: o['first']=round(cs.area()); o['first_parts']=len(cs.decompose())
        else:
            un=(cs-prev.offset(D,R)).offset(-.12,R).offset(.12,R)
            if un.area()>.15:
                near=prev.offset(.35,R)
                for u in un.decompose():
                    a=u.area()
                    if a<.15: continue
                    touch=(u.offset(.45,R)^prev)
                    if touch.area()<.01: isl.append((round(float(z),1),round(a,1))); continue
                    ub=u.bounds(); span=math.hypot(ub[2]-ub[0],ub[3]-ub[1]); r=0
                    for q in(.4,.8,1.5,2.5,4,6,9,13):
                        if u.offset(-q,R).is_empty(): break
                        r=q
                    T=[t for t in touch.decompose() if t.area()>.02]; c=cen(u); br=False
                    if len(T)>=2:
                        v=[cen(t)-c for t in T]; br=any(np.dot(v[i],v[j])<-.5*np.linalg.norm(v[i])*np.linalg.norm(v[j]) for i in range(len(v)) for j in range(i))
                    (bri if br else can).append((round(float(z),1),round(span,1),r,round(a,1)))
        if k%5==2:
            t=(cs-cs.offset(-.38,R).offset(.38,R)).offset(-.1,R)
            if t.area()>.05:
                thin=max(thin,t.area()); zthin=zthin or round(float(z),1)
            l=(cs-cs.offset(-.19,R).offset(.19,R)).offset(-.06,R); lost=max(lost,l.area())
        prev=cs
    o['islands']=len(isl); o['island_at']=isl[:4]
    big=[c for c in can if c[2]>=.8]; o['overhang']=max([c[2] for c in can],default=0); o['overhang_at']=sorted(big,key=lambda c:-c[2])[:3]; o['overhang_layers']=len(big)
    o['bridge']=max([b[1] for b in bri],default=0); o['bridge_at']=sorted(bri,key=lambda b:-b[1])[:2]
    o['thin']=round(thin,2); o['thin_z']=zthin; o['lost']=round(lost,2); o['s']=round(time.time()-t0,1); return o
if __name__=='__main__':
    P=json.load(open('/home/claude/site-files/manifest.json'))['pieces']; ids=[p['id'] for p in P if not p.get('mirrored')]
    if len(sys.argv)>1: ids=[i for i in ids if re.search(sys.argv[1],i)]
    print(len(ids),'pieces',flush=True); out=[]
    with Pool(2) as pool:
        for o in pool.imap_unordered(audit,ids):
            out.append(o); print(json.dumps(o),flush=True)
    json.dump(out,open('/home/claude/audit.json' if len(sys.argv)<2 else '/home/claude/audit_part.json','w'))
