P='/home/claude/cad-2ff9/project/'
W='#f1eee6'
def mk(w,i,col=W): return f'''  material "PETG"
  color "{col}"
  made by print(walls: {w}, infill: {i})
  or made by print(process: "SLS"), material "PA12"
'''
def w(n,t):
    if '@@BUTTON@@' in t: t=t.replace('@@BUTTON@@',BTN['rect(46 mm, 46 mm' not in t])
    open(P+n+'.txt','w').write(t)
BED='  frame print_bed = place(origin: [0, 0, 0], z: [0, 0, -1])\n'

SP='''line([14.7 mm, H + 21 mm]), line([16.3 mm, H + 19.4 mm]), line([16.3 mm, H + 17 mm]), line([14.7 mm, H + 15.4 mm]), line([14.7 mm, H + 13.4 mm]), line([ring.root_r, H + 11.5 mm]), line([ring.root_r, H - 0.4 mm]), line([21.2 mm, H - 0.4 mm]), line([21.6 mm, H])'''
SO='''line([21.6 mm, 0]), line([21.4 mm, 0.2 mm]), line([21.4 mm, 5.4 mm]), line([ring.root_r + p, 10.2 mm - p]), line([ring.root_r + p, 11.9 mm]), line([14.7 mm + p, 13.8 mm])'''
SPB=SP[:SP.index(', line([ring.root_r, H - 0.4 mm])')]
def sect(a): return f'place(origin: [0, 0, 0], z: [sin({a} deg), -cos({a} deg), 0], x: [cos({a} deg), sin({a} deg), 0])'
def keys(H,at=None,wrap=lambda q:q):
    at=at or (lambda h:f'xy({H} + {h})')
    return f'''
  // Twelve lugs near the tip lock over the teeth in the next socket, and set the direction in steps of 30 degrees.
  // Their undersides slope at 45 degrees, so they print cleanly
  sketch lug_gaps on {at('21 mm')} {{ gaps = {wrap("circle(r: 16.5 mm) - circle(r: 14.7 mm) - spin(polygon([[13 mm, -1.366 mm], [17 mm, -1.787 mm], [17 mm, 1.787 mm], [13 mm, 1.366 mm]]), count: 12, step: 30 deg)")} }}
  lugs = cut(lug_gaps, depth: 5.6 mm)

  // Twelve notches that the two noses of the lock drop into
  sketch notch_plan_12 on {at('9.8 mm')} {{ notches = {wrap("spin(polygon([[ring.nose_r - 0.1 mm, -2.4 mm], [18 mm, -2.8 mm], [18 mm, 2.8 mm], [ring.nose_r - 0.1 mm, 2.4 mm]]), count: 12, step: 30 deg)")} }}
  notches = cut(notch_plan_12, depth: 9.8 mm)
'''
KEYWAY=f'''
  // Lead-in slots between the twelve teeth
  sketch entry_half on {sect(-5.6)} {{ entry_half = polygon([[13 mm, 9 mm], [16.3 mm + p, 9 mm], [16.3 mm + p, 19.9 mm], [13 mm, 23.2 mm + p]]) }}
  one_entry = cut(entry_half, axis: y, angle: 13.8 deg)
  entries = spin(one_entry, count: 12, about: z)
  // Room above the teeth, where the lugs turn 12 degrees to a stop
  sketch room_half on {sect(6.2)} {{ room_half = polygon([[13 mm, 13.65 mm - p], [16.3 mm + p, 16.95 mm], [16.3 mm + p, 19.9 mm], [13 mm, 23.2 mm + p]]) }}
  one_room = cut(room_half, axis: y, angle: 25.6 deg)
  lug_rooms = spin(one_room, count: 12, about: z)

  // why: the lugs carry the weight, this ring only stops them turning back. Squeezing its two buttons draws the
  // two noses out of their notches. Printed in place: 0.4 mm gaps all round, held by four sloped lips and four thin ties
  // that snap at the first squeeze
  sketch pocket_plan on xy(10.5 mm) {{ pocket = rect(45 mm, 5.7 mm) - circle(r: 15.2 mm) - (circle(r: 40 mm) - circle(r: 21.8 mm)) }}
  nose_pockets = cut(pocket_plan, depth: 10.5 mm)
  sketch window_plan on xy(5.4 mm) {{ window = rect(9.8 mm, 60 mm) + (rect(16 mm, 60 mm) & circle(r: 22.2 mm)) - circle(r: 19 mm) }}
  windows = cut(window_plan, depth: 5.4 mm)

  sketch ring_plan on xy {{ ring_band = ellipse(w: 37.8 mm + ring.spring_t, h: 40.2 mm + ring.spring_t) - ellipse(w: 37.8 mm - ring.spring_t, h: 40.2 mm - ring.spring_t) + ((circle(r: 19.2 mm) - circle(r: 17.8 mm)) & (turn(rect(44 mm, 8 mm), 45 deg) + turn(rect(44 mm, 8 mm), 135 deg))) }}
  spring_ring = extrude(ring_plan, 5 mm)
  sketch nose_side on xz {{ nose = polygon([[19.5 mm, 0], [18.4 mm, 0], [ring.nose_r, 2.9 mm], [ring.nose_r, 8.2 mm], [ring.nose_r + 1 mm, 9.2 mm], [17.4 mm, 9.2 mm], [18.2 mm, 10 mm], [19.6 mm, 10 mm]]) }}
  nose_right = extrude(nose_side, 4.9 mm, both: true)
  nose_left = mirror(nose_right, across: yz)
  sketch taper_plan on xy(10.2 mm) {{ taper = spin(polygon([[15 mm, 2.2 mm], [17 mm, 2.46 mm], [17 mm, 2.7 mm], [15 mm, 2.7 mm]]) + polygon([[15 mm, -2.2 mm], [17 mm, -2.46 mm], [17 mm, -2.7 mm], [15 mm, -2.7 mm]]), count: 2, step: 180 deg) }}
  nose_taper = cut(taper_plan, depth: 10.2 mm)
  @@BUTTON@@
  buttons = extrude(button_plan, 5 mm)

  sketch ring_slope on {sect(52)} {{ ring_slope = polygon([[19.5 mm, 0], [20.9 mm, 0], [20.9 mm, 2.17 mm], [19.5 mm, 0.77 mm]]) }}
  one_slope = cut(ring_slope, axis: y, angle: 14 deg)
  sketch lip_half on {sect(50)} {{ lip = polygon([[22 mm, 0], [19.9 mm, 0], [19.9 mm, 0.6 mm], [21.4 mm, 2.1 mm], [22 mm, 2.1 mm]]) }}
  one_lip = revolve(lip_half, axis: y, angle: 10 deg)
  sketch other_slope on {sect(142)} {{ ring_slope = polygon([[19.5 mm, 0], [20.9 mm, 0], [20.9 mm, 2.17 mm], [19.5 mm, 0.77 mm]]) }}
  two_slope = cut(other_slope, axis: y, angle: 14 deg)
  sketch other_lip on {sect(140)} {{ lip = polygon([[22 mm, 0], [19.9 mm, 0], [19.9 mm, 0.6 mm], [21.4 mm, 2.1 mm], [22 mm, 2.1 mm]]) }}
  two_lip = revolve(other_lip, axis: y, angle: 10 deg)
  slopes_a = spin(one_slope, count: 2, about: z)
  slopes_b = spin(two_slope, count: 2, about: z)
  lips = spin(one_lip + two_lip, count: 2, about: z)
  sketch tie_plan on xy {{ ties = (turn(rect(44 mm, 0.6 mm), 45 deg) + turn(rect(44 mm, 0.6 mm), 135 deg)) & (circle(r: 20.1 mm) - circle(r: 19.2 mm)) }}
  ties = extrude(tie_plan, 0.3 mm)
'''
BTN={1:'sketch button_plan on xy { button = (rect(9 mm, 60 mm) & circle(r: 24.2 mm)) + polygon([[-8.2 mm, 18.6 mm], [8.2 mm, 18.6 mm], [4.5 mm, 21.6 mm], [-4.5 mm, 21.6 mm]]) + polygon([[-8.2 mm, -18.6 mm], [8.2 mm, -18.6 mm], [4.5 mm, -21.6 mm], [-4.5 mm, -21.6 mm]]) - circle(r: 19.4 mm) }',
     0:'sketch button_plan on xy { button = rect(9 mm, 48.4 mm) + polygon([[-8.2 mm, 18.6 mm], [8.2 mm, 18.6 mm], [4.5 mm, 21.6 mm], [-4.5 mm, 21.6 mm]]) + polygon([[-8.2 mm, -18.6 mm], [8.2 mm, -18.6 mm], [4.5 mm, -21.6 mm], [-4.5 mm, -21.6 mm]]) - circle(r: 19.4 mm) }'}
def knuckle(rnd):
    kn = '''
  // Knuckle the branch grows from; its underside slopes, so it prints without supports
  sketch knuckle_plan on xz { knuckle = polygon([[12 mm, H], [35 mm, H], [35 mm, H - 33.4 mm], [17.2 mm, H - 51.2 mm], [12 mm, H - 51.2 mm]]) & rect(80 mm, H, center: [0, H / 2]) }
  knuckle = extrude(knuckle_plan, 27.6 mm, both: true)
'''
    kn += ('''  knuckle_edges = fillet(edges(knuckle.front + knuckle.back, knuckle.right + knuckle.side(knuckle.edge[2])), 5 mm)
''' if rnd else '''  knuckle_edges = chamfer(edges(knuckle.right, knuckle.front + knuckle.back), 1.2 mm)
''')
    return kn+'''
  // The branch's tongue slides down into this dovetail
  sketch tongue_plan on xy(H) { dovetail = polygon([[37 mm, -5.5 mm - g], [34 mm + g, -5.5 mm - g], [30.5 mm + g, -9 mm - g], [24.5 mm - g, -9 mm - g], [24.5 mm - g, 9 mm + g], [30.5 mm + g, 9 mm + g], [34 mm + g, 5.5 mm + g], [37 mm, 5.5 mm + g]]) }
  tongue_slot = cut(tongue_plan, depth: 30.8 mm)

  // Notch that the tongue's spring clicks into
  sketch notch_plan on xz { notch = polygon([[25 mm, H - 25.6 mm], [24.3 mm, H - 25.4 mm], [23.4 mm, H - 24.5 mm], [23.4 mm, H - 22.5 mm], [24.3 mm, H - 21.6 mm], [25 mm, H - 21.4 mm]]) }
  notch = cut(notch_plan, depth: 18.4 mm, both: true)

  // The next module's rim covers the tongue's lug here, so a branch can't lift out
  sketch lug_plan on xy(H) { lug = rect(6.4 mm, 18 mm + 2 * g, center: [21.6 mm, 0]) }
  lug_slot = cut(lug_plan, depth: 7.8 mm)

  // A cable drops into the bore through this slot before the next module goes on
  sketch slot_plan on xy(H + 21 mm) { way = rect(20 mm, cable_slot, center: [16 mm, 0]) }
  cable_way = cut(slot_plan, depth: 25.4 mm)

  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame branch = place(origin: [0, 0, H - 30 mm], z: [0, 0, 1], x: [1, 0, 0])
  frame seat = place(origin: [0, 0, H], z: [0, 0, 1], x: [1, 0, 0])
'''+BED
HEAD='''  use ring = part("click_tester.part")
'''
def tester():
    sp=re.sub(r'\bH\b','height',SP)
    w('click_tester.part',f'''partdown 3
part "Click tester" {{
{mk(4,30,'#9db08c')}
  // why: every joint reads its sizes from here, so any module fits any other. Print two of these first
  param play = 0.2 mm in 0.1..0.4 mm "Gap in the joint, each side"
  param spring_t = 1.6 mm in 1.4..2 mm "Lock ring thickness: thicker clicks harder"
  let root_r = 16.6 mm
  let nose_r = root_r - 1 mm
  let height = 28 mm
  let p = play
  // A short stub with the socket below and the spigot on top
  sketch skin on xz {{ half = path([11 mm, 24.8 mm], line([11 mm, height + 21 mm]), {sp}, line([22.2 mm, height]), line([23 mm, height - 0.8 mm]), line([23 mm, 0.5 mm]), line([22.5 mm, 0]), {SO}, line([14.7 mm + p, 21 mm])) }}
  body = revolve(skin, axis: y)
{keys('height')}{KEYWAY.replace('ring.','')}
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame seat = place(origin: [0, 0, height], z: [0, 0, 1], x: [1, 0, 0])
{BED}}}
'''.replace('ring.',''))
import re
tester()
def node(rnd,low):
    n=('round_' if rnd else 'block_')+('low_module' if low else 'module')
    title=('Round ' if rnd else 'Blocky ')+('low module' if low else 'trunk module')
    t=f'partdown 3\npart "{title}" {{\n{HEAD}{mk(5,60)}\n'
    t+=('  param height = 36 mm in 36..60 mm "Module height"\n' if low else '  param height = 75 mm in 68..120 mm "Module height"\n')
    if not low: t+='  param waist = 34 mm in 33..42 mm "Waist, where the trunk narrows"\n'
    t+='''  param cable_slot = 5 mm in 4..7 mm "Cable slot"
  param slide = 0.2 mm in 0.1..0.4 mm "Gap round a branch tongue"
  let H = height
  let p = ring.play
  let g = slide
'''.replace('let H','let h_all').replace('  let h_all = height\n','')
    t=t
    if rnd:
        if low: outer='line([23 mm, H - 0.8 mm]), line([23 mm, 0.5 mm]), line([22.5 mm, 0])'
        else: outer='line([23 mm, H - 0.8 mm]), line([23 mm, H - 18 mm]), spline([[22.4 mm, H - 25 mm], [19.6 mm, H - 32 mm], [waist / 2, H - 41 mm], [waist / 2 + 0.7 mm, 28 mm], [20.3 mm, 20 mm], [22.4 mm, 13 mm], [23 mm, 7 mm]], smooth: both), line([23 mm, 0.5 mm]), line([22.5 mm, 0])'
        body=f'''  // why: a plain smooth outside, so that it wipes clean. Spigot on top, socket below
  sketch skin on xz {{
    half = path([11 mm, 24.8 mm], line([11 mm, H - 9 mm]), line([10 mm, H - 7.4 mm]), line([10 mm, H + 21 mm]), {SP}, line([22.2 mm, H]), {outer}, {SO}, line([14.7 mm + p, 21 mm]))
  }}
  body = revolve(skin, axis: y)
'''
    else:
        if low: sq='''  sketch block_plan on xy { block = rect(46 mm, 46 mm, corner: 2 mm) }
  block = extrude(block_plan, H)
  crisp = chamfer(edges(block.top + block.bottom, block.sides), 0.5 mm)
'''
        else: sq='''  sketch block_plan on xy { block = rect(46 mm, 46 mm, corner: 2 mm) }
  block = extrude(block_plan, H)
  crisp = chamfer(edges(block.top + block.bottom, block.sides), 0.5 mm)
  // Square waist with 45 degree shoulders
  let dip = 23 mm - waist / 2
  sketch waist_x on xz { side_cut = polygon([[30 mm, 24 mm - 7 mm], [23 mm - dip, 24 mm + dip], [23 mm - dip, 40 mm - dip + 2 mm], [30 mm, 42 mm + 7 mm]]) + polygon([[-30 mm, 24 mm - 7 mm], [dip - 23 mm, 24 mm + dip], [dip - 23 mm, 40 mm - dip + 2 mm], [-30 mm, 42 mm + 7 mm]]) }
  waist_x = cut(waist_x)
  sketch waist_y on yz { side_cut = polygon([[30 mm, 24 mm - 7 mm], [23 mm - dip, 24 mm + dip], [23 mm - dip, 40 mm - dip + 2 mm], [30 mm, 42 mm + 7 mm]]) + polygon([[-30 mm, 24 mm - 7 mm], [dip - 23 mm, 24 mm + dip], [dip - 23 mm, 40 mm - dip + 2 mm], [-30 mm, 42 mm + 7 mm]]) }
  waist_y = cut(waist_y)
'''.replace('waist_x = cut(waist_x)','waist_cut_x = cut(waist_x)').replace('waist_y = cut(waist_y)','waist_cut_y = cut(waist_y)')
        body=f'''  // Square block
{sq}
  // The same round joint as the smooth tree: spigot on top, socket below
  sketch spigot_half on xz {{ half = path([10 mm, H - 2 mm], line([10 mm, H + 21 mm]), {SPB}, line([ring.root_r, H - 2 mm])) }}
  spigot = revolve(spigot_half, axis: y)
  // Shallow relief, so the springs of the next module can move freely
  sketch relief_plan on xy(H) {{ relief = circle(r: 21.5 mm) - circle(r: ring.root_r) }}
  relief = cut(relief_plan, depth: 0.4 mm)
  @@KN@@
  sketch bore_half on xz {{ half = path([0, H + 30 mm], line([0, -1 mm]), line([21.6 mm, -1 mm]), {SO}, line([14.7 mm + p, 21 mm]), line([11 mm, 24.8 mm]), line([11 mm, H - 9 mm]), line([10 mm, H - 7.4 mm]), line([10 mm, H + 30 mm])) }}
  bore = cut(bore_half, axis: y)
'''
    k=knuckle(rnd)
    a,b=k.split("\n  // The branch's tongue",1)
    b="\n  // The branch's tongue"+b
    if rnd:
        # knuckle fills only outside: cut socket again
        t+=a+'\n'+body
        if low: t+=f'''
  // Clear the joint again where the knuckle ran into it
  sketch bore_half on xz {{ half = path([0, H - 1 mm], line([0, -1 mm]), line([21.6 mm, -1 mm]), {SO}, line([14.7 mm + p, 21 mm]), line([11 mm, 24.8 mm]), line([11 mm, H - 1 mm])) }}
  bore = cut(bore_half, axis: y)
'''
    else: t+=body.replace('  @@KN@@\n',a+'\n')
    t+=keys('H')+KEYWAY+b+'}\n'
    t=t.replace('H','height') if False else t
    import re
    t=re.sub(r'\bH\b','height',t)
    w(n+'.part',t)
