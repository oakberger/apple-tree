import sys; sys.argv=['kit','x']
exec(open('/home/claude/sitepics.py').read())
import fast_simplification as fs, base64, json
def weld(P,I):
    q=np.round(P,3); u,inv=np.unique(q,axis=0,return_inverse=True); I=inv.reshape(-1)[I.reshape(-1)].reshape(-1,3)
    ok=(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2]); return u,I[ok]
def lines(P,I,ang=32,least=2.2):
    """creases as line pieces; short curved bits are left out"""
    m=pv.PolyData(P,np.hstack([np.full((len(I),1),3),I]).ravel()).clean(tolerance=1e-5); e=m.extract_feature_edges(feature_angle=ang,boundary_edges=False,non_manifold_edges=False,manifold_edges=False)
    if not e.n_cells: return np.zeros((0,3))
    e=e.connectivity(); Q=np.asarray(e.points); L=e.lines.reshape(-1,3)[:,1:]; r=np.asarray(e.cell_data['RegionId']) if 'RegionId' in e.cell_data else np.asarray(e.point_data['RegionId'])[L[:,0]]
    d=np.linalg.norm(Q[L[:,0]]-Q[L[:,1]],axis=1); tot=np.bincount(r,d); keep=tot[r]>14; L=L[keep]
    return Q[L].reshape(-1,3)
def pack(P,I,err=6,ed=True):
    P,I=weld(np.asarray(P,float),np.asarray(I)); n0=len(I); E=lines(P,I) if ed else np.zeros((0,3))
    v0=chk(P,I)
    if v0<0: I=I[:,::-1]
    if n0>1500:
        t=max(1000,min(2700,int(n0*.16))) if np.ptp(P[:,0])<160 else min(n0,5200); P,I=fs.simplify(P.astype(np.float32),I.astype(np.int32),target_count=t,agg=5)
    m=pv.PolyData(P,np.hstack([np.full((len(I),1),3),I]).ravel()).clean().compute_normals(feature_angle=38,split_vertices=True,consistent_normals=False,auto_orient_normals=False,cell_normals=False,point_normals=True)
    P=np.asarray(m.points); N=np.asarray(m.point_data['Normals']); assert len(N)==len(P); I=m.faces.reshape(-1,4)[:,1:]
    v1=chk(P,I); print(f'{v0/1000:.1f}->{v1/1000:.1f}',end=' ')
    lo,hi=P.min(0),P.max(0); s=np.maximum(hi-lo,1e-3)/65535
    b=lambda a:base64.b64encode(a.tobytes()).decode()
    return dict(e=b(np.round((np.clip(E,lo,hi)-lo)/s).astype('<u2')) if len(E) else '',lo=lo.round(3).tolist(),s=s.tolist(),p=b(np.round((P-lo)/s).astype('<u2')),n=b(np.round(N*127).astype('i1')),i=b(I.astype('<u2' if len(P)<65536 else '<u4')),t=len(I))
def ci(stem,m=np.eye(4)): c=CI(stem,m); return c.P,c.I,c.c
def poly3(a): 
    q=a.extract_surface().triangulate(); return np.asarray(q.points),q.faces.reshape(-1,4)[:,1:]
def chk(P,I): 
    a=P[I]; return np.einsum('ij,ij->',a[:,0],np.cross(a[:,1],a[:,2]))/6

# ---- devices, drawn plainly but true to size
def pd(h): return pv.PolyData(np.asarray(h.vertices),np.hstack([np.full((len(h.faces),1),3),h.faces]).ravel())
from shapely.geometry import Polygon
def rr(w,h,r,cx=0,cy=0,n=2.35):      # rounded rectangle with softened corners
    a=np.linspace(0,np.pi/2,13); q=[]
    for sx,sy,k in((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)):
        c=np.sign(np.cos(a))*np.abs(np.cos(a))**(2/n); s_=np.abs(np.sin(a))**(2/n); p=np.c_[w/2-r+r*c,h/2-r+r*s_]
        if k%2: p=p[::-1]
        q.append(p*[sx,sy])
    return np.vstack(q)+[cx,cy]
