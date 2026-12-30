# clearance tables for the website's own planner: what may stand where, for one style
import sys,json,math,time,base64; ST=sys.argv[1]; sys.argv=['x']
from layouts import *
t0=time.time(); DISH={'round':'round-key-dish','block':'blocky-key-dish-narrow'}[ST]
K=['phone_mag','phone_cable','airpods_mag','airpods_cable','watch']; BT=[DISH,'top-pen-cup','top-hooks','top-fir','top-stepped-fir']; KK=K+['bough:'+t for t in BT]
for t in BT:
    b=X[ST,'bough']+X[t].translate([74,0,66]); OB[('H',ST,'bough:'+t)]=b; OB[('O',ST,'bough:'+t)]=b.trim_by_plane([1,0,0],37.)
MD=['m75','t75','m120','t120']; TP=[DISH]+(['blocky-key-dish'] if ST=='block' else [])+['top-pen-cup','top-hooks','top-charging-stand','top-fir','top-stepped-fir']
DZ=[0,75,120,150,195,225,240,270,300,315,345,360,375,390]
# the iPad, in every lean it can come to rest at
def ipad(w,h,t,a):
    a=math.radians(a); m=mf.Manifold.cube([w,t,h]).translate([-w/2,0,0]).rotate([math.degrees(a),0,0]); return m.translate([0,99-t*math.cos(a),8])
OB[('IP',)]=uni([ipad(w,h,t,a) for w,h,t in((281.6,215.5,5.1),(249.7,177.5,5.3),(287,221,18)) for a in(11,14,17,20,24)])
mir.cache_clear(); gp.cache_clear()
BB={}
def zb(k):
    if k not in BB: b=OB[k].bounding_box(); BB[k]=(b[2],b[5])
    return BB[k]
def far_(a,ma,b,dz,dt,mb,lim):
    p,q=zb(a),zb(b)
    if q[0]+dz>p[1]+lim or q[1]+dz<p[0]-lim: return True
    return gp(a,b,dz,dt%360,ma,mb,lim)>=lim-1e-6
bg=lambda k:k.startswith('bough')
def AA(a,b,rel,dz,dt):
    k=lambda n,x:(n,ST,x)
    if not far_(k('H',a),0,k('H',b),dz,dt,rel,.8): return 0
    if not bg(a) and not(far_(k('D',a),0,k('H',b),dz,dt,rel,1.5) and far_(k('W',a),0,k('H',b),dz,dt,rel,.5)): return 0
    if not bg(b) and not(far_(k('H',a),0,k('D',b),dz,dt,rel,1.5) and far_(k('H',a),0,k('W',b),dz,dt,rel,.5)): return 0
    return int(bg(a) or bg(b) or far_(k('D',a),0,k('D',b),dz,dt,rel,3.))
def AM(a,ma,mk,dz,dt,adj=False,ip=False):
    if bg(a): return int(far_(('O' if adj else 'H',ST,a),ma,mk,dz,dt,0,.5 if adj else 1. if ip else .8))
    return int(far_(('D',ST,a),ma,mk,dz,dt,0,3. if ip else 1.2) and far_(('W',ST,a),ma,mk,dz,dt,0,.3) and (adj or far_(('H',ST,a),ma,mk,dz,dt,0,.8)))
T={}; n=len(KK); A12=range(0,360,30); T5=(-60,-30,0,30,60)
T['aa']=[AA(a,b,r,dz,dt) for a in KK for b in KK for r in(0,1) for dz in DZ for dt in range(-120,121,30)]; print(ST,'aa',round(time.time()-t0),sum(T['aa']),len(T['aa']),flush=True)
T['above']=[AM(a,m,('X',ST,q),30+dz,dt,dz==0) for a in KK for m in(0,1) for q in MD for dz in DZ for dt in A12]; print(ST,'above',round(time.time()-t0),sum(T['above']),len(T['above']),flush=True)
T['below']=[AM(a,m,('X',ST,q),-r-H[q]-dz,dt) for a in KK for m in(0,1) for q in MD for r in(45,90) for dz in DZ for dt in A12]; print(ST,'below',round(time.time()-t0),sum(T['below']),len(T['below']),flush=True)
own=[AM(a,m,('X',ST,q),-ROOT[H[q]],180 if m and q[0]=='m' else 0,True) for a in KK for m in(0,1) for q in MD]; print('own',own); T['own']=own
T['foot']=[AM(a,m,('X',ST,f),-(ZB[ST,f]+36*i+r+dz),-t) for a in KK for m in(0,1) for f in('big','roots') for i in(0,1) for r in(45,90) for dz in DZ for t in T5]; print(ST,'foot',round(time.time()-t0),flush=True)
T['ipad']=[int(AM(a,m,('IP',),-(36+r+dz),-t,False,True) and AM(a,m,('X',ST,'ipad'),-(36+r+dz),90-t)) for a in KK for m in(0,1) for r in(45,90) for dz in DZ for t in T5]; print(ST,'ipad',round(time.time()-t0),flush=True)
T['top']=[AM(a,m,('T',q),30+dz,-t,dz==0) for a in KK for m in(0,1) for q in TP for dz in DZ for t in T5]; print(ST,'top',round(time.time()-t0),flush=True)
SEATB=np.array([[math.cos(.349066),0,math.sin(.349066),30*math.sin(.349066)],[0,1,0,0],[-math.sin(.349066),0,math.cos(.349066),38+30*math.cos(.349066)]])
OB[('X',ST,'bendtop')]=uni([X[ST,'bend'],X[DISH].transform(SEATB)])
T['bend']=[AM(a,m,('X',ST,'bendtop'),30+dz,dt,dz==0) for a in KK for m in(0,1) for dz in DZ for dt in A12]
T['topip']=[int(far_(('IP',),0,('T',q),36+dz,0,0,1.)) for q in TP for dz in DZ]; T['bendip']=[int(far_(('IP',),0,('X',ST,'bendtop'),36+dz,t,0,1.)) for dz in DZ for t in A12]
prof=[]
for q in MD:
    for t in A12:
        m=OB[('X',ST,q)].rotate([0,0,t]); r=[]
        for z in np.arange(1.25,H[q],2.5): b=m.slice(z).bounds(); r.append(round(b[3]*10))
        prof.append(r)
o=dict(kinds=KK,mods=MD,tops=TP,dz=DZ,prof=prof,**{k:base64.b64encode(np.packbits(np.array(v,np.uint8),bitorder='little').tobytes()).decode() for k,v in T.items()})
json.dump(o,open(f'/home/claude/pairs_{ST}.json','w'),separators=(',',':')); print(ST,'done',round(time.time()-t0),{k:len(v) for k,v in T.items()},flush=True)
