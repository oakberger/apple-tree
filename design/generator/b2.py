import json
W=[]; T=('round','blocky','reshaped')
def m(a,o,f='+z',**k): return dict(add=a,on=o,**{'from':f},**k)
sn=dict(by='snap')
def base(t,x,w): return [[t+'.base',f'{x} mm','0 mm','24 mm'],[t+'.base',f'{x} mm','26 mm','5 mm'],[t+'.base',f'{x} mm','60 mm','5 mm']]
XT={'round':-150,'blocky':150,'reshaped':520,'plugs':-480,'short':-790}
def end(t,x): return [f'{XT[t]+x*1.3:g} mm','135 mm','3 mm']
def wire(ends,fr,via,t,x): return dict(color=['white'],d='3 mm',ends=ends,**{'from':fr},via=via+base(t,x,0),to=end(t,x))
mag={'round':[(51,3,20.2),(45,6,21.3),(39,6,25),(38,2,28.2),(30,0,28.4)],'blocky':[(55,3,19.6),(49.5,6.3,19.6),(41,6.3,19.6),(39,6,25.5),(38,2,28.2),(30,0,28.4)]}
wat={'round':[(73,3.5,49),(69,6.3,46),(57,6,37),(44.4,6,23.6),(39,6,27),(39,1.5,28.4),(30,0,28.4)],'blocky':[(73,3.5,50),(69,6.3,50),(56,6.3,48),(56,6.3,21),(42,6.3,19.4),(39,6,25.5),(38,2,28.2),(30,0,28.4)]}
PT=('plugs','short'); TT=T+PT
def pw(t,d,sg,x):
    import sys; sys.path.insert(0,'/home/claude'); from cable import path
    q=[tuple(round(v,1) for v in p) for p in [path(d)[k] for k in(6,8,10,12,14,17,18,20)]]
    down=[[t+'.ipad','3 mm','-3 mm','20 mm']] if t=='plugs' else [[t+'.twin','2 mm','2 mm','60 mm']]
    return wire(['attached','plug'],[f'{t}.{d}_plug',0,0,'-23.4 mm'],P(f'{t}.{d}',q,sg)+down,t,x)
T5=['pen_cup','hooks','stand','fir','step_fir']
P=lambda n,L,s=1:[[n,f'{s*x:g} mm',f'{y:g} mm',f'{z:g} mm'] for x,y,z in L]
two=('round','blocky')
def wires(kind):
    o=[]
    for t in two:
        if kind=='ipad': o.append(wire(['plug','plug'],[t+'.ipad','75 mm','36 mm','13.6 mm'],[[t+'.ipad','72 mm','0 mm','14.4 mm'],[t+'.ipad','30 mm','0 mm','32 mm'],[t+'.ipad','6 mm','0 mm','30 mm']],t,-6))
        if kind=='phone': o.append(wire(['attached','plug'],[t+'.phone_charger',0,0,'0.2 mm'],P(t+'.phone',mag[t])+[[t+'.phone_module','-2 mm','-4 mm','40 mm'],[t+'.ipad','-4 mm','2 mm','20 mm']],t,-2))
        if kind=='top':
            o.append(wire(['attached','plug'],[t+'.airpods_charger',0,0,'0.2 mm'],P(t+'.airpods',mag[t],-1)+[[t+'.twin','-3 mm','4 mm','85 mm'],[t+'.phone_module','2 mm','5 mm','30 mm']],t,2))
            o.append(wire(['attached','plug'],[t+'.watch_charger',0,0,'0.2 mm'],P(t+'.watch',wat[t])+[[t+'.twin','6 mm','0 mm','85 mm']]+([[t+'.phone_module','6 mm','0 mm','30 mm']] if t=='round' else []),t,6))
    return o