for r in (1,0): node(r,0)

# ---- tops
import re
SOCK=f"line([0, -1 mm]), line([21.6 mm, -1 mm]), {SO}, line([14.7 mm + p, 21 mm])"
CLOSED=f"half = path([0, 32.6 mm], {SOCK}, line([3 mm, 32.6 mm]))"
def top(name,title,why,body,par='',walls=3,infill=15,bore=CLOSED,after=''):
    w(name+'.part',f"""partdown 3
part "{title}" {{
{HEAD}{mk(walls,infill,'#9db08c')}
{par}  let p = ring.play
  // why: {why}
{body}  sketch bore_half on xz {{ {bore} }}
  bore = cut(bore_half, axis: y)
{after}{KEYWAY}
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
{BED}}}
""")
SQ="""  sketch block_plan on xy { block = rect(46 mm, 46 mm, corner: 2 mm) }
  block = extrude(block_plan, 40 mm)
  crisp = chamfer(edges(block.bottom, block.sides), 0.5 mm)
"""
top('round_cap','Round key dish','the round partner of the square dish, for keys and small things. It flares at 45 degrees at most, so it prints without supports',"""  sketch skin on xz {
    half = path([0, 0], line([22.5 mm, 0]), line([23 mm, 0.5 mm]), line([23 mm, 13 mm]), spline([[24 mm, 19 mm], [26.8 mm, 25 mm], [31.4 mm, 31 mm], [37 mm, 36.8 mm], [42 mm, 42.4 mm], [44.6 mm, 48 mm]], smooth: start), arc([41.8 mm, 48.4 mm], through: [43.3 mm, 49.6 mm]), spline([[38.6 mm, 43 mm], [33 mm, 39 mm], [25 mm, 37.2 mm], [16 mm, 37 mm]], smooth: end), line([0, 37 mm]))
  }
  body = revolve(skin, axis: y)
""")
top('block_cap','Square key dish','an open square dish for keys and small things',SQ+"""  sketch low_square on xy(18 mm) { low_square = rect(46 mm, 46 mm, corner: 2 mm) }
  sketch high_square on xy(39 mm) { high_square = rect(width, width, corner: 2 mm) }
  flare = loft([low_square, high_square])
  sketch rim_plan on xy(39 mm) { rim = rect(width, width, corner: 2 mm) }
  rim = extrude(rim_plan, 10 mm)
  sketch dish_plan on xy(49 mm) { dish = rect(width - 8 mm, width - 8 mm, corner: 1 mm) }
  dish = cut(dish_plan, depth: 12 mm)
  rim_edge = chamfer(edges(rim.top), 0.8 mm)
""",'  param width = 88 mm in 60..88 mm "Dish width"\n')
top('top_pen_cup','Pen cup top','a cup for pens, scissors and an Apple Pencil, wide at the mouth so that it reads as a cup',"""  sketch skin on xz {
    half = path([0, 0], line([22.5 mm, 0]), line([23 mm, 0.5 mm]), line([23 mm, 13 mm]), spline([[24 mm, 20 mm], [27 mm, 30 mm], [31.6 mm, 46 mm], [36 mm, 66 mm], [39 mm, 88 mm]], smooth: start), arc([36.4 mm, 88 mm], through: [37.7 mm, 89.3 mm]), spline([[33.4 mm, 66 mm], [29 mm, 47 mm], [25 mm, 37.6 mm], [21 mm, 36 mm]]), line([0, 36 mm]))
  }
  body = revolve(skin, axis: y)
""")
top('top_hooks','Twig hooks top','four twigs that rise at 45 degrees, so they print without supports and a key ring slides in to the trunk instead of off the end',"""  sketch skin on xz { half = path([0, 0], line([22.5 mm, 0]), line([23 mm, 0.5 mm]), line([23 mm, 14 mm]), line([19 mm, 34 mm]), arc([16 mm, 36.4 mm], through: [18 mm, 35.8 mm]), line([0, 36.4 mm])) }
  body = revolve(skin, axis: y)
  sketch twig_plan on place(origin: [0, 0, 0], z: [sin(45 deg), -cos(45 deg), 0], x: [cos(45 deg), sin(45 deg), 0]) { twig = round(polygon([[16 mm, 6 mm], [22.6 mm, 11 mm], [48 mm, 36.4 mm], [48 mm, 52 mm], [40 mm, 52 mm], [40 mm, 41 mm], [22 mm, 23 mm], [16 mm, 23 mm]]), 2.5 mm) }
  twig = extrude(twig_plan, 8 mm, both: true)
  soft_twig = fillet(edges(twig.start + twig.end, twig.sides), 2 mm)
  twigs = spin(twig + soft_twig, count: 4, about: z)
""",walls=4,infill=40)
top('top_stand','Plug-in stand top','a cable comes up through the middle, for a phone or e-reader that has no MagSafe or lies better in a slot',SQ+"""  sketch low_sq on xy(20 mm) { low_sq = rect(46 mm, 46 mm, corner: 2 mm) }
  sketch high_sq on xy(38 mm) { high_sq = rect(width, 46 mm, corner: 2 mm) }
  flare = loft([low_sq, high_sq])
  sketch side_plan on yz { side = polygon([[-23 mm, 38 mm], [23 mm, 38 mm], [23 mm, 82 mm], [12 mm, 82 mm], [6 mm, 56 mm], [-23 mm, 56 mm]]) }
  rest = extrude(side_plan, width, both: true)
  crisp_rest = chamfer(edges(rest.start + rest.end, rest.sides), 1 mm)
  // Slot that leans the device back by 12 degrees
  sketch slot_plan on yz { slot = move(turn(rect(slot, 80 mm, center: [0, 40 mm]), -12 deg), by: [-3 mm, 44 mm]) }
  slot_cut = cut(slot_plan, depth: width + 10 mm, both: true)
""",'  param width = 80 mm in 70..88 mm "Width"\n  param slot = 14 mm in 10..16 mm "Room for the device and its case"\n',walls=4,infill=25,bore=f"half = path([0, 60 mm], {SOCK}, line([11 mm, 24.8 mm]), line([11 mm, 44 mm]), line([7 mm, 48 mm]), line([7 mm, 60 mm]))")
top('top_fir','Little fir top','a small tree on the tip, only for looks',"""  sketch skin on xz {
    half = path([0, 0], line([22.5 mm, 0]), line([23 mm, 0.5 mm]), line([23 mm, 13 mm]), line([32 mm, 22.5 mm]), spline([[25.5 mm, 28 mm], [19 mm, 34.5 mm], [14 mm, 42 mm]]), line([22.5 mm, 50.5 mm]), spline([[17.6 mm, 55 mm], [12.6 mm, 60 mm], [8.6 mm, 66 mm]]), line([14.5 mm, 72 mm]), spline([[10 mm, 76.5 mm], [5.8 mm, 82 mm], [2 mm, 89 mm]]), line([0, 90 mm]))
  }
  body = revolve(skin, axis: y)
  soft_tiers = fillet(edges(near: [32 mm, 0, 22.5 mm]) + edges(near: [22.5 mm, 0, 50.5 mm]) + edges(near: [14.5 mm, 0, 72 mm]), 2 mm)
  soft_tip = fillet(edges(near: [2 mm, 0, 89 mm]), 1 mm)
""")
top('top_step_fir','Stepped fir top','the little tree again in square steps, only for looks',SQ+"""  sketch low_sq on xy(12 mm) { low_sq = rect(46 mm, 46 mm, corner: 2 mm) }
  sketch high_sq on xy(24 mm) { high_sq = rect(70 mm, 70 mm, corner: 2 mm) }
  flare = loft([low_sq, high_sq])
"""+''.join(f"""  sketch tier_{k}_plan on xy({z} mm) {{ tier_{k} = rect({a} mm, {a} mm, corner: 2 mm) }}
  tier_{k} = extrude(tier_{k}_plan, {h} mm)
  crisp_{k} = chamfer(edges(tier_{k}.top), 1 mm)
""" for k,(z,h,a) in enumerate([(24,11,70),(34,15,52),(48,15,34),(62,15,16)])))

# ---- one-piece base
for rnd in (1,0):
    sp=re.sub(r'\bH\b','height',SP); spb=re.sub(r'\bH\b','height',SPB)
    if rnd:
        par='param size = 176 mm in 170..178 mm "Base diameter"'
        body=f'''  // Smooth dome with the first joint on top
  sketch skin on xz {{
    half = path([11 mm, 0], line([11 mm, height - 9 mm]), line([10 mm, height - 7.4 mm]), line([10 mm, height + 21 mm]), {sp}, line([25 mm, height]), spline([[40 mm, height - 0.8 mm], [56 mm, height - 2.6 mm], [70 mm, height - 6 mm], [edge - 7 mm, height - 12 mm], [edge - 1.8 mm, height - 20 mm], [edge, height - 30 mm]], smooth: both), line([edge, 1.5 mm]), line([edge - 1.5 mm, 0]))
  }}
  body = revolve(skin, axis: y)
'''
        rooms=[('circle(r: edge - wall)','24 mm'),('circle(r: edge - 10 mm)','15 mm'),('circle(r: edge - 25 mm)','8 mm')]; feet='ring(center: [0, 0], d: 2 * edge - 23 mm, count: 7, start: 90 deg)'; nf=7; first='[(edge - 11.5 mm) * cos(90 deg / 7), (edge - 11.5 mm) * sin(90 deg / 7)]'
        ribs='spin(rect(200 mm, 1.8 mm), count: 6, step: 30 deg)'
    else:
        par='param size = 176 mm in 170..178 mm "Base width"'
        body=f'''  // Three square steps with the first joint on top
  sketch step_1 on xy {{ slab = rect(size, size, corner: 6 mm) }}
  slab = extrude(step_1, height - 9 mm)
  sketch step_2 on xy {{ slab_2 = rect(size - 34 mm, size - 34 mm, corner: 5 mm) }}
  slab_2 = extrude(step_2, height - 4 mm)
  sketch step_3 on xy {{ slab_3 = rect(66 mm, 66 mm, corner: 4 mm) }}
  slab_3 = extrude(step_3, height)
  crisp = chamfer(edges(slab.top, slab.sides) + edges(slab_2.top, slab_2.sides) + edges(slab_3.top, slab_3.sides), 1 mm)
  lower_edge = chamfer(edges(slab.bottom, slab.sides), 1.5 mm)
  sketch spigot_half on xz {{ half = path([11 mm, height - 2 mm], line([11 mm, height + 21 mm]), {spb}, line([ring.root_r, height - 2 mm])) }}
  spigot = revolve(spigot_half, axis: y)
  sketch relief_plan on xy(height) {{ relief = circle(r: 21.5 mm) - circle(r: ring.root_r) }}
  relief = cut(relief_plan, depth: 0.4 mm)
  sketch bore_half on xz {{ half = path([0, -1 mm], line([11 mm, -1 mm]), line([11 mm, height - 9 mm]), line([10 mm, height - 7.4 mm]), line([10 mm, height + 30 mm]), line([0, height + 30 mm])) }}
  bore = cut(bore_half, axis: y)
'''
        rooms=[('rect(size - 2 * wall, size - 2 * wall, corner: 3 mm)','13 mm'),('rect(size - 42 mm, size - 42 mm, corner: 3 mm)','8 mm')]; feet='grid(center: [0, 0], count: [2, 2], step: [size - 24 mm, size - 24 mm])'; nf=4; first='[edge - 12 mm, edge - 12 mm]'
        ribs='rect(200 mm, 1.8 mm) + rect(1.8 mm, 200 mm) + repeat(rect(200 mm, 1.8 mm), at: [[0, 39 mm], [0, -39 mm]]) + repeat(rect(1.8 mm, 200 mm), at: [[39 mm, 0], [-39 mm, 0]])'
    N='round' if rnd else 'block'
    ups=''.join(f'  sketch room_{k}_plan on xy(height - {t}) {{ room_{k} = {r} - circle(r: 21 mm) - ({ribs}) }}\n  room_{k} = cut(room_{k}_plan, depth: height - {t} - 15.5 mm)\n' for k,(r,t) in enumerate(rooms,1))
    w(N+'_base.part',f'''partdown 3
part "{'Round' if rnd else 'Blocky'} base" {{
{HEAD}{mk(4,25)}
  {par}
  param height = {70 if rnd else 54} mm in 44..80 mm "Base height"
  param wall = 3 mm in 2.4..5 mm "Wall"
  let edge = size / 2

{body}{keys('height')}
  // why: one closed piece, no lid and no screws. Thin ribs carry the roof while it prints, and tie the walls to the trunk
  sketch room_plan on xy(16 mm) {{ room = {rooms[0][0]} - circle(r: 21 mm) - rect(24 mm, edge, center: [0, edge / 2]) - ({ribs}) }}
  room = cut(room_plan, depth: 16 mm - wall)
  // Above the cable trench the chambers go all the way round, and rise in steps under the roof
{ups}
  // Openings low in the ribs, so the shot runs into every chamber while the base is upside down
  sketch gate_plan on xy(wall + 14 mm) {{ gates = {'circle(r: 66 mm) - circle(r: 40 mm)' if rnd else 'rect(2 * edge - 22 mm, 2 * edge - 22 mm) - rect(2 * edge - 44 mm, 2 * edge - 44 mm) + rect(68 mm, 68 mm) - rect(52 mm, 52 mm) + repeat(rect(20 mm, 9 mm), at: [[39 mm, -28 mm], [-39 mm, -28 mm], [39 mm, 28 mm], [-39 mm, 28 mm]])'} - rect(24 mm, edge, center: [0, edge / 2]) }}
  gates = cut(gate_plan, depth: 14 mm)

  // Cables come down the middle and leave by a trench to the back, open below
  sketch well_half on xz {{ half = path([0, -1 mm], line([17 mm, -1 mm]), line([17 mm, 11 mm]), line([11 mm, 17 mm]), line([0, 17 mm])) }}
  well = cut(well_half, axis: y)
  sketch trench_plan on xz {{ trench = rect(18 mm, 22 mm, corner: 2 mm) }}
  trench = cut(trench_plan, depth: edge + 1 mm)

  // Three tabs hold the cables up and make them weave, so a tug at the back stops here
  sketch tab_plan on xy {{
    tab_a = rect(12 mm, 5 mm, center: [-4 mm, 34 mm])
    tab_b = rect(12 mm, 5 mm, center: [4 mm, 52 mm])
    tab_c = rect(12 mm, 5 mm, center: [-4 mm, 70 mm])
  }}
  tabs = extrude(tab_plan, 2.4 mm)

  // Recesses for the rubber feet, and the filling hole that one of them closes
  feet = hole(body.bottom, at: {feet}, d: 18.6 mm, depth: 1 mm)
  sketch fill_plan on xy(wall + 1 mm) {{ filler = circle(d: 12 mm, center: {first}) }}
  filler = cut(fill_plan, depth: wall + 2 mm)

  frame floor = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame seat = place(origin: [0, 0, height], z: [0, 0, 1], x: [1, 0, 0])
  frame foot_seats = axis(feet, at: feet.floor)
{BED}}}
'''.replace('body.bottom','body.bottom' if rnd else 'slab.bottom'))
    fx=lambda q: re.sub(r'\b(edge|wall|size)\b',r'base.\1',q)
    bups=''.join(f'  sketch fill_{k}_plan on xy(16.2 mm) {{ fill_{k} = offset({fx(r)} - circle(r: 21 mm) - ({ribs}), -0.3 mm) }}\n  fill_{k} = extrude(fill_{k}_plan, base.height - {t} - 16.4 mm)\n' for k,(r,t) in enumerate(rooms,1))
    w(N+'_ballast.part',f'''partdown 3
part "Steel shot, {'round' if rnd else 'blocky'} base" {{
  use base = part("{N}_base.part")
  // rough: loose shot, drawn a little short of the chambers at the density it packs to
  material "Steel shot, packed" (density: 4500 kg/m3)
  color "#8d9196"
  bought
  designation "Steel shot 2 mm, {'4.6' if rnd else '4.5'} kg"
  sketch low_sq on xy(base.wall + 0.2 mm) {{ low = offset({fx(rooms[0][0])} - circle(r: 21 mm) - rect(24 mm, base.edge, center: [0, base.edge / 2]) - ({ribs}), -0.3 mm) }}
  low = extrude(low_sq, 16.2 mm - base.wall)
{bups}  sketch link_plan on xy(base.wall + 2 mm) {{ link = {('circle(r: 65 mm) - circle(r: 41 mm)' if rnd else 'rect(2 * base.edge - 24 mm, 2 * base.edge - 24 mm) - rect(2 * base.edge - 42 mm, 2 * base.edge - 42 mm) + rect(66 mm, 66 mm) - rect(54 mm, 54 mm) + repeat(rect(18 mm, 6 mm), at: [[39 mm, -28 mm], [-39 mm, -28 mm], [39 mm, 28 mm], [-39 mm, 28 mm]])')} - rect(25 mm, base.edge, center: [0, base.edge / 2]) }}
  link = extrude(link_plan, 11 mm)
  frame floor = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}
''')

