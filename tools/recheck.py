# checks the website planner's trees again, straight from the solid shapes, not from its tables
import sys,json,math; ST=sys.argv[1]; SN={'round':'round','block':'blocky'}[ST]
src=open('/home/claude/pairs.py').read().split("T={}; n=len(KK)")[0].replace("ST=sys.argv[1]; sys.argv=['x']",""); exec(src)
SEATB=np.array([[math.cos(.349066),0,math.sin(.349066),30*math.sin(.349066)],[0,1,0,0],[-math.sin(.349066),0,math.cos(.349066),38+30*math.cos(.349066)]]); BT_=uni([X[ST,'bend'],X[DISH].transform(SEATB)])
L=[t for t in json.load(open('/home/claude/t2.json')) if t['style']==SN][:170]; bad=0; low=9
def pl(m,z,t,f=False): return (m.mirror([1,0,0]) if f else m).rotate([0,0,t]).translate([0,0,z])
for tr in L:
    ft='roots' if tr['base']=='roots' else 'big'; z=ZB[ST,ft]; S_=[('foot',X[ST,ft],0)]; HD=[]
    if tr['ipad']: S_.append(('ledge',pl(X[ST,'ipad'],z,90),z)); IPM=ipad(281.6,215.5,5.1,tr['lean']).translate([0,0,z]); z+=36
    else: IPM=None
    own=[]; trunk=None
    for i,(m,t,r,l) in enumerate(tr['lv']):
        h=H[MD[m]]; q=pl(X[ST,MD[m]],z,t+(180 if m%2==0 and l>=0 else 0)); S_.append((f'L{i}',q,z))
        for k,f in((r,False),(l,True)):
            if k<0: continue
            n=KK[k]; g=lambda c:pl(OB[(c,ST,n)],z+h-30,t,f); HD.append((i,n,g('H'),None if bg(n) else g('D'),None if bg(n) else g('W'),g('O') if bg(n) else None))
        z+=h
    top=pl(BT_,z,tr['bend']) if tr['bend'] is not None else X[tr['top']].translate([0,0,z]); S_.append(('top',top,z)); e=[]
    for a in range(len(HD)):
        i,n,h_,d,w,o=HD[a]
        for nm,q,zz in S_:
            if d is not None:
                g=d.min_gap(q,5); low=min(low,g)
                if g<1.15: e.append((n,nm,'device',round(g,2)))
                if w.min_gap(q,5)<.25: e.append((n,nm,'way'))
            if nm not in(f'L{i}',f'L{i+1}') and not(nm=='top' and i==len(tr['lv'])-1) and h_.min_gap(q,5)<.75: e.append((n,nm,'holder',round(h_.min_gap(q,5),2)))
            if o is not None and nm!=f'L{i}' and o.min_gap(q,5)<.45: e.append((n,nm,'branch'))
        if IPM is not None and min(x.min_gap(IPM,5) for x in(h_,d) if x is not None)<.9: e.append((n,'iPad'))
        for j,n2,h2,d2,w2,o2 in HD[a+1:]:
            for A_,B_,lim,nm in((h_,h2,.75,'hh'),(d,h2,1.4,'dh'),(h_,d2,1.4,'hd'),(d,d2,2.9,'dd'),(w,h2,.45,'wh'),(h_,w2,.45,'hw')):
                if A_ is not None and B_ is not None and A_.min_gap(B_,5)<lim: e.append((n,n2,nm))
    if IPM is not None:
        for nm,q,zz in S_:
            v=(IPM^q).volume()
            if v>15: e.append(('iPad in',nm,round(v),round(tr['lean'],1)))
    if e: bad+=1; print(tr['lv'],tr['ipad'],e[:4]) if bad<7 else 0
print(ST,len(L),'trees checked,',bad,'with a clash; smallest device gap',round(low,2))
