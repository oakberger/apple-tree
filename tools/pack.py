# how many cables (d) still leave room for one more plug (12.35 x 6.5, corner r) in the narrowest hole, r = 10 mm
import numpy as np
rng=np.random.default_rng(1)
def fit(n,d,R=10.,W=12.35,H=6.5,tries=60,it=900):
    best=9
    for _ in range(tries):
        x=rng.uniform(-6,6,(n+1,2)); th=0
        for k in range(it):
            c=x[0]; p=x[1:]; g=np.zeros_like(x); m=0
            # plug = stadium: segment half (W-H)/2, radius H/2
            s=(W-H)/2; q=np.clip(p[:,0]-c[0],-s,s); near=np.c_[c[0]+q,np.full(n,c[1])]; v=p-near; l=np.hypot(*v.T)+1e-9; o=H/2+d/2-l
            for i in np.where(o>0)[0]: u=v[i]/l[i]; g[i+1]+=u*o[i]*.6; g[0]-=u*o[i]*.4; m=max(m,o[i])
            for e in(-s,s):
                P=c+[e,0]; r=np.hypot(*P); z=r+H/2-R
                if z>0: g[0]-=P/r*z*.8; m=max(m,z)
            r=np.hypot(*p.T)+1e-9; z=r+d/2-R
            for i in np.where(z>0)[0]: g[i+1]-=p[i]/r[i]*z[i]; m=max(m,z[i])
            for i in range(n):
                for j in range(i):
                    w=p[i]-p[j]; l2=np.hypot(*w)+1e-9; o2=d-l2
                    if o2>0: g[i+1]+=w/l2*o2/2; g[j+1]-=w/l2*o2/2; m=max(m,o2)
            x+=g
            if m<.03: return True
        best=min(best,m)
    return False
for d in(3.,3.5,4.,4.5,5.):
    n=0
    while fit(n+1,d): n+=1
    print('cable',d,'mm: cables beside the last plug',n,'-> total',n+1,flush=True)
