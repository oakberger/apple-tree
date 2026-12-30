exec(open('/home/claude/render.py').read())
from pyvista import Spline
from PIL import Image
def tube(pts,r=1.6,n=400): return Spline(np.array(pts,float),n).tube(radius=r,n_sides=24)
_r=render
def render(name,items,dirn,crop=True,**k):
    _r(name,items,dirn,**k)
    if crop:
        im=Image.open(OUT+name+'.png').convert('RGB'); a=np.asarray(im).astype(int); d=np.abs(a-a[3,3]).max(2)>7; ys,xs=np.where(d); m=70
        im.crop((max(0,xs.min()-m),max(0,ys.min()-m),min(im.width,xs.max()+m),min(im.height,ys.max()+m))).save(OUT+name+'.png')
def A(p,off=(0,0,0)): return [Item(n,off) for n in B if n.startswith(p+'.')]
def T(name,X0,dz=0,rot=0,X=0,Y=0,flip=False):
    """copy of a body whose tree axis is at X0, turned about it, lifted, and moved to X"""
    c,s=np.cos(np.radians(rot)),np.sin(np.radians(rot)); R=np.eye(4); R[:2,:2]=[[c,-s],[s,c]]
    a=np.eye(4); a[0,3]=-X0; b=np.eye(4); b[:3,3]=(X,Y,dz); return Item(name,mat=b@R@a@M0(B[name]))
def devs(ph=(),ap=(),wa=(),ip=()):
    e=[]
    for x,z in ph: e+=[(box(78,8.75,163.4,4,(x,-9.2,z)),'#59646f'),(box(73,1,158,.45,(x,-13.4,z)),'#1f252c')]
    for x,z in ap: e+=[(box(60,21.6,45,10,(x,-15.6,z)),'#f7f7f5')]
    for x,z in wa:
        e+=[(box(38,11,45,5,(x,-11,z)),'#aeb3b9'),(box(33,1,40,.45,(x,-16.6,z)),'#1f252c')]
        a=np.linspace(np.radians(118),np.radians(-118),90); o=np.c_[16+27*np.cos(a),31*np.sin(a)]; n=np.c_[16+24.8*np.cos(a),28.6*np.sin(a)]
        k=len(a); V=[]
        for xx in (x-11,x+11):
            for L in (o,n): V.append(np.c_[np.full(k,xx),L[:,0],L[:,1]+z])
        V=np.vstack(V); F=[]
        q=lambda p,r:[F.append([4,p+t,p+t+1,r+t+1,r+t]) for t in range(k-1)]
        q(0,2*k);q(k,3*k);q(0,k);q(2*k,3*k)
        for t in(0,k-1): F.append([4,t,k+t,3*k+t,2*k+t])
        e.append((pv.PolyData(V,np.hstack(F)).triangulate().compute_normals(feature_angle=35,split_vertices=True,auto_orient_normals=True),'#6d8a76'))
    for x,y,z,t in ip: e+=[(box(281.6,5.1,215.5,2.4,(x,y,z),np.radians(t)),'#b9bdc3')]
    return e
V=(.5,-1,.36)