# ---- branches
MS='''  param puck_d = 55.9 mm in 54..58 mm "MagSafe charger diameter"
  param puck_t = 4.5 mm in 4..6 mm "MagSafe charger thickness"
  param puck_gap = 0.25 mm in 0.1..0.5 mm "Gap round the charger"
  param squeeze = 0.15 mm in 0..0.3 mm "How far each grip rib presses on the charger"
  let holder_d = puck_d + 2 * puck_gap + 6 mm
  let seat_depth = puck_t - 0.6 mm'''
WS='''  // rough: Apple gives no size for this charger, so measure yours first
  param puck_d = 28 mm in 26..32 mm "Watch charger diameter"
  param puck_t = 8 mm in 5..11 mm "Watch charger thickness"
  param puck_gap = 0.25 mm in 0.1..0.5 mm "Gap round the charger"
  param squeeze = 0.15 mm in 0..0.3 mm "How far each grip rib presses on the charger"
  let holder_d = puck_d + 2 * puck_gap + 7 mm
  let seat_depth = puck_t - 1 mm'''
TONGUE='''
  // Tongue that drops into any module, with a spring that clicks into its notch
  sketch tongue_plan on xy(-0.6 mm) { tongue = polygon([[38 mm, FF], [35.4 mm, FF], [35.4 mm, -5.5 mm], [34 mm, -5.5 mm], [30.5 mm, -9 mm], [24.5 mm, -9 mm], [24.5 mm, 9 mm], [30.5 mm, 9 mm], [34 mm, 5.5 mm], [38 mm, 5.5 mm]]) }
  tongue = extrude(tongue_plan, 30.4 mm)
  sketch nose_plan on xz { nose = polygon([[25 mm, 4.7 mm], [24.5 mm, 4.7 mm], [23.6 mm, 5.9 mm], [23.6 mm, 7.1 mm], [24.5 mm, 8 mm], [25 mm, 8 mm]]) }
  nose = extrude(nose_plan, 18 mm, both: true)
  sketch slit_plan on xz { slit = rect(1.2 mm, 22 mm, center: [27.2 mm, 9 mm], corner: 0.5 mm) }
  slit = cut(slit_plan)

  // Lug that the next module's rim covers
  sketch lug_plan on xz(-9 mm) { lug = polygon([[26 mm, 29.8 mm], [19 mm, 29.8 mm], [19 mm, 27.6 mm], [24.1 mm, 22.5 mm], [26 mm, 22.5 mm]]) }
  lug = extrude(lug_plan, 17 mm)
'''
def branch(rnd,dev,title,par,c,shape,slot,groove,hole,sw):
    N=('round_' if rnd else 'block_')+dev
    if rnd:
        a,b,up,lo=shape
        ol=f'''    outline = path([24 mm, 29.8 mm], line([35.4 mm, 29.8 mm]), spline([{up}], smooth: both), arc(tip_b, center: center, way: cw), spline([{lo}], smooth: both), line([24 mm, 3.4 mm]))'''
        extra=f'''  let tip_a = [center[0] + hr * cos({a} deg), center[1] + hr * sin({a} deg)]
  let tip_b = [center[0] + hr * cos({b} deg), center[1] + hr * sin({b} deg)]
'''
        soft='''  soft_front = fillet(edges(limb.end, limb.sides), 3 mm)
  bed_edge = chamfer(edges(limb.start, limb.sides), 0.8 mm)
'''
    else:
        a_,r_,w_=('16','6..18','the bevelled limbs') if dev=='magsafe' else ('10','9..10','the MagSafe holder')
        par=re.sub(r'(  param puck_gap = .*\n)',lambda q:q[1]+f'  param bevel = {a_} mm in {r_} mm "Tapered corners of the holder"\n',par)
        ol=f'''    // why: the corners taper at 45 degrees, like {w_}, and still leave a full wall round the charger
    holder = polygon([[center[0] - hr + bevel, center[1] - hr], [center[0] + hr - bevel, center[1] - hr], [center[0] + hr, center[1] - hr + bevel], [center[0] + hr, center[1] + hr - bevel], [center[0] + hr - bevel, center[1] + hr], [center[0] - hr + bevel, center[1] + hr], [center[0] - hr, center[1] + hr - bevel], [center[0] - hr, center[1] - hr + bevel]])
    outline = {shape} + holder'''
        extra=''
        soft='''  soft_front = chamfer(edges(limb.end, limb.sides), 1.2 mm)
  bed_edge = chamfer(edges(limb.start, limb.sides), 0.8 mm)
'''
    w(N+'.part',f'''partdown 3
part "{title}" {{
{mk(5,95)}
{par}
  param cable_d = 3.4 mm in 2.5..4.5 mm "Charger cable"
  let back = 9 mm
  let front = -4 mm
  let center = [{c}]
  let hr = holder_d / 2
{extra}
  // Flat {'curved' if rnd else 'square-cut'} limb with the charger holder at its tip, printed lying on its back
  sketch limb_plan on xz(-back) {{
{ol}
  }}
  limb = extrude(limb_plan, back - front)
{soft}  // The limb stops just clear of the trunk
  sketch root_plan on xz {{ root_end = rect(20 mm, 60 mm, center: [25.4 mm, 16 mm]) }}
  root_end = cut(root_plan)
{TONGUE.replace('FF','front + 1.2 mm' if not rnd else 'front + 3 mm')}
  // Cable leaves over the top of the tongue into the trunk
  let cw = cable_d / 2 + 0.6 mm
  sketch top_plan on yz(41 mm) {{ top_way = polygon([[-cw, 25.6 mm], [cw, 25.6 mm], [cw, 31 mm], [-cw - 3.1 mm, 31 mm]]) }}
  top_way = cut(top_plan, depth: 24 mm)
  sketch drop_plan on xy(31 mm) {{ drop = rect(6.5 mm, back + cable_d / 2 + 4.6 mm, center: [39 mm, (back + 4 mm - cable_d / 2 - 0.6 mm) / 2], corner: 1.6 mm) }}
  drop = cut(drop_plan, depth: 5.4 mm)

  // Charger seat: it sits a little proud
  sketch seat_plan on xz(-front) {{ seat = circle(d: puck_d + 2 * puck_gap, center: center) }}
  seat = cut(seat_plan, depth: seat_depth)
  // why: four thin ribs are crushed as the charger is pushed in, and grip it, so it needs no tape or glue
  let rb = puck_d / 2 + puck_gap + 0.4 mm
  let rt = puck_d / 2 - squeeze
  sketch rib_plan on xz(-front - 0.8 mm) {{ ribs = move(spin(turn(polygon([[rb, -rb + rt], [rt, 0], [rb, rb - rt]]), 45 deg), count: 4, step: 90 deg) , by: center) }}
  grip_ribs = extrude(rib_plan, seat_depth - 0.7 mm, down: true)

  // The plug goes through the big hole, then the cable slides out along the slot
  sketch plug_plan on xz(-front) {{ way = circle(d: {hole}, center: center) + slot(from: center, to: [{slot}], width: {sw}) }}
  plug_way = cut(plug_plan)

  // Cable groove along the back, with a narrower mouth that holds the cable in
  sketch groove_plan on xz(-4.8 mm) {{ groove = stroke({groove}, width: cable_d + 1.2 mm) }}
  groove = cut(groove_plan, depth: 3 mm)
  sketch mouth_plan on xz(-7.7 mm) {{ mouth = stroke({groove}, width: 0.88 * cable_d) }}
  mouth = cut(mouth_plan, depth: 2 mm)

  frame root = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame charger = place(origin: [center[0], front + seat_depth, center[1]], z: [0, -1, 0], x: [1, 0, 0])
  frame print_bed = place(origin: [center[0] + hr - 2 mm, back, center[1]], z: [0, 1, 0])
}}
''')
branch(1,'magsafe','Round MagSafe branch',MS,'90 mm, 24 mm',(160,215,'[48 mm, 28.4 mm], [56 mm, 29.6 mm], tip_a','[56 mm, 9.6 mm], [46 mm, 6.4 mm], [35.4 mm, 3.4 mm]'),'50.5 mm, 20 mm','[52 mm, 20.2 mm], spline([[45 mm, 21.4 mm], [40.4 mm, 24.4 mm], [39 mm, 29 mm]])','34 mm','6 mm')

branch(1,'watch','Round Watch branch',WS,'94 mm, 50 mm',(140,220,'[47 mm, 38 mm], [59 mm, 51 mm], [71 mm, 58.5 mm], tip_a','[73 mm, 39.4 mm], [63 mm, 26 mm], [52 mm, 7 mm], [44 mm, 2.4 mm], [35.4 mm, 3.4 mm]'),'71 mm, 49 mm','[72.6 mm, 48.8 mm], spline([[57 mm, 37 mm], [44.4 mm, 23.4 mm], [39 mm, 29 mm]])','20 mm','5 mm')
r=lambda x0,z0,x1,z1:f'rect({x1-x0:g} mm, {z1-z0:g} mm, center: [{(x0+x1)/2:g} mm, {(z0+z1)/2:g} mm])'
branch(0,'magsafe','Blocky MagSafe branch',MS,'90 mm, 19.6 mm','polygon([[24 mm, 3.4 mm], [46 mm, 3.4 mm], [52.2 mm, 9.6 mm], [52.2 mm, 29.8 mm], [24 mm, 29.8 mm]])'+' + '+r(24,9.6,76,29.8),'53 mm, 19.6 mm','[55 mm, 19.6 mm], line([39 mm, 19.6 mm]), line([39 mm, 29 mm])','34 mm','6 mm')

branch(0,'watch','Blocky Watch branch',WS,'94 mm, 50 mm','polygon([[24 mm, 3.4 mm], [46 mm, 3.4 mm], [66 mm, 23.4 mm], [66 mm, 41 mm], [90 mm, 41 mm], [90 mm, 59 mm], [46 mm, 59 mm], [46 mm, 29.8 mm], [24 mm, 29.8 mm]])','71 mm, 50 mm','[73 mm, 50 mm], line([56 mm, 50 mm]), line([56 mm, 19.4 mm]), line([39 mm, 19.4 mm]), line([39 mm, 29 mm])','20 mm','5 mm')

