// The fixed drawings of the manual. Runs in the page, next to manual.js
window.bake = async (K0, only) => {
  const { draw, scene, put, solid, tube, move, rot, NEW } = Manual, T = Stage.tools, M = THREE.Matrix4;
  const dec = b => { const s = atob(b), u = new Uint8Array(s.length); for (let i = 0; i < u.length; i++) u[i] = s.charCodeAt(i); return u.buffer; };
  const cache = {};
  const get = name => {
    cache[name] = cache[name] || K0[name].map(x => {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(dec(x.p)), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(dec(x.n)), 3)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(dec(x.i)), 1));
      const e = new THREE.BufferGeometry(); e.setAttribute('position', new THREE.BufferAttribute(new Float32Array(dec(x.e)), 3)); return [g, x.c, e];
    });
    return cache[name].map(([g, c, e]) => { const m = new THREE.Mesh(g), l = new THREE.LineSegments(e); m.userData.c = l.userData.c = c; return [m, l]; });
  };
  const part = (n, ...idx) => (idx.length ? idx.map(i => get(n)[i]) : get(n)).flat();
  const mul = (...a) => a.reduce((p, q) => p.clone().multiply(q));
  // the same tester with its lock buttons pressed in
  const pressed = d => part('tester').map(q => {
    const g = q.geometry.clone(), p = g.attributes.position; p.array = new Float32Array(p.array);
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); if (Math.abs(x) < 4.7 && Math.abs(y) > 19.3 && z < 5.2) p.setY(i, y - Math.sign(y) * d); }
    const m = q.isMesh ? new THREE.Mesh(g) : new THREE.LineSegments(g); m.userData.c = q.userData.c; return m;
  });
  const out = {}, W = 760, H = 640, S = {};
  const Q = (name, f) => (S[name] = f);
  // ---- the click, shown on the two testers
  Q('click-1', () => { const g = scene(); put(g, part('tester'), rot('Z', 90)); return draw(g, { w: W, h: H, c: [0, 0, 23], r: 40, yaw: 18, pitch: 16, marks: [['arrow', [62, 0, 2.5], [27, 0, 2.5]], ['arrow', [-62, 0, 2.5], [-27, 0, 2.5]]] }); });
  Q('click-2', () => { const g = scene(); put(g, part('tester'), rot('Z', 90)); put(g, part('tester'), mul(move(0, 0, 66), rot('Z', 102)), NEW); return draw(g, { w: W, h: H, c: [0, 0, 58], r: 64, yaw: 18, pitch: 16, marks: [['arrow', [44, 0, 108], [44, 0, 62]]] }); });
  Q('click-3', () => { const g = scene(); put(g, part('tester'), rot('Z', 90)); put(g, part('tester'), mul(move(0, 0, 28), rot('Z', 96)), NEW); return draw(g, { w: W, h: H, c: [0, 0, 38], r: 48, yaw: 18, pitch: 24, marks: [['turn', [0, 0, 42], 33, -10, -140]] }); });
  const closeup = good => () => { const g = scene(); put(g, part('tester'), rot('Z', 90)); put(g, good ? part('tester') : pressed(1.15), mul(move(0, 0, 28), rot('Z', good ? 90 : 102)), NEW); const s = good ? 0 : 12 * Math.PI / 180, r = good ? 24.2 : 23; return draw(g, { w: W, h: H, c: [22, -3, 30], r: 13, yaw: 14, pitch: 14, step: .3, marks: [['ok', good]] }); };
  Q('click-ok', closeup(true)); Q('click-no', closeup(false));
  Q('open-1', () => { const g = scene(); put(g, part('tester'), rot('Z', 90)); put(g, part('tester'), mul(move(0, 0, 28), rot('Z', 90)), NEW); return draw(g, { w: W, h: H, c: [0, 0, 38], r: 48, yaw: 18, pitch: 24, marks: [['arrow', [62, 0, 30.5], [27, 0, 30.5]], ['arrow', [-62, 0, 30.5], [-27, 0, 30.5]], ['turn', [0, 0, 50], 33, -140, -10]] }); });
  Q('open-2', () => { const g = scene(); put(g, part('tester'), rot('Z', 90)); put(g, pressed(1.15), mul(move(0, 0, 66), rot('Z', 102)), NEW); return draw(g, { w: W, h: H, c: [0, 0, 58], r: 64, yaw: 18, pitch: 16, marks: [['arrow', [62, 0, 68.5], [27, 0, 68.5]], ['arrow', [-62, 0, 68.5], [-27, 0, 68.5]], ['arrow', [44, 0, 82], [44, 0, 124]]] }); });
  for (const s of ['round', 'blocky']) {
    const R = s === 'round', flip = (top) => mul(move(0, 0, top), rot('X', 180));
    // ---- the base, upside down on a roll of tape
    const TOP = R ? 114 : 102, a7 = 90 / 7 * Math.PI / 180, hole = R ? [76.5 * Math.cos(a7), -76.5 * Math.sin(a7)] : [76, -76];
    const roll = () => { const L = (r, z) => new THREE.Vector2(r, z); return solid(new THREE.LatheGeometry([L(38, 0), L(56, 0), L(56, 48), L(38, 48), L(38, 0)], 60), '#dfe3e7'); };
    const funnel = z => { const L = (r, h) => new THREE.Vector2(r, h); return mul(move(hole[0], hole[1], z), rot('X', 90)); };
    const upside = () => { const g = scene(); put(g, [roll()], rot('X', 90)); put(g, part(s + ':base'), flip(TOP)); return g; };
    const fill = c => () => { const g = upside(), L = (r, h) => new THREE.Vector2(r, h); put(g, [solid(new THREE.LatheGeometry([L(5, 0), L(5, 22), L(26, 46), L(27, 46), L(6, 21), L(6, 0), L(5, 0)], 40), '#dfe3e7')], funnel(TOP - 8));
      let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 26; i++) put(g, [solid(new THREE.SphereGeometry(c, 8, 6), '#59636e')], move(hole[0] + (rnd() - .5) * 14, hole[1] + (rnd() - .5) * 14, TOP + 42 + rnd() * 46));
      return draw(g, { w: W, h: H, c: [10, 0, 92], r: R ? 108 : 122, yaw: 34, pitch: 30, marks: [['arrow', [hole[0] - 36, hole[1], TOP + 84], [hole[0] - 36, hole[1], TOP + 40]]] }); };
    Q('fill-shot-' + s, fill(2.6)); Q('fill-sand-' + s, fill(1.5));
    Q('feet-' + s, () => { const g = upside(), P = R ? [...Array(7).keys()].map(k => [76.5 * Math.cos(Math.PI / 2 + k * 2 * Math.PI / 7), 76.5 * Math.sin(Math.PI / 2 + k * 2 * Math.PI / 7)]) : [[76, 76], [-76, 76], [-76, -76], [76, -76]];
      const disc = () => { const m = solid(new THREE.CylinderGeometry(9, 9, 3, 36), NEW); return m; }; for (const [x, y] of P) { const last = Math.hypot(x - hole[0], y + 0 - hole[1]) < 3; put(g, [disc()], mul(move(x, y, TOP + (last ? 38 : 1)), rot('X', 90))); }
      return draw(g, { w: W, h: H, c: [6, 0, 80], r: R ? 104 : 118, yaw: 34, pitch: 38, marks: [['arrow', [hole[0], hole[1], TOP + 33], [hole[0], hole[1], TOP + 5]]] }); });
    Q('stopper-' + s, () => { const g = upside(); put(g, part('stopper'), mul(move(hole[0], hole[1], TOP + 34), rot('X', 180)), NEW); return draw(g, { w: W, h: H, c: [6, 0, 80], r: R ? 104 : 118, yaw: 34, pitch: 38, marks: [['arrow', [hole[0], hole[1], TOP + 26], [hole[0], hole[1], TOP + 2]]] }); });
    Q('roots-' + s, () => { const g = scene(), n = R ? 5 : 4, a0 = R ? -90 : 45, h = s + ':root-hub'; put(g, part(h), flip(56)); const f = flip(57), marks = []; for (let i = 0; i < n; i++) { const a = a0 + i * 360 / n, up = i === (R ? 1 : 3) ? 48 : 0; put(g, part(s + ':root'), mul(move(0, 0, up), f, rot('Z', a)), NEW); if (up) { const t = -a * Math.PI / 180; marks.push(['arrow', [100 * Math.cos(t), 100 * Math.sin(t), 90], [100 * Math.cos(t), 100 * Math.sin(t), 56]]); } } return draw(g, { w: W, h: H, c: [0, 0, 56], r: 124, yaw: 20, pitch: 40, marks }); });
    // ---- cables under the foot
    const under = (n, tabs, H0, end, one) => () => { const g = scene(); put(g, part(n), flip(H0)); const marks = [];
      const wv = (o, c) => { const P = [[o, 0, 40], [o, 4, 16], [o + 1, 14, 7]]; tabs.forEach(([y, x]) => P.push([x * .75 + o * .6, y, 5.6])); P.push([o, end - 6, 5], [o * 2, end + 14, 3], [o * 4, end + 46, 2.2]); return tube(P.map(([x, y, z]) => [x, -y, H0 - z]), 1.9, c); };
      put(g, [wv(one ? 0 : -2.6, '#c93c0a')]); if (!one) put(g, [wv(2.6, '#4a535d')]); return draw(g, { w: W, h: H, c: [0, -end * .62, H0 - 4], r: R || 1 ? end * .72 : 60, yaw: 24, pitch: 52, step: .7, marks }); };
    Q('under-base-' + s, under(s + ':base', [[34, -4], [52, 4], [70, -4]], 91, 88)); Q('under-base-one-' + s, under(s + ':base', [[34, -4], [52, 4], [70, -4]], 91, 88, true));
    for (const one of [false, true]) S[`under-roots${one ? '-one' : ''}-${s}`] = () => { const n = R ? 5 : 4, a0 = R ? -90 : 45, g = scene(), H0 = 56; put(g, part(s + ':root-hub'), flip(H0)); for (let i = 0; i < n; i++) put(g, part(s + ':root'), mul(flip(H0 + 1), rot('Z', a0 + i * 360 / n)));
      const wv = (o, c) => { const P = [[o, 0, 36], [o, 4, 14], [o + 1, 12, 7], [-3 + o * .6, 24, 5.6], [3 + o * .6, 40, 5.6], [o, 48, 5], [o * 2, 64, 3], [o * 4, 104, 2.2]]; return tube(P.map(([x, y, z]) => [x, -y, H0 - z]), 1.9, c); }; put(g, [wv(one ? 0 : -2.6, '#c93c0a')]); if (!one) put(g, [wv(2.6, '#4a535d')]); return draw(g, { w: W, h: H, c: [0, -48, H0 - 4], r: 66, yaw: 20, pitch: 52, step: .7 }); };
    // ---- chargers in their holders
    const C = R ? { m: [90, 24], g: [[52, 20.2], [45, 21.4], [40.4, 24.4], [39, 28]], w: [94, 50], gw: [[72.6, 48.8], [57, 37], [44.4, 23.4], [39, 28]], sm: [54, 20.8] } : { m: [90, 19.6], g: [[55, 19.6], [47, 19.6], [39.6, 19.8], [39, 24], [39, 28]], w: [94, 50], gw: [[73, 50], [58, 49.6], [56, 46], [56, 30], [55, 20.5], [50, 19.4], [40, 19.8], [39, 23], [39, 28]], sm: [56, 19.6] };
    const plug = () => { const b = solid(new THREE.BoxGeometry(6.5, 20, 12), '#ffffff'), t = solid(new THREE.BoxGeometry(2.4, 7, 8.4), '#aab0b8'); return [b, t]; };
    const setPlug = (g, x, y, z) => { const [b, t] = plug(); put(g, [b], move(x, y, z)); put(g, [t], move(x, y + 13, z)); };
    for (const [k, ce, r0, rr] of [['magsafe', C.m, 1.7, 42], ['watch', C.w, 1.7, 32]]) {
      const [cx, cz] = ce, ex = k === 'watch' ? 14 : 27.8, dz = R ? (k === 'watch' ? .6 : 2.8) : 0, ym = k === 'watch' ? -1.5 : -2.8, n = s + ':' + k, groove = k === 'watch' ? C.gw : C.g;
      Q(`${k}-1-${s}`, () => { const g = scene(), d = 58; put(g, part(n, 0)); put(g, part(n, 1), move(0, -d, 0), NEW); put(g, [tube([[cx - ex + 1, -d + ym, cz - dz], [cx - ex - 8, -d + ym, cz - dz], [cx - ex - 12, -d + 8, cz - dz], [cx - 8, -14, cz], [cx, 4, cz], [cx, 30, cz], [cx, 44, cz]], r0)]); setPlug(g, cx, 54, cz); return draw(g, { w: W, h: H, c: [cx - 8, 6, cz - (k === 'watch' ? 12 : 1)], r: k === 'watch' ? 56 : 60, yaw: -52, pitch: 20, marks: [['arrow', [cx, 20, cz + 17], [cx, 62, cz + 17]]] }); });
      Q(`${k}-2-${s}`, () => { const g = scene(), q = k === 'watch' ? 9 : 17; put(g, part(n, 0)); put(g, part(n, 1), move(0, -16, 0), NEW); put(g, [tube([[cx - ex + 1, -16 + ym, cz - dz], [cx - ex - 5, -15 + ym, cz - dz], [cx - ex - 8, -4, cz - dz * 1.3], [cx - ex - 8.4, 5, cz - dz * 1.35], [cx - ex - 9, 20, cz - dz * 1.35 - 4], [cx - ex - 10, 34, cz - 22]], r0, '#c93c0a')]); return draw(g, { w: W, h: H, c: [cx - (k === 'watch' ? 26 : 22), -10, cz - (k === 'watch' ? 17 : 1)], r: k === 'watch' ? 44 : 46, yaw: -30, pitch: 18, marks: [['arrow', [cx - q, -62, cz], [cx - q, -20, cz]], ['arrow', [cx + q, -62, cz], [cx + q, -20, cz]]] }); });
      Q(`${k}-3-${s}`, () => { const g = scene(); put(g, part(n)); const P = [[cx - ex + 2, ym, cz - dz], [cx - ex - 3.5, ym + 1.2, cz - dz * 1.15], [cx - ex - 7, 3.6, cz - dz * 1.3]]; groove.forEach(([x, z]) => P.push([x, 6.3, z])); P.push([38.6, 8, 33], [38, 14, 40], [37, 24, 36], [36, 32, 22]); put(g, [tube(P, r0, '#c93c0a')]); return draw(g, { w: W, h: H, c: [cx - (k === 'watch' ? 29 : 25), 0, cz - (k === 'watch' ? 18 : 3)], r: k === 'watch' ? 44 : 46, yaw: 162, pitch: 14, step: .7 }); });
    }
    // ---- plugs in their cups
    const CB = { cup: 89.5, aircup: 80 };
    const cable = (cx, y0) => { const P = [[cx, y0, 30], [cx, y0, 23], [cx, y0 + 2, 17], [cx - 2, 0, 11], [cx - 7, 3, 7], [cx - 12, 4.2, 6.2]]; (cx > 85 ? [[70.5, 8.3], [60.5, 15.4]] : [[58.4, 10.8]]).concat([[48.4, 24.2], [44, 27], [40, 28]]).forEach(([x, z]) => P.push([x, 4.4, z])); P.push([38.4, 7, 32], [38, 13, 39], [37, 24, 35], [36, 32, 20]); return P; };
    Q('cup-2-' + s, () => { const g = scene(), n = s + ':cup'; put(g, part(n, 0)); const m = mul(move(89.5, 58, 36), rot('X', 40)); put(g, part('rocker'), m, NEW); const [b, t] = [solid(new THREE.BoxGeometry(12, 6.4, 18), '#ffffff'), solid(new THREE.BoxGeometry(8.4, 2.4, 7), '#aab0b8')]; put(g, [b], mul(m, move(0, 0, .2))); put(g, [t], mul(m, move(0, 0, 12.6))); const pt = (x, y, z) => new THREE.Vector3(x, y, z).applyMatrix4(m).toArray(); put(g, [tube([pt(0, 0, -8), pt(0, 0, -20), pt(-4, 2, -34), pt(-14, 6, -46)], 2)]); return draw(g, { w: W, h: H, c: [86, 24, 30], r: 60, yaw: 148, pitch: 16, step: .8, marks: [['arrow', [120, 60, 40], [120, 24, 40]], ['path', [...Array(24).keys()].map(i => { const t = (46 - i * 2.6) * Math.PI / 180; return [108, 58 + 40 * Math.sin(t), 36 - 40 * Math.cos(t)]; })]] }); });
    Q('cup-3-' + s, () => { const g = scene(), n = s + ':cup'; put(g, part(n)); put(g, [tube(cable(89.5, -5), 2, '#c93c0a')]); return draw(g, { w: W, h: H, c: [80, 0, 36], r: 50, yaw: 162, pitch: 6, step: .8 }); });
    Q('air-1-' + s, () => { const g = scene(), n = s + ':aircup'; put(g, part(n, 0)); const y = 46; put(g, part(n, 1), move(0, y, 0), NEW); put(g, [tube([[80, y - 4, 20], [80, y - 4, 10], [78, y, -2], [70, y + 6, -12]], 2)]); return draw(g, { w: W, h: H, c: [74, 14, 30], r: 46, yaw: 148, pitch: 16, step: .8, marks: [['arrow', [98, 56, 36], [98, 22, 36]]] }); });
    Q('air-2-' + s, () => { const g = scene(), n = s + ':aircup'; put(g, part(n)); put(g, [tube(cable(80, -4), 2, '#c93c0a')]); return draw(g, { w: W, h: H, c: [72, 0, 28], r: 42, yaw: 162, pitch: 6, step: .8 }); });
    Q('fit-1-' + s, () => { const g = scene(), n = s + ':fitcup'; put(g, part(n, 0)); const y = 46; put(g, part(n, 1), move(0, y, 0), NEW); put(g, [tube([[88, y - 5, 20], [88, y - 5, 10], [86, y, -2], [78, y + 6, -12]], 2)]); return draw(g, { w: W, h: H, c: [80, 14, 32], r: 49, yaw: 148, pitch: 16, step: .8, marks: [['arrow', [106, 56, 38], [106, 22, 38]]] }); });
    Q('fit-2-' + s, () => { const g = scene(), n = s + ':fitcup'; put(g, part(n)); put(g, [tube(cable(88, -5), 2, '#c93c0a')]); return draw(g, { w: W, h: H, c: [79, 0, 31], r: 46, yaw: 162, pitch: 6, step: .8 }); });
    // ---- the cable below the rim
    const slot = good => () => { const g = scene(), z = 75; put(g, part(s + ':single-level-75mm')); put(g, part(s + ':magsafe'), move(0, 0, 45), good ? 0 : 0); const P = good ? [[39, 6.3, 70], [39, 5, 72.2], [37.5, 1.5, 72.6], [34, 0, 72.6], [22, 0, 72.6], [12, 0, 72.4], [5, 0, 69], [1, 0, 60], [0, 0, 40]] : [[39, 6.3, 70], [39, 6, 76], [36, 3, 85], [28, 0, 91], [18, 0, 96], [10, 0, 102], [3, 0, 104], [0, 0, 98], [0, 0, 60]]; put(g, [tube(P, 1.7, '#c93c0a')]); return draw(g, { w: W, h: H, c: [16, 0, 82], r: 32, yaw: 40, pitch: 40, step: .7, marks: [['ok', good]] }); };
    Q('slot-ok-' + s, slot(true)); Q('slot-no-' + s, slot(false));
  }
  Q('cup-1', () => { const g = scene(); put(g, part('rocker'), new M()); const y = -34; const [b, t] = [solid(new THREE.BoxGeometry(12, 6.4, 18), '#ffffff'), solid(new THREE.BoxGeometry(8.4, 2.4, 7), '#aab0b8')]; put(g, [b], move(0, y, .2)); put(g, [t], move(0, y, 12.6)); put(g, [tube([[0, y, -8], [0, y, -18], [2, y, -26], [8, y, -34]], 2)]); b.userData.tint = NEW; return draw(g, { w: W, h: H, c: [0, -16, -2], r: 23, yaw: 38, pitch: 24, step: .5, marks: [['arrow', [15, -36, 2], [15, -12, 2]]] }); });
  Q('tester', () => { const g = scene(); put(g, part('tester'), rot('Z', 60)); return draw(g, { w: 360, h: 320, c: [0, 0, 24], r: 36, yaw: 25, pitch: 20 }); });
  Q('stopper', () => { const g = scene(); put(g, part('stopper')); return draw(g, { w: 360, h: 320, c: [0, 0, 2.4], r: 12, yaw: 25, pitch: 26, step: .3 }); });
  Q('rocker', () => { const g = scene(); put(g, part('rocker')); return draw(g, { w: 360, h: 320, c: [0, 0, -5], r: 15, yaw: 32, pitch: 22, step: .4 }); });
  for (const [n, f] of Object.entries(S)) if (!only || new RegExp(only).test(n)) { const c = f(); if (c) out[n] = c.toDataURL('image/png'); await new Promise(r => setTimeout(r)); }
  return out;
};
