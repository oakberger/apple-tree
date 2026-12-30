# print files for the website. argv: names of sets to make (base, or a case thickness such as 1.5)
import os,re,shutil,subprocess,sys,json,zipfile,struct
import numpy as np, manifold3d as mf
from concurrent.futures import ThreadPoolExecutor
P='/home/claude/cad-2ff9/project/'; OUT='/home/claude/site-files/'; cad=open('/home/claude/cad-2ff9.path').read().strip()
ph=['17','18_pro','18_pro_max','air','duo','16_plus','16_pro','16_pro_max','15_pro','15_pro_max']; pod=['pro_3','5','pro_2','pro_1']
def pieces(which):
    L=[]                    # file stem, part, params, sides (None or 'both')
    if which=='base':
        for N,S in(('round','round'),('block','blocky')):
            L+=[(f'{S}-base',f'{N}_base','',0),(f'{S}-root-hub',f'{N}_hub','',0),(f'{S}-root',f'{N}_root','',0),(f'{S}-ipad-level',f'{N}_ipad','',0),
             (f'{S}-single-level-75mm',f'{N}_module','height: 75 mm',0),(f'{S}-single-level-120mm',f'{N}_module','height: 120 mm',0),(f'{S}-double-level-75mm',f'{N}_twin','height: 75 mm',0),(f'{S}-double-level-120mm',f'{N}_twin','height: 120 mm',0),
             (f'{S}-magsafe-holder',f'{N}_magsafe','',1),(f'{S}-watch-holder',f'{N}_watch','',1),(f'{S}-iphone-cup-any-model',f'{N}_iphone_any','',1),(f'{S}-bend',f'{N}_bend','',0),(f'{S}-bough',f'{N}_bough','',1),(f'{S}-key-dish',f'{N}_cap','',0)]
        L+=[('blocky-key-dish-narrow','block_cap','width: 80 mm',0),('base-stopper','fill_stopper','',0),('click-tester','click_tester','',0),('top-pen-cup','top_pen_cup','',0),('top-hooks','top_hooks','',0),('top-charging-stand','top_stand','',0),('top-fir','top_fir','',0),('top-stepped-fir','top_step_fir','',0)]
        for v in(10.5,11,11.5,12,12.35): L.append((f"plug-rocker-{str(v).replace('.','-')}mm",'plug_rocker',f'plug_w: {v} mm',0))
        return L
    c=float(which); t=which.replace('.','-')+'mm'
    for N,S in(('round','round'),('block','blocky')):
        for k in ph:
            if k=='duo': L+=[(f'{S}-iphone-duo-case-{t}-right',f'{N}_iphone_duo',f'case_t: {which} mm',0),(f'{S}-iphone-duo-case-{t}-left',f'{N}_iphone_duo',f'case_t: {which} mm, port_side: -0.65 mm','L')]
            else: L.append((f"{S}-iphone-{k.replace('_','-')}-case-{t}",f'{N}_iphone_{k}',f'case_t: {which} mm',1))
        if c<=2.5: L+=[(f"{S}-airpods-{k.replace('_','-')}-case-{t}",f'{N}_airpods_{k}',f'case_t: {which} mm',1) for k in pod]
    return L
def load(z):
    x=z.read('3D/3dmodel.model').decode()
    V=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',x),float); F=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',x),int); return x,V,F
def slim(V,F):
    m=mf.Mesh(V.astype(np.float32),F.astype(np.uint32)); m.merge(); M=mf.Manifold(m)
    if M.is_empty(): return V,F,None,0
    v0=M.volume(); M2=M.simplify(.006); 
    if abs(M2.volume()/v0-1)>2e-3 or len(M2.decompose())!=len(M.decompose()): M2=M
    g=M2.to_mesh(); return np.asarray(g.vert_properties)[:,:3].astype(float),np.asarray(g.tri_verts).astype(int),M2,v0
def foot(W,G):
    T=W[G]; T=T[T[:,:,2].max(1)<.02]; a=T[:,1]-T[:,0]; b=T[:,2]-T[:,0]; return round(float(np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2)/100,1)