# ---- iPad module: ledge and joint in one piece
for rnd in (1,0):
    N='round' if rnd else 'block'
    sp=re.sub(r'\bH\b','height',SP); spb=re.sub(r'\bH\b','height',SPB)
    if rnd:
        body=f'''  sketch skin on xz {{ half = path([11 mm, 24.8 mm], line([11 mm, height + 21 mm]), {sp}, line([22.2 mm, height]), line([23 mm, height - 0.8 mm]), line([23 mm, 0.5 mm]), line([22.5 mm, 0]), {SO}, line([14.7 mm + p, 21 mm])) }}
  body = revolve(skin, axis: y)
'''
        foot='round(rect(95 mm, 30 mm, center: [43.5 mm, 0]) + rect(slot + lip_t + 5 mm, width, center: [(outer + inner - 5 mm) / 2, 0]), 12 mm)'; c2='2.4 mm'; F,a1,a2='fillet','1.8 mm','1.5 mm'
        spine='path([10 mm, 1 mm], line([10 mm, height - 3 mm]), line([26 mm, height - 3 mm]), spline([[36 mm, height - 7.6 mm], [56 mm, 17 mm], [77 mm, 12 mm]], smooth: start), line([81 mm, 11.6 mm]), line([81 mm, 1 mm]))'
        groove='polygon([[17 mm, height - 4.4 mm], [27 mm, height - 4.6 mm], [36 mm, height - 12.6 mm], [55 mm, 13.4 mm], [72 mm, 12 mm], [87 mm, 12 mm], [87 mm, height + 21 mm], [10 mm, height + 21 mm], [10 mm, height - 4.4 mm]])'
    else:
        body=f'''  sketch block_plan on xy {{ block = rect(46 mm, 46 mm, corner: 2 mm) }}
  block = extrude(block_plan, height)
  crisp = chamfer(edges(block.top + block.bottom, block.sides), 0.5 mm)
  sketch spigot_half on xz {{ half = path([11 mm, height - 2 mm], line([11 mm, height + 21 mm]), {spb}, line([ring.root_r, height - 2 mm])) }}
  spigot = revolve(spigot_half, axis: y)
  sketch relief_plan on xy(height) {{ relief = circle(r: 21.5 mm) - circle(r: ring.root_r) }}
  relief = cut(relief_plan, depth: 0.4 mm)
'''
        foot='rect(75 mm, 42 mm, center: [53.5 mm, 0]) + rect(slot + lip_t + 5 mm, width, center: [(outer + inner - 5 mm) / 2, 0], corner: 2 mm)'; c2='1 mm'; F,a1,a2='chamfer','0.8 mm','0.8 mm'
        spine='polygon([[10 mm, 1 mm], [10 mm, height - 3 mm], [34 mm, height - 3 mm], [70 mm, 12 mm], [81 mm, 11.6 mm], [81 mm, 1 mm]])'
        groove='polygon([[17 mm, height - 4.4 mm], [31 mm, height - 7.4 mm], [64 mm, 12 mm], [87 mm, 12 mm], [87 mm, height + 21 mm], [10 mm, height + 21 mm], [10 mm, height - 4.4 mm]])'
    w(N+'_ipad.part',f'''partdown 3
part "{'Round' if rnd else 'Blocky'} iPad module" {{
{HEAD}{mk(5,60)}
  param height = 36 mm in 36..60 mm "Module height"
  param slot = 18 mm in 10..22 mm "Room for the iPad and its case"
  param width = 120 mm in 90..170 mm "Ledge width"
  param cable_d = 3.4 mm in 2.5..4.5 mm "Charger cable"
  let p = ring.play
  // why: this far out, an iPad leans back 12 to 21 degrees and touches only the trunk
  let inner = 81 mm
  let lip_t = 5 mm
  let outer = inner + slot + lip_t

  // Ledge that lies flat on the bed, with a lip the iPad stands behind and a low rail on the trunk side
  sketch foot_plan on xy {{ outline = ({foot}) & rect(120 mm, 300 mm, center: [72 mm, 0]) }}
  foot = extrude(foot_plan, 8 mm)
  sketch lip_plan on xy(7 mm) {{ lip = rect(lip_t, width - {'14' if rnd else '4'} mm, center: [outer - lip_t / 2, 0], corner: {c2}) }}
  lip = extrude(lip_plan, 11 mm)
  sketch rail_plan on xy(7 mm) {{ rail = rect(5 mm, width - {'16' if rnd else '4'} mm, center: [inner - 2.5 mm, 0], corner: {c2}) }}
  rail = extrude(rail_plan, 5 mm)
  soft_lip = {F}(edges(lip.top + rail.top), {a1})
  soft_foot = {F}(edges(foot.top, foot.sides, convex), {a2})
  // Spine that carries the ledge back to the trunk
  sketch spine_plan on xz {{ spine = {spine} }}
  spine = extrude(spine_plan, 27.6 mm, both: true)

  // why: the ledge is part of its module, one piece fewer to print and to fit
{body}{keys('height')}
  // Socket and bore
  sketch bore_half on xz {{ half = path([0, height + 30 mm], line([0, -1 mm]), line([21.6 mm, -1 mm]), {SO}, line([14.7 mm + p, 21 mm]), line([11 mm, 24.8 mm]), line([11 mm, height + 30 mm])) }}
  bore = cut(bore_half, axis: y)
{KEYWAY}
  // Slot and groove: the cable drops in from above and lies down the spine
  sketch groove_plan on xz {{ groove = {groove} }}
  groove = cut(groove_plan, depth: cable_d + 1.2 mm, both: true)

  frame foot_seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame seat = place(origin: [0, 0, height], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [40 mm, 0, 0], z: [0, 0, -1])
}}
''')

# ---- chargers
for n,t,b,m,d,rim in (('magsafe_charger','MagSafe charger','round_magsafe','46 g','Apple MagSafe Charger, USB-C, 2 m','4 mm'),('watch_charger','Apple Watch charger','round_watch','30 g','Apple Watch Magnetic Fast Charger to USB-C, 1 m','3 mm')):
    w(n+'.part',f'''partdown 3
part "{t}" {{
  use branch = part("{b}.part")
  mass {m}
  color "#c9ccd0"
  bought
  designation "{d}"
  sketch plan on xy {{ disc = circle(d: branch.puck_d) }}
  disc = extrude(plan, branch.puck_t)
  soft = fillet(edges(disc.sides, disc.bottom + disc.top), 0.8 mm)
  sketch face_plan on disc.top {{ white = circle(d: branch.puck_d - {rim}) }}
  face_ring = cut(face_plan, depth: 0.05 mm)
  color face_ring.floor "#ffffff"
  frame back = place(origin: [0, 0, -0.5 mm], z: [0, 0, 1], x: [1, 0, 0])
}}
''')

# ==================== add-ons that change the tree's shape
KK=re.sub(r'\bH\b','0 mm',SP)          # spigot profile with its seat at 0
for rnd in (1,0):
    N='round' if rnd else 'block'; W='Round' if rnd else 'Blocky'
    # twin module: a trunk module with a second socket opposite the first
    s=open(P+N+'_module.part.txt').read()
    s=s.replace(f'part "{W} trunk module"',f'part "{W} twin module"')
    i=s.index('  // The branch\'s tongue slides down')
    kn=s.index('  knuckle_edges = '); e=s.index('\n',kn)
    s=s[:e+1]+'  // why: a second, opposite socket, so two branches can leave at one height\n  knuckle_b = mirror(knuckle + knuckle_edges, across: yz)\n'+s[e+1:]
    c=s.index('  cable_way = cut('); e=s.index('\n',c)
    s=s[:e+1]+'  sockets_b = mirror(tongue_slot + notch + lug_slot + cable_way, across: yz)\n'+s[e+1:]
    s=s.replace('  frame seat = ','  frame branch_b = place(origin: [0, 0, height - 30 mm], z: [0, 0, 1], x: [-1, 0, 0])\n  frame seat = ',1)
    s=s.replace('height - 7.4 mm','height - 6.4 mm').replace('[10 mm, height','[9 mm, height')
    w(N+'_twin.part',s)

    # bend module
    TP='place(origin: [30 mm * s, 0, 38 mm + 30 mm * c], z: [0, -1, 0], x: [c, 0, -s])'
    up=lambda h: f'place(origin: [(30 mm + {h}) * s, 0, 38 mm + (30 mm + {h}) * c], z: [s, 0, c], x: [c, 0, -s])'
    if rnd:
        body=f'''  // Foot, a leaning neck, and a head that sits square to the lean
  sketch foot_half on xz {{ half = path([0, 0], line([22.5 mm, 0]), line([23 mm, 0.5 mm]), line([23 mm, 12 mm]), spline([[22.2 mm, 19 mm], [20.6 mm, 26 mm], [19.4 mm, 34 mm]], smooth: start), line([0, 34 mm])) }}
  foot = revolve(foot_half, axis: y)
  neck = tube(along: [[0, 0, 20 mm], [0, 0, 38 mm], [28 mm * s, 0, 38 mm + 28 mm * c]], d: 39 mm, bend: 60 mm)
  sketch head_half on {TP} {{ half = path([0, -22 mm], line([19 mm, -22 mm]), spline([[20.2 mm, -17 mm], [22.2 mm, -11 mm], [23 mm, -6 mm]], smooth: end), line([23 mm, -0.8 mm]), line([22.2 mm, 0]), line([ring.root_r, 0]), line([ring.root_r, 0 - 0.4 mm]), line([0, -0.4 mm])) }}
  head = revolve(head_half, axis: y)
'''.replace('line([22.2 mm, 0]), line([ring.root_r, 0]), line([ring.root_r, 0 - 0.4 mm]), line([0, -0.4 mm])','line([22.2 mm, 0]), line([21.6 mm, 0]), line([21.2 mm, -0.4 mm]), line([0, -0.4 mm])')
    else:
        body=f'''  // A square trunk that leans
  sketch square on xy {{ outline = rect(46 mm, 46 mm, corner: 2 mm) }}
  body = sweep(square, along: [[0, 0, 0], [0, 0, 38 mm], [30 mm * s, 0, 38 mm + 30 mm * c]], bend: 60 mm)
  crisp = chamfer(edges(body.start + body.end, body.sides), 0.5 mm)
  sketch relief_plan on {up('0 mm')} {{ relief = circle(r: 21.5 mm) }}
  relief = cut(relief_plan, depth: 0.4 mm)
'''
    SPZ=KK.replace('line([ring.root_r, 0 mm - 0.4 mm]), line([21.2 mm, 0 mm - 0.4 mm]), line([21.6 mm, 0 mm])','line([ring.root_r, -2 mm])')
    assert SPZ!=KK
    w(N+'_bend.part',f'''partdown 3
part "{W} bend module" {{
{HEAD}{mk(5,60)}
  param lean = 20 deg in 8..24 deg "Lean"
  let s = sin(lean)
  let c = cos(lean)
  let p = ring.play

{body}
  // The usual spigot, square to the leaning end
  sketch spigot_half on {TP} {{ half = path([0, -2 mm], line([0, 21 mm]), {SPZ}) }}
  spigot = revolve(spigot_half, axis: y)
{keys('0 mm',at=up)}
  // Socket below, and a cable bore that follows the lean
  sketch bore_half on xz {{ half = path([0, 26 mm], line([0, -1 mm]), line([21.6 mm, -1 mm]), {SO}, line([14.7 mm + p, 21 mm]), line([11 mm, 24.8 mm]), line([11 mm, 26 mm])) }}
  bore = cut(bore_half, axis: y)
  cable_bore = cut(along: [[0, 0, 24 mm], [0, 0, 38 mm], [60 mm * s, 0, 38 mm + 60 mm * c]], d: 22 mm, bend: 60 mm)
{KEYWAY}
  frame foot_seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame seat = place(origin: [30 mm * s, 0, 38 mm + 30 mm * c], z: [s, 0, c], x: [c, 0, -s])
{BED}}}
''')

    # bough: plugs into any branch socket and carries a second trunk
    TB=TONGUE.replace('38 mm, FF','40 mm, -5.5 mm').replace('[35.4 mm, FF], [35.4 mm, -5.5 mm], ','').replace('[38 mm, 5.5 mm]','[40 mm, 5.5 mm]').replace('xy(-0.6 mm)','xy(3.4 mm)').replace('30.4 mm)','26.4 mm)').replace('22 mm, center: [27.2 mm, 9 mm]','18 mm, center: [27.2 mm, 11 mm]')
    SPR=re.sub(r'\[(.*?), height',lambda m:f'[reach + {m.group(1)}, height',re.sub(r'\bH\b','height',SPB))
    if rnd:
        body='''  // One bent limb, cut flat below so that it stands on the bed
  limb = tube(along: [[30 mm, 0, 18 mm], [reach, 0, 18 mm], [reach, 0, height - 8 mm]], d: 35 mm, bend: 25 mm)
  sketch trim_plan on xz { root_end = rect(40 mm, 80 mm, center: [15.4 mm, 20 mm]) + rect(200 mm, 20 mm, center: [60 mm, -6.6 mm]) }
  trim = cut(trim_plan)
  // Head that swells to the size of a joint
  sketch head_half on xz { half = path([reach, height - 20 mm], line([reach + 17 mm, height - 20 mm]), spline([[reach + 18.4 mm, height - 15 mm], [reach + 21.6 mm, height - 9 mm], [reach + 23 mm, height - 4 mm]], smooth: end), line([reach + 23 mm, height - 0.8 mm]), line([reach + 22.2 mm, height]), line([reach, height])) }
  head = revolve(head_half, axis: y, at: reach)
'''
    else:
        body='''  // A square elbow with a bevelled heel
  sketch limb_plan on xz { limb = polygon([[35.4 mm, 3.4 mm], [reach + 7 mm, 3.4 mm], [reach + 23 mm, 19.4 mm], [reach + 23 mm, height], [reach - 23 mm, height], [reach - 23 mm, 35.4 mm], [35.4 mm, 35.4 mm]]) }
  limb = extrude(limb_plan, 34 mm, both: true)
  sketch head_plan on xy(height - 18 mm) { head_plan = rect(46 mm, 34 mm, center: [reach, 0]) }
  sketch head_top on xy(height - 11 mm) { head_top = rect(46 mm, 46 mm, center: [reach, 0]) }
  flare = loft([head_plan, head_top])
  sketch head_box on xy(height - 11 mm) { head_box = rect(46 mm, 46 mm, center: [reach, 0]) }
  head = extrude(head_box, 11 mm)
  crisp = chamfer(edges(head.top, head.sides), 0.5 mm)
'''
    w(N+'_bough.part',f'''partdown 3
part "{W} bough" {{
{HEAD}{mk(5,60)}
  param reach = 74 mm in 72..90 mm "Distance from the trunk"
  param height = 66 mm in 64..90 mm "Height of its joint"
  param cable_d = 3.4 mm in 2.5..4.5 mm "Charger cable"

{body}
  // The usual spigot on top
  sketch spigot_half on xz {{ half = path([reach, height - 2 mm], line([reach, height + 21 mm]), {SPR}, line([reach + ring.root_r, height - 2 mm])) }}
  spigot = revolve(spigot_half, axis: y, at: reach)
{keys('height',wrap=lambda q:f'move({q}, by: [reach, 0])')}  sketch relief_plan on xy(height) {{ relief = circle(r: 21.5 mm, center: [reach, 0]) - circle(r: ring.root_r, center: [reach, 0]) }}
  relief = cut(relief_plan, depth: 0.4 mm)
{TB}
  // why: the bore is wide enough for a whole plug, which comes out through the window next to the trunk
  bore = cut(along: [[47 mm, 0, 18.6 mm], [reach, 0, 18.6 mm], [reach, 0, height + 30 mm]], d: 22 mm, bend: 22 mm)
  sketch window_plan on xy(60 mm) {{ window = slot(from: [47.5 mm, 0], to: [58 mm, 0], width: 14 mm) }}
  window = cut(window_plan, depth: 40 mm)
  sketch groove_plan on yz(52 mm) {{ groove = polygon([[-cable_d / 2 - 0.6 mm, 25.6 mm], [cable_d / 2 + 0.6 mm, 25.6 mm], [cable_d / 2 + 0.6 mm, 40 mm], [-cable_d / 2 - 0.6 mm, 40 mm]]) }}
  groove = cut(groove_plan, depth: 35 mm)

  frame root = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame seat = place(origin: [reach, 0, height], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [60 mm, 0, 3.4 mm], z: [0, 0, -1])
}}
''')