def slab(out,z0,z1,b=1.):            # outline extruded from z0 to z1 with softened rims
    P=Polygon(out); L=lambda e,z:np.c_[np.array(P.buffer(-e,join_style=1).exterior.coords)[:-1],np.full(len(P.buffer(-e,join_style=1).exterior.coords)-1,z)]
    return pd(hullmesh([L(b,z0),L(b*.3,z0+b*.3),L(0,z0+b),L(0,z1-b),L(b*.3,z1-b*.3),L(b,z1)]))
def put_(m,f): q=m.copy(); q.points=f(np.asarray(q.points)); return q
FR,GL,LE,AL,BA='#3d4249','#0e1013','#17191d','#aab0b8','#2f343b'
def phone_(name):
    """axes: x across, y up, z from the back (0) to the glass"""
    w,h,th,pb,px,k,*_=A6[name]; k=11 if not isinstance(k,(int,float)) else k; o=[(slab(rr(w,h,min(k,12)*1.0,w/2,h/2),0,th,1.5),FR),(slab(rr(w-5,h-5,9,w/2,h/2),th-.5,th+.35,.3),GL)]
    o.append((slab(rr(w-9,31,8,w/2,h-20.5),-1.9,.6,.7),FR))
    for x in(17,37): o.append((put_(pv.Cylinder(center=(0,0,0),direction=(0,0,1),radius=7.2,height=1.6,resolution=40).triangulate(),lambda p,x=x:p+[w-x-1,h-20.5,-2.5]),LE))
    o.append((slab(rr(3,20,.9),0,1.2,.4),FR)); m=o.pop()[0]; o.append((put_(m,lambda p:np.c_[w-.3+p[:,2],h*.68+p[:,1],th/2+p[:,0]]),FR))
    return o,w,h,th,pb,px or w/2
def upright(name,col,RZ):
    o,w,h,th,pb,px=phone_(name); return [(put_(m,lambda p:np.c_[p[:,0]-w/2+90,-5.12-p[:,2],p[:,1]+RZ-h/2]),c) for m,c in o]
def anyphone(name,col=None):
    t,y,z=REST[name]; o,w,h,th,pb,px=phone_(name); U=np.array([0,math.sin(t),math.cos(t)]); N_=np.array([0,-math.cos(t),math.sin(t)])
    return [(put_(m,lambda p:np.outer(p[:,0]-px,[1,0,0])+np.outer(p[:,1],U)+np.outer(p[:,2]-pb,N_)+[89.5,y,z]),c) for m,c in o]
def sweep(C,W,t):
    """a strap along the closed curve C (y,z), W wide in x"""
    n=len(C); T_=np.roll(C,-1,0)-np.roll(C,1,0); T_/=np.linalg.norm(T_,axis=1)[:,None]; N_=np.c_[T_[:,1],-T_[:,0]]; V=[]
    for sx,sn in((-1,-.5),(1,-.5),(1,.5),(-1,.5)): V.append(np.c_[sx*W/2,C+N_*(sn*t)[:,None]] if 0 else np.c_[(sx*W/2)*np.ones(n) if np.isscalar(W) else sx*W/2,C+N_*sn*t])
    P=np.vstack(V); F=[]
    for a in range(4):
        b_=(a+1)%4
        for i in range(n): j=(i+1)%n; F+= [[a*n+i,b_*n+i,b_*n+j],[a*n+i,b_*n+j,a*n+j]]
    return pv.PolyData(P,np.hstack([np.full((len(F),1),3),np.array(F)]).ravel())