import re
CUPS=['cups.'+x for x in re.findall(r'use (\w+) = part',open('/home/claude/cad-2ff9/project/other_cups.asm.txt').read())]
steps=[
 {"title":"Fill the bases and stick on the feet","note":"Turn the base upside down, with its peg inside a roll of tape so that it sits level.\nPour the shot through the round hole with a funnel and shake it into every chamber: about {round_ballast.mass / 3 as mass} for a round base, {block_ballast.mass / 2 as mass} for a blocky one.\nPress a rubber foot into each recess. The one over the hole keeps the shot in, so wipe that spot clean first.\nNo shot? Dry sand or fine gravel weighs about a third as much. Press the printed stopper into the hole instead of a foot, leave the other feet off, and hold the trunk with your other hand when you take a device.",
  "moves":[m('blocky.base','round.base'),m('reshaped.base','round.base'),m('plugs.base','round.base'),m('short.base','blocky.base'),{"on":"round.base","up":"-z"}]+[m(t+'.ballast',t+'.base','-z') for t in TT]+[m(t+'.feet',t+'.base','-z',glue=False) for t in TT]},
 {"title":"Put the chargers in their branches","note":"The iPhone and the AirPods use the same branch, one of them printed as its mirror image.\nPass the plug through the big hole from the front and slide the cable out along the slot.\nPush the charger straight in with both thumbs, white side out. Four thin ribs in the seat are crushed a little and are meant to grip it. If it's loose, put a ring of thin double-sided tape under it. Press the cable into the groove behind.",
  "moves":[{"on":"round.base","up":"+z"}]+[m(f'{t}.{d}_charger',f'{t}.{d}','-y') for t in T for d in('phone','airpods','watch')]},
 {"title":"Click on the iPad module","note":"Squeeze its two buttons and push it right down, with its ledge almost at the back. Let go and turn it clockwise, like a jar lid, until it clicks with the ledge straight behind. It's a short turn, about 12 degrees.\nEach joint has two buttons. Standing out by a millimetre means locked. Flush means keep turning.\nDrop one end of the iPad cable down the trunk and lay the rest along the groove. Leave about 40 cm free.",
  "moves":[m(t+'.ipad',t+'.base',**sn) for t in T],"wires":wires('ipad')},
 {"title":"Add the iPhone level","note":"Push the short module down, turn it clockwise until it clicks with its socket to the right, and check that both buttons stand out.\nSlide the branch down into the socket until it clicks, and drop its plug down the trunk.\nThe cable has to lie in the slot, below the rim, or the next module won't go down and turn.",
  "moves":[x for t in two for x in(m(t+'.phone_module',t+'.ipad',**sn),m(t+'.phone',t+'.phone_module',**sn))],"wires":wires('phone')},
 {"title":"Add the AirPods and Watch level","note":"The tall module has two sockets. AirPods left, Watch right, plugs down the trunk one at a time.\nKeep the Watch up here, so that a closed band clears the iPad behind it.",
  "moves":[x for t in two for x in(m(t+'.twin',t+'.phone_module',**sn),m(t+'.airpods',t+'.twin',**sn),m(t+'.watch',t+'.twin',**sn))],"wires":wires('top')},
 {"title":"Click on the top and plug in","note":"Push the top down and turn it until it clicks. It covers the last cable slots and locks both branches in.\nFeel every joint: all the buttons should stand out.\nTip the tree on its side, weave the cables behind the three tabs in the trench, and lead them out at the back.\nCarry the tree with both hands under the base, which is heavy. The locks are meant to hold it if someone does grab the trunk, but only when every button stands out.\nThe Watch charger's cable is 1 m, and about half of it is inside, so the adapter has to sit within about half a metre. If it can't, add a USB-C extension.\nPlug in and hang up one device at a time. Each should come off with one hand, pulled straight at you.",
  "moves":[m(t+'.cap',t+'.twin',**sn) for t in two]},
 {"title":"Reshape it with a bend and a bough","note":"This is the round tree again, with four more pieces.\nThe bend goes between any two modules and leans the trunk above it, in any of 12 directions.\nThe bough takes a branch's place and carries a second trunk of one level.\nTo rearrange or repair a tree, start at the top: squeeze a joint's two buttons, turn that piece back anticlockwise, and keep squeezing while you lift it off. Then the branch below it lifts out by hand.",
  "moves":[m('reshaped.twin','reshaped.ipad',**sn),m('reshaped.phone','reshaped.twin',**sn),m('reshaped.bough','reshaped.twin',**sn),m('reshaped.bend','reshaped.twin',**sn),m('reshaped.phone_module','reshaped.bend',**sn),m('reshaped.watch','reshaped.phone_module',**sn),m('reshaped.cap','reshaped.phone_module',**sn),m('reshaped.side','reshaped.bough',**sn),m('reshaped.airpods','reshaped.side',**sn),m('reshaped.side_cap','reshaped.side',**sn)]},
 {"title":"Pick a cup for ordinary cables","note":"The trees with plugs wear one iPhone cup that takes every iPhone from the 15 on, bare or in a case up to 3 mm thick, with nothing to set. The iPhone Duo fits closed, without a case. Print that cup and its small plug rocker.\nIf you'd rather have a cup cut to one bare model, this block holds one for each, named after its models in Parts here and in the editor. For a case, set Case thickness on it first. It holds the plug itself, with no rocker.\nEach AirPods case has a cup of its own. The trees wear the one for AirPods Pro 3.\nThe iPhone cups hang on the right of the tree and the AirPods cups on the left. To swap sides, mirror a cup in your slicer. On the fitted iPhone Duo cup, also give Port off the middle a minus sign.\nOn a tree with an iPad, turn the iPhone's level one click towards the front, as on the round tree here, so that the phone leans clear of the iPad.",
  "moves":[{"add":c,"on":"reshaped.base","from":"+z"} for c in CUPS]},
 {"title":"Or charge from ordinary cables","note":"The cups fit the same branch sockets as the MagSafe branches. They print standing on their flat undersides without supports. Give them a brim, as the foot is small.\nFor the iPhone, measure your plug across its wide face and set Plug body width on the rocker to match. Press the plug into the rocker, foot on the ledge. Four thin ribs are meant to grip its edges. If it's still loose, add a layer of tape at each edge.\nTilt the rocker so that its cable end points out at you from behind the cup. Slide its two ears into the slots, then swing the cable end in. From then on it can slide and tilt a little, but not come out.\nFor AirPods, push the plug straight into the slot from behind. Set Plug body width and thickness on that cup first, most of all for a Lightning plug, whose size is a guess.\nPress the cable round the bend and up into the groove, and drop the other end down the trunk. Hang the cup up like any branch, then lock the next piece on top.\nThe first time, set the iPhone's foot against the front lip, line its middle up with the mark, and lower it until the plug finds the port. Press down and lean it back. The plug moves with it and stays there for next time. After a change of phone or case, feel for it once more.\nTo take a device out, hold the trunk and lift straight up. To change the cable, take the rocker or the plug out from behind.",
  "moves":[m('plugs.phone_plug','plugs.rocker',[-0.4851,-0.8403,0.2419]),m('plugs.rocker','plugs.phone',[0.4851,0.8403,-0.2419]),m('plugs.airpods_plug','plugs.airpods',[0.4981,0.8627,-0.0872]),m('short.phone_plug','short.rocker','-y'),m('short.rocker','short.phone','+y'),m('short.airpods_plug','short.airpods','+y'),m('plugs.watch_charger','plugs.watch',[0.5,-0.866,0])]+[m('plugs.ipad','plugs.base',**sn),m('plugs.phone_level','plugs.ipad',**sn),m('plugs.phone','plugs.phone_level',**sn),m('plugs.watch_level','plugs.phone_level',**sn),m('plugs.watch','plugs.watch_level',**sn),m('plugs.airpods_level','plugs.watch_level',**sn),m('plugs.airpods','plugs.airpods_level',**sn),m('plugs.cap','plugs.airpods_level',**sn),m('short.twin','short.base',**sn),m('short.phone','short.twin',**sn),m('short.airpods','short.twin',**sn),m('short.cap','short.twin',**sn)],
  "wires":[pw('plugs','phone',1,-2),pw('plugs','airpods',-1,2),pw('short','phone',1,-2),pw('short','airpods',-1,2)]},
 {"title":"Swap the top, if you like","note":"Every top fits every tree, round or blocky. Squeeze its two buttons, turn it back and lift it off, still squeezing.\nThe pen cup, the twig hooks and the plug-in stand are useful, the two firs are only for looks. Print the ones you want.\nFor the plug-in stand, lead one more USB-C cable up through the trunk before you click it on.\nLift the top off and the branches below it come free, so put the next one straight on, turn it and check its buttons.",
  "moves":[{"add":"tops."+n,"on":"reshaped.base" if i==0 else "tops."+T5[i-1],"from":"+z"} for i,n in enumerate(T5)]}]