# printed stopper for the filling hole
w('fill_stopper.part',f"""partdown 3
part "Stopper for the filling hole" {{
{mk(4,40)}
  // Closes the hole under a base that is filled with sand or gravel and stands without rubber feet
  param squeeze = 0.15 mm in 0..0.3 mm "How far its ribs press on the hole"
  sketch head_plan on xy {{ head = circle(d: 18 mm) }}
  head = extrude(head_plan, 0.8 mm)
  sketch stem_plan on xy(0.8 mm) {{ stem = circle(d: 11.4 mm) + spin(polygon([[5 mm, -1.3 mm], [6 mm + squeeze, 0], [5 mm, 1.3 mm]]), count: 6, step: 60 deg) }}
  stem = extrude(stem_plan, 4 mm)
  lead = chamfer(edges(stem.top), 0.5 mm)
  frame floor = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame seat = place(origin: [0, 0, 0.8 mm], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, 0, 0], z: [0, 0, -1])
}}
""")
# rubber foot
w('rubber_foot.part','''partdown 3
part "Rubber foot" {
  material "Rubber" (density: 1200 kg/m3)
  color "#c9c9c5"
  bought
  designation "Stick-on rubber foot, 18 mm x 3 mm"
  sketch plan on xy { disc = circle(d: 18 mm) }
  disc = extrude(plan, 3 mm)
  frame glue = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
}
''')

