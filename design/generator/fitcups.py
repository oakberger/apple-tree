# every cup against the bare body it is made for. All sizes in mm, from Apple's drawings
import json,base64,numpy as np,manifold3d as mf,trimesh,sys
src=open('/home/claude/sweep.py').read(); D=json.load(open('/home/claude/cad-2ff9/built.json'))
b64=lambda s,t: np.frombuffer(base64.b64decode(s),t)
def man(P,I):
    t=trimesh.Trimesh(P,I,process=True); t.merge_vertices(merge_tex=True,merge_norm=True); return mf.Manifold(mf.Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32)))
C={}; X={}
for b in D['bodies']:
    n=b['id'].split('#')[1]
    if 'feet' in n or 'ballast' in n: continue
    s_=D['shapes'][b['shape']]; P=b64(s_['positions'],'<f4').reshape(-1,3).astype(float); I=b64(s_['indices'],'<u4').reshape(-1,3).astype(int); M=np.array(b['matrix'],float).reshape(4,4).T
    if n.startswith('cups.'): C[n[5:]]=man(P*np.array([np.sign(np.linalg.det(M[:3,:3])),1,1]) if 0 else P, I)
    if n in('plugs.phone','plugs.airpods','short.phone','short.airpods'): C[{'plugs':'round_','short':'block_'}[n.split('.')[0]]+{'phone':'iphone_17','airpods':'airpods_pro_3'}[n.split('.')[1]]]=man(P,I)
    if n.split('.')[0] in('plugs','short'):
        J=I[:,::-1] if np.linalg.det(M[:3,:3])<0 else I; X[n]=man(P@M[:3,:3].T+M[:3,3],J)
s,c=np.sin(np.radians(5)),np.cos(np.radians(5)); U=np.array([0,s,c]); N=np.array([0,-c,s])
# name: width, length, thickness, port from back, port from the left seen from the front, corner points, camera (side it bulges, plateau proud, glass proud, plateau's lower edge from the top), camera control's lower end from the bottom, housing to display, cup
K17=[(0,19.23),(.02,14.53),(.48,9.87),(2.26,5.56)]; K15=[(0,17.40),(.04,13.21),(.59,9.06),(2.29,5.24)]; KP=[(0,17.24),(.05,12.36),(.9,7.58),(3.48,3.48)]; K16P=[(0,19.23),(.04,13.75),(.89,8.36),(3.74,3.74)]; K18=[(0,19.43),(.04,13.9),(.92,8.46),(3.8,3.8)]; KE=[(0,16),(.07,11.5),(.95,7.1),(3.3,3.3)]
A={'iPhone 17':(71.45,149.61,7.95,3.97,None,K17,43.62,42.86,2.44,'17'),'iPhone 17e':(71.52,146.71,7.80,3.90,None,KE,22,None,3.47,'17'),'iPhone 16':(71.63,147.64,7.81,3.91,None,K15,43.72,42.86,3.27,'17'),'iPhone 16e':(71.52,146.71,7.80,3.90,None,KE,22,None,3.47,'17'),'iPhone 15':(71.63,147.64,7.81,3.91,None,K15,37.15,None,3.27,'17'),
 'iPhone 18 Pro':(71.85,150.01,8.75,4.375,None,K18,48,43.06,2.64,'18_pro'),'iPhone 17 Pro':(71.85,150.01,8.75,4.375,None,K18,48,43.06,2.64,'18_pro'),'iPhone 18 Pro Max':(77.98,163.43,8.75,4.375,None,K18,48,43.06,2.56,'18_pro_max'),'iPhone 17 Pro Max':(77.98,163.43,8.75,4.375,None,K18,48,43.06,2.56,'18_pro_max'),
 'iPhone Air':(74.70,156.18,5.64,2.60,None,[(0,19),(.04,13.85),(.91,8.43),(3.78,3.78)],33,42.86,2.58,'air'),'iPhone Duo':(84.10,117.80,11.30,8.475,42.70,[(0,17.3),(.06,12.44),(1.0,7.68),(3.63,3.62)],34.62,24.28,2.71,'duo'),
 'iPhone 16 Plus':(77.76,160.89,7.81,3.91,None,K15,43.72,42.86,3.27,'16_plus'),'iPhone 15 Plus':(77.76,160.89,7.81,3.91,None,K15,37.15,None,3.27,'16_plus'),'iPhone 16 Pro':(71.45,149.61,8.25,4.12,None,K16P,46.54,42.87,2.44,'16_pro'),'iPhone 16 Pro Max':(77.58,163.03,8.25,4.12,None,K16P,46.54,42.86,2.36,'16_pro_max'),
 'iPhone 15 Pro':(70.60,146.61,8.25,4.12,None,KP,46.54,None,2.76,'15_pro'),'iPhone 15 Pro Max':(76.73,159.86,8.25,4.12,None,KP,46.54,None,2.76,'15_pro_max')}
def poly(w,h,k,left=None):
    q=k+[(y,x) for x,y in reversed(k)]; q=[p for i,p in enumerate(q) if i==0 or p!=q[i-1]]      # from the side to the bottom
    L=left or q; r=[(w-x,y) for x,y in q][::-1]
    return [(x,y) for x,y in L]+r+[(w-x,h-y) for x,y in q]+[(x,h-y) for x,y in L][::-1]
def phone(w,h,t,pb,px,k):
    """origin at the port, x to the right, y along the phone, z to the front"""
    left=[(0,3.72),(.26,2.0),(.92,1.36),(1.82,.67),(3.03,0)] if w>80 else None
    px=px or w/2; m=mf.CrossSection([[(x-px,y) for x,y in poly(w,h,k,left)]]); m=mf.Manifold.extrude(m,t).translate([0,0,-pb])
    return m-mf.Manifold.cube([9.5,14,3.6],True)