rt=lambda t,n:[m(t+'.hub','reshaped.base' if n==5 else 'rooted.hub')]+[m(f'{t}.roots[{i}]',t+'.hub',**sn) for i in range(n)]+[m(f'{t}.{d}_charger',f'{t}.{d}','-y') for d in('phone','airpods')]+[m(t+'.twin',t+'.hub',**sn),m(t+'.phone',t+'.twin',**sn),m(t+'.airpods',t+'.twin',**sn),m(t+'.cap',t+'.twin',**sn)]
steps.insert(-1,{"title":"Or stand it on printed roots","note":"This foot needs no shot, no rubber feet and no tape, and takes far less plastic. Use it in place of the base on any tree.\nTurn the hub upside down and push each root in from below until it clicks: five on the round hub, four on the blocky one.\nTurn it over, lead the cables out between the two roots at the back, behind the two tabs, and build the tree up as usual.\nAn iPhone on MagSafe needs the tall module, or an iPad module under it, so that it hangs clear of the roots.\nThis tree is light. Hold its trunk with one hand while you take a device off with the other, or it slides and tips. The heavy base is the one for one-handed use.\nThe small round stopper beside it closes a base filled with sand or gravel.",
 "moves":rt('rooted',5)+rt('rooted_blocky',4)+[m('stopper','rooted.hub')],
 "wires":[dict(color=['white'],d='3 mm',ends=['attached','plug'],**{'from':[t+f'.{d}_charger',0,0,'0.2 mm']},via=P(f'{t}.{d}',mag[k],sg)+[[t+'.twin',f'{sg*3} mm','3 mm','60 mm'],[t+'.hub',f'{sg*2} mm','0 mm','28 mm'],[t+'.hub',f'{sg*3} mm','16 mm','6 mm'],[t+'.hub',f'{sg*3} mm','46 mm','5 mm']],to=[f'{x+sg*5} mm','140 mm','3 mm']) for t,k,x in(('rooted','round',-1160),('rooted_blocky','blocky',-1540)) for d,sg in(('phone',1),('airpods',-1))]})
