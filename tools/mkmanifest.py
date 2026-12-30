import json,os,re,glob,math
O='/home/claude/site-files/'
NAME={'base':('{S} base','The heavy foot. Fill it with steel shot, or with dry sand or gravel.'),'root-hub':('{S} root hub','Middle of the foot made of printed roots. Takes the place of the base.'),'root':('{S} root','Clicks into the root hub from below.'),
 'ipad-level':('{S} iPad level','A ledge behind the tree that an iPad stands on.'),'single-level-75mm':('{S} level, 1 holder, short','A piece of trunk with one socket for a holder.'),'single-level-120mm':('{S} level, 1 holder, tall','A taller piece of trunk with one socket for a holder.'),
 'double-level-75mm':('{S} level, 2 holders, short','A piece of trunk with a socket on each side.'),'double-level-120mm':('{S} level, 2 holders, tall','A taller piece of trunk with a socket on each side.'),
 'magsafe-holder':('{S} MagSafe holder','Holds an Apple MagSafe Charger for an iPhone or an AirPods Pro case.'),'watch-holder':('{S} Watch holder','Holds an Apple Watch charger.'),'iphone-cup-any-model':('{S} iPhone cup, any model','Holds any iPhone from the 15 on, bare or in a case up to 3 mm thick, on a USB-C cable. Needs a plug rocker.'),
 'bend':('{S} bend','Leans everything above it by 20 degrees.'),'bough':('{S} bough','A side branch that carries a second top.'),'key-dish':('{S} key dish','Top with a dish for keys and rings.'),'key-dish-narrow':('Blocky key dish, narrow','The same dish, 80 mm wide, so that phones pass beside it.')}
ONE={'base-stopper':('Base stopper','Closes the filling hole of a base filled with sand or gravel. No rubber foot needed.'),'click-tester':('Click tester','Print two first, to check that the click joint suits your printer.'),'top-pen-cup':('Pen cup','Top that holds pens and small tools.'),'top-hooks':('Twig hooks','Top with hooks for keys, glasses and earphones.'),'top-charging-stand':('Plug-in stand','Top that holds one more USB-C cable and a small device.'),'top-fir':('Fir tree','A little round tree, only for looks.'),'top-stepped-fir':('Stepped fir tree','A little square tree, only for looks.')}
PH={'17':['iPhone 17','iPhone 17e','iPhone 16','iPhone 16e','iPhone 15'],'18-pro':['iPhone 18 Pro','iPhone 17 Pro'],'18-pro-max':['iPhone 18 Pro Max','iPhone 17 Pro Max'],'air':['iPhone Air'],'duo':['iPhone Duo'],'16-plus':['iPhone 16 Plus','iPhone 15 Plus'],'16-pro':['iPhone 16 Pro'],'16-pro-max':['iPhone 16 Pro Max'],'15-pro':['iPhone 15 Pro'],'15-pro-max':['iPhone 15 Pro Max']}
PD={'pro-3':['AirPods Pro 3'],'5':['AirPods 5','AirPods 4'],'pro-2':['AirPods Pro 2 (USB-C)'],'pro-1':['AirPods Pro 2 (Lightning)','AirPods Pro 1']}
def info(f):
    b=f; side=None
    for s in('-right','-left'):
        if b.endswith(s): b=b[:-len(s)]; side=s[1:]
    st='round' if b.startswith('round-') else 'blocky' if b.startswith('blocky-') else 'both'; S=st.capitalize(); r=b[len(st)+1:] if st!='both' else b; d={}
    m=re.match(r'(iphone|airpods)-(.+)-case-([\d-]+)mm$',r)
    if m:
        w,k,c=m[1],m[2],float(m[3].replace('-','.')); who=(PH if w=='iphone' else PD)[k]; nm=f"{S} cup for {' / '.join(who)}, "+('no case' if c==0 else f'{c:g} mm case'); ds=f"Fits {' and '.join(who)} exactly"+(' without a case.' if c==0 else f' in a case that is {c:g} mm thick.')+(' On a Lightning cable.' if k=='pro-1' else ' On a USB-C cable.'); d=dict(group='fitted-cup',device=w,model=k,case_mm=c)
    elif b.startswith('plug-rocker'): v=float(b[12:-2].replace('-','.')); nm=f'Plug rocker, {v:g} mm'; ds=f"Holds your cable's plug in the any-model iPhone cup. For a plug that is {v:g} mm wide."; d=dict(group='plug-rocker',plug_width_mm=v)
    elif st=='both': nm,ds=ONE[b]; d=dict(group='top' if b.startswith('top') else 'small part')
    else: nm,ds=NAME[r]; nm=nm.format(S=S); d=dict(group={'base':'base','root-hub':'base','root':'base','ipad-level':'level','magsafe-holder':'holder','watch-holder':'holder','iphone-cup-any-model':'holder','bend':'shape','bough':'shape','key-dish':'top','key-dish-narrow':'top'}.get(r,'level'))
    if side: nm+=f', {side} side'
    return st,nm,ds,side,d
