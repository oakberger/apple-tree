// The manual that comes with a tree: line drawings of the visitor's own pieces, with arrows and very few words.
// draw() makes one picture. book() puts the whole manual together as a page that opens, and prints, on its own.
const Manual = (() => {
  const M = THREE.Matrix4,
    V = (x, y, z) => new THREE.Vector3(x, y, z),
    RAD = Math.PI / 180;
  const INK = '#14181d',
    HOT = '#c93c0a',
    NEW = '#ffd0ae',
    LOOK = {
      body: '#ffffff',
      top: '#ffffff',
      '#f1eee6': '#ffffff',
      '#dcdee1': '#d5dade',
      '#3d4249': '#c3cad0',
      '#0e1013': '#59636e',
      '#17191d': '#59636e',
      '#aab0b8': '#dfe3e7',
      '#2f343b': '#b4bcc4',
      line: INK,
      ink: 0.62,
    };
  // ---- small helpers to set up a scene
  const move = (x, y, z) => new M().makeTranslation(x, y, z),
    rot = (axis, deg) => new M()['makeRotation' + axis](deg * RAD);
  const scene = () => new THREE.Group();
  function put(g, list, m, tint, soft) {
    for (const q of list) {
      q.matrixAutoUpdate = false;
      q.matrix.copy(m || new M());
      if (tint && q.isMesh && (tint !== NEW || /^(body|top|#f1eee6)$/.test(q.userData.c))) q.userData.tint = tint;
      g.add(q);
    }
    return g;
  }
  function solid(geo, c) {
    // a plain shape from three.js, with normals as the painter wants them
    const g = geo.index ? geo : geo;
    if (!g.index) g.setIndex([...Array(g.attributes.position.count).keys()]);
    const n = g.attributes.normal.array,
      N = new Int8Array(n.length);
    for (let i = 0; i < n.length; i++) N[i] = Math.round(n[i] * 127);
    g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
    const q = new THREE.Mesh(g);
    q.userData.c = c;
    return q;
  }
  const tube = (P, r, c = '#4a535d') =>
    solid(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P.map(p => V(...p)), false, 'centripetal'), P.length * 10, r, 10, false), c);

  // ---- one picture
  // o: { w, h, c: [x, y, z] middle of the view, r: half its height in mm, yaw, pitch, top: look straight down, marks: [...] }
  function camera(o) {
    const k = new THREE.PerspectiveCamera(10, o.w / o.h, 50, 20000),
      d = o.r / Math.tan(5 * RAD),
      c = V(...o.c),
      y = (o.yaw ?? 25) * RAD,
      p = (o.pitch ?? 18) * RAD;
    if (o.top) {
      k.up.set(0, 1, 0);
      k.position.set(c.x, c.y, c.z + d);
    } else {
      k.up.set(0, 0, 1);
      k.position.set(c.x + d * Math.sin(y) * Math.cos(p), c.y - d * Math.cos(y) * Math.cos(p), c.z + d * Math.sin(p));
    }
    k.lookAt(c);
    k.updateMatrixWorld();
    k.updateProjectionMatrix();
    return k;
  }
  function draw(g, o) {
    const ss = o.ss || 2,
      k = camera(o),
      vp = new M().multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse),
      cv = document.createElement('canvas'),
      x = cv.getContext('2d'),
      u = o.h / 100;
    const big = Soft.draw(document.createElement('canvas'), g, vp.elements, {
      w: o.w * ss,
      h: o.h * ss,
      line: Math.max(1, Math.round(u * 0.17 * ss)),
      look: LOOK,
      soft: 0.34,
      outline: u * 0.24 * ss * (o.bold || 1),
      step: o.step || o.r * 0.012,
    });
    cv.width = o.w;
    cv.height = o.h;
    x.fillStyle = '#fff';
    x.fillRect(0, 0, o.w, o.h);
    x.imageSmoothingQuality = 'high';
    x.drawImage(big, 0, 0, o.w, o.h);
    const at = p => {
      const v = V(...p).project(k);
      return [((v.x + 1) / 2) * o.w, ((1 - v.y) / 2) * o.h];
    };
    for (const m of o.marks || []) MARK[m[0]](x, u * (o.big || 1), at, ...m.slice(1));
    return cv;
  }
  const halo = (x, u, f) => {
    x.lineJoin = x.lineCap = 'round';
    x.strokeStyle = '#fff';
    x.lineWidth = u * 1.5;
    f();
    x.stroke();
    x.fillStyle = HOT;
    f();
    x.fill();
  };
  function head(x, u, px, py, a, s = 1) {
    const L = 5.6 * u * s,
      B = 3.7 * u * s,
      c = Math.cos(a),
      n = Math.sin(a);
    x.moveTo(px, py);
    x.lineTo(px - L * c - B * n, py - L * n + B * c);
    x.lineTo(px - L * c + B * n, py - L * n - B * c);
    x.closePath();
  }
  function band(x, u, P, s = 1) {
    // an arrow along a line of points on the picture
    const n = P.length - 1,
      end = P[n],
      cut = 5 * u * s;
    let i = n,
      d = 0;
    while (i > 1 && d < cut) {
      d += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
      i--;
    }
    if (n === 1) i = 0;
    const a = Math.atan2(end[1] - P[i][1], end[0] - P[i][0]),
      Q = n === 1 ? [P[0], [end[0] - cut * Math.cos(a), end[1] - cut * Math.sin(a)]] : P.slice(0, i + 1);
    x.lineJoin = 'round';
    x.lineCap = 'butt';
    for (const [c, w] of [
      ['#fff', 4.1],
      [HOT, 2.5],
    ]) {
      if (c === '#fff') halo(x, u, () => (x.beginPath(), head(x, u, end[0], end[1], a, s)));
      x.strokeStyle = c;
      x.lineWidth = w * u * s;
      x.beginPath();
      Q.forEach((p, j) => (j ? x.lineTo(...p) : x.moveTo(...p)));
      x.stroke();
    }
    x.fillStyle = HOT;
    x.beginPath();
    head(x, u, end[0], end[1], a, s);
    x.fill();
  }
  const MARK = {
    // a straight arrow between two points of the scene
    arrow: (x, u, at, a, b, s) => band(x, u, [at(a), at(b)], s),
    path: (x, u, at, P, s) => band(x, u, P.map(at), s),
    // a turning arrow round an upright axis, from angle a to b in degrees. From above, falling angles are clockwise
    turn: (x, u, at, c, r, a, b, s) => {
      const P = [];
      for (let i = 0; i <= 40; i++) {
        const t = (a + ((b - a) * i) / 40) * RAD;
        P.push(at([c[0] + r * Math.cos(t), c[1] + r * Math.sin(t), c[2]]));
      }
      band(x, u, P, s);
    },
    text: (x, u, at, p, t, dx = 0, dy = 0, al = 'center', s = 1) => {
      const [X, Y] = at(p);
      x.font = `500 ${5 * u * s}px "IBM Plex Sans",system-ui,sans-serif`;
      x.textAlign = al;
      x.textBaseline = 'middle';
      x.lineJoin = 'round';
      x.strokeStyle = '#fff';
      x.lineWidth = 1.8 * u;
      x.strokeText(t, X + dx * u, Y + dy * u);
      x.fillStyle = INK;
      x.fillText(t, X + dx * u, Y + dy * u);
    },
    line: (x, u, at, a, b, c = INK, w = 0.45) => {
      x.strokeStyle = c;
      x.lineWidth = w * u;
      x.lineCap = 'round';
      x.beginPath();
      x.moveTo(...at(a));
      x.lineTo(...at(b));
      x.stroke();
    },
    // the height, as a dimension line with a tick at every joint, like the one in the 3D view
    ruler: (x, u, at, d, yaw, zs, label) => {
      const c = Math.cos(yaw * RAD),
        q = Math.sin(yaw * RAD),
        P = (k, z) => at([(-d + k) * c, (-d + k) * q, z]),
        top = zs[zs.length - 1];
      x.strokeStyle = HOT;
      x.lineWidth = u * 0.24;
      x.lineCap = 'butt';
      x.beginPath();
      x.moveTo(...P(0, zs[0]));
      x.lineTo(...P(0, top));
      zs.forEach((z, i) => {
        const t = i && i < zs.length - 1 ? 3.5 : 7;
        x.moveTo(...P(-t, z));
        x.lineTo(...P(t, z));
      });
      x.stroke();
      const mid = zs.slice(1).reduce((b, z, i) => (z - zs[i] > b[1] - b[0] ? [zs[i], z] : b), [0, 0]),
        [X, Y] = P(0, (mid[0] + mid[1]) / 2);
      x.font = `500 ${2.5 * u}px "IBM Plex Mono",ui-monospace,monospace`;
      x.textAlign = 'center';
      x.textBaseline = 'middle';
      const w = x.measureText(label).width + 2 * u;
      x.fillStyle = '#fff';
      x.fillRect(X - w / 2, Y - 2.1 * u, w, 4.2 * u);
      x.fillStyle = HOT;
      x.fillText(label, X, Y);
    },
    ring: (x, u, at, p, r) => {
      const [X, Y] = at(p);
      for (const [c, w] of [
        ['#fff', 2.2],
        [HOT, 1.1],
      ]) {
        x.strokeStyle = c;
        x.lineWidth = w * u;
        x.beginPath();
        x.arc(X, Y, r * u, 0, 7);
        x.stroke();
      }
    },
    // right or wrong, in the corner of the picture
    ok: (x, u, at, good) => {
      const X = 9 * u,
        Y = 9 * u;
      x.fillStyle = good ? INK : HOT;
      x.beginPath();
      x.arc(X, Y, 6 * u, 0, 7);
      x.fill();
      x.strokeStyle = '#fff';
      x.lineWidth = 1.6 * u;
      x.lineCap = x.lineJoin = 'round';
      x.beginPath();
      if (good) {
        x.moveTo(X - 2.7 * u, Y + 0.2 * u);
        x.lineTo(X - 0.7 * u, Y + 2.3 * u);
        x.lineTo(X + 2.9 * u, Y - 2.2 * u);
      } else {
        x.moveTo(X - 2.2 * u, Y - 2.2 * u);
        x.lineTo(X + 2.2 * u, Y + 2.2 * u);
        x.moveTo(X + 2.2 * u, Y - 2.2 * u);
        x.lineTo(X - 2.2 * u, Y + 2.2 * u);
      }
      x.stroke();
    },
  };

  // ---- the pictures that depend on the tree
  const W = 760,
    H = 640,
    CORD = HOT,
    CORD2 = '#4a535d';
  const isCharger = c => c === '#dcdee1' || c === '#ffffff';
  const HOLD = ['iphone_magsafe', 'airpods_magsafe', 'watch', 'iphone_cable', 'iphone_fit', 'airpods_cable'];
  async function artist(p) {
    const T = Stage.tools,
      s = p.s.style,
      K = await T.kit(s),
      at = T.at,
      roots = p.s.base === 'roots',
      Z = [T.FOOT[s][roots ? 'roots' : 'big']],
      get = (name, f) => T.meshes(K, s, name).filter(q => !f || f(q));
    const zi = Z[0];
    if (p.s.ipad) Z[0] += 36;
    p.levels.forEach((v, i) => (Z[i + 1] = Z[i] + v.h));
    const reach = roots ? 158 : 92;
    const seat = (v, l, i) => at(Z[i] + v.h - 30, v.turn, l);
    const foot = g => {
      if (roots) {
        put(g, get('hub'), at(1));
        const k = s === 'round' ? 5 : 4,
          a0 = s === 'round' ? -90 : 45;
        for (let i = 0; i < k; i++) put(g, get('root'), at(0, a0 + (i * 360) / k));
      } else put(g, get('base'));
      return g;
    };
    const sides = v => [
      [v.right, false],
      [v.left, true],
    ].filter(x => x[0] && x[0].kind !== 'spare');
    const hang = (g, v, i, tint, up = 0, dev) => {
      for (const [h, l] of sides(v)) {
        const m = move(0, 0, up).multiply(seat(v, l, i));
        if (h.kind === 'side') {
          put(g, get('bough'), m, tint);
          put(g, get(h.device.top), move(0, 0, up ? 46 : 0).multiply(m.clone().multiply(at(66, 0, l, 74))), tint);
        } else {
          put(g, get(h.look), m, tint);
          if (dev) put(g, get(h.look + ':dev'), m);
        }
      }
    };
    const level = (g, v, i, m, tint) => put(g, get(v.piece.replace(/^(round|blocky)-/, '')), m || at(Z[i], v.spin), tint);
    const pad = (g, m, tint) => put(g, get('ipad-level'), m || at(zi, 90), tint);
    // the tree as it stands with n levels on
    const stand = n => {
      const g = foot(scene());
      if (p.s.ipad && n >= 0) pad(g);
      for (let i = 0; i < n; i++) {
        level(g, p.levels[i], i);
        hang(g, p.levels[i], i);
      }
      return g;
    };
    const N = p.levels.length,
      topZ = Z[N];
    const crown = (g, up, turn, tint, bendUp) => {
      if (p.shape === 'bend') {
        const c = Math.cos(Math.PI / 9),
          q = Math.sin(Math.PI / 9),
          k = new M().set(c, 0, q, 30 * q, 0, 1, 0, 0, -q, 0, c, 38 + 30 * c, 0, 0, 0, 1);
        put(g, get('bend'), at(topZ + (bendUp || 0), p.L.bend + (bendUp ? 12 : 0)), bendUp ? tint : null);
        if (bendUp) return;
        put(g, get(Plan.dish(p.s)), at(topZ, p.L.bend).multiply(k).multiply(at(up, turn)), tint);
      } else put(g, get(p.top), at(topZ + up, turn), tint);
    };
    const yaw = v => 22 + v.turn * 0.5;
    // a view that takes in everything from z a to b, and x to the sides
    const span = (a, b, side = 0) => ({ c: [0, 0, (a + b) / 2], r: Math.max(((b - a) / 2) * 1.04, side / 1.19) });
    const F = {};
    F.cover = () => {
      const g = stand(N);
      p.levels.forEach((v, i) => {
        for (const [h, l] of sides(v)) if (h.kind !== 'side') put(g, get(h.look + ':dev'), seat(v, l, i));
      });
      crown(g, 0, 0);
      const a = p.lean * RAD;
      if (p.s.ipad) put(g, get('ipad:dev'), new M().makeTranslation(0, 99 - 5.1 * Math.cos(a), zi + 8).multiply(new M().makeRotationX(a)));
      const w = 1300,
        h = 1240,
        z1 = Math.max(p.tall, 200, ...p.levels.flatMap((v, i) => sides(v).map(([h]) => Z[i + 1] - 30 + ({ iphone_cable: 192, iphone_magsafe: 100, airpods_cable: 90, watch: 82 }[h.kind] || 0))));
      const d = reach > 100 ? 176 : 156;
      return draw(g, {
        w,
        h,
        c: [0, 0, z1 / 2 - 6],
        r: Math.max(z1 * 0.56 + 14, (d + 14) / 1.048),
        yaw: 24,
        pitch: 13,
        bold: 0.62,
        marks: [['ruler', d, 24, [...new Set([0, zi, ...Z, topZ, p.tall].map(Math.round))].sort((a, b) => a - b), `${Math.round(p.tall)} mm`]],
      });
    };
    F.ipad = [
      () => {
        const g = stand(-1);
        pad(g, at(zi + 56, 102), NEW);
        return draw(g, { w: W, h: H, ...span(zi - 72, zi + 122, 118), yaw: 205, pitch: 22, marks: [['arrow', [-52, 0, zi + 108], [-52, 0, zi + 52]], ['turn', [0, 0, zi + 64], 34, 130, 30]] });
      },
      () => {
        const g = stand(0),
          m = at(zi, 90);
        put(g, [tube([[0, 3, 4], [0, 2, 24], [3, 0, 32], [12, 0, 33.8], [24, 0, 33.6], [36, 0, 26], [54, 0, 16.4], [72, 0, 14.4], [80, 0, 13.6], [84, -6, 10.6], [84, -24, 10.2], [84, -50, 10.2], [86, -62, 12], [92, -74, 26], [96, -80, 52], [96, -78, 74]], 2, CORD)], m);
        return draw(g, { w: W, h: H, ...span(zi - 72, zi + 96, 118), yaw: 205, pitch: 34, marks: [['arrow', [0, 8, zi + 98], [0, 0, zi + 58]]] });
      },
      () => plan(0),
    ];
    // Straight down on it, the way you stand in front of it: which way each new piece points
    const plan = n => {
      const g = stand(n < 0 ? N : n - 1),
        r = reach > 100 ? 186 : 166,
        zc = n < 0 ? topZ : n ? Z[n] : zi + 20,
        marks = [];
      if (n > 0) {
        level(g, p.levels[n - 1], n - 1, null, NEW);
        hang(g, p.levels[n - 1], n - 1, NEW);
      } else if (n === 0) pad(g, null, NEW);
      else put(g, get('bend'), at(topZ, p.L.bend), NEW);
      for (let a = 0; a < 360; a += 30) {
        const c = Math.cos(a * RAD),
          q = Math.sin(a * RAD);
        if (a !== 90 && a !== 270) marks.push(['line', [c * r * 0.86, q * r * 0.86, zc], [c * r * 0.92, q * r * 0.92, zc], '#8d959e', 0.7]);
      }
      marks.push(['text', [0, r * 0.89, zc], 'Back', 0, 0, 'center', 1.25], ['text', [0, -r * 0.89, zc], 'You', 0, 0, 'center', 1.25]);
      if (n < 0) marks.push(['arrow', [0, 0, zc], [78 * Math.cos(p.L.bend * RAD), 78 * Math.sin(p.L.bend * RAD), zc]]);
      return draw(g, { w: 560, h: 560, c: [0, 0, zc], r, top: true, marks });
    };
    // Set down on two books, seen from behind, so that the cables can come out below
    F.books = () => {
      const g = stand(-1),
        w = roots ? 78 : 58,
        a = roots ? 34 : 26,
        box = (x, z, h) => put(g, [solid(new THREE.BoxGeometry(w, roots ? 210 : 200, h), z ? '#dfe3e7' : '#ffffff')], move(x, 0, -h / 2 - 0.5));
      for (const k of [-1, 1]) box(k * (a + w / 2), 1, 34);
      put(g, [tube([[2, 0, 6], [2, 10, -1], [1, 30, -8], [0, 70, -22], [-6, 116, -30], [-20, 150, -33]], 2, CORD)]);
      const e = roots ? 128 : 96;
      return draw(g, { w: W, h: H, ...span(-78, zi + (roots ? 96 : 50), roots ? 178 : 132), yaw: 205, pitch: 14, marks: [['text', [-6, e, -44], 'Back', 0, 5]] });
    };
    F.level = i => {
      const v = p.levels[i],
        z0 = Z[i],
        z1 = Z[i + 1],
        up = 54,
        out = [];
      out.push([
        'on',
        () => {
          const g = stand(i);
          level(g, v, i, at(z0 + up, v.spin + 12), NEW);
          const y = yaw(v) * RAD,
            e = [-52 * Math.cos(y), -52 * Math.sin(y)],
            f = -90 + yaw(v);
          return draw(g, { w: W, h: H, ...span(z0 - 62, z1 + up + 26, 118), yaw: yaw(v), pitch: 18, marks: [['arrow', [e[0], e[1], z0 + up + 58], [e[0], e[1], z0 + 6]], ['turn', [0, 0, z0 + up + v.h * 0.42], 30, f + 62, f - 62]] });
        },
      ]);
      const S = sides(v);
      if (S.length)
        out.push([
          'hang',
          () => {
            const g = stand(i),
              L = 74,
              marks = [],
              cable = S.some(x => x[0].kind !== 'side');
            level(g, v, i);
            hang(g, v, i, NEW, L);
            let hi = z1 + L + 40,
              lo = z1 - 58;
            S.forEach(([h, l], j) => {
              const m = seat(v, l, i),
                P = (x, y, z) => V(x, y, z).applyMatrix4(m).toArray(),
                o = j ? -2.4 : 2.4;
              marks.push(['arrow', P(30, -4, L - 5), P(30, -4, 33)]);
              if (h.kind === 'side') {
                hi = z1 + L + 60 + 46 + 60;
                marks.push(['arrow', P(116, 0, L + 118), P(116, 0, L + 78)]);
              }
              else {
                put(g, [tube([[39, 7, L + 24], [38.6, 8, L + 34], [34, 8, L + 44], [20, 4, L + 42], [6, o, L + 26], [2, o, L + 6], [1, o, 52], [1, o, 20]], 1.8, j ? CORD2 : CORD)], m);
                const low = { watch: 26, iphone_cable: -8, airpods_cable: -8 }[h.kind] ?? (s === 'round' ? -14 : -18);
                marks.push(['text', P(h.kind === 'watch' ? 92 : 98, 0, L + low), Plan.label(h.device), 0, 4]);
                lo = Math.min(lo, z1 - 30 + L + low - 22);
                hi = Math.max(hi, z1 - 30 + L + (h.kind === 'iphone_cable' ? 92 : 78));
              }
            });
            for (const [q, l] of [
              [v.right, false],
              [v.left, true],
            ])
              if (q && q.kind === 'spare') marks.push(['text', V(38, 0, 12).applyMatrix4(seat(v, l, i)).toArray(), 'stays empty', l ? -3 : 3, 0, l ? 'right' : 'left']);
            return draw(g, { w: W, h: H, ...span(lo, hi, 146), yaw: yaw(v), pitch: 18, marks });
          },
        ]);
      out.push(['plan', () => plan(i + 1)]);
      return out;
    };
    F.bend = () => {
      const g = stand(N);
      crown(g, 0, 0, NEW, 54);
      return draw(g, { w: W, h: H, ...span(topZ - 62, topZ + 150, 118), yaw: 22, pitch: 18, marks: [['arrow', [-50, -18, topZ + 110], [-50, -18, topZ + 56]], ['turn', [0, 0, topZ + 60], 30, 0, -124]] });
    };
    F.bendPlan = () => plan(-1);
    F.top = () => {
      const g = stand(N),
        b = p.shape === 'bend',
        wire = p.top === 'top-charging-stand',
        tall = 95,
        z = topZ + (b ? 66 : 0);
      crown(g, 54, 12, NEW);
      const c = Math.cos(Math.PI / 9),
        q = Math.sin(Math.PI / 9),
        k = b ? at(topZ, p.L.bend).multiply(new M().set(c, 0, q, 30 * q, 0, 1, 0, 0, -q, 0, c, 38 + 30 * c, 0, 0, 0, 1)) : at(topZ),
        f = -68 - (b ? p.L.bend : 0),
        P = (a, d, h) => V(d * Math.cos(a * RAD), d * Math.sin(a * RAD), h).applyMatrix4(k).toArray(),
        arc = [];
      for (let a = 62; a >= -62; a -= 4) arc.push(P(f + a, 32, 62));
      if (wire) put(g, [tube([[0, 0, topZ - 20], [0, 0, topZ + 30], [1, 0, topZ + 62], [0, 0, topZ + 90]], 2, CORD)]);
      return draw(g, { w: W, h: H, ...span(z - 62, z + 54 + tall, 118), yaw: 22, pitch: 18, marks: [['arrow', P(f - 90, 58, 114), P(f - 90, 58, 60)], ['path', arc]] });
    };
    // ---- using it
    const one = (kind, f) => {
      for (let i = 0; i < N; i++) for (const [h, l] of sides(p.levels[i])) if (f(h.kind)) return { v: p.levels[i], i, h, l };
      return null;
    };
    const turnTo = o => (o.l ? o.v.turn + 62 : o.v.turn - 62) * 1;
    const using = (o, off, marks, view) => {
      const g = stand(o.i);
      level(g, o.v, o.i);
      for (const [h, l] of sides(o.v)) {
        const m = seat(o.v, l, o.i);
        if (h.kind === 'side') continue;
        put(g, get(h.look), m);
        if (h === o.h) put(g, get(h.look + ':dev'), m.clone().multiply(off), NEW);
      }
      const z = Z[o.i + 1],
        m = seat(o.v, o.l, o.i),
        P = (...q) => V(...q).applyMatrix4(m).toArray();
      const y = view.yaw ?? turnTo(o),
        f = span(z + view.lo, z + view.hi, 0),
        d = view.side || 0;
      f.c = [d * Math.cos(y * RAD), d * Math.sin(y * RAD), f.c[2]];
      return draw(g, { w: W, h: H, ...f, yaw: y, pitch: view.pitch || 20, marks: marks(P, z) });
    };
    const mag = one('', k => /magsafe|watch/.test(k)),
      phone = one('', k => /magsafe/.test(k)) || mag,
      wire = one('', k => /_cable/.test(k)),
      any = p.levels.flatMap((v, i) => sides(v).map(([h, l]) => ({ v, i, h, l }))).find(o => o.h.kind === 'iphone_cable' && o.h.device.cup === 'any');
    const grip = (o, z) => {
      if (p.one) return [];
      const y = turnTo(o) * RAD,
        k = o.l ? 1 : -1,
        a = d => [k * d * Math.cos(y), k * d * Math.sin(y), z - 58];
      return [
        ['arrow', a(64), a(25)],
        ['text', a(50), 'hold', 0, 6],
      ];
    };
    if (phone) F.pull = () => using(phone, move(0, -44, 0), (P, z) => [['arrow', P(90, -66, 30), P(90, -112, 30)], ...grip(phone, z)], { lo: -112, hi: 104, side: phone.l ? -34 : 34 });
    if (wire) F.lift = () => using(wire, move(0, 0, 62), (P, z) => [['arrow', P(wire.h.kind === 'iphone_cable' ? 140 : 126, 0, 70), P(wire.h.kind === 'iphone_cable' ? 140 : 126, 0, 150)], ...grip(wire, z)], { lo: -112, hi: wire.h.kind === 'iphone_cable' ? 232 : 150, side: wire.l ? -14 : 14 });
    if (any) F.first = () => using(any, move(0, 14, 56), P => [['arrow', P(144, 0, 150), P(144, 0, 82)], ['ring', P(89.5, -13.8, 51), 5]], { lo: -46, hi: 150, side: any.l ? -56 : 56, yaw: any.v.turn + (any.l ? 14 : -14), pitch: 24 });
    if (!roots)
      F.carry = () => {
        const g = stand(N);
        crown(g, 0, 0);
        const r = 104;
        return draw(g, { w: W, h: H, ...span(-40, Math.max(230, p.tall + 6), 140), yaw: 22, pitch: 12, marks: [['arrow', [-r, -30, -26], [-r + 26, -8, 14], 1.2], ['arrow', [r, 30, -26], [r - 26, 8, 14], 1.2]] });
      };
    // ---- one piece on its own, for the parts list
    F.piece = id => {
      const q = id.replace(/^(round|blocky)-/, ''),
        l = /-left$/.test(id);
      if (id === 'click-tester') return 'tester';
      if (id === 'base-stopper') return 'stopper';
      if (/^plug-rocker/.test(id)) return 'rocker';
      const name = K[q]
        ? q
        : K[id]
          ? id
          : q === 'root-hub'
            ? 'hub'
            : /^bough/.test(q)
              ? 'bough'
              : /^magsafe/.test(q)
                ? 'iphone_magsafe'
                : /^watch/.test(q)
                  ? 'watch'
                  : /^iphone/.test(q)
                    ? /any-model/.test(q)
                      ? 'iphone_cable'
                      : 'iphone_fit'
                    : /^airpods/.test(q)
                      ? 'airpods_cable'
                      : null;
      if (!name) return null;
      const list = HOLD.includes(name) ? get(name).slice(0, 2) : get(name),
        g = put(scene(), list, at(0, 0, l)),
        b = new THREE.Box3();
      for (const m of g.children)
        if (m.isMesh) {
          m.geometry.computeBoundingBox();
          b.union(m.geometry.boundingBox.clone().applyMatrix4(m.matrix));
        }
      const c = b.getCenter(V(0, 0, 0)),
        d = b.getSize(V(0, 0, 0));
      return draw(g, { w: 360, h: 320, c: c.toArray(), r: Math.max(d.z * 0.56 + d.y * 0.16, (d.x * 0.5 + d.y * 0.2) * 0.95) + 2, yaw: name === 'hub' || name === 'base' ? 25 : 22, pitch: 20, bold: 1.3 });
    };
    return F;
  }

  // ---- the booklet
  const esc = t => String(t).replace(/[&<>"]/g, c => '&#' + c.charCodeAt() + ';'),
    many = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight'],
    short = t => {
      const q = t.replace(/^(Round|Blocky) /, '').replace(/ for ([^/,]+)( \/ [^,]+)+/, ' for $1');
      return /^i[A-Z]/.test(q) ? q : q[0].toUpperCase() + q.slice(1);
    };
  // A caption of one sentence carries no full stop
  const cap1 = t => (/[.?!] /.test(t) ? t : t.replace(/\.$/, '')),
    SANS = '"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif',
    MONO = '"IBM Plex Mono",ui-monospace,Menlo,Consolas,monospace';
  const dim = (w, label, shape) =>
    `<svg viewBox="0 0 200 150" role="img" aria-label="${label} across"><g fill="none" stroke="${INK}" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">${shape}</g><g stroke="${HOT}" stroke-width="1.6" fill="${HOT}"><path d="M${100 - w / 2} 128v-10M${100 + w / 2} 128v-10M${100 - w / 2} 123h${w}"/></g><text x="100" y="145" text-anchor="middle" font-size="13" font-weight="500" font-family='${MONO}' fill="${HOT}">${label}</text></svg>`;
  const DIMS = {
    magsafe: dim(92, '55.9 mm', `<circle cx="100" cy="58" r="46" fill="#fff"/><circle cx="100" cy="58" r="42" fill="#d5dade" stroke-width=".8"/><path d="M146 54h40v8h-40" fill="#fff"/>`),
    watch: dim(60, '28 mm', `<circle cx="100" cy="66" r="30" fill="#fff"/><circle cx="100" cy="66" r="26" fill="#d5dade" stroke-width=".8"/><path d="M130 62h50v8h-50" fill="#fff"/>`),
    plug: dim(58, 'width', `<path d="M82 14h36v26h-36z" fill="#d5dade"/><path d="M74 40h52q3 0 3 3v50q0 6-6 6h-46q-6 0-6-6v-50q0-3 3-3z" fill="#fff"/><path d="M92 99v14M108 99v14"/>`),
  };
  const ICON = (() => {
    const i = t => `<svg viewBox="0 0 64 64" aria-hidden="true"><g fill="#fff" stroke="${INK}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">${t}</g></svg>`,
      cable = '<path d="M18 40c-14 0-14-26 4-26h22c16 0 16 26 0 26H28" fill="none"/>',
      bag = '<path d="M16 22c-6 12-6 26 0 34h32c6-8 6-22 0-34zM20 22l-4-12h32l-4 12z"/>';
    return {
      'magsafe-charger': i('<circle cx="26" cy="26" r="20"/><circle cx="26" cy="26" r="16" fill="#d5dade" stroke-width="1"/><path d="M42 38c14 10 14 18 4 20" fill="none"/>'),
      'watch-charger': i('<circle cx="26" cy="26" r="13"/><circle cx="26" cy="26" r="10" fill="#d5dade" stroke-width="1"/><path d="M36 34c18 10 18 22 4 24" fill="none"/>'),
      'usb-c-cable': i(cable + '<path d="M8 36h12v8H8zM28 36h12v8H28z"/>'),
      'lightning-cable': i(cable + '<path d="M8 36h12v8H8zM28 36h12v8H28z"/>'),
      'usb-c-adapter': i('<path d="M14 18h36v36H14zM24 18V8M40 18V8"/><rect x="24" y="28" width="16" height="5" rx="2.5" fill="#59636e"/><rect x="24" y="40" width="16" height="5" rx="2.5" fill="#59636e"/>'),
      'steel-shot': i(bag + '<g fill="#59636e" stroke="none"><circle cx="26" cy="46" r="3"/><circle cx="34" cy="46" r="3"/><circle cx="42" cy="46" r="3"/><circle cx="30" cy="40" r="3"/><circle cx="38" cy="40" r="3"/></g>'),
      sand: i(bag + '<path d="M18 44c8-8 20-8 28 0" fill="none"/>'),
      'rubber-feet': i('<path d="M6 36v6a11 5 0 0 0 22 0v-6M34 24v6a11 5 0 0 0 22 0v-6"/><ellipse cx="17" cy="36" rx="11" ry="5"/><ellipse cx="45" cy="24" rx="11" ry="5"/>'),
      tools: i('<path d="M6 40h38a4 4 0 0 1 0 12H6zM16 26h40v14H16a7 7 0 0 1 0-14z"/><path d="M14 46h30M16 33h40" fill="none" stroke-width="1"/>'),
      tape: i('<circle cx="30" cy="32" r="22"/><circle cx="30" cy="32" r="11"/><path d="M30 54h28" fill="none"/>'),
    };
  })();
  // Which steps this tree needs, each with its pictures and as few words as it takes
  async function book(p, mine, version) {
    // the pictures carry words in the page's own type
    await Promise.all(['500 20px "IBM Plex Sans"', '500 20px "IBM Plex Mono"'].map(f => document.fonts.load(f))).catch(() => {});
    const s = p.s.style,
      F = await artist(p),
      any = p.s.devices.some(d => d.type === 'iphone' && d.how === 'cable' && d.cup === 'any'),
      kinds = p.levels.flatMap(v => [v.right, v.left]).filter(Boolean).map(h => h.kind),
      mags = kinds.filter(k => /magsafe/.test(k)).length,
      watches = kinds.filter(k => k === 'watch').length,
      cups = kinds.filter(k => /_cable/.test(k)).length,
      anys = p.s.devices.filter(d => d.type === 'iphone' && d.how === 'cable' && d.cup === 'any').length,
      named = Object.fromEntries(p.pieces.map(x => [x.id, x]));
    const pic = async f => {
      const c = typeof f === 'function' ? f() : f;
      await new Promise(r => setTimeout(r));
      return typeof c === 'string' ? still(c) : c && c.toDataURL('image/webp', 0.9);
    };
    const stills = {};
    const still = n =>
      (stills[n] =
        stills[n] ||
        fetch(`pics/manual/${n}.webp`)
          .then(r => {
            if (!r.ok) throw Error('missing');
            return r.blob();
          })
          .then(b => new Promise((ok, no) => Object.assign(new FileReader(), { onload: e => ok(e.target.result), onerror: no }).readAsDataURL(b))));
    for (const h of p.levels.flatMap(v => [v.right, v.left]))
      if (h && h.id && /-case-/.test(h.id)) named[h.id].called = `Cup for ${Plan.label(h.device)}${named[h.id].name.match(/, .*/)}`;
    const thumbs = {},
      thumb = id => (thumbs[id] = thumbs[id] || pic(() => F.piece(id)));
    let n = 0;
    const fig = async (f, text = '', alt = '', cap = cap1(text)) => `<figure><img src="${await pic(f)}" alt="${esc(alt || cap)}">${cap ? `<figcaption>${esc(cap)}</figcaption>` : ''}</figure>`;
    const part = async (id, k = 1, who) => `<li><img src="${await thumb(id)}" alt=""><span><i>${k}×</i> ${esc(named[id].called || short(named[id].name))}${who ? `<small>for ${esc(who)}</small>` : ''}</span></li>`;
    const step = async (title, figs, { parts = [], note = '', text = '', more = [], cols } = {}) => {
      const o = [],
        o2 = [];
      for (const f of figs) o.push(typeof f === 'string' ? f : await fig(...f));
      for (const f of more) o2.push(await fig(...f));
      const q = [];
      for (const x of parts) q.push(await part(...x));
      return `<section class="step"><header><span class="no">${++n}</span><h3>${esc(title)}</h3>${q.length ? `<ul class="parts">${q.join('')}</ul>` : ''}</header>${text ? `<p>${cap1(text)}</p>` : ''}<div class="figs n${cols || Math.min(4, o.length)}">${o.join('')}</div>${o2.length ? `<div class="figs n${o2.length}">${o2.join('')}</div>` : ''}${note ? `<p class="tip">${cap1(note)}</p>` : ''}</section>`;
    };
    const out = [];
    // ---- print
    const big = `${Math.round(p.grams / 10) * 10} g`,
      count = p.count;
    const why = {
      'magsafe-charger': 'The one with the 2 m cable.',
      'watch-charger': 'Its 1 m cable leaves about half a metre outside the tree.',
      'lightning-cable': '',
      tape: 'Only if something sits loose.',
    };
    const names = f => [...new Set(p.s.devices.filter(f).map(Plan.label))],
      light = d => d.type === 'airpods' && d.how === 'cable' && /Lightning|Pro 1/.test(d.model),
      usb = names(d => d.how === 'cable' && d.type !== 'watch' && !light(d)).concat(p.s.ipad ? ['iPad'] : [], p.top === 'top-charging-stand' ? ['the stand on top'] : []);
    why['usb-c-cable'] = `For ${usb.join(', ')}. ${p.cables > 5 ? 'Thin and soft, 4 mm or less: many share one trunk.' : 'A thin, soft one bends best.'}`;
    why['lightning-cable'] = `For ${names(light).join(', ')}.`;
    const need = p.buy.concat({ id: 'tools', n: '', name: p.s.base === 'roots' ? 'Two thick books' : 'Funnel, roll of packing tape, two thick books', note: p.s.base === 'roots' ? 'To build on.' : 'To fill the base and to build on.' });
    const cell = (k, v, c = '') => `<div${c ? ` class="${c}"` : ''}><dt>${k}</dt><dd>${v}</dd></div>`;
    const cover = `<section class="cover"><h1>Apple Tree</h1><p class="lead">${esc(mine)}</p><img src="${await pic(F.cover)}" alt="The finished tree, ${Math.round(p.tall)} mm tall"><dl class="plate">${cell('Style', s === 'round' ? 'Round' : 'Blocky')}${cell('Height', `${Math.round(p.tall)} mm`, 'hot')}${cell('PETG', big)}${cell('Pieces', count)}${cell('Files of', esc(version))}</dl><h3>Have ready</h3><ul class="need">${need.map(x => `<li>${ICON[x.id] || ''}<span>${x.n ? `<i>${x.n}×</i> ` : ''}${esc(x.name)}<small>${esc(cap1(why[x.id] ?? x.note))}</small></span></li>`).join('')}</ul></section>`;
    out.push('<h2>Print</h2>');
    out.push(
      await step(
        'Try the click',
        [
          ['click-1', 'Squeeze both buttons once. This frees the lock ring inside.'],
          ['click-2', 'Push on. If it doesn’t drop, turn it a little.'],
          ['click-3', 'Turn clockwise until it clicks.'],
        ],
        {
          more: [
          ['click-ok', 'Button sticks out: locked.'],
          ['click-no', 'Button flush: keep turning.'],
          ['open-1', 'To open, squeeze and turn back.'],
          ['open-2', 'Keep squeezing and lift.'],
          ],
          parts: [['click-tester', 2]],
          text: 'Print the two click testers before anything else. Every joint in the tree works like this one.',
          note: '<b>Too tight?</b> Set XY size compensation in your slicer to −0.05 mm. <b>Rattles?</b> Set it to +0.05 mm. Print the testers again, and use the setting that works for every piece.',
        },
      ),
    );
    const M_ = (k, cap) => `<figure>${DIMS[k]}<figcaption>${cap1(cap)}</figcaption></figure>`,
      sizes = [
        mags && M_('magsafe', 'MagSafe charger. Up to 56.2 mm goes in.'),
        watches && M_('watch', 'Watch charger. Up to 28.3 mm goes in. Do check this one: its size isn’t published.'),
        cups &&
          M_(
            'plug',
            any
              ? `Cable plug. There are five plug rockers. Print only the one nearest to your plug${cups > anys ? '. The other cups take up to 12.35 mm' : ''}.`
              : 'Cable plug. Up to 12.35 mm goes in.',
          ),
      ].filter(Boolean);
    if (sizes.length)
      out.push(
        await step(mags || watches ? (cups ? 'Measure chargers and plugs' : mags + watches > 1 ? 'Measure your chargers' : 'Measure your charger') : 'Measure your plug', sizes, {
          cols: 3,
          note: 'Smaller is fine, thin tape takes up the gap. If yours is larger, it won’t fit, so don’t print that holder.',
        }),
      );
    const extra = new Map(p.extra),
      spare = x => (!extra.has(x.id) ? '' : extra.get(x.id) >= x.n ? ' (spare)' : ` (${extra.get(x.id)} spare)`);
    const cells = [];
    for (const x of p.pieces) {
      if (x.id === 'click-tester') continue;
      if (/^plug-rocker/.test(x.id)) {
        if (x.id === 'plug-rocker-12-35mm')
          cells.push(`<li><img src="${await thumb(x.id)}" alt=""><i>${anys}×</i> Plug rocker, in your size<small>${x.walls} walls, ${x.infill}%</small></li>`);
        continue;
      }
      cells.push(`<li><img src="${await thumb(x.id)}" alt=""><i>${x.n}×</i> ${esc(x.called || short(x.name))}${spare(x)}<small>${x.walls} walls, ${x.infill}%${x.brim ? ', <b>brim</b>' : ''}</small></li>`);
    }
    out.push(
      `<section class="step"><header><span class="no">${++n}</span><h3>Print the pieces</h3></header><p><b>PETG</b>, 0.4 mm nozzle, 0.2 mm layers, part fan on, <b>no supports</b>. Leave each piece the way it lies in its file.</p><ul class="grid${cells.length > 12 ? ' long' : ''}">${cells.join('')}</ul><p class="tip">Squeeze the two buttons once on every piece that has them, as in step 1. Scrape off any brim there first.</p></section>`,
    );
    // ---- prepare and stack
    out.push('<h2>Build</h2>');
    const roots = p.s.base === 'roots',
      books = p.cables ? [[F.books, 'Set it on two books with the cable trench at the back. Pull each cable out below as you build.']] : [];
    if (roots) out.push(await step('Roots', [['roots-' + s, `Upside down, push in all ${many[s === 'round' ? 5 : 4]} roots until they click.`], ...books], { parts: [[s + '-root-hub'], [s + '-root', s === 'round' ? 5 : 4]] }));
    else if (p.s.base === 'shot')
      out.push(
        await step('Base', [
          ['fill-shot-' + s, 'Stand it upside down in a roll of tape. Pour in the shot and shake it into every corner.'],
          ['feet-' + s, 'Press on the rubber feet. One of them closes the hole.'],
          ...books,
        ]),
      );
    else
      out.push(
        await step('Base', [
          ['fill-sand-' + s, 'Stand it upside down in a roll of tape. Pour in dry sand and shake it down.'],
          ['stopper-' + s, 'Press the stopper in until it is flush.'],
          ...books,
        ]),
      );
    const L_ = [
      'Plug first, through the hole from the front.',
      'Slide the cable into the slot, then press the charger in, white side out.',
      'Press the cable into the groove behind.',
    ];
    const row = k => L_.map((c, i) => [`${k}-${i + 1}-${s}`, c]);
    if (mags) out.push(await step(mags > 1 ? `MagSafe chargers, ${mags}×` : 'MagSafe charger', row('magsafe')));
    if (watches)
      out.push(
        await step(
          watches > 1 ? `Watch chargers, ${watches}×` : 'Watch charger',
          mags ? [['watch-3-' + s, 'The same again: plug through the hole, cable into the slot, charger in, white side out, cable into the groove behind.']] : row('watch'),
        ),
      );
    if (anys)
      out.push(
        await step(anys > 1 ? `iPhone cups, ${anys}×` : 'iPhone cup', [
          ['cup-1', 'Press the plug into the rocker, down onto its ledge.'],
          ['cup-2-' + s, 'From behind, slide the two ears into their slots with the cable pointing at you. Then swing the cable end in.'],
          ['cup-3-' + s, 'Press the cable into the groove.'],
        ]),
      );
    const fitted = cups - anys,
      k_ = p.s.devices.some(d => d.type === 'iphone' && d.how === 'cable' && d.cup !== 'any') ? 'fit' : 'air';
    if (fitted)
      out.push(
        await step(fitted > 1 ? `${anys ? 'Other cable cups' : 'Cable cups'}, ${fitted}×` : k_ === 'fit' ? 'iPhone cup' : 'AirPods cup', [
          [`${k_}-1-${s}`, 'Push the plug in from behind, down onto its ledge.'],
          [`${k_}-2-${s}`, 'Press the cable round the bend and into the groove.'],
        ]),
      );
    const wired = mags + watches + cups > 0;
    const checks = [];
    if (wired) checks.push(await fig('click-ok', 'Both buttons stick out.'), await fig('slot-ok-' + s, 'The cable lies in its slot, below the rim.'), await fig('slot-no-' + s, 'Otherwise the next piece won’t go on.'));
    out.push(
      `<section class="step check"><header><h3>Check at every level</h3></header>${wired ? `<div class="figs n3">${checks.join('')}</div>` : '<p>Both buttons stick out, as in step 1</p>'}<p class="tip">The round view in each step shows the tree from straight above. You are at the bottom and the cables leave at the back. New pieces are orange.</p></section>`,
    );
    if (p.s.ipad)
      out.push(
        await step('iPad level', [
          [F.ipad[0], 'Seen from behind. Push on and turn until it clicks.'],
          [F.ipad[1], 'Drop one end of the iPad cable down the trunk. The rest lies in the groove and along the ledge, behind the iPad, to the side where its port is. Leave about 400 mm free.'],
          [F.ipad[2], 'The ledge points straight back.'],
        ]),
      );
    const last = p.levels[p.levels.length - 1],
      crowned = !!last && [last.right, last.left].some(h => h && h.kind !== 'spare');
    let first = true,
      firstHang = true;
    for (let i = 0; i < p.levels.length; i++) {
      const v = p.levels[i],
        hs = [v.right, v.left].filter(h => h && h.kind !== 'spare'),
        parts = [[v.piece]],
        f = [];
      for (const h of hs) {
        if (h.id) parts.push([h.id, 1, h.kind === 'side' || /-case-/.test(h.id) ? undefined : Plan.label(h.device)]);
        if (h.kind === 'side') parts.push([h.device.top]);
      }
      const side = hs.some(h => h.kind === 'side'),
        hold = hs.some(h => h.kind !== 'side'),
        where = hs.map(h => `${h.kind === 'side' ? 'side branch' : Plan.label(h.device)} at ${Plan.clock(h.side === 'right' ? v.turn : v.turn + 180)} o’clock`).join(', ');
      for (const [k, d] of F.level(i))
        f.push(
          k === 'on'
            ? [d, first ? 'Push on and turn until it clicks.' : '', `Level ${i + 1} goes on`]
            : k === 'hang'
              ? [d, [hold && firstHang ? (hs.length > 1 ? 'Plugs down the trunk first. Then slide each holder in until it clicks.' : 'Plug down the trunk first. Then slide the holder in until it clicks.') : '', side ? 'Slide the side branch in, then click its top on.' : ''].filter(Boolean).join(' '), 'Slide in: ' + where]
              : [d, '', 'Seen from above: ' + (where || 'its socket can point anywhere')],
        );
      if (hold) firstHang = false;
      first = false;
      out.push(await step(`Level ${i + 1}`, f, { parts, cols: 3, note: hs.length ? '' : v.right || v.left ? 'The empty socket is your free spot for later.' : 'This one only adds height, so its socket stays empty.' }));
    }
    if (p.shape === 'bend') out.push(await step('Bend', [[F.bend, crowned ? 'It also locks the holders below it.' : ''], [F.bendPlan, 'It leans along the arrow.']], { parts: [[s + '-bend']] }));
    out.push(
      '<div class="pair">',
      await step('Top', [[F.top, (p.top === 'top-charging-stand' && p.shape !== 'bend' ? 'First drop one end of a USB-C cable down the trunk. The other end comes out through the stand. ' : '') + 'Click it on.' + (crowned && p.shape !== 'bend' ? ' It also locks the holders below it.' : '')]], { parts: [[p.top]] }),
    );
    if (p.cables)
      out.push(
        await step(p.cables > 1 ? 'Cables' : 'Cable', [
          [
            `under-${roots ? 'roots' : 'base'}${p.cables > 1 ? '' : '-one'}-${s}`,
            `Lift the tree off the books and tip it on its side. ${p.cables > 1 ? 'Weave the cables' : 'Weave the cable'} behind the ${roots ? 'two' : 'three'} tabs and out at the back${roots ? ', between the two roots' : ''}.`,
          ],
        ]),
      );
    out.push('</div>');
    // ---- use
    const use = [];
    const hold = p.one ? '' : ' Hold the trunk with your other hand, or the tree can tip.';
    if (F.first) use.push(await fig(F.first, 'The first time, set the iPhone against the front lip with its middle on the mark. Lower it until the plug finds the port, then lean it back. The plug stays there until you change phone or case.'));
    if (F.pull) use.push(await fig(F.pull, (mags ? 'Off the magnet: pull straight towards you.' : 'Watch: pull straight towards you.') + hold));
    if (F.lift) use.push(await fig(F.lift, 'Off a cable: lift straight up.' + hold));
    if (F.carry) use.push(await fig(F.carry, 'Carry it by the base, with both hands. The base is the heavy part.'));
    use.push(await fig('open-1', 'To swap or repair a piece, start at the top: squeeze, turn back, lift.' + (kinds.some(k => k !== 'spare') ? ' The holder below then slides out upwards.' : '') + (p.extra.length ? ' Your spares go on the same way.' : '')));
    out.push(`<h2>Use</h2><section class="step"><div class="figs n${use.length > 4 ? 3 : use.length}">${use.join('')}</div></section>`);
    return `${cover}${out.join('')}<footer>New design, not test printed yet. Sizes, strength and steadiness come from drawings and simulation. An independent project, not made by or linked to Apple. Files of ${esc(version)}.</footer>`;
  }
  // Hairlines, two weights, a 4 px grid. Orange only for what moves, what is new and what is measured.
  const CSS = `
.book{--line:#d9dde1;--soft:#59626c;font:400 16px/24px ${SANS};color:${INK};background:#fff;max-width:944px;margin:0 auto;padding:40px 32px 64px;-webkit-text-size-adjust:100%}
.book *{box-sizing:border-box}.book h1,.book h2,.book h3,.book p,.book dl,.book dd,.book figure,.book ul{margin:0;padding:0}.book h1,.book h2,.book h3,.book b{font-weight:500}
.book h1{font-size:56px;line-height:56px;letter-spacing:-.03em}.book h2{font-size:32px;line-height:40px;letter-spacing:-.02em;margin-top:80px;padding-top:16px;border-top:1px solid ${INK}}.book h3{font-size:20px;line-height:24px;flex:0 0 auto;max-width:100%}
.book small,.book .lead,.book footer{color:var(--soft)}.book small{display:block;font-size:14px;line-height:20px}.book i{font:400 14px/20px ${MONO};color:var(--soft)}
.book .lead{margin-top:8px;font-size:20px;line-height:28px}.book .cover>img{display:block;width:100%;max-width:720px;margin:16px auto}
.book .plate{display:grid;grid-template-columns:repeat(4,auto) 1.4fr;border:1px solid ${INK}}.book .plate div{padding:8px 16px}.book .plate div+div{border-left:1px solid var(--line)}.book dt{font-size:14px;line-height:20px;color:var(--soft)}.book dd{font:400 16px/24px ${MONO};white-space:nowrap}.book .plate .hot dd{color:${HOT}}
.book .cover h3{margin:40px 0 16px}.book ul{list-style:none}
.book .need{display:grid;grid-template-columns:repeat(2,1fr);gap:16px 32px}.book .need li{display:flex;gap:16px;align-items:flex-start}.book .need svg{flex:0 0 48px;height:48px}
.book .step{padding-top:40px}.book .step+.step{margin-top:40px;border-top:1px solid var(--line);padding-top:24px}.book header{display:flex;align-items:center;gap:16px;min-height:56px;margin-bottom:8px}.book .no{min-width:64px;font-size:56px;line-height:56px;letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.book .parts{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:4px 24px;margin-left:auto;font-size:14px;line-height:20px}.book .parts li{display:flex;align-items:center;gap:8px;max-width:216px}.book .parts img{width:56px;height:auto}
.book .figs{display:grid;gap:16px;margin-top:16px}.book .n1 figure{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:24px;align-items:center}.book .n2{grid-template-columns:repeat(2,1fr)}.book .n3{grid-template-columns:repeat(3,1fr)}.book .n4{grid-template-columns:repeat(4,1fr)}
.book figure{break-inside:avoid}.book figure img,.book figure svg{display:block;width:100%;height:auto;aspect-ratio:19/16;object-fit:contain}.book figcaption{font-size:14px;line-height:20px;margin-top:4px}.book .n1 figcaption{font-size:16px;line-height:24px;margin:0}
.book .tip{margin-top:16px;max-width:68ch;color:var(--soft)}.book .tip b{color:${INK}}
.book .grid{display:grid;grid-template-columns:repeat(4,1fr);gap:24px 16px;margin-top:24px;font-size:14px;line-height:20px}.book .grid img{display:block;width:100%;max-width:144px;margin-bottom:4px}.book .grid li,.book .need li{break-inside:avoid}
.book .check{margin-top:40px;padding:24px;border:1px solid ${INK}}.book .step.check+.step{border-top:0}.book .step+.step.check{padding-top:24px;border-top:1px solid ${INK}}.book .check header{min-height:0}
.book .pair{display:grid;grid-template-columns:1fr 1fr;gap:32px;margin-top:40px;border-top:1px solid var(--line)}.book .pair .step{margin:0;border:0;padding-top:24px}.book .pair .n1 figure{display:block}.book .pair .n1 figcaption{font-size:14px;line-height:20px;margin-top:4px}.book .pair>:only-child{grid-column:1}
.book footer{margin-top:64px;padding-top:16px;border-top:1px solid var(--line);font-size:14px;line-height:20px;max-width:none}
@media(max-width:640px){.book{padding:24px 16px 48px}.book h1{font-size:40px;line-height:44px}.book h2{margin-top:56px}.book .plate{grid-template-columns:repeat(2,1fr)}.book .plate div:nth-child(odd){border-left:0}.book .plate div:nth-child(n+3){border-top:1px solid var(--line)}.book .plate div:last-child{grid-column:1/-1}.book .no{min-width:0;font-size:40px;line-height:40px}.book header{flex-wrap:wrap}.book .parts{margin-left:0;width:100%;justify-content:flex-start}.book .n1 figure{grid-template-columns:1fr;gap:4px}.book .n2,.book .n3,.book .pair{grid-template-columns:1fr}.book .n4,.book .grid{grid-template-columns:repeat(2,1fr)}.book .need{grid-template-columns:1fr}.book .check{padding:16px}}
@media print{@page{margin:14mm 12mm;@bottom-left{content:"Apple Tree";font:9pt ${SANS.replace(/"/g, "'")};color:#59626c}@bottom-right{content:counter(page) " / " counter(pages);font:9pt ${MONO.replace(/"/g, "'")};color:#59626c}}
.book{max-width:none;padding:0;font-size:10.5pt;line-height:15pt;print-color-adjust:exact;-webkit-print-color-adjust:exact}.book h2{break-before:page;break-after:avoid;margin-top:0}.book .cover{break-after:page}.book .cover+h2,.book h2:last-of-type{break-before:auto}.book h2:last-of-type{margin-top:10mm}.book .cover>img{max-width:124mm;margin:2mm auto}.book .cover h3{margin:6mm 0 3mm}.book .lead{font-size:13pt;line-height:18pt}
.book .step,.book .step+.step{break-inside:avoid;margin-top:5mm;padding-top:4mm}.book h2+.step{margin-top:0}.book .step:has(.long){break-inside:auto}.book header{break-after:avoid;min-height:0;margin-bottom:2mm}.book .no{min-width:14mm;font-size:34pt;line-height:34pt}.book .check,.book .step+.step.check{padding:4mm}
.book .figs{gap:4mm;margin-top:2mm}.book .n1 figure{grid-template-columns:84mm 1fr}.book .n2{grid-template-columns:repeat(2,72mm)}.book figure svg{aspect-ratio:auto;height:32mm}.book .pair{gap:8mm;margin-top:5mm;break-inside:avoid}.book .pair .step{margin:0;padding-top:4mm}.book .pair .n1 figure img{max-width:84mm}.book .n1 figcaption{font-size:10.5pt;line-height:15pt}
.book .grid{gap:3mm 4mm;margin-top:3mm}.book .grid img{max-width:30mm}.book .need{gap:3mm 6mm}.book .need svg{flex-basis:11mm;height:11mm}.book .parts img{width:12mm}.book .tip{margin-top:3mm}.book small,.book figcaption,.book .parts,.book .grid,.book footer,.book dt,.book i{font-size:9pt;line-height:12.5pt}.book dd{font-size:10.5pt}.book footer{margin-top:8mm}}`;
  // The downloaded manual opens without a connection, so it brings its type along
  const FACES = [
    ['IBM Plex Sans', 400, 'plex-sans-400'],
    ['IBM Plex Sans', 500, 'plex-sans-500'],
    ['IBM Plex Mono', 400, 'plex-mono-400'],
    ['IBM Plex Mono', 500, 'plex-mono-500'],
  ];
  const faces = () =>
    Promise.all(
      FACES.map(async ([f, w, n]) => {
        const r = await fetch(`fonts/${n}.woff2`);
        if (!r.ok) throw Error('font');
        const b = await r.blob(),
          u = await new Promise((ok, no) => Object.assign(new FileReader(), { onload: e => ok(e.target.result), onerror: no }).readAsDataURL(b));
        return `@font-face{font-family:"${f}";font-weight:${w};src:url(${u}) format("woff2")}`;
      }),
    ).then(
      x => x.join(''),
      () => '',
    );
  const file = async html =>
    `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Apple Tree manual</title><style>${await faces()}body{margin:0;background:#fff}${CSS}</style></head><body><main class="book">${html}</main></body></html>`;
  return { draw, scene, put, solid, tube, move, rot, V, INK, HOT, NEW, artist, book, file, CSS };
})();