old=json.load(open('/home/claude/cad-2ff9/tabs/build_it.tab.txt'))
white=[f'{n}_{k}.part' for n in('round','block') for k in('base','ipad','module','twin','magsafe','watch')]+['round_bend.part','round_bough.part']+[f'{n}_{k}.part' for n in('round','block') for k in('iphone_any','airpods_pro_3')]+['plug_rocker.part','fill_stopper.part']+[f'{n}_{k}.part' for n in('round','block') for k in('hub','root')]
OTHER=[c[5:]+'.part' for c in CUPS]
d={"title":"Build it","about":"Print, fill, click together, run the cables","show":"build","format":old['format'],
 "buy":[{"name":"{material} filament, white","parts":white,"note":"About {parts.mass as mass} for all seven trees","inputs":["material = PETG"]},{"name":"{material} filament, white, for the other cups","parts":OTHER,"note":"About 55 to 75 g for a cup. Print only the ones that you need.","inputs":["material = PETG"]},{"name":"{material} filament, sage green","parts":["round_cap.part","block_cap.part"]+["top_%s.part"%n for n in T5],"note":"About {parts.mass as mass} for the dishes and every other top","inputs":["material = PETG"]},
  {"name":"USB-C charge cable for the iPad, 2 m","count":4,"note":"One for each tree. A thin, soft one bends best."},{"name":"USB-C power adapter with 4 ports","count":4,"note":"One for each tree with chargers. Look for at least 20 W on every port."},{"name":"Thin double-sided tape, 0.5 mm","count":1,"note":"Only if a charger or plug sits loose in its ribs."}],
 "tools":["Small funnel","Scissors","Calipers or a ruler"],
 "inputs":["54 mm <= round_magsafe.puck_d <= 58 mm","54 mm <= block_magsafe.puck_d <= 58 mm","26 mm <= round_watch.puck_d <= 32 mm","26 mm <= block_watch.puck_d <= 32 mm","0.1 mm <= click_tester.play <= 0.4 mm","1.4 mm <= click_tester.spring_t <= 2 mm","10 mm <= round_ipad.slot <= 22 mm","10 mm <= block_ipad.slot <= 22 mm","170 mm <= round_base.size <= 178 mm","170 mm <= block_base.size <= 178 mm"],
 "before":[{"title":"Measure your chargers","note":"MagSafe charger: the seats fit {round_magsafe.puck_d as length (mm):1} across, {round_magsafe.puck_t as length (mm):1} thick.\nWatch charger: {round_watch.puck_d as length (mm):1} across, {round_watch.puck_t as length (mm):1} thick. That one is a guess, so do measure it.\niPad in its case: up to {round_ipad.slot as length (mm):0} thick.","do":old['before'][0]['do']},
  {"title":"Print two click testers","note":"They have the real joint and take little plastic. The lock ring inside is printed in place and held by four hair-thin ties, so squeeze the two buttons once to free it.\nSqueeze, push one tester onto the other, let go and turn it clockwise until it clicks. Pull hard: it should stay. Then squeeze, turn back and lift.\nIf the buttons are too stiff, or they don't spring back, change Lock ring thickness on the click tester. If the parts jam or wobble, change Gap in the joint. Every module follows.\nSqueeze every new module's buttons once before you use it, and scrape off any brim there.\nYou need a bed of at least 180 \u00d7 180 mm for the bases.","do":old['before'][1]['do']}],
 "flexible":[t+'.ballast' for t in TT],
 "steps":steps}
