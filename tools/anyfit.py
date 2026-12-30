# every iPhone, bare and cased, in the one cup: where it comes to rest, where the plug has to be, what touches
import json,base64,numpy as np,manifold3d as mf,trimesh,sys,math
_s=open('/home/claude/fitcups.py').read()
exec(_s.split("if __name__=='__main__':")[0].split("for n_ in list(C):")[0].replace("if n in('plugs.phone'","if n in('__'"))
from shapely.geometry import Polygon
RAW={}
for b in D['bodies']:
    n=b['id'].split('#')[1]
    if n in('plugs.phone','short.phone','plugs.rocker','plugs.phone_plug'):
        s_=D['shapes'][b['shape']]; P=b64(s_['positions'],'<f4').reshape(-1,3).astype(float); I=b64(s_['indices'],'<u4').reshape(-1,3).astype(int); RAW[n]=man(P,I)
LIP,PINZ,Q,CX=-4.1,35.6,9.2,89.5
def rotx(t): c,s=math.cos(t),math.sin(t); return np.array([[1,0,0],[0,-s,-c],[0,0,0]])  # unused
def frame(t):  # columns: x, along the phone (up), to the front
    return np.array([[1,0,0],[0,math.sin(t),math.cos(t)],[0,-math.cos(t),math.sin(t)]]).T
def solid(name,c,fl):
    w,h,t,pb,px,k,plat,*_=A[name]; px=px or w/2; left=[(0,3.72),(.26,2.0),(.92,1.36),(1.82,.67),(3.03,0)] if w>80 else None
    P=Polygon([(x-px,y) for x,y in poly(w,h,k,left)]); P=P.buffer(c,quad_segs=8) if c else P
    e=lambda P,r:np.array(P.buffer(-r).exterior.coords)[:-1]
    r=1.4 if not c else min(2.5,1+c*.6); a,b_=-(pb+c),t-pb+fl; L=[]
    for d,z in((r,0),(r*.3,r*.3),(0,r)):   # rounded long edges
        L+= [np.c_[e(P,d),np.full(len(e(P,d)),a+z)], np.c_[e(P,d),np.full(len(e(P,d)),b_-z)]]
    m=mf.Manifold.hull_points(np.vstack(L).astype(np.float32)) if hasattr(mf.Manifold,'hull_points') else None
    m=m-mf.Manifold.cube([9.6,14,3.4],True)
    if c: m=m-mf.Manifold.cube([14.2,2*c,8.2],True)
    # cameras, if the case doesn't hide them: a plateau proud of the back
    return m,-a,b_
def pose(m,t,y,z,x=CX): R=frame(t); return m.transform(np.c_[R,np.array([x,y,z])])
def rest(m,bk,fr,cup,name,c=0):
    """port point: front face through the lip, ears at their height; lean back until the rim stops it"""
    def at(t): 
        y=LIP+.02+fr*math.cos(t)+c*math.sin(t); z=PINZ+Q*math.cos(t); return pose(m,t,y,z),y,z
    lo,hi=0,math.radians(30)
    if (at(0)[0]^cup).volume()>.3: return None
    for _ in range(18):
        k=(lo+hi)/2
        if (at(k)[0]^cup).volume()>.05: hi=k
        else: lo=k
    return lo,*at(lo)
if __name__=='__main__':
    for st,tag in(('round','plugs.phone'),('block','short.phone')):
        cup=RAW[tag]; print(st)
        for n in A:
            if n in('iPhone 17e','iPhone 16e','iPhone 17 Pro','iPhone 17 Pro Max','iPhone 15 Plus'): continue
            for c,fl in((0,0),(1,.8),(2,1.2),(3,1.5),(3,3),(3.5,1.5)):
                if n=='iPhone Duo' and c: continue
                m,bk,fr=solid(n,c,fl); r=rest(m,bk,fr,cup,n,c)
                if r is None: print(f'  {n:18s} case {c} lip {fl}: DOES NOT FIT'); continue
                t,d,y,z=r; py=y-Q*math.sin(t); 
                R=frame(t); 
                # rocker and plug in their own axes: z along the plug, front -y
                M=np.c_[np.array([R[:,0],-R[:,2],R[:,1]]).T,np.array([CX,py,PINZ])]
                rk=RAW['plugs.rocker'].transform(M); pl=RAW['plugs.phone_plug'].transform(np.c_[M[:,:3],M[:,3]+M[:,2]*Q])
                sp=mf.Manifold.cube([21.0,60,60],True).translate([CX,py,PINZ])   # leaves the springs out
                o1=((rk^sp)^cup).volume(); o2=(pl^cup).volume(); o3=(pl^d).volume(); low=d.bounding_box()[2]
                # slack: how far the phone can be shaken front to back at rest, sideways
                print(f'  {n:18s} case {c} lip {fl}: lean {math.degrees(t):4.1f}  port from lip {fr:.2f}  ears at y {py:5.2f}  side play {(85.4-(A[n][0]+2*c))/2:4.1f}  hits rocker {o1:.2f} plug {o2:.2f} phone/plug {o3:.2f}  gap to shelf {(d.min_gap(cup,5) if 0 else 0):.1f}')