def pod(w,h,t):
    # a rounded body a hair inside the traced outline: ends of radius 9.5 in plan, foot of radius 10, corners of radius 15 from the front
    a=mf.Manifold.extrude(mf.CrossSection.square([w-19,t-19],True).offset(9.5,mf.JoinType.Round),h).translate([0,0,0])
    b=mf.Manifold.extrude(mf.CrossSection.square([w-30,h-30],True).offset(15,mf.JoinType.Round),t+2,center=True) if 0 else mf.Manifold.extrude(mf.CrossSection.square([w-30,h-30],True).offset(15,mf.JoinType.Round),t+2).translate([0,0,-(t+2)/2]).rotate([90,0,0]).translate([0,0,h/2])
    d=mf.Manifold.extrude(mf.CrossSection.square([t-20,h-20],True).offset(10,mf.JoinType.Round),w+2).translate([0,0,-(w+2)/2]).rotate([90,0,0]).rotate([0,0,90]).translate([0,0,h/2])
    m=a^b^d; return m.transform(np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0]],float))   # y along the height, z to the front
def top(cup,cx,PB,x,n,zs=41):
    """how far up the phone the cup's material reaches at a depth n (from the port's plane, to the front) and x"""
    o=np.array([cx+x,-2.5,zs+PB*s]); u=60.
    while u>-5:
        if (mf.Manifold.cube([.2,.2,.2],True).translate(list(o+N*n+U*u))^cup).volume()>.003: return u
        u-=.2
    return None
def seat(m,cx,pb,lift=0,dx=0,dn=0,zs=41,mir=1):
    R=np.array([[1,0,0],U,N]).T; o=np.array([cx+dx,-2.5,zs+pb*s])+U*(lift+.02)+N*dn
    q=m.transform(np.c_[R,o]); return q if mir==1 else q.mirror([1,0,0])
def slack(cup,mk,ax,sg):
    lo,hi=0,3.
    while hi-lo>.01:
        k=(lo+hi)/2
        if (mk(ax,sg*k)^cup).volume()>.02: hi=k
        else: lo=k
    return lo
for n_ in list(C):
    if C[n_].bounding_box()[0]<0: C[n_]=C[n_].mirror([1,0,0])
if __name__=='__main__':
    mirror=lambda m:m
    print('cup/model | seated overlap mm3 | sideways play total | front-back play total | slides in | back wall top, control starts, plateau starts | screen hidden at the bottom')
    for st in('round','block'):
        for n,(w,h,t,pb,px,k,plat,ctrl,bez,key) in A.items():
            cup=C[f'{st}_iphone_{key}']; cx=89.5 if key=='duo' else 88; ph=phone(w,h,t,pb,px,k)
            # rest it on the back wall: back plane of the pocket is at the cup's own port_back
            PB={'17':3.95,'air':2.60,'duo':8.475,'16_plus':3.91,'18_pro':4.375,'18_pro_max':4.375}.get(key,4.12); rest=pb-PB   # +: away from the back wall
            mk=lambda ax,v:seat(ph,cx,PB,dx=v if ax=='x' else 0,dn=rest+.01+(v if ax=='n' else 0))
            ov=(mk('x',0)^cup).volume(); sx=slack(cup,mk,'x',1)+slack(cup,mk,'x',-1); sn=slack(cup,mk,'n',1)+slack(cup,mk,'n',-1)
            sl=max((seat(ph,cx,PB,lift=l,dn=rest+.06)^cup).volume() for l in(0,1,2,4,7,10,14,18,22,26,30))
            # height of the walls along the phone, from the shelf
            tf=t-pb+rest; back=top(cup,cx,PB,w/4,-PB-.6); fr=max(top(cup,cx,PB,x,q) for x in(0,w/4) for q in(tf+.8,tf+1.5,tf+2.5)); side=top(cup,cx,PB,w/2-(px-w/2 if px else 0)+1,-PB+4)
            print(f'{st} {n:18s} {ov:.2f} | {sx:.2f} | {sn:.2f} | {"yes" if sl<.05 else round(sl,2)} | {back:.1f} (side {side:.1f}), {ctrl or "-"}, {h-plat:.0f} | {fr:.1f}-{bez}={fr-bez:.1f}')
        for n,(w,h,t,pb,key,cxx) in {'AirPods Pro 3':(62.22,47.22,21.84,10.92,'pro_3',80),'AirPods 4':(50.08,46.20,21.2,10.6,'5',80),'AirPods 5':(50.1,46.2,21.2,10.6,'5',80),'AirPods Pro 2':(60.62,45.21,21.7,10.85,'pro_2',80),'AirPods Pro 1':(60.6,45.2,21.7,10.85,'pro_1',80)}.items():
            cup=C[f'{st}_airpods_{key}']; p=pod(w,h,t); bb=p.bounding_box() if callable(p.bounding_box) else p.bounding_box
            mk=lambda ax,v:seat(p,80,pb,dx=v if ax=='x' else 0,dn=.02+(v if ax=='n' else 0))
            ov=(mk('x',0)^cup).volume(); print(f'{st} {n:18s} {ov:.2f} | {slack(cup,mk,"x",1)+slack(cup,mk,"x",-1):.2f} | {slack(cup,mk,"n",1)+slack(cup,mk,"n",-1):.2f} | {"yes" if max((seat(p,80,pb,lift=l,dn=.1)^cup).volume() for l in(0,1,2,4,8,12,18,24,30))<.05 else "NO"} | box {[round(v,1) for v in bb]}')