json.dump(d,open('/home/claude/cad-2ff9/project/build_it.tab.txt','w'),indent=1)
t=open('/home/claude/cad-2ff9/tabs/try_it.tab.txt').read(); t=t.replace('"151.9 mm"','"166.5 mm"').replace('"54.4 mm"','"53 mm"').replace('round.ipad.ymin > 0 mm','round.ipad.ymax > 40 mm').replace('"53 mm", "166.5 mm"], "turn": ["18 deg", 0, 0]','"63 mm", "164.9 mm"], "turn": ["21.5 deg", 0, 0]'); open('/home/claude/cad-2ff9/project/try_it.tab.txt','w').write(t)
j=json.load(open('/home/claude/cad-2ff9/project/design.json')); j['title']='Apple device trees'; j['suggest']=[{"title":"Build it","about":"Print, fill, click and route the cables"},{"title":"Simulate tipping","about":"Pull the iPhone off one-handed"},{"title":"Another scenario","about":"Take a branch off and swap it"},{"title":"Check cables","about":"Estimate: how many fit in one trunk?"}]; json.dump(j,open('/home/claude/cad-2ff9/project/design.json','w'))
json.dump({"title":"More room for the iPad","reason":"The ledge stands 15 mm further out, so an iPad leans on the trunk without being pushed upright by its thicker parts."},open('/home/claude/cad-2ff9/project/change.json','w'))
# ---- plug-in scene for Try it, on the short blocky tree
import math
d=json.load(open('/home/claude/cad-2ff9/project/try_it.tab.txt'))
mm=lambda v:f'{v:g} mm'
def B_(x0,x1,y0,y1,z0,z1,**k): return dict(box=[mm(x1-x0),mm(y1-y0),mm(z1-z0)],at=[mm((x0+x1)/2),mm((y0+y1)/2),mm((z0+z1)/2)],**k)
def ported(w,yb,yf,h,lip,col,rnd,screen=None):
    # back at +yb, front at -yf, port in the middle of the underside
    S=[]; W=w/2; e=2.2 if lip else 6
    S+=[B_(-W+e,-4.9,-yf+.8,yb-.8,0,9.4,color=col),B_(4.9,W-e,-yf+.8,yb-.8,0,9.4,color=col),B_(-4.9,4.9,1.9,yb-.8,0,9.4,color=col),B_(-4.9,4.9,-yf+.8,-1.9,0,9.4,color=col)]
    if lip: S+=[B_(-W,W,-yf,yb,9.4,h,color=col,round=mm(rnd))]
    else:
        # fully round ends, as on the real case
        S+=[dict(cylinder=[mm(2*yf),"24 mm"],at=[mm(x),0,"21.4 mm"],color=col,finish='gloss') for x in(-(W-yf),W-yf)]+[B_(-(W-yf),W-yf,-yf,yb,9.4,33.4,color=col),B_(-W,W,-yf,yb,25,h,color=col,round=mm(rnd),finish='gloss')]
    if lip:
        for q in S: q['finish']='metal'
    if screen: S+=[B_(-W+4,W-4,-yf-.3,-yf+.3,12,h-4,color='#101725',finish='gloss',ghost=True),dict(cylinder=["26 mm","0.5 mm"],at=[0,mm(-yf-.4),"100 mm"],turn=["90 deg",0,0],color="#7ddc8a",finish="glow",ghost=True)]
    else: S+=[B_(-W+.2,W-.2,-yf+.1,yb-.1,30,30.5,color='#c4c6c8',ghost=True)]
    return S
