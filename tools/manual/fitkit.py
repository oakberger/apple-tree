# Adds the exact-fit iPhone cup (drawn from the iPhone 17 one) to the page's two kits and to the drawing kit
import sys,re; sys.path.insert(0,'/home/claude')
src=open('/home/claude/kit.py').read(); src=src[:src.index("# ---- devices, drawn plainly")]
exec(src)
import trimesh,math; kpack=pack
D='/home/claude/host/stage_full/apple-tree/print-files/stl/'
def stl(n): m=trimesh.load(D+n+'.stl'); return np.asarray(m.vertices)-[128,128,0],np.asarray(m.faces)
def place(P,flip,c): Q=P*[-1,-1,1] if flip else P.copy(); return Q+c
from scipy.spatial import cKDTree
# the way a file lies on the bed, found from the cup whose place is known
K0=json.load(open('/home/claude/manual/mkit.json')); dec=lambda x:np.frombuffer(base64.b64decode(x['p']),'<f4').reshape(-1,3)
A=dec(K0['round:cup'][0]); P,I=stl('round-iphone-cup-any-model-right'); r=[]
for f in(0,1):
    Q=place(P,f,0); Q=Q+[A[:,i].min()-Q[:,i].min() for i in range(3)]; r.append(cKDTree(A).query(Q)[0].max())
print('match in mm, as is and turned round:',r); flip=int(r[1]<r[0]); assert min(r)<1.5 and max(r)>10
REST=json.load(open('/home/claude/rest.json')); t0,y0,z0=REST['iPhone 17']; t1=math.radians(5); O0=np.array([89.5,y0,z0]); O1=np.array([88,-2.5,41+3.95*math.sin(t1)])
ax=lambda t:np.array([[1,0,0],[0,math.sin(t),math.cos(t)],[0,-math.cos(t),math.sin(t)]]); R=ax(t1).T@ax(t0)
rigid=lambda P:(P-O0)@R.T+O1
def unp(x): lo,s=np.array(x['lo']),np.array(x['s']); return np.frombuffer(base64.b64decode(x['p']),'<u2').reshape(-1,3)*s+lo,np.frombuffer(base64.b64decode(x['i']),'<u2').reshape(-1,3)
exec(open('/home/claude/manual/mkit.py').read().split('K={}')[0].split("import base64, json")[1].replace('def pack','def full'))
for n in('round','blocky'):
    P,I=stl(n+'-iphone-17-case-0mm-right'); Q=place(P,flip,0); Q=Q+[19-Q[:,0].min(),0,-.6-Q[:,2].min()]
    Q[:,1]+=(-13.2 if True else 0)-Q[:,1].min(); print(n,Q.min(0).round(2),Q.max(0).round(2))
    f=f'/home/claude/site/kit-{n}.json'; K=json.load(open(f)); plug=K['iphone_cable'][2]; pp,pi=unp(plug)
    K['iphone_fit']=[dict(kpack(Q,I),c='body'),dict(kpack(rigid(pp),pi),c='#ffffff')]
    K['iphone_fit:dev']=[dict(kpack(rigid(a),b,ed=x['c'] not in('#17191d','#0e1013')),c=x['c']) for x in K['iphone_cable:dev'] for a,b in[unp(x)]]
    json.dump(K,open(f,'w'),separators=(',',':'))
    K0[n+':fitcup']=[full(Q,I,'body'),full(rigid(pp),pi,'#ffffff')]; print(n,[(x['c'],x['t']) for x in K['iphone_fit']],os.path.getsize(f)//1000,'kB',rigid(pp).min(0).round(1),rigid(pp).max(0).round(1))
json.dump(K0,open('/home/claude/manual/mkit.json','w'))
