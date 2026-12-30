# phones and AirPods cases drawn from the measured outlines. Needs lib5 and fitcups' tables
_f=open('/home/claude/fitcups.py').read(); _a=_f.index("K17=["); _b=_f.index("def phone("); import manifold3d as mf
exec(_f[_a:_b])
from shapely.geometry import Polygon
_U=np.array([0,np.sin(np.radians(5)),np.cos(np.radians(5))]); _N=np.array([0,-np.cos(np.radians(5)),np.sin(np.radians(5))])
def smooth(P,n=1):
    P=Polygon(P); return P.buffer(-1.5).buffer(1.5,quad_segs=12)
def hullmesh(layers):
    V=np.vstack(layers); h=trimesh.convex.convex_hull(V); return h
def place(h,cx,root,pb):
    V=np.asarray(h.vertices); V=np.outer(V[:,0],[1,0,0])+np.outer(V[:,1],_U)+np.outer(V[:,2],_N)+np.array([cx,-2.5,root+41])+pb*_N*0+_U*0+np.array([0,0,pb*np.sin(np.radians(5))])
    m=pv.PolyData(V,np.hstack([np.full((len(h.faces),1),3),h.faces]).ravel()); return m.compute_normals(feature_angle=40,split_vertices=True)
def body(name,cx,root,col='#59707f'):
    w,h,t,pb,px,k,*_=A[name]; px=px or w/2; left=[(0,3.72),(.26,2.0),(.92,1.36),(1.82,.67),(3.03,0)] if w>80 else None
    P=smooth([(x-px,y) for x,y in poly(w,h,k,left)]); L=lambda e,z:np.c_[np.array(P.buffer(-e).exterior.coords),np.full(len(P.buffer(-e).exterior.coords),z)]
    f=t-pb; b=hullmesh([L(1.4,-pb),L(.4,-pb+.5),L(0,-pb+1.6),L(0,f-1.6),L(.4,f-.5),L(1.4,f)]); g=hullmesh([L(2.5,f-.6),L(2.5,f+.08)])
    return [(place(b,cx,root,pb),col),(place(g,cx,root,pb),'#1f252c')]
def case(w,h,t,cx,root):
    # rounded body: a hull of balls and rounded slices that follows the traced outline
    s=trimesh.creation.icosphere(subdivisions=5,radius=1.0).vertices; r=t/2; V=[]
    for x in(-1,1):
        for y in(-1,1): V.append(s*[15.5,15.5,r]+[x*(w/2-15.5),h/2+y*(h/2-15.5),0])
    return [(place(trimesh.convex.convex_hull(np.vstack(V)),cx,root,t/2),'#fbfbf9')]