d['props']['phone_3']=dict(mass="177 g",material="Glass",at=["-735 mm","-272 mm","4.4 mm"],turn=["-90 deg",0,"8 deg"],shapes=ported(71.4,3.95,3.95,149.6,1,'#3d5a73',3,True))
d['props']['airpods_3']=dict(mass="44 g",material="Polycarbonate",at=["-870 mm","-190 mm","0.3 mm"],shapes=ported(62.2,10.8,10.8,47.2,0,'#f4f4f2',9))
d['grips']['phone_3']=dict(kind="edge",at=["40 mm",0,"60 mm"],**{'from':[1,0,0]},thumb=[0,-1,0])
d['grips']['airpods_3']=dict(kind="pinch",at=["-26 mm",0,"38 mm"],**{'from':[-1,-0.3,0.3]},thumb=[0,-1,0])
d['design']['hollow']=sorted(set(d['design']['hollow'])|{'short.phone','short.airpods','round.twin','blocky.twin'})
s5,c5=math.sin(math.radians(5)),math.cos(math.radians(5))
s14,c14=math.sin(math.radians(14)),math.cos(math.radians(14))
def tgt(x,y,z,up,fw=0):
    s_,c_=(s14,c14) if x>-790 else (s5,c5); return [mm(round(x,2)),mm(round(y+up*s_-fw,2)),mm(round(z+up*c_,2))]
ph=(-700.5,-0.22,190.55); ai=(-870,-2.5,187.95); R5=["-5 deg",0,0]
st=[]
def go(t,f,n,pos,**k): st.append(dict(t=f'{t} s',**{'for':f'{f} s'},carry=n,to=pos,turn=["-14 deg",0,0] if n=='phone_3' else R5,lift=k.pop('lift',0),**k))
go(.6,1.6,'phone_3',tgt(*ph,26,70),lift="70 mm",button="Slide the iPhone in"); go(2.2,.8,'phone_3',tgt(*ph,13)); go(3.0,.8,'phone_3',tgt(*ph,.2))
go(4.8,1.4,'airpods_3',tgt(*ai,34,60),lift="70 mm",button="Slide the AirPods in"); go(6.2,.7,'airpods_3',tgt(*ai,30)); go(6.9,1.0,'airpods_3',tgt(*ai,.2))
go(9.0,.7,'phone_3',tgt(*ph,11),button="Take the iPhone out"); go(9.7,.7,'phone_3',tgt(*ph,14,60)); go(10.4,1.2,'phone_3',["-702 mm","-190 mm","215 mm"])
sc=dict(title="Slide onto the plug",duration="11.6 s",expect=["design stays upright","airpods_3 on short.airpods"],camera={"from":["-22 deg","11 deg"],"at":["-790 mm","-30 mm","190 mm"],"span":"620 mm"},steps=st,inputs=["15.5 mm <= block_iphone_any.deep <= 16.5 mm","80 mm <= block_iphone_any.wide <= 92 mm","62 mm <= block_airpods_pro_3.dev_w <= 63 mm"])
d['scenes']=[x for x in d['scenes'] if x['title']!=sc['title']]+[sc]; d['about']="Hang up or plug in a family's devices"
json.dump(d,open('/home/claude/cad-2ff9/project/try_it.tab.txt','w'))
