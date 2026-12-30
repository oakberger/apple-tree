# trees as data: what stands where, what touches, what tips
import functools,itertools
_src=open('/home/claude/anyfit.py').read().split("if __name__=='__main__':\n    for st,tag")[0]; import sys; _av=sys.argv; sys.argv=['x']; exec(_src); sys.argv=_av
def box(w,d,h,at,tilt=0): return mf.Manifold.cube([w,d,h],True).rotate([tilt,0,0]).translate(list(at))
def band(x,z):
    a=mf.Manifold.cylinder(24,31,31,48,True)-mf.Manifold.cylinder(30,28.4,28.4,48,True); return a.rotate([0,90,0]).scale([1,.87,1]).translate([x,16,z])
NAMES={'round':dict(base='round.base',ipad='round.ipad',m75='round.phone_module',t75='plugs.twin',m120='plugs.watch_module',t120='round.twin',cap='round.cap',phone_mag='round.phone',airpods_mag='round.phone',watch='round.watch',phone_any='plugs.phone',airpods_plug='plugs.airpods',phone_fit='cups.round_iphone_18_pro_max'),
 'block':dict(base='blocky.base',ipad='blocky.ipad',m75='blocky.phone_module',t120='blocky.twin',cap='blocky.cap',phone_mag='blocky.phone',airpods_mag='blocky.phone',watch='blocky.watch',phone_any='short.phone',airpods_plug='short.airpods',phone_fit='cups.block_iphone_18_pro_max')}
_b={b['id'].split('#')[1]:b for b in D['bodies']}
@functools.lru_cache(None)
def mesh(st,k):
    n=NAMES[st].get(k)
    if k in('m120','t75') and st=='block':      # the same module at the other height: stretch the plain middle
        src=mesh(st,'m75' if k=='m120' else 't120'); h0,h1=(75,120) if k=='m120' else (120,75); P=np.asarray(src.to_mesh().vert_properties)[:,:3].astype(float); F_=np.asarray(src.to_mesh().tri_verts); P[:,2]+=np.where(P[:,2]>30,h1-h0,0); return mf.Manifold(mf.Mesh(P.astype(np.float32),F_.astype(np.uint32)))
    s_=D['shapes'][_b[n]['shape']]; P=b64(s_['positions'],'<f4').reshape(-1,3).astype(float); I=b64(s_['indices'],'<u4').reshape(-1,3).astype(int); m=man(P,I)
    if k in('phone_mag','airpods_mag','watch','phone_any','airpods_plug','phone_fit') and P[:,0].mean()<0: m=m.mirror([1,0,0])
    return m
RING={'round':24,'block':19.6}
@functools.lru_cache(None)
def device(st,k):
    """list of outlines that the device can have in its holder, in the holder's axes, and its way out"""
    if k=='phone_mag':
        z=RING[st]; return [box(81,12,166.4,(90,-4.6-6,z-low+83.2)) for low in(61,83)]+[box(70.6,8.25,146.6,(90,-4.6-4.2,z))],[(0,-70,0)]
    if k=='airpods_mag': return [box(62.2,21.8,47.2,(90,-15.6,RING[st]))],[(0,-60,0)]
    if k=='watch': return [band(94,50)+box(40,12,47,(94,-11,50))],[(0,-60,0)]
    if k=='airpods_plug': return [seat(pod(62.22,47.22,21.84),80,10.92)],[(0,3,35)]
    if k=='phone_fit':
        m=phone(77.98,163.43,8.75,4.375,None,[(0,19.43),(.04,13.9),(.92,8.46),(3.8,3.8)])+mf.Manifold.cube([70,40,5.7],True).translate([0,140,-7.2])
        m2=phone(77.98+3,163.43+3,11.75,5.9,None,[(0,19.43),(.04,13.9),(.92,8.46),(3.8,3.8)]); return [seat(m,88,4.375),seat(m2,88,5.9)],[(0,7,80),(0,14,160)]
    if k=='phone_any':
        o=[]
        for n,c,fl in(('iPhone 17',0,0),('iPhone Air',0,0),('iPhone 18 Pro Max',0,0),('iPhone 18 Pro Max',3,1.5),('iPhone Duo',0,0)):
            m,bk,fr=solid(n,c,fl); w,h,t0,pb,px,kk,plat,*_=A[n]; r=rest(m,bk,fr,mesh(st,'phone_any'),n,c); 
            if not c: m=m+mf.Manifold.cube([w-10,plat-8,5.7],True).translate([w/2-(px or w/2),h-plat/2-4,-pb-2.8])
            o.append(pose(m,r[0],r[2],r[3]))
        return o,[(0,18,80),(0,36,160)]