def write(stem,z,x,V,F):
    F=F[(np.diff(np.sort(F,1),axis=1)>0).all(1)]
    vs=''.join('<vertex x="%g" y="%g" z="%g"/>'%tuple(p) for p in np.round(V,4)); fs=''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t) for t in F)
    x2=re.sub(r'<vertices>.*</vertices>',lambda _:'<vertices>'+vs+'</vertices>',x,flags=re.S); x2=re.sub(r'<triangles>.*</triangles>',lambda _:'<triangles>'+fs+'</triangles>',x2,flags=re.S)
    with zipfile.ZipFile(OUT+'3mf/'+stem+'.3mf','w',zipfile.ZIP_DEFLATED,compresslevel=9) as o:
        for i in z.infolist():
            d=z.read(i)
            if i.filename=='3D/3dmodel.model': d=x2.encode()
            if i.filename.endswith('Slic3r_PE_model.config'): d=re.sub(rb'lastid="\d+"',b'lastid="%d"'%(len(F)-1),d)
            o.writestr(i.filename,d)
    T=V[F].astype('<f4'); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    r=np.zeros(len(F),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]); r['n']=n; r['v']=T; b=stem.encode()[:79].ljust(80,b' ')+struct.pack('<I',len(F))+r.tobytes(); f=OUT+'stl/'+stem+'.stl'
    if len(b)<3e6: open(f,'wb').write(b)
    elif os.path.exists(f): os.remove(f)
    return len(F),len(b)
def run(which):
    L=pieces(which); D=f'/tmp/site/{which}'; shutil.rmtree(D,ignore_errors=True); os.makedirs(D)
    for f in {'manifest.txt','design.json'}|{q[1]+'.part.txt' for q in L}: shutil.copy(P+f,D)
    u=''
    for i,(s,p,a,_) in enumerate(L):
        fr={'cap':'foot','twin':'foot','module':'foot','ipad':'foot_seat','bend':'foot_seat','bough':'root','base':'floor','hub':'base_floor','root':'hub'}.get(p.split('_',1)[1] if p[:5] in('round','block') else '', 'root')
        t=open(P+p+'.part.txt').read(); names=re.findall(r'frame (\w+) =',t); fr=fr if fr in names else [n for n in names if n not in('print_bed',)][0]
        u+=f'  use p{i} = part("{p}.part"{", "+a if a else ""})\n  frame a{i} = place(origin: [{(i%8)*260} mm, {(i//8)*260} mm, 0], z: [0, 0, 1], x: [1, 0, 0])\n  joint j{i} = fixed(a{i}, p{i}.{fr}, same_way: true)\n'
    open(D+'/main.asm.txt','w').write('partdown 3\nassembly "Print files" {\n'+u+'}\n')
    def one(q):
        i,(s,p,a,side)=q; f=f'/tmp/site/{which}_{i}.3mf'
        for k in range(3):
            o=subprocess.run([cad,D,'--3mf',f,'--body',f'p{i}'],capture_output=True,text=True); o=o.stdout+o.stderr
            if os.path.exists(f): break
        else: print('NO FILE',s,[l for l in o.split('\n') if l.startswith('ERROR')][:3],flush=True); return
        g=re.search(r'takes about ([0-9.]+) g',o); z=zipfile.ZipFile(f); x,V,F=load(z); sup='enable_support' in ''.join(z.read(n).decode() for n in z.namelist() if n.endswith('.config'))
        V,F,M,v0=slim(V,F); lo,hi=V.min(0),V.max(0); cfg=z.read('Metadata/model_settings.config').decode()
        r=[]
        for sd in({0:[''],'L':[None],1:['-right','-left']}[side]):
            W=V.copy(); G=F
            if sd=='-left' or sd is None: W[:,0]=lo[0]+hi[0]-W[:,0]; G=F[:,::-1]
            st=s+(sd or ''); n,b=write(st,z,x,W,G)
            r.append(dict(file=st,part=p,params=a,mirrored=sd in('-left',None),grams=float(g[1]) if g else None,size=[round(float(v),1) for v in hi-lo],tris=n,stl=b<3e6,closed=M is not None,walls=int(re.search(r'wall_loops" value="(\d+)',cfg)[1]),infill=int(re.search(r'density" value="(\d+)',cfg)[1]),supports=sup,volume=round(v0/1000,2),bed_area=foot(W,G)))
        os.remove(f); print(s,r[0]['grams'],r[0]['size'],r[0]['tris'],'OPEN' if M is None else '',flush=True); return r
    with ThreadPoolExecutor(2) as e: R=[x for r in e.map(one,enumerate(L)) if r for x in r]
    json.dump(R,open(f'/home/claude/site-files/.{which}.json','w'),indent=1); print(which,len(R),'files',flush=True)
for w_ in sys.argv[1:]: run(w_)