def watch_(x,z):
    from scipy.interpolate import splprep,splev
    y=lambda p:np.c_[p[:,0]+x,-6.1-p[:,2],p[:,1]+z]             # z of the drawing: from the wrist to the glass
    o=[(put_(slab(rr(38.5,45.5,12.5),0,8.6,2.2),y),AL),(put_(slab(rr(36.5,43.5,11.5),7.9,10.6,1.5),y),GL)]
    c=pv.Cylinder(center=(0,0,0),direction=(1,0,0),radius=3.5,height=2.6,resolution=36).triangulate(); o.append((put_(c,lambda p:p+[x+20.2,-6.1-4.3,z+8.5]),AL)); o.append((put_(slab(rr(2.6,13,1.2),0,1,.3),lambda p:np.c_[x+19+p[:,2],-6.1-4.3+p[:,0],z-8+p[:,1]]),AL))
    k=np.array([(-9.6,22.4),(-7.2,25.8),(-1,28.6),(9,30.2),(21,29.2),(32,23.5),(39.6,12.5),(41.6,0)]); k=np.vstack([k,(k*[1,-1])[:-1][::-1]]); tck,_=splprep(k.T,s=0,k=3); u=np.linspace(0,1,120); C=np.array(splev(u,tck)).T
    # the lower end closes behind the watch's back, out of sight
    back=np.c_[np.full(14,-8.4),np.linspace(-21,21,14)]; C=np.vstack([C,back]); W=np.interp(np.arange(len(C)),[0,8,60,111,119,133],[24,23.4,20.5,23.4,24,24])
    m=sweep(C,W,2.3); m.points=np.asarray(m.points)+[x,0,z]; o.append((m,BA))
    b=slab(rr(23,6.5,1.4),0,3.4,.5); o.append((put_(b,lambda p:np.c_[x+p[:,0],40.4+p[:,2]-.6,z+p[:,1]]),AL)); return o
_devs=devs
def devs(ph=(),ap=(),wa=(),ip=()):
    e=[]
    for x,z in wa: e+=watch_(x,z)
    for x,z in ap:
        q=lambda p:np.c_[p[:,0]+x,-4.8-p[:,2],p[:,1]+z]
        e+=[(put_(slab(rr(60,45,17),0,21.6,7.5),q),'#f4f5f6'),(put_(slab(rr(6,1.4,.6,0,1.5),21.2,21.75,.1),q),LE)]
    return e
def ipad_():
    q=lambda p:np.c_[p[:,0],p[:,2],p[:,1]]; w,h,t=281.6,215.5,5.1          # x across, y from the trunk side out, z up
    return [(put_(slab(rr(w,h,14,0,h/2),0,t,1.1),q).flip_faces(),AL),(put_(slab(rr(w-5,h-5,11.5,0,h/2),t-.4,t+.35,.3),q).flip_faces(),GL)]
for st in('round','block'):
    n=S[st]; K={}; tri=0
    def add(k,parts):
        global tri; K[k]=[dict(pack(P,I,ed=c not in('#17191d','#0e1013')),c={'#9db08c':'top','#f1eee6':'body','#f7f5ef':'body'}.get(c,c)) for P,I,c in parts]; tri+=sum(x['t'] for x in K[k])
    add('base',[ci(n+'-base')]); add('hub',[ci(n+'-root-hub')]); add('root',[ci(n+'-root')]); add('ipad-level',[ci(n+'-ipad-level')])
    for k,v in MODF.items(): add(v,[ci(n+'-'+v)])
    add('bend',[ci(n+'-bend')]); add('bough',[ci(n+'-bough')])
    for t in [n+'-key-dish']+(['blocky-key-dish-narrow'] if st=='block' else [])+['top-pen-cup','top-hooks','top-charging-stand','top-fir','top-stepped-fir']: add(t,[ci(t)])
    for k,name in(('phone_mag','iphone_magsafe'),('airpods_mag','airpods_magsafe'),('watch','watch'),('phone_cable','iphone_cable'),('airpods_cable','airpods_cable')):
        it,ex=hang(st,k,np.eye(4)); add(name,[(q.P,q.I,q.c) for q in it]); add(name+':dev',[(*poly3(a),c) for a,c in ex])
    add('ipad:dev',[(*poly3(a),c) for a,c in ipad_()])
    json.dump(K,open(f'/home/claude/site/kit-{n}.json','w'),separators=(',',':')); print(n,tri,len(K),sum(len(x['e']) for v in K.values() for x in v)//1000,'kB lines',os.path.getsize(f'/home/claude/site/kit-{n}.json')//1000,'kB',[ (k,[ (x['c'],x['t']) for x in v]) for k,v in K.items()][:8])