IPAD=[box(281.6,5.1,215.5,(0,53,114),18),box(249.7,5.3,177.5,(0,53,95),18),box(284,8.5,218,(0,53,114),18)]
H={'m75':75,'t75':75,'m120':120,'t120':120}; ROOT={75:45,120:90}
def build(st,levels,ipad=False,top='cap'):
    """levels: (module, turn, right, left). Returns [(name, kind, [outlines], z, turn, mirrored, ways)]"""
    z=70 if st=='round' else 54; o=[('base','print',[mesh(st,'base')],0,0,False,[])]
    if ipad: o+=[('ipad module','print',[mesh(st,'ipad')],z,90,False,[]),('iPad','device',IPAD,z,0,False,[(0,70,0)])]; z+=36
    for i,(m,t,r,l) in enumerate(levels):
        o.append((f'L{i+1} {m}','print',[mesh(st,m)],z,t,False,[]))
        for side,h in(('right',r),('left',l)):
            if h:
                zz=z+ROOT[H[m]]; o.append((f'L{i+1} {side} {h}','holder',[mesh(st,h)],zz,t,side=='left',[])); d,w=device(st,h); o.append((f'L{i+1} {side} {h}*','device',d,zz,t,side=='left',w))
        z+=H[m]
    o.append(('top','print',[mesh(st,top)],z,0,False,[])); return o,z
@functools.lru_cache(200000)
def _gap(a,b,dz,dt,ma,mb):
    A_=OBJ[a].mirror([1,0,0]) if ma else OBJ[a]; B_=OBJ[b].mirror([1,0,0]) if mb else OBJ[b]
    return A_.min_gap(B_.rotate([0,0,dt]).translate([0,0,dz]),12.)
OBJ={}
def reg(m): OBJ[id(m)]=m; return id(m)
def check(st,levels,ipad=False,need=3.0,verbose=False):
    o,z=build(st,levels,ipad); worst=[]
    for (na,ka,ma,za,ta,fa,wa),(nb,kb,mb,zb,tb,fb,wb) in itertools.combinations(o,2):
        if ka=='print' and kb=='print' or ka!='device' and kb!='device' and (ka=='print' or kb=='print') and 0: continue
        if ka=='print' and kb=='print': continue
        if nb==na+'*': continue
        if {ka,kb}=={'print','holder'}:
            if na.split()[0]==nb.split()[0] or True: 
                # a holder touches its own module and the one above; anything else needs a gap
                la,lb=na.split()[0],nb.split()[0]
                if la==lb or {la,lb} & {'top'} or (la[0]=='L' and lb[0]=='L' and abs(int(la[1:])-int(lb[1:]))<=1): continue
        if {na,nb}=={'ipad module','iPad'} or (ka=='print' and nb=='iPad') or (kb=='print' and na=='iPad'): continue   # the iPad leans on the trunk
        n_=1.0 if 'device' not in(ka,kb) else need
        for x in ma:
            for y in mb:
                g=_gap(reg(x),reg(y),round(zb-za,1),(tb-ta)%360,fa,fb)
                if g<n_: worst.append((round(g,1),na,nb))
    return sorted(set(worst))
# ---- tipping
MASS={'round':dict(base=398,shot=4597,ipad=102,m75=89,t75=101,m120=114,t120=124,cap=41,phone_mag=37,airpods_mag=37,watch=30,phone_any=93,phone_fit=70,airpods_plug=61),
 'block':dict(base=400,shot=4509,ipad=121,m75=121,t75=145,m120=170,t120=199,cap=59,phone_mag=48,airpods_mag=48,watch=36,phone_any=92,phone_fit=72,airpods_plug=62)}
