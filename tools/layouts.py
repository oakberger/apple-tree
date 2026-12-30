# which arrangements work: every wish list of devices -> levels from the bottom up, checked for clearance and tipping
import time,sys,json,heapq,functools,itertools,numpy as np
_a=sys.argv; sys.argv=['x']
exec(open('/home/claude/treecfg.py').read().rsplit(chr(10)+"if __name__=='__main__':",1)[0])
import sitegen_names as sn
C2=json.load(open('/home/claude/cat.json')); CB={b['id'].split('#')[1]:b for b in C2['bodies']}; IDX={q[0]:i for i,q in enumerate(sn.pieces('base'))}
def raw(D_,b): s_=D_['shapes'][b['shape']]; return b64(s_['positions'],'<f4').reshape(-1,3).astype(float),b64(s_['indices'],'<u4').reshape(-1,3).astype(int)
def cat(stem): return man(*raw(C2,CB[f'p{IDX[stem]}']))
def rgt(P,I): m=man(P,I); return m.mirror([1,0,0]) if P[:,0].mean()<0 else m
S={'round':'round','block':'blocky'}
def uni(L):
    m=L[0]
    for x in L[1:]: m=m+x
    return m.simplify(.05)
ZB={('round','big'):70,('block','big'):54,('round','roots'):35,('block','roots'):35}
MODF={'m75':'single-level-75mm','m120':'single-level-120mm','t75':'double-level-75mm','t120':'double-level-120mm'}
TOPS={'round-key-dish':'round','blocky-key-dish':'block','blocky-key-dish-narrow':'block','top-pen-cup':'','top-hooks':'','top-charging-stand':'','top-fir':'','top-stepped-fir':''}
KIND=('phone_mag','airpods_mag','watch','phone_cable','airpods_cable')
ref={'phone_cable':'phone_any','airpods_cable':'airpods_plug'}
X={}
def mesh(st,k): return X[(st,k)]
for st in S:
    X[st,'big']=cat(S[st]+'-base')
    h=cat(S[st]+'-root-hub').translate([0,0,1]); r=cat(S[st]+'-root'); n,a0=(5,-90) if st=='round' else (4,45)
    for i in range(n): h=h+r.rotate([0,0,a0+i*360/n])
    X[st,'roots']=h; X[st,'ipad']=cat(S[st]+'-ipad-level')
    for m,f in MODF.items(): X[st,m]=cat(S[st]+'-'+f)
    X[st,'phone_mag']=X[st,'airpods_mag']=cat(S[st]+'-magsafe-holder'); X[st,'watch']=cat(S[st]+'-watch-holder')
    X[st,'phone_any']=cat(S[st]+'-iphone-cup-any-model'); X[st,'phone_fit']=rgt(*raw(D,_b[f'cups.{st}_iphone_18_pro_max'])); X[st,'duo']=rgt(*raw(D,_b[f'cups.{st}_iphone_duo']))
    X[st,'airpods_plug']=rgt(*raw(D,_b[('plugs' if st=='round' else 'short')+'.airpods'])); X[st,'bend']=cat(S[st]+'-bend'); X[st,'bough']=cat(S[st]+'-bough')
for t in TOPS: X[t]=cat(t)
def sw(m,steps): return uni([m.translate(list(s)) for s in steps])
DEV={}; WAY={}; HOLDER={}
for st in S:
    for k in('phone_mag','airpods_mag','watch'):
        o,_=device(st,k); DEV[st,k]=uni(o); HOLDER[st,k]=X[st,k]; WAY[st,k]=sw(DEV[st,k],[(0,-20,0),(0,-45,0),(0,-80,0)])
    o=device(st,'phone_any')[0]+device(st,'phone_fit')[0]
    w,h,t,pb,px,k_,*_=A['iPhone Duo']; m=phone(w,h,t,pb,px,k_); fr=lambda xb:(w-xb)-px
    m=m+mf.Manifold.cube([64.4,29.9,3.64],True).translate([fr((4.94+69.37)/2),h-(4.7+34.62)/2,-pb-1.82])
    for xb in(15.25,32.98): m=m+mf.Manifold.cylinder(5.72,8.1,8.1,48,True).translate([fr(xb),h-15.25,-pb-2.86])
    o.append(seat(m,89.5,pb)); DEV[st,'phone_cable']=uni(o); HOLDER[st,'phone_cable']=uni([X[st,'phone_any'],X[st,'phone_fit'],X[st,'duo']])
    WAY[st,'phone_cable']=sw(DEV[st,'phone_cable'],[(0,1,8),(0,2,20),(0,-40,26),(0,-90,30)])
    DEV[st,'airpods_cable']=seat(pod(67.3,52.3,26.9),80,13.4); HOLDER[st,'airpods_cable']=X[st,'airpods_plug']; WAY[st,'airpods_cable']=sw(DEV[st,'airpods_cable'],[(0,1,10),(0,2,27),(0,-35,30),(0,-60,32)])
IP=uni(IPAD); OB={('IP',):IP}
for q,v in X.items(): OB[('X',)+q if isinstance(q,tuple) else ('T',q)]=v
for d,n in((DEV,'D'),(WAY,'W'),(HOLDER,'H')):
    for (st,k),m in d.items(): OB[(n,st,k)]=m
@functools.lru_cache(None)
def mir(k): return OB[k].mirror([1,0,0])
@functools.lru_cache(None)
def gp(a,b,dz,dt,ma,mb,lim):
    A_=mir(a) if ma else OB[a]; B_=(mir(b) if mb else OB[b]).rotate([0,0,dt]).translate([0,0,dz])
    p,q=A_.bounding_box(),B_.bounding_box()
    if any(p[i]-lim>q[i+3] or q[i]-lim>p[i+3] for i in range(3)): return lim
    return A_.min_gap(B_,lim)
