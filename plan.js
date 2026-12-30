// Works out a tree from what the visitor picked: levels, pieces to print, things to buy, and the steps.
const Plan = (() => {
  const NAMES = { iphone: 'iPhone', airpods: 'AirPods', watch: 'Apple Watch' };
  const kindOf = d => (d.type === 'watch' ? 'watch' : d.type === 'spare' ? 'spare' : `${d.type}_${d.how}`);
  const caseId = c => String(c).replace('.', '-') + 'mm';
  const clock = deg => {
    const h = (((3 - Math.round(deg / 30)) % 12) + 12) % 12;
    return h === 0 ? 12 : h;
  };
  const foot = s => (s.base === 'roots' ? 'roots' : 'big');
  const count = (s, k) => s.devices.filter(d => kindOf(d) === k).length;
  const dish = s => (s.style === 'round' ? 'round-key-dish' : 'blocky-key-dish-narrow');
  const TOPN = {
    'round-key-dish': 'key dish',
    'blocky-key-dish-narrow': 'key dish',
    'top-pen-cup': 'pen cup',
    'top-hooks': 'twig hooks',
    'top-fir': 'fir tree',
    'top-stepped-fir': 'stepped fir',
    'top-charging-stand': 'plug-in stand',
  };
  const label = d =>
    d.type === 'watch'
      ? 'Apple Watch'
      : d.type === 'spare'
        ? 'a free spot'
        : d.type === 'side'
          ? `the side branch with the ${TOPN[d.top]}`
          : d.model;

  // ---- What fits where. The tables say, for every pair of pieces, height and turn, whether they keep clear of each other.
  const IDX = { iphone_magsafe: 0, iphone_cable: 1, airpods_magsafe: 2, airpods_cable: 3, watch: 4 },
    KN = ['iphone_magsafe', 'iphone_cable', 'airpods_magsafe', 'airpods_cable', 'watch'];
  const MODS = [
      ['single-level-75mm', 75, 1],
      ['double-level-75mm', 75, 2],
      ['single-level-120mm', 120, 1],
      ['double-level-120mm', 120, 2],
    ],
    TURN = [0, -30, 30, -60, 60];
  const HOLD = [13.7, 20, 5.5, 20, 9.2, 2, 2, 2, 2, 2],
    Z0 = { round: { big: 70, roots: 35 }, blocky: { big: 54, roots: 35 } },
    MAX_Z = 700,
    CABLES = 8;
  const sets = {},
    memo = new Map();
  function tables(D, st) {
    if (sets[st]) return sets[st];
    const t = D.pairs[st],
      o = { tops: t.tops, kinds: t.kinds, prof: t.prof, at: new Int8Array(2000).fill(-1), nz: t.dz.length };
    t.dz.forEach((z, i) => (o.at[z / 15] = i));
    for (const k of ['aa', 'above', 'below', 'foot', 'ipad', 'top', 'bend', 'topip', 'bendip']) {
      const b = atob(t[k]),
        u = new Uint8Array(b.length * 8);
      for (let i = 0; i < u.length; i++) u[i] = (b.charCodeAt(i >> 3) >> (i & 7)) & 1;
      o[k] = u;
    }
    return (sets[st] = o);
  }
  const a12 = d => (((d % 360) + 360) % 360) / 30,
    t5 = t => t / 30 + 2;
  // a: a holder {k, m (1 on the left), z, t}; both holders, b above a or level with it
  const pair = (T, a, b) => {
    const z = T.at[(b.z - a.z) / 15];
    if (z < 0) return true;
    const dt = (a.m ? a.t - b.t : b.t - a.t) / 30 + 4;
    return !!T.aa[(((a.k * 10 + b.k) * 2 + (a.m ^ b.m)) * T.nz + z) * 9 + dt];
  };
  function fits(T, S, lv, z, m, t, hs) {
    const [, h, socks] = MODS[m],
      mt = socks === 1 && hs.length && hs[0].m ? t + 180 : t,
      r = h - 30,
      N = T.nz;
    for (const a of S.h) {
      const q = T.at[(z - a.z - 30) / 15];
      if (q >= 0 && !T.above[(((a.k * 2 + a.m) * 4 + m) * N + q) * 12 + a12(mt - a.t)]) return false;
      for (const b of hs) if (!pair(T, a, b)) return false;
    }
    for (const b of hs) {
      const g = T.at[(b.z - r2(b) - T.z0 - (T.ipad ? 36 : 0)) / 15],
        R = r2(b) === 90 ? 1 : 0;
      if (g >= 0) {
        if (!T.foot[((((b.k * 2 + b.m) * 2 + T.f) * 2 + (T.ipad ? 1 : 0)) * 2 + R) * N * 5 + g * 5 + t5(b.t)]) return false;
        if (T.ipad && !T.ipadT[((b.k * 2 + b.m) * 2 + R) * N * 5 + g * 5 + t5(b.t)]) return false;
      }
      for (const l of S.m) {
        const q = T.at[(z - l.z - l.h) / 15];
        if (q >= 0 && !T.below[((((b.k * 2 + b.m) * 4 + l.i) * 2 + R) * N + q) * 12 + a12(l.t - b.t)]) return false;
      }
    }
    return hs.length < 2 || pair(T, hs[0], hs[1]);
    function r2() {
      return r;
    }
  }
  const topOk = (T, S, z, id) => {
    const q = T.tops.indexOf(id),
      i = T.at[(z - T.z0 - (T.ipad ? 36 : 0)) / 15];
    if (T.ipad && i >= 0 && !T.topip[q * T.nz + i]) return false;
    return S.h.every(a => {
      const d = T.at[(z - a.z - 30) / 15];
      return d < 0 || T.top[(((a.k * 2 + a.m) * T.tops.length + q) * T.nz + d) * 5 + t5(a.t)];
    });
  };
  const bendAt = (T, S, z) => {
    for (const t of [0, 180, 30, -30, 150, -150, 60, -60, 90, -90, 120, -120]) {
      const i = T.at[(z - T.z0 - (T.ipad ? 36 : 0)) / 15];
      if (T.ipad && i >= 0 && !T.bendip[i * 12 + a12(t)]) continue;
      if (
        S.h.every(a => {
          const d = T.at[(z - a.z - 30) / 15];
          return d < 0 || T.bend[((a.k * 2 + a.m) * T.nz + d) * 12 + a12(t - a.t)];
        })
      )
        return t;
    }
    return null;
  };

  // Builds the tree from the bottom up and keeps the best few hundred half-built trees at every level
  function pack(D, st, ft, ipad, want, top, bend, wide) {
    const T = Object.assign(Object.create(tables(D, st)), { z0: Z0[st][ft], f: ft === 'roots' ? 1 : 0, ipad });
    T.ipadT = tables(D, st).ipad;
    const base = T.z0 + (ipad ? 36 : 0);
    let beam = [{ left: want, n: want.reduce((a, b) => a + b, 0), z: base, m: [], h: [], lv: [], c: 0, e: 0 }],
      best = null;
    const done = s => {
      if (ipad && s.z - base < 150) return;
      const b = bend ? bendAt(T, s, s.z) : null;
      if (bend ? b === null : !topOk(T, s, s.z, top)) return;
      const pen = tipping(st, 'shot', ipad, s.lv).worst;
      const c = s.c + Math.max(0, 1.3 - pen) * 250;
      if (!best || c < best.c) best = { c, lv: s.lv, z: s.z, bend: b };
    };
    for (let round = 0; beam.length && round < 16; round++) {
      const next = [];
      for (const s of beam) {
        if (!s.n) {
          done(s);
          if (!ipad || s.z - base >= 150) continue;
        }
        if (best && s.c > best.c) continue;
        const ks = [];
        s.left.forEach((v, k) => v && ks.push(k));
        const opts = [];
        for (const a of ks) {
          opts.push([a, -1], [-1, a]);
          for (const b of ks) if (a !== b || s.left[a] > 1) opts.push([a, b]);
        }
        if (ipad && s.z - base < 150) opts.push([-1, -1]);
        for (const [r, l] of opts) {
          const two = r >= 0 && l >= 0;
          for (const m of two ? [1, 3] : [0, 2]) {
            const h = MODS[m][1];
            if (s.z + h > MAX_Z) continue;
            const z = s.z + h - 30;
            for (const t of r < 0 && l < 0 ? [0] : TURN) {
              const hs = [];
              if (r >= 0) hs.push({ k: r, m: 0, z, t });
              if (l >= 0) hs.push({ k: l, m: 1, z, t });
              if (!fits(T, s, s.lv, s.z, m, t, hs)) continue;
              const left = s.left.slice();
              hs.forEach(q => left[q.k]--);
              const n = s.n - hs.length;
              const c =
                s.c +
                h +
                28 +
                Math.abs(t) * 0.6 +
                hs.reduce((q, x) => q + HOLD[x.k] * z * 0.012 - (x.k > 4 ? z * 0.05 : 0), 0) +
                (l >= 0 && r < 0 ? 6 : 0) +
                (hs.length ? 0 : 10);
              next.push({
                left,
                n,
                z: s.z + h,
                m: s.m.concat({ i: m, z: s.z, h, t: MODS[m][2] === 1 && l >= 0 ? t + 180 : t }),
                h: s.h.concat(hs),
                lv: s.lv.concat([[m, t, r, l]]),
                c,
                e: c + 139 * Math.ceil(n / 2),
              });
            }
          }
        }
      }
      next.sort((a, b) => a.e - b.e);
      beam = [];
      const seen = new Map();
      for (const s of next) {
        const k = s.left.join() + '/' + s.z,
          q = seen.get(k) || 0;
        if (q >= wide / 6) continue;
        seen.set(k, q + 1);
        beam.push(s);
        if (beam.length >= wide) break;
      }
    }
    return best;
  }

  // ---- How steady: the least pull that tips the tree against what holds each device, with only that device on it
  const G = {
    round: {
      base: 398,
      shot: 4597,
      sand: 1634,
      roots: 301,
      ipad: 106,
      m: [89, 101, 114, 124],
      h: [37, 93, 37, 61, 30, 130, 130, 130, 130, 130],
      reach: 145,
    },
    blocky: {
      base: 400,
      shot: 4509,
      sand: 1603,
      roots: 272,
      ipad: 128,
      m: [121, 145, 170, 199],
      h: [48, 92, 48, 62, 36, 170, 160, 160, 160, 160],
      reach: 154,
    },
  };
  const EXTRA = [46, 6, 46, 4, 30, 0, 0, 0, 0, 0],
    DEVM = [249, 249, 61, 44, 60, 0, 0, 0, 0, 0],
    AT = [
      [90, -9, 24],
      [89.5, 0, 45],
      [90, -15, 24],
      [80, -2, 42],
      [94, -6, 50],
      [74, 0, 60],
      [74, 0, 60],
      [74, 0, 60],
      [74, 0, 60],
      [74, 0, 60],
    ];
  function feet(st, base) {
    const ring = (n, a0, r) =>
      Array.from({ length: n }, (_, i) => {
        const a = ((a0 + (i * 360) / n) * Math.PI) / 180;
        return [r * Math.cos(a), r * Math.sin(a)];
      });
    return base === 'roots'
      ? st === 'round'
        ? ring(5, -90, G.round.reach)
        : ring(4, 45, G.blocky.reach)
      : st === 'round'
        ? ring(7, 90, 76.5)
        : ring(4, 45, 74 * Math.SQRT2);
  }
  function tipping(st, base, ipad, lv) {
    const g = G[st],
      F = feet(st, base),
      z0 = base === 'roots' ? 35 : Z0[st].big,
      P = [],
      add = (m, x, y, z) => P.push([m, x, y, z]);
    let z = z0;
    const dev = [];
    add(base === 'roots' ? g.roots : g.base + (g[base] || 0), 0, 0, base === 'roots' ? 14 : 28);
    if (ipad) {
      add(g.ipad, 0, 30, z + 15);
      z += 36;
    }
    for (const [m, t, r, l] of lv) {
      const h = MODS[m][1],
        a = (t * Math.PI) / 180;
      add(g.m[m], 0, 0, z + h / 2);
      for (const [s, k] of [
        [1, r],
        [-1, l],
      ])
        if (k >= 0) {
          const [x, y, q] = AT[k],
            p = [s * x * Math.cos(a) - y * Math.sin(a), s * x * Math.sin(a) + y * Math.cos(a), z + h - 30 + q];
          add(g.h[k] + EXTRA[k], p[0] * 0.7, p[1], p[2] - 10);
          if (k < 5) dev.push([k, p, a]);
        }
      z += h;
    }
    add(100, 0, 0, z + 25);
    const sum = L => {
      const M = L.reduce((q, p) => q + p[0], 0);
      return [M, ...[1, 2, 3].map(i => L.reduce((q, p) => q + p[0] * p[i], 0) / M)];
    };
    const edges = F.map((a, i) => {
      const b = F[(i + 1) % F.length],
        e = [b[0] - a[0], b[1] - a[1]],
        L = Math.hypot(...e),
        n = [e[1] / L, -e[0] / L],
        d = n[0] * a[0] + n[1] * a[1];
      return d > 0 ? [n[0], n[1], d] : [-n[0], -n[1], -d];
    });
    const least = ([M, x, y], at, d) => {
      let o = 1e9;
      const L = Math.hypot(...d);
      for (const [nx, ny, r] of edges) {
        const v = ((d[0] * nx + d[1] * ny) / L) * at[2] - (d[2] / L) * (at[0] * nx + at[1] * ny - r);
        if (v > 1e-9) o = Math.min(o, ((M / 1000) * 9.81 * (r - x * nx - y * ny)) / v);
      }
      return o;
    };
    const each = dev.map(([k, p, a]) => {
      const c = sum(P.concat([[DEVM[k], ...p]])),
        s = Math.sin(a),
        q = Math.cos(a);
      const f =
        k === 1 || k === 3
          ? Math.min(least(c, p, [-s * 0.156, q * 0.156, 0.988]), c[0] * 0.00981)
          : Math.min(
              ...[-0.35, 0, 0.35].map(b =>
                least(c, p, [s * Math.cos(b) + q * Math.sin(b), s * Math.sin(b) - q * Math.cos(b), 0]),
              ),
            );
      return [k, f / HOLD[k]];
    });
    // everything on: how far it may lean, and the push at the top that tips it
    const all = P.concat(dev.map(([k, p]) => [DEVM[k], ...p]));
    if (ipad) all.push([650, 0, 62, z0 + 135]);
    const c = sum(all),
      arm = Math.min(...edges.map(([nx, ny, r]) => r - c[1] * nx - c[2] * ny));
    return {
      kg: c[0] / 1000,
      each,
      worst: Math.min(9, ...each.map(e => e[1])),
      lean: (Math.atan2(arm, c[3]) * 180) / Math.PI,
      push: ((c[0] / 1000) * 9.81 * arm) / z,
      height: z,
    };
  }
  // The lean at which an iPad comes to rest against the trunk
  function ipadLean(D, st, lv) {
    const T = tables(D, st),
      z = [],
      y = [];
    let h = 36;
    for (const [m, t, , l] of lv) {
      const s = MODS[m],
        q = T.prof[m * 12 + a12(s[2] === 1 && l >= 0 ? t + 180 : t)];
      q.forEach((v, i) => {
        z.push(h + 1.25 + i * 2.5);
        y.push(v / 10);
      });
      h += s[1];
    }
    let a = 0.5;
    for (let k = 0; k < 40; k++) {
      const y0 = 99 - 5.1 * Math.cos(a),
        top = 8 + 215.5 * Math.cos(a);
      a = Math.min(0.45, ...z.map((v, i) => (v < top ? Math.atan((y0 - y[i]) / (v - 8)) : 9)));
    }
    return (a * 180) / Math.PI - 0.4;
  }

  const steady = t => t.lean >= 9 && t.push >= 4;
  const plugs = s =>
    s.devices.filter(d => d.type !== 'spare').length +
    (s.ipad ? 1 : 0) +
    (s.top === 'top-charging-stand' && s.shape !== 'bend' ? 1 : 0);
  function layout(D, s) {
    const T = tables(D, s.style),
      want = Array(10).fill(0);
    s.devices.forEach(d => want[d.type === 'spare' ? 0 : IDX[kindOf(d)]]++);
    (s.sides || []).forEach(t => want[T.kinds.indexOf('bough:' + (t === '' ? dish(s) : t))]++);
    const bend = s.shape === 'bend',
      top = bend ? dish(s) : s.top || dish(s),
      k = [s.style, foot(s), s.ipad ? 1 : 0, want.join(), top, bend].join('|');
    if (plugs(s) > CABLES) return null;
    if (!memo.has(k)) {
      const go = w => pack(D, s.style, foot(s), !!s.ipad, want, top, bend, w);
      memo.set(k, go(90) || go(700));
    }
    return memo.get(k);
  }
  const why = (D, s) => (plugs(s) > CABLES ? 'cables' : layout(D, s) ? '' : 'room');

  // Which holder goes in a socket
  function holder(D, s, d, side) {
    if (d.type === 'spare') return null;
    if (d.type === 'side') return `${s.style}-bough-${side}`;
    if (d.type === 'watch') return `${s.style}-watch-holder-${side}`;
    if (d.how === 'magsafe') return `${s.style}-magsafe-holder-${side}`;
    const m = (d.type === 'iphone' ? D.iphones : D.airpods).find(x => x.name === d.model);
    if (d.type === 'iphone' && d.cup === 'any') return `${s.style}-iphone-cup-any-model-${side}`;
    return `${s.style}-${d.type}-${m.cup}-case-${caseId(d.case || 0)}-${side}`;
  }

  // The levels from the bottom up, with a real device in every socket
  function levels(D, s) {
    const L = layout(D, s);
    if (!L) return null;
    const T = tables(D, s.style);
    const pool = {};
    s.devices
      .filter(d => d.type !== 'spare')
      .concat(s.devices.filter(d => d.type === 'spare'))
      .forEach(d => {
        const k = d.type === 'spare' ? 'iphone_magsafe' : kindOf(d);
        (pool[k] = pool[k] || []).push(d);
      });
    return L.lv.map(([m, turn, r, l]) => {
      const slot = (k, side) => {
        if (k < 0) return null;
        if (k > 4) return { side, kind: 'side', device: { type: 'side', top: T.kinds[k].slice(6) } };
        const d = pool[KN[k]].shift();
        return { side, device: d, kind: kindOf(d) };
      };
      const right = slot(r, 'right'),
        left = slot(l, 'left'),
        [name, , n] = MODS[m];
      // A single level has one socket, on its right. For a left holder the level itself goes on half a turn round.
      return {
        piece: `${s.style}-${name}`,
        h: MODS[m][1],
        turn,
        spin: n === 1 && left ? turn + 180 : turn,
        single: n === 1,
        right,
        left,
      };
    });
  }

  const TOPH = {
    'round-key-dish': 50,
    'blocky-key-dish-narrow': 49,
    'top-pen-cup': 89,
    'top-hooks': 52,
    'top-charging-stand': 82,
    'top-fir': 90,
    'top-stepped-fir': 77,
  };
  function make(D, s) {
    const L = layout(D, s),
      lv = levels(D, s);
    if (!L) return null;
    const list = new Map(),
      add = (id, n = 1) => {
        if (!D.pieces[id]) throw Error('No piece ' + id);
        if (n) list.set(id, (list.get(id) || 0) + n);
      };
    const shape = s.shape === 'bend' ? 'bend' : 'straight',
      topOn = shape === 'bend' ? dish(s) : s.top || dish(s),
      st = s.style;
    add('click-tester', 2);
    if (s.base === 'roots') {
      add(`${st}-root-hub`);
      add(`${st}-root`, st === 'round' ? 5 : 4);
    } else {
      add(`${st}-base`);
      if (s.base === 'sand') add('base-stopper');
    }
    if (s.ipad) add(`${st}-ipad-level`);
    lv.forEach(v => {
      add(v.piece);
      [v.right, v.left].forEach(h => {
        if (!h) return;
        h.id = holder(D, s, h.device, h.side);
        if (h.id) add(h.id);
        if (h.kind === 'side') add(h.device.top);
      });
    });
    if (s.devices.some(d => kindOf(d) === 'iphone_cable' && d.cup === 'any'))
      ['10-5', '11', '11-5', '12', '12-35'].forEach(w => add(`plug-rocker-${w}mm`));
    if (shape === 'bend') add(`${st}-bend`);
    add(topOn);
    const extra = Object.entries(s.extras || {})
      .map(([id, n]) => [id === '' ? dish(s) : id.replace('*', st), n])
      .filter(([id, n]) => n && D.pieces[id]);
    extra.forEach(([id, n]) => add(id, n));
    const tip = {},
      known = {}; // worked out only for the base that is asked for
    for (const b of ['roots', 'sand', 'shot'])
      Object.defineProperty(tip, b, {
        enumerable: true,
        get() {
          if (!(b in known)) {
            const x = Object.assign({}, s, { base: b }),
              l = foot(x) === foot(s) ? L : layout(D, x);
            known[b] = l ? tipping(st, b, s.ipad, l.lv) : null;
          }
          return known[b];
        },
      });

    const mags = count(s, 'iphone_magsafe') + count(s, 'airpods_magsafe'),
      w = count(s, 'watch');
    const light = s.devices.filter(
      d => kindOf(d) === 'airpods_cable' && D.airpods.find(a => a.name === d.model).plug === 'Lightning',
    ).length;
    const usbc =
      count(s, 'iphone_cable') + count(s, 'airpods_cable') - light + (s.ipad ? 1 : 0) + (topOn === 'top-charging-stand' ? 1 : 0);
    const B = D.bought,
      buy = [],
      b = (id, n, note) => n && buy.push({ n, name: B[id].name, note: note || B[id].note });
    b('magsafe-charger', mags, 'The seat fits 55.9 mm across and 4.5 mm thick. Measure another make first.');
    b(
      'watch-charger',
      w,
      'Measure yours before you print its holder. The seat, 28 mm across and 8 mm deep, is a best guess. With a 1 m cable, about half a metre is left outside the tree.',
    );
    b(
      'usb-c-cable',
      usbc,
      mags + w + usbc + light > 5 ? 'Thin, soft ones, 4 mm or less. This many share one trunk.' : 'A thin, soft one bends best.',
    );
    b('lightning-cable', light, 'Measure its plug first. No official size is published.');
    b(
      'usb-c-adapter',
      1,
      `At least ${mags + w + usbc + light} USB-C port${mags + w + usbc + light > 1 ? 's' : ''}, 20 W each.${mags + w + usbc + light > 4 ? ' Two smaller adapters do as well.' : ''}`,
    );
    if (s.base === 'shot') {
      b('steel-shot', 1, `About ${B['steel-shot'].kg[st]} kg.`);
      b('rubber-feet', B['rubber-feet'].count[st], 'One of them closes the filling hole.');
    }
    if (s.base === 'sand') b('sand', 1, 'About 1.6 kg. It has to be dry.');
    b('tape', 1, 'Only if a charger or plug sits loose.');

    // How tall the printed tree is: to the top piece, or to the top of a side branch that stands higher
    let zz = Z0[st][foot(s)] + (s.ipad ? 36 : 0);
    const sideTops = [];
    for (const v of lv) {
      for (const h of [v.right, v.left]) if (h && h.kind === 'side') sideTops.push(zz + v.h + 36 + TOPH[h.device.top]);
      zz += v.h;
    }
    const pieces = [...list].map(([id, n]) => {
      const [name, g, h, walls, infill, brim] = D.pieces[id];
      return { id, n, name, g, h, walls, infill, brim };
    });
    const cable = s.devices.some(d => d.how === 'cable' && d.type !== 'watch'),
      one = !cable && s.base !== 'roots' && tip[s.base].worst >= 1.3;
    const p = {
      s,
      L,
      levels: lv,
      top: topOn,
      shape,
      extra,
      tip,
      steady: steady(tip[s.base]),
      height: L.z,
      tall: Math.max(L.z + (shape === 'bend' ? 128 : TOPH[topOn]), ...sideTops),
      lean: s.ipad ? ipadLean(D, st, L.lv) : 0,
      cables: mags + w + usbc + light,
      pieces,
      buy,
      cable,
      one,
      grams: pieces.reduce((a, x) => a + x.g * x.n, 0),
      hours: pieces.reduce((a, x) => a + x.h * x.n, 0),
    };
    p.steps = steps(D, p);
    return p;
  }

  const TUNE =
    "If the testers won't go together or won't turn, your printer prints a little fat. Set the slicer's XY size compensation (also called horizontal expansion) to \u22120.05 mm and print them again. If they rattle, try +0.05 mm. Then print every piece with that setting.";
  const BRIDGE = 'Use a 0.4 mm nozzle and keep the part fan on. The widest gap a layer has to bridge is 24 mm, inside the base.';
  // A step is a sentence, or { text, upto } where the guide shows the tree as it stands with that many levels on
  function steps(D, p) {
    const { s, L, levels: lv } = p,
      T = Object.fromEntries(D.steps.map(x => [x.id, x.text])),
      G = [];
    const has = k => s.devices.some(d => kindOf(d) === k),
      mag = has('iphone_magsafe') || has('airpods_magsafe'),
      watch = has('watch');
    const any = s.devices.some(d => kindOf(d) === 'iphone_cable' && d.cup === 'any'),
      fitted = has('airpods_cable') || s.devices.some(d => kindOf(d) === 'iphone_cable' && d.cup !== 'any');
    const group = (title, ...x) => {
      const t = x.flat().filter(Boolean);
      if (t.length) G.push({ title, steps: t });
    };
    const size = [mag && 'a MagSafe charger 55.9 mm across', watch && 'a Watch charger 28 mm across']
      .filter(Boolean)
      .join(' and ');
    group(
      'Print',
      T.test,
      TUNE,
      size && `Measure your chargers before you print their holders. The seats fit ${size}.`,
      p.cable &&
        `Measure the wide face of your cable's plug.${any ? ' The files hold five plug rockers, from 10.5 to 12.35 mm wide. Print only the one nearest to your plug.' : ' The slot fits a plug up to 12.35 mm wide.'}`,
      T.print,
      BRIDGE,
      T.free,
    );
    group(
      'Prepare',
      s.base === 'shot'
        ? T['fill-shot']
        : s.base === 'sand'
          ? T['fill-sand']
          : `Turn the hub upside down and push all ${s.style === 'round' ? 'five' : 'four'} roots in from below until they click. Turn it over.`,
      (mag || watch) && T.chargers,
      any && T.rocker,
      fitted && T['plug-fitted'],
      p.cable && T['cable-groove'],
    );
    const S = ['Look at the tree from above like a clock, with you at 6. That is how the steps below say where a holder points.'];
    if (s.ipad) S.push({ text: T.ipad, upto: 0 });
    lv.forEach((v, i) => {
      const all = [v.right, v.left].filter(Boolean),
        hs = all.filter(h => h.kind !== 'spare' && h.kind !== 'side'),
        sides = all.filter(h => h.kind === 'side'),
        free = all.filter(h => h.kind === 'spare'),
        at = h => clock(h.side === 'right' ? v.turn : v.turn + 180),
        nm = D.pieces[v.piece][0].replace(/^(Round|Blocky) l/, 'L');
      const where = all.length
        ? all.map(h => `${label(h.device)} at ${at(h)} o'clock`).join(', ')
        : 'its socket can point anywhere';
      S.push(
        `Level ${i + 1} from the bottom is "${nm}". Push it down, turn it clockwise until it clicks, and check that both buttons stand out. Flush means keep turning. Facing: ${where}.`,
      );
      if (hs.length)
        S.push(
          hs.length > 1
            ? `Slide in the holders for ${hs.map(h => label(h.device)).join(' and ')}, one at a time, until each clicks, and drop their plugs down the trunk. Lay each cable in its slot, below the rim, or the next piece won't go down.`
            : `Slide in the holder for ${label(hs[0].device)} until it clicks, and drop its plug down the trunk. Lay the cable in its slot, below the rim, or the next piece won't go down.`,
        );
      sides.forEach(h =>
        S.push(
          `Slide in the side branch at ${at(h)} o'clock until it clicks. Push its ${TOPN[h.device.top]} down on it and turn it clockwise until it clicks.`,
        ),
      );
      if (free.length)
        S.push(`Leave the socket at ${free.map(at).join(' and ')} o'clock empty. An iPhone holder on MagSafe fits there later.`);
      if (!all.length) S.push(T.empty);
      S.push({ text: S.pop(), upto: i + 1 }); // the picture goes with the last step of this level
    });
    if (p.shape === 'bend')
      S.push(`Click on the bend, leaning towards ${clock(L.bend)} o'clock. It leans the top that sits on it.`);
    if (p.top === 'top-charging-stand') S.push(T['stand-cable']);
    S.push(T.top);
    group('Stack the tree', S);
    group('Finish', s.base === 'roots' ? T['route-roots'] : [T['route-base'], T.carry], T['plug-in'], any && T['first-iphone']);
    group(
      'Use and repair',
      p.extra.length &&
        'Your spare pieces swap in the same way: squeeze the two buttons, turn the old one back, lift it off, and click the new one on.',
      p.one
        ? T['take-one-hand']
        : p.cable
          ? T['take-two-hands']
          : 'Hold the trunk with one hand while you take a device off with the other.',
      T.repair,
    );
    return G;
  }
  return { make, layout, why, plugs, levels, kindOf, clock, dish, label, TOPN, NAMES, CABLES, tables };
})();
if (typeof module !== 'undefined') module.exports = Plan;