R=[]
for f in sorted(glob.glob(O+'.*.json')): R+=json.load(open(f))
P=[]
for r in R:
    st,nm,ds,side,d=info(r['file']); cup='cup' in r['file'] and 'pen' not in r['file'] or d['group']=='fitted-cup'; g=r['grams'] or 0
    brim=bool(cup or (r['size'][2]/math.sqrt(max(r['bed_area'],.1)*100)>4))
    P.append(dict(id=r['file'],name=nm,style=st,**d,side=side,mirrored=r['mirrored'],use=ds,files={'3mf':'3mf/'+r['file']+'.3mf',**({'stl':'stl/'+r['file']+'.stl'} if r['stl'] else {})},grams=g,hours=round(max(.2,g/17+.15),1),hours_fast_printer=round(max(.1,g/40+.1),1),size_mm=r['size'],bed_mm=[round(r['size'][0]+(6 if brim else 2)),round(r['size'][1]+(6 if brim else 2))],walls=r['walls'],infill_percent=r['infill'],brim=brim,supports=r['supports'],
        color='sage green' if d['group']=='top' else 'white'))
ids={p['id'] for p in P}; HN=dict(phone_mag='iphone_magsafe',phone_cable='iphone_cable',airpods_mag='airpods_magsafe',airpods_cable='airpods_cable',watch='watch')
code={'big':'big','roots':'roots'}; LV={'m75':'single-level-75mm','t75':'double-level-75mm','m120':'single-level-120mm','t120':'double-level-120mm'}
L={}; none=[]
for st,S in(('round','round'),('block','blocky')):
    q=json.load(open(f'/home/claude/lay_{st}.json')); T={}
    for e in q:
        k='-'.join(str(int(e[x])) for x in('ipad','phone_mag','phone_cable','airpods_mag','airpods_cable','watch'))+'-'+e['foot']
        if not e['levels']: T[k]=None; none.append(S+' '+k); continue
        t={b:{'tree_kg':v['kg'],'margin':{d:min(m for a,m in v['margins'] if a==d) for d in dict(v['margins'])}} for b,v in e['tip'].items()}
        for b in t: mg=t[b]['margin']; t[b]={'tree_kg':t[b]['tree_kg'],'margin':{NM:round(mg[o],2) for o,NM in(('phone_mag','iphone_magsafe'),('phone_any','iphone_cable'),('airpods_mag','airpods_magsafe'),('airpods_plug','airpods_cable'),('watch','watch')) if o in mg}}; t[b]['one_handed']=bool(t[b]['margin']) and min(t[b]['margin'].values())>=1.3
        T[k]=dict(levels=[dict(piece=f'{S}-{LV[m]}',turn_deg=a,right=HN.get(r),left=HN.get(l)) for m,a,r,l in e['levels']],trunk_top_mm=e['height'],tops=e['tops'],tipping=t,bend=None if e['bend'] is None else dict(turn_deg=e['bend']),bough=None if not e['bough'] else dict(extra_level=f'{S}-single-level-75mm' if e['bough']['side']=='right' else f'{S}-single-level-75mm',level_turn_deg=e['bough']['turn']+(180 if e['bough']['side']=='left' else 0),piece=f"{S}-bough-{e['bough']['side']}",needs_second_top=True))
    L[S]=T
IPH=[dict(name=n,cup=k,magsafe=n!='iPhone 16e' and n!='iPhone Duo',any_cup='bare only, closed' if n=='iPhone Duo' else 'bare or in a case up to 3 mm',fitted_cases_mm=[0,1,1.5,2,2.5,3],why_no_magsafe={'iPhone 16e':'It has no magnets.','iPhone Duo':'Its size and magnets were not checked on this holder.'}.get(n)) for k,v in PH.items() for n in v]
APD=[dict(name=n,cup=k,plug='Lightning' if k=='pro-1' else 'USB-C',magsafe=k!='5' ,why_no_magsafe='Its case is not made to hold on by magnets.' if k=='5' else None,note='Only if its case is the MagSafe one, sold from late 2021.' if n=='AirPods Pro 1' else None,fitted_cases_mm=[0,1,1.5,2,2.5]) for k,v in PD.items() for n in v]
B=lambda id,name,note,**k: dict(id=id,name=name,note=note,**k)
bought=[B('magsafe-charger','Apple MagSafe Charger (USB-C)','One for each iPhone or AirPods Pro on MagSafe. The seat fits 55.9 mm across and 4.5 mm thick. Measure another make first.'),
 B('watch-charger','Apple Watch charger (USB-C)','One for each Watch. Its size, 28 mm across and 8 mm thick, is a guess, so measure yours before you print the holder. The 1 m cable leaves about half a metre outside the tree.'),
 B('usb-c-cable','USB-C charge cable, 2 m','One for each iPhone or AirPods on a cable, and one for an iPad. A thin, soft one bends best.'),B('lightning-cable','USB-C to Lightning cable, 2 m','For AirPods Pro 1, and Pro 2 with a Lightning case. No size is published for its plug, so measure it.'),
 B('usb-c-adapter','USB-C power adapter','One port for each cable, at least 20 W a port.'),B('steel-shot','Steel shot, 2 mm','Only for a base filled with shot: 4.6 kg round, 4.5 kg blocky.',kg={'round':4.6,'blocky':4.5}),B('rubber-feet','Stick-on rubber feet, 18 mm wide, 3 mm thick','Only for a base filled with shot: 7 round, 4 blocky.',count={'round':7,'blocky':4}),
 B('sand','Dry sand or fine gravel','Only for a base filled with sand: about 1.6 kg.'),B('tape','Thin double-sided tape','Only if a charger or plug sits loose in its ribs.',optional=True)]