# ==================== plug-in holders: the device slides onto the plug of an ordinary cable
def TP(d): return f'place(origin: [0, y0 - ({d}) * c, zs + ({d}) * s], z: [0, -c, s], x: [1, 0, 0])'   # plane d in front of the rest, y axis runs up along the device
UP='place(origin: [0, y0, zs], z: [0, s, c], x: [1, 0, 0])'                                             # plane of the shelf, y axis runs to the back
# key: (titles, width, thickness, back to port, port right of the middle, corner of the pocket, note)
PHONES={
 '17':('iPhone 17, 17e, 16, 16e, 15',71.63,7.95,3.95,0,10,'The widest and the thickest of the five, which are within 0.2 mm of each other'),
 '18_pro':('iPhone 18 Pro, 17 Pro',71.85,8.75,4.375,0,10,'Both have the same body'),
 '18_pro_max':('iPhone 18 Pro Max, 17 Pro Max',77.98,8.75,4.375,0,10,'Both have the same body'),
 'air':('iPhone Air',74.70,5.64,2.60,0,10,''),
 'duo':('iPhone Duo, closed',84.10,11.30,8.475,0.65,2.5,'Its port is in the front half, 0.65 mm to the right of the middle. For the left side of the tree, give Port off the middle a minus sign'),
 '16_plus':('iPhone 16 Plus, 15 Plus',77.76,7.81,3.91,0,10,'Both have the same body'),
 '16_pro':('iPhone 16 Pro',71.45,8.25,4.12,0,10,''),
 '16_pro_max':('iPhone 16 Pro Max',77.58,8.25,4.12,0,10,''),
 '15_pro':('iPhone 15 Pro',70.60,8.25,4.12,0,10,''),
 '15_pro_max':('iPhone 15 Pro Max',76.73,8.25,4.12,0,10,''),
}
PODS={
 'pro_3':('AirPods Pro 3',62.22,21.84,10.92,0,8.5,''),
 '5':('AirPods 5, AirPods 4',50.10,21.20,10.60,0,8.5,'Both cases have the same size'),
 'pro_2':('AirPods Pro 2, USB-C',60.62,21.70,10.85,0,8.5,''),
 'pro_1':('AirPods Pro 2 and Pro 1, Lightning',60.62,21.70,10.85,0,8.5,'The case of the first AirPods Pro has the same size to 0.1 mm'),
}
def cupfile(N,ph,key): return f"{N}_{'iphone' if ph else 'airpods'}_{key}.part"
def holder(rnd,ph,key):
    N='round' if rnd else 'block'; title,dw,dt,pb,off,cr,note=(PHONES if ph else PODS)[key]; light=key=='pro_1'
    what='iPhone' if ph else 'AirPods case'
    src=("Apple's dimensional drawing" if ph or key=='pro_3' else "Apple's drawing and specifications")
    par=f"""  // The bare body, from {src}.{' '+note+'.' if note else ''}
  param case_t = 0 mm in 0..{3 if ph else 2.5} mm "Case thickness, 0 without a case"
  param dev_w = {dw:g} mm in {dw-2:g}..{dw+2:g} mm "{what} width"
  param dev_t = {dt:g} mm in {dt-1:g}..{dt+1:g} mm "{what} thickness"
  param port_back = {pb:g} mm in {pb-.6:g}..{pb+.6:g} mm "Back to the middle of the port"
  param gap = 0.3 mm in 0.1..0.6 mm "Gap on each side"
"""+(f'  param port_side = {off:g} mm in -1..1 mm "Port off the middle, to the right"\n' if off else '')
    ay=2.5
    if ph: cx=89.5 if key=='duo' else 88; x2=cx-22; ah=6
    else: cx=80; x2=58; ah=4
    mid='mid' if off else 'cx'
    # where the line up the limb leaves the 12 mm turn, tangent to it
    import math
    Cx,Cz,Tx,Tz=cx-12,18,48.4,24.2; D=math.hypot(Tx-Cx,Tz-Cz); al=math.atan2(Tz-Cz,Tx-Cx)+math.acos(12/D); ex=f'[cx - {-(12*math.cos(al)-12):.4f} mm, zt - {-12*math.sin(al):.4f} mm]'; e0=(cx-12+12*math.cos(al),18+12*math.sin(al)); fz=lambda x:e0[1]+(24.2-e0[1])*(e0[0]-x)/(e0[0]-48.4); ux,uz=(e0[0]+.45*(48.4-e0[0]),e0[1]+.45*(24.2-e0[1]))
    # sections of the cup: height, half width, front, back, corner
    f0,b0=-12.6,8.6          # the stem, just round the plug
    m=lambda v:f'{v:g} mm'; F,B=('front','back')
    if rnd and ph: S=[(m(-.6),m(12.5),m(f0),m(b0),9),(m(9),m(13.2),m(f0),m(b0),9),(m(15),'max(16.8 mm, w - 27.4 mm)',m(f0),m(b0),9),(m(24),'w - 18.4 mm',F,'9.2 mm + (back - 9.2 mm) * 0.4',9),(m(34),'w - 8.4 mm',F,B,9),(m(43),'w - 2 mm',F,B,8.5),(m(52),'w',F,B,8.5),(m(75),'w',F,B,8.5)]
    elif rnd: S=[(m(-.6),m(12.5),m(f0),m(b0),9),(m(12),m(13),m(f0),m(b0),9),(m(20),'max(w - 19.2 mm, 13.9 mm)',m(f0-.8),m(b0+1.4),9.5),(m(29),'max(w - 12.2 mm, 17 mm)',m(f0-3.2),m(b0+3.6),10.5),(m(37),'w - 5.2 mm','front + 0.3 mm',B,11.5),(m(44),'w - 1.4 mm',F,B,12),(m(52),'w',F,B,12),(m(75),'w',F,B,12)]
    else: S=[(m(-.6),m(14),m(f0),m(b0),1),('44.7 mm - (w - 14 mm)',m(14),m(f0),m(b0),1),(m(44.7),'w',F,B,1),(m(75),'w',F,B,1)]
    sec=''.join(f'  sketch cup_{i} on xy({z}) {{ outline = rect(2 * ({h}), {yb} - ({yf}), center: [{mid}, ({yf} + {yb}) / 2], corner: {r:g} mm) }}\n' for i,(z,h,yf,yb,r) in enumerate(S))
    if rnd: cup=sec+f'  cup = loft([{", ".join(f"cup_{i}" for i in range(len(S)))}])\n'
    else: cup=sec+'  stem = loft([cup_0, cup_1])\n  flare = loft([cup_1, cup_2])\n  band = loft([cup_2, cup_3])\n'
    xm=(40+x2)/2; lim_b=8.6
    if rnd: limb=f"""  sketch limb_view on xz(-{lim_b} mm) {{ outline = path([24 mm, bed], line([40 mm, bed]), spline([[{xm-(x2-40)*.27:.4g} mm, {ah*.62:.3g} mm], [{xm:g} mm, {ah} mm], [{xm+(x2-40)*.27:.4g} mm, {ah*.62:.3g} mm], [{x2} mm, bed]]), line([cx, bed]), line([cx, 31 mm]), spline([[62 mm, 30.4 mm], [50 mm, 28.8 mm], [40 mm, 29.8 mm]], smooth: end), line([24 mm, 29.8 mm])) }}
  limb = extrude(limb_view, {lim_b+11.6:g} mm)
  soft = fillet(edges(limb.start + limb.end, limb.sides), 4 mm)
"""
    else: limb=f"""  sketch limb_view on xz(-{lim_b} mm) {{ outline = polygon([[24 mm, bed], [41 mm, bed], [{41+ah+.6} mm, {ah} mm], [{x2-ah-.6} mm, {ah} mm], [{x2} mm, bed], [cx, bed], [cx, 29.8 mm], [24 mm, 29.8 mm]]) }}
  limb = extrude(limb_view, {lim_b+11.6:g} mm)
  soft = chamfer(edges(limb.start + limb.end, limb.sides), 1.2 mm)
"""
    plug=("  // rough: no size is published for a Lightning plug's body. These fill the smallest opening that Apple allows a case,\n  // so measure the plug and set them\n" if light else "  // rough: the defaults are the largest plug that Apple's guidelines allow. Measure the cable's plug and set these\n")+f'''  param plug_w = {'12.05' if light else '12.35'} mm in 7..12.5 mm "Plug body width"
  param plug_t = {'6.3' if light else '6.5'} mm in 4..7 mm "Plug body thickness"
  param plug_len = 18 mm in 12..18 mm "Plug body length"
'''
    lets='''  let y0 = (port_back + case_t) * c - 2.5 mm
  let hw = dev_w / 2 + case_t + gap
  let t = dev_t + 2 * case_t + gap + 0.2 mm
  let w = hw + 3.2 mm
'''+('''  let back = max(9.6 mm, y0 + 8.3 mm)
  let front = min(-13.2 mm, y0 - t / c - 3.8 mm)
''' if ph else '''  let back = y0 + 5.4 mm
  let front = y0 - t / c - 3.4 mm
''')+('  let mid = cx - port_side\n' if off else '')
    rim=('[front - 1 mm, zs + 9 mm], [y0 - t / c, zs + 9 mm]' if ph else '[front - 1 mm, zs + 10 mm]'); high=('20 mm' if key=='duo' else '26 mm') if ph else '24 mm'
    if ph: pocket=f'''  sketch pocket_plan on {TP('t - gap / 2')} {{ pocket = rect(2 * hw, 100 mm, center: [{mid}, 50 mm], corner: {cr:g} mm) }}
  pocket = cut(pocket_plan, depth: t)
'''
    else: pocket=f'''  // why: rounded like the case itself, all round and along its foot
  sketch pocket_plan on place(origin: [0, y0 + 60 mm * s, zs + 60 mm * c], z: [0, s, c], x: [1, 0, 0]) {{ pocket = rect(2 * hw, t, center: [cx, gap / 2 - t / 2], corner: {cr:g} mm) }}
  pocket = cut(pocket_plan, depth: 60 mm)
  pocket_foot = fillet(edges(pocket.floor), 7 mm)
'''
    RIM='  rim_edge = '+('fillet(edges(rim_cut), 1.4 mm)' if rnd else 'chamfer(edges(rim_cut), 0.6 mm)')+'\n'
    w(cupfile(N,ph,key),f"""partdown 3
part "{title}: {'round' if rnd else 'blocky'} cup" {{
{mk(6,50)}
{par}{plug}  param cable_d = 4 mm in 3..4.6 mm "Charge cable"
  let cx = {cx} mm
  let zs = 41 mm
  let bed = -0.6 mm
  let s = sin(5 deg)
  let c = cos(5 deg)
  let pb = port_back + case_t
{lets}  let tape = 0.5 mm
  // The plug stands as far above the shelf as the case is thick, so that it reaches the port
  let foot = min(case_t, 3 mm) - plug_len

  // why: one limb that ends in a cup, like the key dishes. It stands on its flat underside and flares at 45 degrees
  // at most, so it prints without supports
{limb}{cup}  sketch root_plan on xz {{ root_end = rect(20 mm, 80 mm, center: [25.4 mm, 20 mm]) }}
  root_end = cut(root_plan)
{TONGUE.replace('FF','-5.5 mm')}
  // The rim slopes, low in front so that the screen stays clear, high behind to lean on
  sketch rim_plan on yz(200 mm) {{ above = polygon([[back + 1 mm, zs + {high}], [back + 1 mm, zs + 60 mm], [front - 1 mm, zs + 60 mm], {rim}]) }}
  rim_cut = cut(rim_plan, depth: 190 mm)
{RIM}  // The device slides in here, leaning back 5 degrees
{pocket}
  // why: no separate clip. The cable's own plug pushes in from behind between four thin ribs that grip its edges, and
  // stands on the ledge at its foot. For a slimmer plug set its size here, or fill the gap with tape
  sketch plug_plan on {TP('pb + plug_t / 2 + 0.15 mm')} {{ bay = rect(plug_w + 2 * tape + 0.2 mm, plug_len + 1 mm, center: [cx, foot + (plug_len + 1 mm) / 2], corner: 1 mm) }}
  bay = cut(plug_plan, depth: 40 mm)
  sketch tip_plan on {TP('pb + 2 mm')} {{ tip_way = rect(9.6 mm, 12 mm, center: [cx, 4 mm], corner: 2 mm) }}
  tip_way = cut(tip_plan, depth: 40 mm)
  sketch neck_plan on {TP('pb + cable_d / 2 + 1.4 mm')} {{ neck = rect(cable_d + 2.8 mm, 9 mm, center: [cx, foot - 4 mm]) }}
  neck = cut(neck_plan, depth: 40 mm)
  let gw = plug_w / 2 + tape + 0.4 mm
  let gt = plug_w / 2 - 0.15 mm
  sketch grip_plan on {TP('pb + plug_t / 2 + 0.15 mm')} {{ grips = repeat(polygon([[cx + gw, foot + 5 mm - gw + gt], [cx + gt, foot + 5 mm], [cx + gw, foot + 5 mm + gw - gt]]) + polygon([[cx - gw, foot + 5 mm - gw + gt], [cx - gt, foot + 5 mm], [cx - gw, foot + 5 mm + gw - gt]]), at: [[0, 0], [0, 8 mm]]) }}
  grips = extrude(grip_plan, plug_t, down: true)

  // The cable turns below the plug with a 12 mm radius, runs up inside the limb and over the tongue into the trunk
  let zt = zs - 23 mm
  // First a slope of 45 degrees above its way, so that nothing starts in the air while it prints
  let yf = -({ay} mm + 25 mm * s + cable_d / 2 + 0.6 mm)
  let zi = zt - 12 mm + cable_d / 2 + 0.6 mm
  sketch slope_plan on yz(cx - 1.5 mm) {{ slope = polygon([[yf, zi], [yf + 24 mm, zi + 24 mm], [yf + 24 mm, zi - 1.2 mm], [{lim_b} mm - 2 mm, zi - 1.2 mm], [{lim_b} mm - 2 mm, zi]]) }}
  slope = cut(slope_plan, depth: cx - 51.5 mm)
  sketch under_plan on xz(-{lim_b} mm) {{ under = polygon([[49 mm, {fz(49):.2f} mm], [{e0[0]:.2f} mm, {e0[1]:.2f} mm], [{e0[0]+2:.2f} mm, 7.2 mm], [49 mm, 7.2 mm]]) }}
  under = extrude(under_plan, {lim_b+11:g} mm)
  sketch turn_plan on xz({ay} mm + 25 mm * s + cable_d / 2 + 0.6 mm) {{ turn_way = stroke([cx, zt + 3 mm], line([cx, zt]), arc({ex}, center: [cx - 12 mm, zt], way: cw), line([{ux:.2f} mm, {uz:.2f} mm]), width: cable_d + 1.2 mm) }}
  turn_way = cut(turn_plan, depth: {ay} mm + 25 mm * s + cable_d / 2 + 0.6 mm + {lim_b} mm - 1.6 mm)
  sketch groove_plan on xz(-({lim_b} mm - 2.6 mm - cable_d)) {{ groove = stroke([cx - 12 mm, zt - 12 mm], arc({ex}, center: [cx - 12 mm, zt], way: cw), line([48.4 mm, 24.2 mm]), spline([[44 mm, 27 mm], [39 mm, 28 mm]], smooth: start), width: cable_d + 0.8 mm) }}
  groove = cut(groove_plan, depth: cable_d + 1.1 mm)
  // Only the lower edge of the groove has a lip. It keeps the cable in
  sketch mouth_plan on xz(-({lim_b} mm - 1.6 mm)) {{ mouth = move(stroke([cx, zt + 3 mm], line([cx, zt]), arc({ex}, center: [cx - 12 mm, zt], way: cw), line([48.4 mm, 24.2 mm]), spline([[44 mm, 27 mm], [39 mm, 28 mm]], smooth: start), width: 0.9 * cable_d), by: [0, 0.75 mm]) }}
  mouth = cut(mouth_plan, depth: 9 mm)
  let cw = cable_d / 2 + 0.4 mm
  sketch top_plan on yz(41 mm) {{ top_way = polygon([[-cw, 25.6 mm], [cw, 25.6 mm], [cw, 31 mm], [-cw - 3.1 mm, 31 mm]]) }}
  top_way = cut(top_plan, depth: 24 mm)
  sketch drop_plan on xy(31 mm) {{ drop_way = rect(6.5 mm, back + cw + 1 mm, center: [39 mm, (back + 1 mm - cw) / 2], corner: 1.6 mm) }}
  drop_way = cut(drop_plan, depth: 5.4 mm)

  frame root = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  // On the shelf, on the axis of the plug: x points up along it, z to the front
  frame plug = place(origin: [cx, y0 - pb * c, zs + pb * s], z: [0, -c, s], x: [0, s, c])
  frame print_bed = place(origin: [cx - 20 mm, 0, bed], z: [0, 0, -1])
}}
""")
# ---- one iPhone cup for all of them. y of the front lip, of the back rest, height of the ears' slots and of the phone's foot
import math as M_
LIP=-4.1; DEEP=16.0; PINZ=35.6; Q=9.2; RIM=78; PIN0=-2.45; TILT0=14
def onecup(rnd):
    N='round' if rnd else 'block'; cx=89.5; x2=67.5; ah=6; lim_b=8.6; F0=11.4
    Cx,Cz,Tx,Tz=cx-12,18,48.4,24.2; D=M_.hypot(Tx-Cx,Tz-Cz); al=M_.atan2(Tz-Cz,Tx-Cx)+M_.acos(12/D); ex=f'[cx - {-(12*M_.cos(al)-12):.4f} mm, zt - {-12*M_.sin(al):.4f} mm]'; e0=(cx-12+12*M_.cos(al),18+12*M_.sin(al)); fz=lambda x:e0[1]+(24.2-e0[1])*(e0[0]-x)/(e0[0]-48.4); ux,uz=(e0[0]+.45*(48.4-e0[0]),e0[1]+.45*(24.2-e0[1]))
    m=lambda v:f'{v:g} mm'; f0,b0=-13.8,8.6; F,B='front','back'
    if rnd: S=[(m(-.6),m(12.5),m(f0),m(b0),9),(m(8),m(14.4),m(f0),m(b0),9),(m(15),'w - 25 mm',m(f0),m(b0+.4),9),(m(24),'w - 15.4 mm',F,m(b0+2.4),9),(m(32.5),'w - 6.2 mm',F,'back - 1.8 mm',8),(m(38.5),'w - 0.9 mm',F,B,6.5),(m(46),'w',F,B,6),(m(56),'w',F,B,6),(m(66),'w',F,B,6),(m(80),'w',F,B,6)]
    else: S=[(m(-.6),m(14),m(f0),m(b0),1),('42 mm - (w - 14 mm)',m(14),m(f0),m(b0),1),(m(42),'w',F,B,1),(m(90),'w',F,B,1)]
    sec=''.join(f'  sketch cup_{i} on xy({z}) {{ outline = rect(2 * ({h}), {yb} - ({yf}), center: [cx, ({yf} + {yb}) / 2], corner: {r:g} mm) }}\n' for i,(z,h,yf,yb,r) in enumerate(S))
    cup=sec+(f'  cup = loft([{", ".join(f"cup_{i}" for i in range(len(S)))}])\n' if rnd else '  stem = loft([cup_0, cup_1])\n  flare = loft([cup_1, cup_2])\n  band = loft([cup_2, cup_3])\n')
    xm=(40+x2)/2
    if rnd: limb=f"""  sketch limb_view on xz(-{lim_b} mm) {{ outline = path([24 mm, bed], line([40 mm, bed]), spline([[{xm-(x2-40)*.27:.4g} mm, {ah*.62:.3g} mm], [{xm:g} mm, {ah} mm], [{xm+(x2-40)*.27:.4g} mm, {ah*.62:.3g} mm], [{x2} mm, bed]]), line([cx, bed]), line([cx, 31 mm]), spline([[62 mm, 30.4 mm], [50 mm, 28.8 mm], [40 mm, 29.8 mm]], smooth: end), line([24 mm, 29.8 mm])) }}
  limb = extrude(limb_view, {lim_b+11.6:g} mm)
  soft = fillet(edges(limb.start + limb.end, limb.sides), 4 mm)
"""
    else: limb=f"""  sketch limb_view on xz(-{lim_b} mm) {{ outline = polygon([[24 mm, bed], [41 mm, bed], [{41+ah+.6} mm, {ah} mm], [{x2-ah-.6} mm, {ah} mm], [{x2} mm, bed], [cx, bed], [cx, 29.8 mm], [24 mm, 29.8 mm]]) }}
  limb = extrude(limb_view, {lim_b+11.6:g} mm)
  soft = chamfer(edges(limb.start + limb.end, limb.sides), 1.2 mm)
"""
    # the back rest: rounded like a leaf, or with cut corners
    def cor(q,R):
        g='+' if q>0 else '-'
        if not rnd: return f'polygon([[cx {g} (w + 1 mm), {RIM-R-1} mm], [cx {g} (w - {R+1} mm), {RIM+1} mm], [cx {g} (w - {R+1} mm), {RIM+14} mm], [cx {g} (w + 1 mm), {RIM+14} mm]])'
        return f'path([cx {g} (w + 1 mm), {RIM-R} mm], line([cx {g} w, {RIM-R} mm]), arc([cx {g} (w - {R} mm), {RIM} mm], center: [cx {g} (w - {R} mm), {RIM-R} mm], way: {"ccw" if q>0 else "cw"}), line([cx {g} (w - {R} mm), {RIM+14} mm]), line([cx {g} (w + 1 mm), {RIM+14} mm]))'
    R_=20 if rnd else 15
    w(f'{N}_iphone_any.part',f"""partdown 3
part "iPhone cup, any model: {'round' if rnd else 'blocky'}" {{
{mk(6,50)}
  // One cup for every iPhone from the 15 on, bare or in a case. The foot rests against the front lip and the back
  // leans on the rim, so any thickness sits without play. A thinner one only leans back further
  param wide = 85.4 mm in 78..92 mm "Pocket width"
  param deep = {DEEP:g} mm in 14..20 mm "Pocket depth"
  param cable_d = 4 mm in 3..4.6 mm "Charge cable"
  let cx = {cx} mm
  let zs = 41 mm
  let bed = -0.6 mm
  let lip = {LIP} mm
  let w = wide / 2 + 3.2 mm
  let rest = lip + deep
  let back = rest + 6.6 mm
  let front = -13.8 mm

{limb}{cup}  sketch root_plan on xz {{ root_end = rect(20 mm, 80 mm, center: [25.4 mm, 20 mm]) }}
  root_end = cut(root_plan)
{TONGUE.replace('FF','-5.5 mm')}
  // Low in front so that the screen stays clear, high behind to lean on
  sketch rim_plan on yz(200 mm) {{ above = path([back + 1 mm, {RIM} mm], line([back + 1 mm, 100 mm]), line([front - 1 mm, 100 mm]), line([front - 1 mm, 51.5 mm]), line([lip + 1.5 mm, 51.5 mm]), arc([rest, 66 mm], through: [rest - 4.25 mm, 55.75 mm]), line([rest, {RIM} mm])) }}
  rim_cut = cut(rim_plan, depth: 190 mm)
  sketch leaf_plan on xz(30 mm) {{
    right = {cor(1,R_)}
    left = {cor(-1,R_)}
  }}
  leaf = cut(leaf_plan, depth: 60 mm)
  rim_edge = {'fillet(edges(rim_cut + leaf), 1.2 mm)' if rnd else 'chamfer(edges(rim_cut + leaf), 0.6 mm)'}
  // why: the phone stands on the shoulder of the plug, 3.7 mm above this shelf, so that the plug also reaches the
  // port through the bottom of a case
  sketch pocket_plan on yz(cx + wide / 2) {{ pocket = polygon([[lip, zs], [0, zs], [rest, zs - 1.8 mm], [rest, 100 mm], [lip, 100 mm]]) }}
  pocket = cut(pocket_plan, depth: wide)
  // The lower corners are filled, clear of the round corners of any phone, so that the wall below stays whole
  sketch corner_plan on xz(-rest - 1 mm) {{
    right_fill = polygon([[cx + wide / 2 + 1 mm, 43.4 mm], [cx + wide / 2 + 1 mm, 41 mm], [cx + wide / 2 - 3 mm, 37 mm], [cx + wide / 2 - 5.4 mm, 37 mm]])
    left_fill = polygon([[cx - wide / 2 - 1 mm, 43.4 mm], [cx - wide / 2 - 1 mm, 41 mm], [cx - wide / 2 + 3 mm, 37 mm], [cx - wide / 2 + 5.4 mm, 37 mm]])
  }}
  corners = extrude(corner_plan, deep + 2 mm)

  // why: the port of a thicker phone lies further back and leans less, so the plug sits in a rocker that slides and
  // tilts in here. Its two ears run in the slots and take the push and the pull
  sketch bay_plan on yz(cx + 9.5 mm) {{ bay = polygon([[-7 mm, 38.6 mm], [-{F0} mm, 24.6 mm], [-{F0} mm, 21.8 mm], [40 mm, 21.8 mm], [40 mm, 38.6 mm]]) }}
  bay = cut(bay_plan, depth: 19 mm)
  sketch cheek_plan on yz(cx + 11.1 mm) {{ cheek_way = polygon([[-8.6 mm, 31.4 mm], [-{F0} mm, 24.6 mm], [-{F0} mm, 21.8 mm], [40 mm, 21.8 mm], [40 mm, 31.4 mm]]) }}
  cheek_way = cut(cheek_plan, depth: 22.2 mm)
  sketch ear_plan on yz(cx + 12 mm) {{
    ear_way = rect(17 mm, 5.9 mm, center: [0.4 mm, {PINZ} mm], corner: 1 mm)
    // The way in is narrower. Only a rocker tilted well forward goes through it, and in use it never tilts so far
    ear_door = rect(34 mm, 4 mm, center: [24 mm, {PINZ} mm])
  }}
  ear_way = cut(ear_plan, depth: 24 mm)
  sketch plug_plan on yz(cx + 6.9 mm) {{ plug_way = polygon([[-6.6 mm, 38 mm], [40 mm, 38 mm], [40 mm, 46.2 mm], [-5.4 mm, 46.2 mm], [-6.4 mm, 41 mm]]) }}
  plug_way = cut(plug_plan, depth: 13.8 mm)
  sketch tip_plan on yz(cx + 4.9 mm) {{ tip_way = polygon([[rest - 3 mm, 46 mm], [40 mm, 46 mm], [40 mm, 53 mm], [rest - 3 mm, 53 mm]]) }}
  tip_way = cut(tip_plan, depth: 9.8 mm)
  // A mark in the middle of the lip, to line the phone up with the plug
  sketch mark_plan on xz(-front + 1 mm) {{ mark = polygon([[cx - 1.4 mm, 52.5 mm], [cx + 1.4 mm, 52.5 mm], [cx, 49.9 mm]]) }}
  mark = cut(mark_plan, depth: 6 mm)

  // The cable turns below the plug with a 12 mm radius, runs up inside the limb and over the tongue into the trunk
  let zt = zs - 23 mm
  let zi = zt - 12 mm + cable_d / 2 + 0.6 mm
  // First a slope of 45 degrees above its way, so that nothing starts in the air while it prints
  sketch slope_plan on yz(cx - 1.5 mm) {{ slope = polygon([[-{F0} mm, zi], [-{F0} mm + 28 mm, zi + 28 mm], [-{F0} mm + 28 mm, zi - 1.2 mm], [{lim_b} mm - 2 mm, zi - 1.2 mm], [{lim_b} mm - 2 mm, zi]]) }}
  slope = cut(slope_plan, depth: 9 mm)
  sketch slope_plan_2 on yz(cx - 10 mm) {{ slope_2 = polygon([[-7.6 mm, zi], [16.4 mm, zi + 24 mm], [16.4 mm, zi - 1.2 mm], [{lim_b} mm - 2 mm, zi - 1.2 mm], [{lim_b} mm - 2 mm, zi]]) }}
  slope_2 = cut(slope_plan_2, depth: cx - 60 mm)
  sketch under_plan on xz(-{lim_b} mm) {{ under = polygon([[49 mm, {fz(49):.2f} mm], [{e0[0]:.2f} mm, {e0[1]:.2f} mm], [{e0[0]+2:.2f} mm, 7.2 mm], [49 mm, 7.2 mm]]) }}
  under = extrude(under_plan, {lim_b+11:g} mm)
  sketch turn_plan on xz(7.6 mm) {{ turn_way = stroke([cx, zt + 6 mm], line([cx, zt]), arc({ex}, center: [cx - 12 mm, zt], way: cw), line([{ux:.2f} mm, {uz:.2f} mm]), width: cable_d + 1.2 mm) }}
  turn_way = cut(turn_plan, depth: 7.6 mm + {lim_b} mm - 1.6 mm)
  sketch swing_plan on xz({F0} mm) {{ swing_way = stroke([cx, zt + 6 mm], line([cx, zt]), arc([cx - 6 mm, zt - 10.392 mm], center: [cx - 12 mm, zt], way: cw), width: cable_d + 1.2 mm) }}
  swing_way = cut(swing_plan, depth: 14 mm)
  sketch groove_plan on xz(-({lim_b} mm - 2.6 mm - cable_d)) {{ groove = stroke([cx - 12 mm, zt - 12 mm], arc({ex}, center: [cx - 12 mm, zt], way: cw), line([48.4 mm, 24.2 mm]), spline([[44 mm, 27 mm], [39 mm, 28 mm]], smooth: start), width: cable_d + 0.8 mm) }}
  groove = cut(groove_plan, depth: cable_d + 1.1 mm)
  // Only the lower edge of the groove has a lip. It keeps the cable in
  sketch mouth_plan on xz(-({lim_b} mm - 1.6 mm)) {{ mouth = move(stroke([cx, zt + 6 mm], line([cx, zt]), arc({ex}, center: [cx - 12 mm, zt], way: cw), line([48.4 mm, 24.2 mm]), spline([[44 mm, 27 mm], [39 mm, 28 mm]], smooth: start), width: 0.9 * cable_d), by: [0, 0.75 mm]) }}
  mouth = cut(mouth_plan, depth: 14 mm)
  let cw = cable_d / 2 + 0.4 mm
  sketch top_plan on yz(41 mm) {{ top_way = polygon([[-cw, 25.6 mm], [cw, 25.6 mm], [cw, 31 mm], [-cw - 3.1 mm, 31 mm]]) }}
  top_way = cut(top_plan, depth: 24 mm)
  sketch drop_plan on xy(31 mm) {{ drop_way = rect(6.5 mm, 10 mm + cw, center: [39 mm, (10 mm - cw) / 2], corner: 1.6 mm) }}
  drop_way = cut(drop_plan, depth: 5.4 mm)

  frame root = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  // The ears in their slots, where a bare iPhone 17 puts them
  frame ears = place(origin: [cx, {PIN0} mm, {PINZ} mm], z: [1, 0, 0], x: [0, sin({TILT0} deg), cos({TILT0} deg)])
  frame print_bed = place(origin: [cx - 20 mm, 0, bed], z: [0, 0, -1])
}}
""")
onecup(1); onecup(0)
w('plug_rocker.part',f"""partdown 3
part "Plug rocker, for the iPhone cup" {{
{mk(4,60)}
  // Holds the cable's own plug and carries it in the cup. This is the only part that has to suit the plug
  // rough: the defaults are the largest plug that Apple's guidelines allow. Measure yours and set its width
  param plug_w = 12.35 mm in 7..12.5 mm "Plug body width"
  param plug_t = 6.5 mm in 4..7 mm "Plug body thickness"
  param plug_len = 18 mm in 14..18 mm "Plug body length"
  param cable_d = 4 mm in 3..4.6 mm "Charge cable"
  param press = 0.45 mm in 0..0.8 mm "How hard its two springs press"
  let tape = 0.5 mm
  let hx = 9.2 mm
  let yb = plug_t / 2 + tape + 2 mm
  let yf = -plug_t / 2
  let low = -12.6 mm
  let foot = {Q} mm - plug_len
  // A tray, open in front: a back, two cheeks, and a ledge that the plug stands on
  sketch tray_plan on yz(-hx) {{ tray = polygon([[yf, low], [yb, low], [yb, -1.4 mm], [1 mm, 2.7 mm], [-0.6 mm, 2.7 mm], [yf, 1.4 mm]]) }}
  tray = extrude(tray_plan, 2 * hx)
  // why: ears with two flats. They pass the narrow way in only while the rocker is tilted forward by 32 degrees
  sketch ear_plan on yz(-hx - 2.4 mm) {{
    round_ear = circle(d: 5.6 mm)
    flats = rect(9 mm, 3.6 mm, turn: -32 deg)
    ear = round_ear & flats
  }}
  ears = extrude(ear_plan, 2 * hx + 4.8 mm)
  sketch seat_plan on xz(10 mm) {{ seat = rect(plug_w + 0.5 mm, 30 mm, center: [0, foot + 15 mm]) }}
  seat = cut(seat_plan, depth: 10 mm + plug_t / 2 + 0.1 mm)
  // why: four thin ribs grip the plug's edges, so it needs no tape or glue
  let gw = plug_w / 2 + 0.6 mm
  let gt = plug_w / 2 - 0.15 mm
  sketch grip_plan on xz(plug_t / 2 - 1.5 mm) {{ grips = repeat(polygon([[gw, -gw + gt], [gt, 0], [gw, gw - gt]]) + polygon([[-gw, -gw + gt], [-gt, 0], [-gw, gw - gt]]), at: [[0, -3 mm], [0, -8 mm]]) }}
  grips = extrude(grip_plan, plug_t - 1 mm, down: true)
  sketch neck_plan on xz(10 mm) {{ neck = rect(cable_d + 2.6 mm, 40 mm, center: [0, foot - 20 mm + 1 mm]) }}
  neck = cut(neck_plan, depth: 10 mm + cable_d / 2 + 1.3 mm)
  // Two springs that rub on the walls, so that the plug stays where the last phone left it
  let toe = 11.1 mm + press
  sketch spring_plan on xy(low) {{
    spring = polygon([[hx - 0.3 mm, yb], [hx + 1.7 mm, yb], [toe, -1.4 mm], [toe - 0.6 mm, -2.8 mm], [toe - 1.1 mm, -2.6 mm], [hx + 0.85 mm, yb - 2 mm], [hx - 0.3 mm, yb - 2 mm]])
    twin = polygon([[-hx + 0.3 mm, yb], [-hx - 1.7 mm, yb], [-toe, -1.4 mm], [-toe + 0.6 mm, -2.8 mm], [-toe + 1.1 mm, -2.6 mm], [-hx - 0.85 mm, yb - 2 mm], [-hx + 0.3 mm, yb - 2 mm]])
  }}
  springs = extrude(spring_plan, 4 mm)
  frame pin = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 0, 1])
  frame plug = place(origin: [0, 0, {Q} mm], z: [0, -1, 0], x: [0, 0, 1])
  frame print_bed = place(origin: [0, 0, low], z: [0, 0, -1])
}}
""")
import math as M2
# ---- a foot of printed roots, for a tree with nothing bought but chargers and cables
for rnd in (1,0):
    N='round' if rnd else 'block'
    sp=re.sub(r'\bH\b','height',SP); spb=re.sub(r'\bH\b','height',SPB); cnt,a0=(5,-90) if rnd else (4,45)
    if rnd: body=f"""  // A low dome with the first joint on top
  sketch skin on xz {{
    half = path([10 mm, 0], line([10 mm, height + 21 mm]), {sp}, line([25 mm, height]), spline([[34 mm, height - 1.2 mm], [42 mm, height - 4 mm], [47.8 mm, height - 7.4 mm], [edge, height - 12.6 mm]], smooth: both), line([edge, 1.5 mm]), line([edge - 1.5 mm, 0]))
  }}
  body = revolve(skin, axis: y)
"""
    else: body=f"""  // A low stepped block with the first joint on top. Its corners are cut at 45 degrees to take the roots
  sketch block_plan on xy {{ block = rect(88 mm, 88 mm) & turn(rect(2 * edge, 2 * edge), 45 deg) }}
  block = extrude(block_plan, height - 9 mm)
  crisp = chamfer(edges(block.top, block.sides), 1.2 mm)
  sketch step_plan on xy(height - 10 mm) {{ step = rect(56 mm, 56 mm, corner: 1 mm) }}
  step = extrude(step_plan, 10 mm)
  step_edge = chamfer(edges(step.top, step.sides), 0.8 mm)
  sketch spigot_half on xz {{ half = path([10 mm, height - 2 mm], line([10 mm, height + 21 mm]), {spb}, line([ring.root_r, height - 2 mm])) }}
  spigot = revolve(spigot_half, axis: y)
  sketch relief_plan on xy(height) {{ relief = circle(r: 21.5 mm) - circle(r: ring.root_r) }}
  relief = cut(relief_plan, depth: 0.4 mm)
  sketch bore_plan on xy(height + 21 mm) {{ bore = circle(r: 10 mm) }}
  bore = cut(bore_plan, depth: height + 22 mm)
"""
    w(f'{N}_hub.part',f"""partdown 3
part "{'Round' if rnd else 'Blocky'} root hub" {{
{HEAD}{mk(6,65)}
  param height = 34 mm in 32..44 mm "Hub height"
  param fit = 0.2 mm in 0.1..0.4 mm "Gap round the roots' tongues"
  let edge = 50 mm
{body}{keys('height')}
  // why: the roots push up when the tree stands, so their slots are open below and closed on top
  sketch slot_plan on xy(20.5 mm) {{ slots = spin(turn(polygon([[52 mm, -5.5 mm - fit], [46 mm, -5.5 mm - fit], [42 mm, -9.5 mm - fit], [37 mm - fit, -9.5 mm - fit], [37 mm - fit, 9.5 mm + fit], [42 mm, 9.5 mm + fit], [46 mm, 5.5 mm + fit], [52 mm, 5.5 mm + fit]]), {a0} deg), count: {cnt}, step: {360//cnt} deg) }}
  slots = cut(slot_plan, depth: 22 mm)
  // A notch in each slot for the root's click nose
  sketch notch_plan on {{NOTCH}} {{ notch = polygon([[37.5 mm, 6 mm], [35.9 mm, 7.6 mm], [35.9 mm, 10.2 mm], [37.5 mm, 10.2 mm]]) }}
  one_notch = cut(notch_plan, depth: 19 mm)
  root_notches = spin(one_notch, count: {cnt}, about: z)

  // Cables come down the middle and leave by a trench to the back
  sketch well_half on xz {{ well = path([0, -1 mm], line([16 mm, -1 mm]), line([16 mm, 10 mm]), line([10 mm, 16 mm]), line([0, 16 mm])) }}
  well = cut(well_half, axis: y)
  sketch trench_plan on xz {{ trench = rect(17 mm, 22 mm, corner: 2 mm) }}
  trench = cut(trench_plan, depth: edge + 1 mm)
  // Two tabs make the cables weave, so a tug at the back stops here
  sketch tab_plan on xy {{
    tab_a = rect(11 mm, 5 mm, center: [-4 mm, 24 mm])
    tab_b = rect(11 mm, 5 mm, center: [4 mm, 40 mm])
  }}
  tabs = extrude(tab_plan, 2.4 mm)

  // It hangs 1 mm clear of the desk, so that only the roots touch it
  frame base_floor = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame seat = place(origin: [0, 0, height], z: [0, 0, 1], x: [1, 0, 0])
  let turn_a = {a0} deg
  frame root_seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [cos(turn_a), sin(turn_a), 0])
  frame root_seats = spin(root_seat, count: {cnt}, about: z)
  frame print_bed = place(origin: [0, 0, 0], z: [0, 0, -1])
}}
""".replace('{NOTCH}',f'place(origin: [{9.5*M2.sin(M2.radians(a0)):.4f} mm, {-9.5*M2.cos(M2.radians(a0)):.4f} mm, 0], z: [{M2.sin(M2.radians(a0)):.6f}, {-M2.cos(M2.radians(a0)):.6f}, 0], x: [{M2.cos(M2.radians(a0)):.6f}, {M2.sin(M2.radians(a0)):.6f}, 0])'))
    if rnd: arm="""  sketch plan on xy {
    arm = path([44 mm, -11 mm], line([51 mm, -11 mm]), spline([[72 mm, -7 mm], [98 mm, -9 mm], [124 mm, -5 mm], [reach - 6 mm, 5 mm]], smooth: start), arc([reach - 11 mm, 17 mm], center: [reach - 8.5 mm, 11 mm], way: ccw), spline([[120 mm, 11 mm], [96 mm, 8 mm], [72 mm, 9.6 mm], [51 mm, 11 mm]], smooth: end), line([44 mm, 11 mm]))
  }
  arm = extrude(plan, 24 mm)
  // It runs down to the tip like a root
  sketch crest_side on xz(40 mm) { above = path([40 mm, 21.5 mm], line([50 mm, 21.5 mm]), spline([[64 mm, 19 mm], [84 mm, 13.4 mm], [112 mm, 9.6 mm], [reach + 2 mm, 7 mm]], smooth: start), line([reach + 2 mm, 40 mm]), line([40 mm, 40 mm])) }
  crest = cut(crest_side, depth: 80 mm)
  soft = fillet(edges(crest, arm.sides), 3 mm)
"""
    else: arm="""  sketch plan on xy { arm = polygon([[44 mm, -11 mm], [92 mm, -11 mm], [reach - 8 mm, -8 mm], [reach, 0], [reach - 8 mm, 8 mm], [92 mm, 11 mm], [44 mm, 11 mm]]) }
  arm = extrude(plan, 24 mm)
  // It steps down to the tip at 45 degrees
  sketch crest_side on xz(40 mm) { above = polygon([[40 mm, 21.5 mm], [66 mm, 21.5 mm], [73 mm, 14.5 mm], [106 mm, 14.5 mm], [112.5 mm, 8 mm], [reach + 2 mm, 8 mm], [reach + 2 mm, 40 mm], [40 mm, 40 mm]]) }
  crest = cut(crest_side, depth: 80 mm)
  soft = chamfer(edges(crest, arm.sides), 1.2 mm)
"""
    w(f'{N}_root.part',f"""partdown 3
part "{'Round' if rnd else 'Blocky'} root" {{
{mk(4,40)}
  param reach = {150 if rnd else 160} mm in 130..{190 if rnd else 200} mm "How far the tip stands from the trunk"
{arm}  sketch end_plan on xy(12 mm) {{ behind = {'circle(r: 50.3 mm)' if rnd else 'rect(30 mm, 60 mm, center: [35.3 mm, 0])'} }}
  behind = cut(end_plan, depth: 30 mm, both: true)
  // Tongue that slides up into the hub
  sketch tongue_plan on xy {{ tongue = polygon([[52 mm, -5.5 mm], [46 mm, -5.5 mm], [42 mm, -9.5 mm], [37 mm, -9.5 mm], [37 mm, 9.5 mm], [42 mm, 9.5 mm], [46 mm, 5.5 mm], [52 mm, 5.5 mm]]) }}
  tongue = extrude(tongue_plan, 21.5 mm)
  // A click nose on a springy strip, so that the roots stay on when the tree is lifted
  sketch nose_plan on xz {{ nose = polygon([[37.5 mm, 7.8 mm], [37 mm, 7.8 mm], [36.4 mm, 8.6 mm], [36.4 mm, 10 mm], [37 mm, 10.7 mm], [37.5 mm, 10.7 mm]]) }}
  nose = extrude(nose_plan, 17 mm, both: true)
  sketch slit_plan on xz {{ slit = rect(1.2 mm, 15 mm, center: [39.2 mm, 9.5 mm], corner: 0.5 mm) }}
  slit = cut(slit_plan)
  frame hub = place(origin: [0, 0, 1 mm], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [95 mm, 0, 0], z: [0, 0, -1])
}}
""")
for r_ in (1,0):
    for k_ in PHONES: holder(r_,1,k_)
    for k_ in PODS: holder(r_,0,k_)

