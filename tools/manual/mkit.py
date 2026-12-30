import sys; sys.argv=['kit','x']
exec(open('/home/claude/sitepics.py').read())
import base64, json
b=lambda a:base64.b64encode(a.tobytes()).decode()
def weld(P,I):
    q=np.round(P,3); u,inv=np.unique(q,axis=0,return_inverse=True); I=inv.reshape(-1)[I.reshape(-1)].reshape(-1,3)
    ok=(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2]); return u,I[ok]
def pack(P,I,c):
    P,I=weld(np.asarray(P,float),np.asarray(I)); a=P[I]
    if np.einsum('ij,ij->',a[:,0],np.cross(a[:,1],a[:,2]))<0: I=I[:,::-1]
    m=pv.PolyData(P,np.hstack([np.full((len(I),1),3),I]).ravel())
    e=m.extract_feature_edges(feature_angle=32,boundary_edges=False,non_manifold_edges=False,manifold_edges=False); E=np.zeros((0,3))
    if e.n_cells:
        e=e.connectivity(); Q=np.asarray(e.points); L=e.lines.reshape(-1,3)[:,1:]; r=np.asarray(e.cell_data['RegionId']) if 'RegionId' in e.cell_data else np.asarray(e.point_data['RegionId'])[L[:,0]]
        d=np.linalg.norm(Q[L[:,0]]-Q[L[:,1]],axis=1); L=L[np.bincount(r,d)[r]>5]; E=Q[L].reshape(-1,3)
    n=m.compute_normals(feature_angle=34,split_vertices=True,consistent_normals=False,auto_orient_normals=False,cell_normals=False,point_normals=True)
    return dict(p=b(np.asarray(n.points).astype('<f4')),n=b(np.round(np.asarray(n.point_data['Normals'])*127).astype('i1')),i=b(n.faces.reshape(-1,4)[:,1:].astype('<u4')),e=b(E.astype('<f4')),c=c)
K={}
ci=lambda stem,c='body':[pack(CI(stem).P,CI(stem).I,c)]
K['tester']=ci('click-tester'); K['stopper']=ci('base-stopper')
for w in('12-35',): K['rocker']=ci(f'plug-rocker-{w}mm')
for st,n in(('round','round'),('block','blocky')):
    for x in('base','root-hub','root','ipad-level','single-level-75mm','double-level-75mm'): K[f'{n}:{x}']=ci(f'{n}-{x}')
    for k,name in(('phone_mag','magsafe'),('watch','watch'),('phone_cable','cup'),('airpods_cable','aircup')):
        it,ex=hang(st,k,np.eye(4)); K[f'{n}:{name}']=[pack(q.P,q.I,q.c) for q in it]
for k,v in K.items():
    P=[np.frombuffer(base64.b64decode(x['p']),'<f4').reshape(-1,3) for x in v]; print(k,[(x['c'],len(base64.b64decode(x['i']))//12,p.min(0).round(1).tolist(),p.max(0).round(1).tolist()) for x,p in zip(v,P)])
stems=[k for k in IDX if 'iphone-17-case-0mm' in k]; print(stems)
if stems: P=CI('round-iphone-17-case-0mm-right').P; print(P.min(0),P.max(0))
json.dump(K,open('/home/claude/manual/mkit.json','w'))