def H_(S): return {'iphone_magsafe':dict(pieces=[S+'-magsafe-holder-{side}'],buy=['magsafe-charger']),'airpods_magsafe':dict(pieces=[S+'-magsafe-holder-{side}'],buy=['magsafe-charger']),'watch':dict(pieces=[S+'-watch-holder-{side}'],buy=['watch-charger']),
  'iphone_cable':{'any':dict(pieces=[S+'-iphone-cup-any-model-{side}','plug-rocker-{width}mm'],buy=['usb-c-cable']),'fitted':dict(pieces=[S+'-iphone-{cup}-case-{case}mm-{side}'],buy=['usb-c-cable'])},'airpods_cable':dict(pieces=[S+'-airpods-{cup}-case-{case}mm-{side}'],buy=['usb-c-cable, or lightning-cable for cup pro-1'])}
bases={'shot':dict(name='Base filled with steel shot',layout='big',pieces={'round':{'round-base':1},'blocky':{'blocky-base':1}},buy=['steel-shot','rubber-feet'],say='Steady. MagSafe devices come off with one hand.'),
 'sand':dict(name='Base filled with sand or gravel',layout='big',pieces={'round':{'round-base':1,'base-stopper':1},'blocky':{'blocky-base':1,'base-stopper':1}},buy=['sand'],say='Nothing to buy if you have the sand. Hold the trunk with your other hand when you take a device.'),
 'roots':dict(name='Printed roots',layout='roots',pieces={'round':{'round-root-hub':1,'round-root':5},'blocky':{'blocky-root-hub':1,'blocky-root':4}},buy=[],say='Printed only, light and quick to make. Hold the trunk with your other hand when you take a device, or the tree slides and tips.')}
steps=json.load(open('/home/claude/steps.json'))
rules=json.load(open('/home/claude/rules.json'))
pics=sorted(os.path.basename(f) for f in glob.glob(O+'pictures/*.webp') if not os.path.basename(f).startswith('_'))
trees=json.load(open('/home/claude/treepics.json')) if os.path.exists('/home/claude/treepics.json') else []
M=dict(title='Apple device trees',design_version='1798530357-a1ed',material='PETG',layer_height_mm=.2,smallest_bed_mm=[180,180],how_to_read=dict(layout_key='ipad-iphone_magsafe-iphone_cable-airpods_magsafe-airpods_cable-watch-foot, counts, foot is big (shot or sand) or roots. Example 0-1-0-1-0-1-big. null means it does not work.',levels='From the bottom up. turn_deg is the turn from facing you, counterclockwise seen from above, 30 degrees a click: -30 brings the right holder towards you. right and left are the holders in its sockets, as seen from the front at turn 0.',side='A holder in a right socket uses the -right file, in a left socket the -left file (its mirror image).',case='Write the case thickness with a dash: 1.5 becomes 1-5.',width='Rocker widths: 10-5, 11, 11-5, 12, 12-35. Take the one nearest to the plug, the narrower if in between.',margin='The pull that tips the tree divided by the force that holds the device, taking the worst one of each kind. 1.3 or more is meant to come off with one hand. All are estimates, nothing has been built.',hours='From the weight at about 17 g an hour, or 40 g for a fast printer. Rough.'),
 devices=dict(iphones=IPH,airpods=APD,ipad=dict(max_thickness_in_case_mm=18,sizes='11-inch and 13-inch, lying on its side'),limits=dict(iphones=3,airpods=2,watches=2,all_hanging=5,ipads=1)),holders={S:H_(S) for S in('round','blocky')},bases=bases,default_top={'round':'round-key-dish','blocky':'blocky-key-dish-narrow'},rules=rules,layouts=L,layouts_that_do_not_work=none,steps=steps,bought=bought,pictures=dict(choices=[p for p in pics if not p.startswith('tree-')],trees=trees),pieces=P)
json.dump(M,open(O+'manifest.json','w'),separators=(',',':'),ensure_ascii=False)
bad=[l['piece'] for T in L.values() for v in T.values() if v for l in v['levels'] if l['piece'] not in ids]+[t for T in L.values() for v in T.values() if v for t in v['tops'] if t not in ids]
print(len(P),'pieces',sum(len(T) for T in L.values()),'layouts',len(none),'do not work',len(trees),'tree pictures','MISSING' if bad else '',set(bad),'missing files',[p['id'] for p in P if not os.path.exists(O+p['files']['3mf'])],round(os.path.getsize(O+'manifest.json')/1e3),'kB')