def far(a,x,b,y,lim): return gp(a,b,round(y[2]-x[2],1),(y[3]-x[3])%360,x[4],y[4],lim)>=lim-1e-6     # items: (class, key or holder, z, turn, mirrored)
def items(st,lv,z):
    m,t,r,l=lv; return [('M',('X',st,m),z,t,False)]+[('A',h,z+ROOT[H[m]],t,f) for h,f in((r,False),(l,True)) if h]
def okpair(st,p,q):
    if p[0]=='A' and q[0]=='A':
        k=lambda n,x:(n,st,x[1])
        return far(k('D',p),p,k('H',q),q,1.5) and far(k('D',q),q,k('H',p),p,1.5) and far(k('D',p),p,k('D',q),q,3.) and far(k('H',p),p,k('H',q),q,.8) and far(k('W',p),p,k('H',q),q,.5) and far(k('W',q),q,k('H',p),p,.5)
    if p[0]=='A' or q[0]=='A':
        a,b=(p,q) if p[0]=='A' else (q,p); mk=b[1]; hz=a[2]
        adj=(mk[0]=='T' or mk[-1] in H or mk[-1]=='bendtop') and abs(b[2]-hz-30)<1 or mk[-1] in H and b[2]<hz<b[2]+H[mk[-1]]      # its own socket, and the rim that locks it
        return far(('D',st,a[1]),a,mk,b,3. if mk==('IP',) else 1.2) and far(('W',st,a[1]),a,mk,b,.3) and (adj or far(('H',st,a[1]),a,mk,b,.8))
    return True
def fits(st,have,new):
    return all(okpair(st,p,q) for q in new for p in have) and all(okpair(st,q,p) for i,q in enumerate(new) for p in new[i+1:])
def ground(st,foot,ipad):
    z=ZB[st,foot]; o=[('M',('X',st,foot),0,0,False)]
    if ipad: o+=[('M',('X',st,'ipad'),z,90,False),('M',('IP',),z,0,False)]; z+=36
    return o,z
LIM=75
def solve(st,foot,ipad,want,maxh=560):
    """want: dict kind -> count. Low, few pieces, little turning. None if nothing is found in time"""
    T0=time.time(); g,z0=ground(st,foot,ipad); cnt=itertools.count(); q=[(0,next(cnt),z0,tuple(sorted(want.items())),(),tuple(g),0)]; seen=set()
    while q:
        f_,_,z,left,lv,have,c=heapq.heappop(q)
        if time.time()-T0>LIM: return None
        d=dict(left)
        if not sum(d.values()) and (not ipad or z-z0>=150):
            if have and have[-1]=='ok': return list(lv)
            tp=tops(st,foot,ipad,lv)
            if not any('key-dish' in t for t in tp): continue
            mg=[x[1] for x in margins(st,ipad,lv)['shot']['margins']]; pen=9*(len(TOPS)-2-len([t for t in tp if t!='blocky-key-dish']))+(max(0,1.3-min(mg))*250 if mg else 0)
            heapq.heappush(q,(c+pen,next(cnt),z,left,lv,have+('ok',),c+pen)); continue
        ks=[k for k in KIND if d.get(k,0)]
        for r,l in ([(None,None)] if ipad and z-z0<150 else [])+[(a,None) for a in ks]+[(None,a) for a in ks]+[(a,b) for a in ks for b in ks if a!=b or d[a]>1]:
            dd=dict(d)
            for x in(r,l):
                if x: dd[x]-=1
            for m in(('t75','t120') if r and l else ('m75','m120')):
                if z+H[m]>maxh+z0: continue
                for t in(0,-30,30,-60,60):
                    key=lv+((m,t,r,l),)
                    if key in seen: continue
                    seen.add(key); new=items(st,(m,t,r,l),z)
                    if not fits(st,have,new): continue
                    ft=sum(HOLD[ref.get(x,x)]*(z+H[m]-30) for x in(r,l) if x); c2=c+H[m]+28+abs(t)*.6+ft*.012+(6 if l and not r else 0)+(10 if not r and not l else 0)
                    heapq.heappush(q,(c2+1.35*103*((sum(dd.values())+1)//2),next(cnt),z+H[m],tuple(sorted(dd.items())),key,have+tuple(new),c2))
    return None
def state(st,foot,ipad,lv):
    g,z=ground(st,foot,ipad); o=list(g)
    for l in lv: o+=items(st,l,z); z+=H[l[0]]
    return o,z
def valid(st,foot,ipad,lv):
    g,z=ground(st,foot,ipad); o=list(g)
    for l in lv:
        n=items(st,l,z)
        if not fits(st,o,n): return False
        o+=n; z+=H[l[0]]
    return True
def tops(st,foot,ipad,lv):
    o,z=state(st,foot,ipad,lv); r=[]
    for t,s in TOPS.items():
        if s and s!=st: continue
        T_=('M',('T',t),z,0,False)
        if all(okpair(st,p,T_) for p in o if p[0]=='A') and not(ipad and gp(('T',t),('IP',),round(ZB[st,foot]-z,1),0,False,False,1.)<.99): r.append(t)
    return r
_t=sys.argv; import roottip as RT
def margins(st,ipad,lv):
    lv=[(m,t,ref.get(r,r),ref.get(l,l)) for m,t,r,l in lv]; o={}
    for b,(mode,rc) in dict(shot=('shot',0),sand=('sand',0),roots=('roots',150 if st=='round' else 160)).items():
        M,q=RT.run(st,lv,ipad,mode,rc); o[b]=dict(kg=round(M/1000,1),margins=[(a,float(b_)) for a,b_,*_ in q])
    return o