w('usb_c_plug.part','''partdown 3
part "USB-C plug" {
  // rough: the cable's own plug, at the largest size that Apple's guidelines allow
  material "Polycarbonate"
  color "#ffffff"
  bought
  designation "USB-C charge cable, 2 m"
  param plug_w = 12.35 mm in 7..12.5 mm "Plug body width"
  param plug_t = 6.5 mm in 4..7 mm "Plug body thickness"
  param plug_len = 18 mm in 12..18 mm "Plug body length"
  param cable_d = 4 mm in 3..4.6 mm "Charge cable"
  param rise = 0 mm in 0..2 mm "Plug body above the shelf, as much as the case is thick"
  let foot = rise - plug_len
  sketch body_plan on xy(foot) { body = rect(plug_w, plug_t, corner: 3 mm) }
  body = extrude(body_plan, plug_len)
  sketch tip_plan on xy(rise) { tip = rect(8.25 mm, 2.4 mm, corner: 1.15 mm) }
  tip = extrude(tip_plan, 6.65 mm)
  sketch neck_plan on xy(foot) { neck = circle(d: cable_d + 0.6 mm) }
  neck = extrude(neck_plan, 6 mm, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, -1, 0], x: [0, 0, 1])
}
''')

# ==================== assemblies
PR='''  param ipad_turn = 90 deg in -180..180 deg "iPad ledge: 90 is behind, -90 in front"
  param phone_turn = 0 deg in -180..180 deg "iPhone level turn, 30 deg clicks"
  param twin_turn = 0 deg in -180..180 deg "AirPods and Watch level turn, 30 deg clicks"
'''
def turn(a): return f'offset_a: place(origin: [0, 0, 0], z: [0, 0, 1], x: [cos({a}), sin({a}), 0])'
def base(N,nf): return f'''  use base = part("{N}_base.part")
  use ballast = part("{N}_ballast.part")
  use feet = part("rubber_foot.part", copies: {nf})
  use ipad = part("{N}_ipad.part")
  use phone_module = part("{N}_module.part", height: 75 mm)
  use twin = part("{N}_twin.part", height: 120 mm)
''','''
  // One-piece base, filled with shot, on rubber feet
  frame floor = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame desk = place(origin: [0, 0, 2 mm], z: [0, 0, 1], x: [1, 0, 0])
  joint stand = fixed(desk, base.floor, same_way: true)
  joint fill = fixed(base.floor, ballast.floor, same_way: true)
  joint stick_on = fixed(base.foot_seats, feet.glue)
'''
def chargers(L): return '\n  // Apple\'s own chargers, pushed into their seats\n'+''.join(f'  joint seat_{b} = fixed({b}.charger, {b}_charger.back, same_way: true)\n  fit grip_{b} = pressed({b}, {b}_charger, by: 0.15 mm)\n' for b in L)
def press(L): return '\n  // The springs are drawn unbent, so each nose sinks a little into the crest it presses on\n'+''.join(f'  fit press_{i} = pressed({a}, {b}, by: 0.7 mm)\n' for i,(a,b) in enumerate(L))
for N,nf,title in (('round',7,'Round tree'),('block',4,'Blocky tree')):
    a,b=base(N,nf)
    w(N+'_tree.asm',f'''partdown 3
assembly "{title}" {{
{PR}
{a}  use cap = part("{N}_cap.part")
  use phone = part("{N}_magsafe.part")
  use airpods = part("{N}_magsafe.part", mirror: yz)
  use watch = part("{N}_watch.part")
  use phone_charger = part("magsafe_charger.part")
  use airpods_charger = part("magsafe_charger.part")
  use watch_charger = part("watch_charger.part")
{b}
  // Trunk: every module pushes down onto the one below, turns 12 degrees and locks
  joint click_1 = fixed(base.seat, ipad.foot_seat, same_way: true, {turn('ipad_turn')})
  joint click_2 = fixed(ipad.seat, phone_module.foot, same_way: true, {turn('phone_turn - ipad_turn')})
  joint click_3 = fixed(phone_module.seat, twin.foot, same_way: true, {turn('twin_turn - phone_turn')})
  joint click_4 = fixed(twin.seat, cap.foot, same_way: true)

  // Branches click down into their sockets
  joint hang_phone = fixed(phone_module.branch, phone.root, same_way: true)
  joint hang_airpods = fixed(twin.branch_b, airpods.root, same_way: true)
  joint hang_watch = fixed(twin.branch, watch.root, same_way: true)
{chargers(('phone','airpods','watch'))}{press([('ipad','base'),('phone_module','ipad'),('twin','phone_module'),('cap','twin')])}}}
''')
a,b=base('round',7)
w('reshaped_tree.asm',f'''partdown 3
assembly "Round tree, reshaped" {{
{a}  use bough = part("round_bough.part", mirror: yz)
  use bend = part("round_bend.part")
  use side = part("round_module.part", height: 75 mm)
  use cap = part("top_fir.part")
  use side_cap = part("round_cap.part")
  use phone = part("round_magsafe.part")
  use airpods = part("round_magsafe.part", mirror: yz)
  use watch = part("round_watch.part")
  use phone_charger = part("magsafe_charger.part")
  use airpods_charger = part("magsafe_charger.part")
  use watch_charger = part("watch_charger.part")
{b}
  joint click_1 = fixed(base.seat, ipad.foot_seat, same_way: true, {turn('90 deg')})
  joint click_2 = fixed(ipad.seat, twin.foot, same_way: true, {turn('-90 deg')})
  // The bend leans the trunk to the right
  joint click_3 = fixed(twin.seat, bend.foot_seat, same_way: true)
  joint click_4 = fixed(bend.seat, phone_module.foot, same_way: true)
  joint click_5 = fixed(phone_module.seat, cap.foot, same_way: true)
  // The bough takes a branch's place on the left and grows a second trunk
  joint hang_bough = fixed(twin.branch_b, bough.root, same_way: true)
  joint click_6 = fixed(bough.seat, side.foot, same_way: true)
  joint click_7 = fixed(side.seat, side_cap.foot, same_way: true)

  joint hang_phone = fixed(twin.branch, phone.root, same_way: true)
  joint hang_watch = fixed(phone_module.branch, watch.root, same_way: true)
  joint hang_airpods = fixed(side.branch, airpods.root, same_way: true)
{chargers(('phone','airpods','watch'))}{press([('ipad','base'),('twin','ipad'),('bend','twin'),('phone_module','bend'),('cap','phone_module'),('side','bough'),('side_cap','side')])}}}
''')
RI=lambda d: ''
PLUGS=lambda L: ''.join(f"""  use {d}_plug = part("usb_c_plug.part"{RI(d)})
""" for d in L)
SPR='  // The two springs of the rocker are drawn unpressed\n  fit rub = pressed(rocker, phone, by: 0.6 mm)\n'
PJ=lambda L: SPR*('phone' in L)+''.join(f"""{"  joint hold_rocker = fixed(phone.ears, rocker.pin, same_way: true)" + chr(10) if d=='phone' else ''}  joint plug_{d} = fixed({'rocker' if d=='phone' else d}.plug, {d}_plug.seat, same_way: true)
  fit grip_{d} = pressed({'rocker' if d=='phone' else d}, {d}_plug, by: 0.15 mm)
""" for d in L)
a,b=base('round',7)
a,b=base('round',7)
a=re.sub(r'  use (phone_module|twin) = .*\n','',a)
w('plug_tree.asm',f'''partdown 3
assembly "Round tree with plugs" {{
{a}  use phone_level = part("round_module.part", height: 75 mm)
  use watch_level = part("round_module.part", height: 75 mm)
  use airpods_level = part("round_module.part", height: 75 mm)
  use cap = part("round_cap.part")
  use phone = part("round_iphone_any.part")
  // The plug rides in a rocker that follows the phone
  use rocker = part("plug_rocker.part")
  use airpods = part("round_airpods_pro_3.part", mirror: yz)
  use watch = part("round_watch.part", mirror: yz)
  use watch_charger = part("watch_charger.part")
{PLUGS(('phone','airpods'))}{b}
  joint click_1 = fixed(base.seat, ipad.foot_seat, same_way: true, {turn('90 deg')})
  // why: a phone in this cup leans back, so its level is turned forward by one click, clear of the iPad. The other two
  // levels turn a click each way as well, so that nothing hangs over the phone
  joint click_2 = fixed(ipad.seat, phone_level.foot, same_way: true, {turn('-120 deg')})
  joint click_3 = fixed(phone_level.seat, watch_level.foot, same_way: true, {turn('240 deg')})
  joint click_4 = fixed(watch_level.seat, airpods_level.foot, same_way: true, {turn('-60 deg')})
  joint click_5 = fixed(airpods_level.seat, cap.foot, same_way: true, {turn('-150 deg')})

  // The cups use the same sockets as the MagSafe branches
  joint hang_phone = fixed(phone_level.branch, phone.root, same_way: true)
  joint hang_airpods = fixed(airpods_level.branch, airpods.root, same_way: true)
  joint hang_watch = fixed(watch_level.branch, watch.root, same_way: true)
{PJ(('phone','airpods'))}  joint seat_watch = fixed(watch.charger, watch_charger.back, same_way: true)
  fit grip_watch = pressed(watch, watch_charger, by: 0.15 mm)
{press([('ipad','base'),('phone_level','ipad'),('watch_level','phone_level'),('airpods_level','watch_level'),('cap','airpods_level')])}}}
''')
w('plug_tree_block.asm',f'''partdown 3
assembly "Short blocky tree with plugs" {{
  use base = part("block_base.part")
  use ballast = part("block_ballast.part")
  use feet = part("rubber_foot.part", copies: 4)
  use twin = part("block_twin.part", height: 120 mm)
  // why: a little narrower, so that the largest iPhones pass beside it
  use cap = part("block_cap.part", width: 80 mm)
  use phone = part("block_iphone_any.part")
  // The plug rides in a rocker that follows the phone
  use rocker = part("plug_rocker.part")
  use airpods = part("block_airpods_pro_3.part", mirror: yz)
{PLUGS(('phone','airpods'))}{b}
  joint click_1 = fixed(base.seat, twin.foot, same_way: true)
  joint click_2 = fixed(twin.seat, cap.foot, same_way: true)
  joint hang_phone = fixed(twin.branch, phone.root, same_way: true)
  joint hang_airpods = fixed(twin.branch_b, airpods.root, same_way: true)
{PJ(('phone','airpods'))}{press([('twin','base'),('cap','twin')])}}}
''')
for N,cnt,title in (('round',5,'Round tree on roots'),('block',4,'Blocky tree on roots')):
    w(f'{N}_root_tree.asm',f"""partdown 3
assembly "{title}" {{
  // Nothing bought but the chargers: no weight, no rubber feet, no tape
  use hub = part("{N}_hub.part")
  use roots = part("{N}_root.part", copies: {cnt})
  use twin = part("{N}_twin.part", height: 120 mm)
  use cap = part("{N}_cap.part"{'' if N=='round' else ', width: 80 mm'})
  use phone = part("{N}_magsafe.part")
  use airpods = part("{N}_magsafe.part", mirror: yz)
  use phone_charger = part("magsafe_charger.part")
  use airpods_charger = part("magsafe_charger.part")
  frame floor = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  // why: only the roots touch the desk, so it cannot rock on the hub
  frame lifted = place(origin: [0, 0, 1 mm], z: [0, 0, 1], x: [1, 0, 0])
  joint stand = fixed(lifted, hub.base_floor, same_way: true)
  joint root_clicks = fixed(hub.root_seats, roots.hub, same_way: true)
  joint click_1 = fixed(hub.seat, twin.foot, same_way: true)
  joint click_2 = fixed(twin.seat, cap.foot, same_way: true)
  joint hang_phone = fixed(twin.branch, phone.root, same_way: true)
  joint hang_airpods = fixed(twin.branch_b, airpods.root, same_way: true)
{chargers(('phone','airpods'))}{press([('twin','hub'),('cap','twin')])}}}
""")
names=[l.split('param ')[1].split(':')[0].split(' ')[0] for l in PR.strip().split('\n')]
args=', '.join(f'{n}: {n}' for n in names)
# the rest of the range, standing as printed in a small block of its own: four rows of round cups, then four of blocky ones
L=[(1,k) for k in PHONES]+[(0,k) for k in PODS if k!='pro_3']; PITCH=126
use=pl=''
for r_,(N,y0_) in enumerate((('round',-215),('block',45))):
    for i_,(p_,k_) in enumerate(L):
        b_=f"{N}_{'iphone' if p_ else 'airpods'}_{k_}"; x_=(i_%3-1)*PITCH+(-76 if p_ else 76); y_=y0_+(i_//3)*50
        use+=f'  use {b_} = part("{b_}.part"{"" if p_ else ", mirror: yz"})\n'
        pl+=f'  frame at_{b_} = place(origin: [{x_:g} mm, {y_} mm, 0.6 mm], z: [0, 0, 1], x: [{1 if p_ else -1}, 0, 0])\n  joint stand_{b_} = fixed(at_{b_}, {b_}.root, same_way: true)\n'
w('other_cups.asm',f'''partdown 3
assembly "Cups for the other models" {{
  // One cup for each body, in both styles, standing as they print. The trees wear the iPhone 17 and AirPods Pro 3 cups
  // why: the AirPods cups are mirrored, since they hang on the left of the tree and the iPhone on the right
{use}
  frame floor = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
{pl}}}
''')
w('main.asm',f'''partdown 3
assembly "Apple device trees" {{
  param apart = 300 mm in 260..400 mm "Distance between the two trees"
  param reshaped_at = 520 mm in 450..700 mm "Where the reshaped tree stands"
{PR}
  use round = assembly("round_tree.asm", {args})
  use blocky = assembly("block_tree.asm", {args})
  // The round tree again, with a bend and a bough to show how the pieces change its shape
  use reshaped = assembly("reshaped_tree.asm")
  // Other tops for the same joint, standing beside the trees
  use tops = assembly("other_tops.asm")
  // The same trees with holders for ordinary cables in place of the MagSafe branches
  use plugs = assembly("plug_tree.asm")
  use short = assembly("plug_tree_block.asm")
  // A fitted cup for every other iPhone and AirPods, in a block of their own beside the tops
  use cups = assembly("other_cups.asm")
  // Trees that stand on printed roots, with nothing bought but the chargers
  use rooted = assembly("round_root_tree.asm")
  use rooted_blocky = assembly("block_root_tree.asm")
  frame roots_a = place(origin: [-apart / 2 - 1010 mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame roots_b = place(origin: [-apart / 2 - 1390 mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  joint place_rooted = fixed(roots_a, rooted.floor, same_way: true)
  joint place_rooted_blocky = fixed(roots_b, rooted_blocky.floor, same_way: true)
  use stopper = part("fill_stopper.part")
  frame by_roots = place(origin: [-apart / 2 - 1200 mm, -90 mm, 0], z: [0, 0, 1], x: [1, 0, 0])
  joint place_stopper = fixed(by_roots, stopper.floor, same_way: true)
  frame far_left = place(origin: [-apart / 2 - 330 mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame farthest = place(origin: [-apart / 2 - 640 mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame left = place(origin: [-apart / 2, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame right = place(origin: [apart / 2, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame far_right = place(origin: [reshaped_at, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame beside = place(origin: [reshaped_at + 240 mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  joint place_tops = fixed(beside, tops.floor, same_way: true)
  joint place_plugs = fixed(far_left, plugs.floor, same_way: true)
  frame beyond = place(origin: [reshaped_at + 720 mm, 60 mm, 0], z: [0, 0, 1], x: [1, 0, 0])
  joint place_cups = fixed(beyond, cups.floor, same_way: true)
  joint place_short = fixed(farthest, short.floor, same_way: true)
  joint place_round = fixed(left, round.floor, same_way: true)
  joint place_blocky = fixed(right, blocky.floor, same_way: true)
  joint place_reshaped = fixed(far_right, reshaped.floor, same_way: true)
}}
''')

T=[('pen_cup',0,55),('hooks',115,55),('stand',230,55),('fir',57,-55),('step_fir',172,-55)]
w('other_tops.asm','partdown 3\nassembly "Other tops" {\n'+''.join(f'  use {n} = part("top_{n}.part")\n' for n,x,y in T)+'  frame floor = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n'+''.join(f'  frame spot_{n} = place(origin: [{x} mm, {y} mm, 0], z: [0, 0, 1], x: [1, 0, 0])\n  joint stand_{n} = fixed(spot_{n}, {n}.foot, same_way: true)\n' for n,x,y in T)+'}\n')