EXTRA=dict(phone_mag=46,airpods_mag=46,watch=30,phone_any=6,phone_fit=4,airpods_plug=4)      # chargers and plugs
DEVM=dict(phone_mag=249,airpods_mag=61,watch=60,phone_any=249,phone_fit=249,airpods_plug=44)
HOLD=dict(phone_mag=13.7,airpods_mag=5.5,watch=9.2,phone_any=20,phone_fit=20,airpods_plug=20)   # N that hold the device
AT=dict(phone_mag=(90,-9,24),airpods_mag=(90,-15,24),watch=(94,-6,50),phone_any=(89.5,0,45),phone_fit=(88,-2,41),airpods_plug=(80,-2,42))
TOPG=dict(phone_any=160,phone_fit=160,airpods_plug=45)
def feet(st,R=None):
    if st=='round': a=np.radians(90+np.arange(7)*360/7); return np.c_[np.cos(a),np.sin(a)]*(R or 76.5)
    r=R or 74.; return np.array([[r,r],[-r,r],[-r,-r],[r,-r]])
def least(M,c,ft,at,d):
    from scipy.spatial import ConvexHull
    f=ft[ConvexHull(ft).vertices]; best=1e9; at=np.array(at,float); d=np.array(d,float)/np.linalg.norm(d)
    for i in range(len(f)):
        a,b=f[i],f[(i+1)%len(f)]; e=(b-a)/np.linalg.norm(b-a); n=np.array([e[1],-e[0]]); n=n if n@a>0 else -n
        over=(d[:2]@n)*at[2]-d[2]*(at[:2]@n-n@a)*1.0
        over=(d[:2]@n)*at[2]+(-d[2])*(at[:2]@n-n@a)
        if over>1e-9: best=min(best,M/1000*9.81*(n@a-n@c[:2])/over)
    return best
def tip(st,levels,ipad=False,shot=True,R=None,basem=None,basez=None,top=59):
    """returns weight in g and, for each device, least pull that tips the tree / what holds the device, with only that device on"""
    m=MASS[st]; z=70 if st=='round' else 54; z0=z; L=[(basem or m['base'],(0,0,28))]+([(m['shot'],(0,0,28))] if shot else [])
    if ipad: L.append((m['ipad'],(0,25,z+15))); z+=36
    dev=[]
    for md,t,r,l in levels:
        L.append((m[md],(0,0,z+H[md]/2))); zz=z+ROOT[H[md]]
        for sg,h in((1,r),(-1,l)):
            if h:
                a=np.radians(t); x,y,zc=AT[h]; p=np.array([sg*x*np.cos(a)-y*np.sin(a),sg*x*np.sin(a)+y*np.cos(a),zz+zc]); L.append((m[h]+EXTRA[h],(p[0]*.7,p[1],p[2]-10))); dev.append((h,p,a))
        z+=H[md]
    L.append((max(m['cap'],top),(0,0,z+25))); M=sum(q for q,_ in L); c=sum(q*np.array(p,float) for q,p in L)/M; ft=feet(st,R); out=[]
    for h,p,a in dev:
        M1=M+DEVM[h]; c1=(M*c+DEVM[h]*p)/M1; n=np.array([np.sin(a),-np.cos(a),0])
        if h in TOPG: s=np.sin(np.radians(9)); d=np.array([-n[0]*s,-n[1]*s,np.cos(np.radians(9))]); fl=least(M1,c1,ft,p,d); fwd=least(M1,c1,ft,p+[0,0,TOPG[h]],n); out.append((h,round(min(fl,M1*.00981)/HOLD[h],2),'fwd at top %.1f N'%fwd))
        else: out.append((h,round(min(least(M1,c1,ft,p,n),*(least(M1,c1,ft,p,[n[0]*np.cos(q)-n[1]*np.sin(q),n[0]*np.sin(q)+n[1]*np.cos(q),0]) for q in(-.35,.35)))/HOLD[h],2)))
    return round(M),out
if __name__=='__main__':
    for st in('round','block'):
        print(st,'MagSafe tree',check(st,[('m75',0,'phone_mag',None),('t120',0,'watch','airpods_mag')],True))
        print(st,'plug old',check(st,[('t75',0,'phone_any','airpods_plug'),('m120',180,'watch',None)],True))
        A_=[('m75',0,'phone_mag',None),('t120',0,'watch','airpods_mag')]; print('  tip magsafe',tip(st,A_,True)); print('  tip plugs old',tip(st,[('t75',0,'phone_any','airpods_plug'),('m120',180,'watch',None)],True)); print('  tip spiral',tip(st,[('m75',-30,'phone_any',None),('m75',30,None,'airpods_plug'),('m75',0,None,'watch')],True))
        print(st,'plug fitted',check(st,[('t75',0,'phone_fit','airpods_plug'),('m120',180,'watch',None)],True))
