// The live 3D tree: true-to-size copies of the printed pieces, stacked as the plan says. Z is up, the front faces -Y, 1 unit is 1 mm.
const Stage = (() => {
  const box = document.getElementById('stage'),
    still = document.getElementById('still'),
    hint = document.getElementById('hint'),
    btn = document.getElementById('apart'),
    tag = document.getElementById('size'),
    note = document.getElementById('note');
  const ok = typeof THREE !== 'undefined',
    M = ok ? THREE.Matrix4 : null,
    kits = {},
    geo = new Map(),
    mats = {},
    FOOT = { round: { big: 70, roots: 35 }, blocky: { big: 54, roots: 35 } };
  const TINT = '#f08a5d',
    DARK = matchMedia('(prefers-color-scheme:dark)'),
    dark = () => {
      const t = document.documentElement.dataset.theme;
      return t ? t === 'dark' : DARK.matches;
    };
  const LOOK = {
    false: { body: '#e4e7ea', top: '#4a515a', line: '#1b2026', ink: 0.5, grid: '#aab1b9', bold: '#8d959e', dim: '#c93c0a' },
    true: { body: '#cfd4d9', top: '#59626d', line: '#0b0d10', ink: 0.62, grid: '#333a42', bold: '#4b545e', dim: '#ff7a45' },
  };
  // gl: the graphics card draws. Without one, or when it is slow or gives up, soft.js draws instead.
  let gl = false,
    ready = false,
    ren,
    cv,
    scene,
    cam,
    sun,
    floor,
    grid,
    lineM,
    axisM,
    dimL,
    dimA,
    tree,
    plan,
    apart = 0,
    want = 0,
    yaw = 0.42,
    pitch = 0.24,
    view = null,
    goal = null,
    token = 0,
    frame = 0,
    due = 0,
    rest = 0,
    tall = 0,
    wide = 0,
    scale = 1,
    slow = 0,
    tries = 0;
  const bytes = b => {
      const s = atob(b),
        u = new Uint8Array(s.length);
      for (let i = 0; i < u.length; i++) u[i] = s.charCodeAt(i);
      return u.buffer;
    },
    ease = x => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
    clamp = x => Math.max(0, Math.min(1, x));
  const calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches,
    col = c => new THREE.Color(c).convertSRGBToLinear(),
    lineMat = (c, o = 1) => new THREE.LineBasicMaterial({ color: col(c), transparent: o < 1, opacity: o }),
    buf = P => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
      return g;
    };
  const GRID = [10, 50].map(step => {
    const P = [],
      R = 260;
    for (let v = -R; v <= R; v += step) {
      if (step === 10 && v % 50 === 0) continue;
      const h = Math.sqrt(R * R - v * v);
      if (h > 1) P.push(v, -h, -0.6, v, h, -0.6, -h, v, -0.6, h, v, -0.6);
    }
    return P;
  });
  const DASH = (() => {
    const D = [];
    for (let z = 0; z < 1400; z += 12) D.push(0, 0, z, 0, 0, z + 7);
    return D;
  })();

  function boot() {
    if (!ok) return false;
    cam = new THREE.PerspectiveCamera(20, 1, 250, 9000);
    cam.up.set(0, 0, 1);
    if (!/soft/.test(location.hash))
      try {
        startGl();
      } catch (e) {
        gl = false;
      }
    if (!gl) canvas();
    new ResizeObserver(() => {
      size();
      if (goal) {
        aim();
        view = { c: goal.c.clone(), r: goal.r };
      }
      ask();
    }).observe(box);
    const again = () => {
      paint();
      ask();
    };
    DARK.addEventListener('change', again);
    new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    let drag = null;
    box.addEventListener('pointerdown', e => {
      if (e.target !== cv) return;
      drag = [e.clientX, e.clientY];
      try {
        box.setPointerCapture(e.pointerId);
      } catch (x) {}
      hint.hidden = true;
    });
    box.addEventListener('pointermove', e => {
      if (!drag) return;
      yaw -= (e.clientX - drag[0]) * 0.008;
      pitch = Math.max(0.02, Math.min(1.3, pitch + (e.clientY - drag[1]) * 0.005));
      drag = [e.clientX, e.clientY];
      ask(true);
    });
    for (const n of ['pointerup', 'pointercancel']) box.addEventListener(n, () => (drag = null));
    box.addEventListener('keydown', e => {
      const k = { ArrowLeft: [0.2, 0], ArrowRight: [-0.2, 0], ArrowUp: [0, 0.12], ArrowDown: [0, -0.12] }[e.key];
      if (!k || e.target !== cv) return;
      e.preventDefault();
      yaw += k[0];
      pitch = Math.max(0.02, Math.min(1.3, pitch + k[1]));
      hint.hidden = true;
      ask(true);
    });
    btn.onclick = () => {
      if (!tree) return;
      want = want ? 0 : 1;
      btn.textContent = want ? 'Put together' : 'Pull apart';
      btn.setAttribute('aria-pressed', !!want);
      aim();
      run();
    };
    paint();
    size();
    return true;
  }
  const canvas = () => {
    const label = cv?.getAttribute('aria-label');
    cv?.remove();
    cv = document.createElement('canvas');
    cv.tabIndex = 0;
    cv.setAttribute('role', 'img');
    cv.setAttribute('aria-label', label || 'Your tree in 3D');
    box.prepend(cv);
  };
  function startGl() {
    canvas();
    // Ask for the graphics card ourselves first, so that a browser without one is passed over quietly
    const want = { alpha: true, antialias: true, depth: true, stencil: true, premultipliedAlpha: true, failIfMajorPerformanceCaveat: true };
    const c = cv.getContext('webgl2', want) || cv.getContext('webgl', want);
    if (!c) throw Error('none');
    ren = new THREE.WebGLRenderer({ canvas: cv, context: c });
    const x = c.getExtension('WEBGL_debug_renderer_info');
    if (x && /swiftshader|llvmpipe|software|basic render/i.test(c.getParameter(x.UNMASKED_RENDERER_WEBGL))) throw Error('slow');
    ren.outputEncoding = THREE.sRGBEncoding;
    ren.shadowMap.enabled = true;
    ren.shadowMap.type = THREE.PCFSoftShadowMap;
    ren.shadowMap.autoUpdate = false;
    scene = new THREE.Scene();
    scene.add(new THREE.HemisphereLight(0xffffff, 0x9aa3ad, 0.58));
    sun = new THREE.DirectionalLight(0xffffff, 0.72);
    sun.position.set(-520, -760, 1100);
    sun.castShadow = true;
    sun.shadow.mapSize.set(1536, 1536);
    sun.shadow.bias = -0.0012;
    sun.shadow.normalBias = 1.2;
    scene.add(sun, sun.target);
    const rim = new THREE.DirectionalLight(0xffffff, 0.2);
    rim.position.set(700, 300, 300);
    scene.add(rim);
    floor = new THREE.Mesh(new THREE.PlaneGeometry(1600, 1600), new THREE.ShadowMaterial({ opacity: 0.2, depthWrite: false }));
    floor.receiveShadow = true;
    floor.position.z = -0.3;
    scene.add(floor);
    grid = GRID.map(P => new THREE.LineSegments(buf(P), lineMat('#888888', 0.5)));
    floor.renderOrder = -2;
    grid.forEach(g => (g.renderOrder = -1));
    scene.add(...grid);
    lineM = lineMat('#c93c0a');
    lineM.depthTest = false;
    axisM = lineMat('#c93c0a', 0.8);
    dimA = new THREE.LineSegments(buf(DASH), axisM);
    scene.add(dimA);
    cv.addEventListener('webglcontextlost', e => {
      e.preventDefault();
      toSoft();
    });
    gl = true;
  }
  // The graphics card is gone or too slow: carry on without it
  function toSoft() {
    if (!gl) return;
    gl = false;
    cancelAnimationFrame(due);
    due = 0;
    try {
      ren.dispose();
    } catch (e) {}
    canvas();
    size();
    ask();
  }
  function paint() {
    // colours of the look, and a 10 mm grid with a stronger line every 50
    if (!gl) return;
    const L = LOOK[dark()];
    for (const k of ['body', 'top']) if (mats[k]) mats[k].color.copy(col(L[k]));
    if (mats.line) {
      mats.line.color.copy(col(L.line));
      mats.line.opacity = L.ink;
    }
    floor.material.opacity = dark() ? 0.45 : 0.2;
    [
      [L.grid, dark() ? 0.5 : 0.32],
      [L.bold, 0.7],
    ].forEach(([c, o], i) => {
      grid[i].material.color.copy(col(c));
      grid[i].material.opacity = o;
    });
    lineM.color.copy(col(L.dim));
    axisM.color.copy(col(L.dim));
  }
  function size() {
    const w = Math.max(1, box.clientWidth),
      h = Math.max(1, box.clientHeight);
    if (gl) {
      ren.setPixelRatio(Math.min(devicePixelRatio || 1, 2) * scale);
      ren.setSize(w, h, false);
    }
    cam.aspect = w / h;
    cam.updateProjectionMatrix();
  }
  const load = (s, n = 2) =>
    fetch(`kit-${s}.json`)
      .then(r => {
        if (!r.ok) throw Error(r.status);
        return r.json();
      })
      .catch(e => {
        if (!n) throw e;
        return new Promise(r => setTimeout(r, 700)).then(() => load(s, n - 1));
      });
  const kit = s =>
    (kits[s] =
      kits[s] ||
      load(s).catch(e => {
        delete kits[s];
        throw e;
      }));
  const unpack = (b, x) => {
    const p = new Uint16Array(bytes(b)),
      P = new Float32Array(p.length);
    for (let i = 0; i < p.length; i++) P[i] = x.lo[i % 3] + p[i] * x.s[i % 3];
    return new THREE.BufferAttribute(P, 3);
  };
  function mat(c) {
    return (mats[c] =
      mats[c] ||
      new THREE.MeshStandardMaterial({
        color: new THREE.Color(LOOK[dark()][c] || c).convertSRGBToLinear(),
        roughness: c === '#0e1013' ? 0.28 : 0.62,
        metalness: 0,
        polygonOffset: true,
        polygonOffsetFactor: 1,
        polygonOffsetUnits: 1,
      }));
  }
  function meshes(K, s, name) {
    const id = s + name;
    if (!geo.has(id))
      geo.set(
        id,
        (K[name] || []).map(x => {
          const g = new THREE.BufferGeometry();
          g.setAttribute('position', unpack(x.p, x));
          g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(bytes(x.n)), 3, true));
          g.setIndex(new THREE.BufferAttribute(new Uint16Array(bytes(x.i)), 1));
          let e = null;
          if (x.e) {
            e = new THREE.BufferGeometry();
            e.setAttribute('position', unpack(x.e, x));
          }
          return [g, x.c, e];
        }),
      );
    mats.line = mats.line || lineMat(LOOK[dark()].line, LOOK[dark()].ink);
    return geo.get(id).flatMap(([g, c, e]) => {
      const m = new THREE.Mesh(g, mat(c));
      m.castShadow = true;
      m.receiveShadow = c !== '#0e1013';
      m.userData.c = c;
      return e ? [m, new THREE.LineSegments(e, mats.line)] : [m];
    });
  }
  const at = (z, deg = 0, flip = false, x = 0) => {
    const m = new M().makeRotationZ((deg * Math.PI) / 180);
    m.setPosition(x, 0, z);
    return flip ? m.multiply(new M().makeScale(-1, 1, 1)) : m;
  };

  // Every piece knows its place, how it comes off, and its turn in the order. Trunk pieces unscrew by 12 degrees first.
  // upto: stop after that many levels and leave the top off, for the guide's step pictures. The newest pieces are tinted.
  function build(K, s, p, upto) {
    const g = new THREE.Group(),
      S = p.s,
      roots = S.base === 'roots',
      GAP = 58;
    const part = upto != null,
      lv = part ? p.levels.slice(0, upto) : p.levels;
    let z = FOOT[s][roots ? 'roots' : 'big'],
      n = 1,
      fresh = false;
    const put = (name, m, off = [0, 0, 0], turn = 1) =>
      meshes(K, s, name).forEach(q => {
        q.matrixAutoUpdate = false;
        Object.assign(q.userData, { m, off, n, turn, tint: fresh && /^(body|top)$/.test(q.userData.c) ? TINT : null });
        g.add(q);
      });
    g.userData.marks = [0, z];
    if (roots) {
      put('hub', at(1), [0, 0, 0], 0);
      const k = s === 'round' ? 5 : 4,
        a0 = s === 'round' ? -90 : 45;
      for (let i = 0; i < k; i++) {
        const a = a0 + (i * 360) / k,
          r = (a * Math.PI) / 180;
        put('root', at(0, a), [45 * Math.cos(r), 45 * Math.sin(r), 0], 0);
      }
    } else put('base', at(0), [0, 0, 0], 0);
    if (S.ipad) {
      fresh = upto === 0;
      put('ipad-level', at(z, 90), [0, 0, GAP]);
      fresh = false;
      const a = (p.lean * Math.PI) / 180,
        m = new M().makeTranslation(0, 99 - 5.1 * Math.cos(a), z + 8).multiply(new M().makeRotationX(a));
      if (!part) put('ipad:dev', m, [0, 95, GAP + 20], 0);
      z += 36;
      n++;
      g.userData.marks.push(z);
    }
    lv.forEach((v, i) => {
      fresh = part && i === upto - 1;
      put(v.piece.replace(/^(round|blocky)-/, ''), at(z, v.spin), [0, 0, GAP * n]);
      for (const q of [v.right, v.left])
        if (q && q.kind !== 'spare') {
          const l = q.side === 'left',
            a = ((v.turn + (l ? 180 : 0)) * Math.PI) / 180,
            m = at(z + v.h - 30, v.turn, l),
            o = [48 * Math.cos(a), 48 * Math.sin(a), GAP * n + 26];
          if (q.kind === 'side') {
            put('bough', m, o, 0);
            put(q.device.top, m.clone().multiply(at(66, 0, l, 74)), [o[0], o[1], o[2] + 50], 0);
          } else {
            put(q.kind, m, o, 0);
            put(
              q.kind + ':dev',
              m,
              [o[0] + 55 * Math.sin((v.turn * Math.PI) / 180), o[1] - 55 * Math.cos((v.turn * Math.PI) / 180), o[2]],
              0,
            );
          }
        }
      z += v.h;
      n++;
      g.userData.marks.push(z);
    });
    if (part) {
      g.userData.n = n;
      return g;
    }
    if (p.shape === 'bend') {
      const c = Math.cos(Math.PI / 9),
        q = Math.sin(Math.PI / 9),
        seat = new M().set(c, 0, q, 30 * q, 0, 1, 0, 0, -q, 0, c, 38 + 30 * c, 0, 0, 0, 1);
      put('bend', at(z, p.L.bend), [0, 0, GAP * n]);
      n++;
      put(Plan.dish(S), at(z, p.L.bend).multiply(seat), [0, 0, GAP * n]);
    } else put(p.top, at(z), [0, 0, GAP * n]);
    g.userData.n = n;
    return g;
  }
  // t runs from 0 (built) to 1 (apart). The top leaves first and comes back last.
  function pose(g = tree, apart_ = apart) {
    const N = g.userData.n || 1,
      span = 0.55,
      Z = new THREE.Vector3(0, 0, 1);
    for (const q of g.children) {
      const { m, off, n, turn } = q.userData,
        wait = (1 - span) * (1 - n / N),
        t = clamp((apart_ - wait) / span),
        lift = ease(clamp((t - 0.14 * turn) / (1 - 0.14 * turn))),
        tw = turn ? (ease(clamp(t / 0.14)) * 12 * Math.PI) / 180 : 0;
      q.matrix.makeTranslation(off[0] * lift, off[1] * lift, off[2] * lift);
      if (tw) q.matrix.multiply(new M().makeRotationAxis(Z, tw));
      q.matrix.multiply(m);
    }
  }
  // The box round a group, from each piece's own box. Cheaper than walking every point.
  function bounds(g) {
    const b = new THREE.Box3(),
      t = new THREE.Box3();
    for (const q of g.children)
      if (q.isMesh) {
        if (!q.geometry.boundingBox) q.geometry.computeBoundingBox();
        b.union(t.copy(q.geometry.boundingBox).applyMatrix4(q.matrix));
      }
    return b;
  }
  function frameOf(g, open, asp, p) {
    pose(g, open);
    const b = bounds(g),
      d = b.getSize(new THREE.Vector3()),
      c = b.getCenter(new THREE.Vector3()),
      w = Math.hypot(d.x, d.y) * 0.5 + 26,
      h = d.z * 0.5 * Math.cos(p) + Math.min(d.x, d.y) * 0.5 * Math.sin(p) + 14;
    c.x *= 0.5;
    c.y *= 0.5;
    return { c, r: Math.max(h, w / Math.min(1.6, asp)), b };
  }
  function aim() {
    goal = frameOf(tree, want, cam.aspect, pitch);
    pose();
    if (!view) view = { c: goal.c.clone(), r: goal.r };
  }
  function place(k, v, y, p) {
    const d = (v.r * 1.07) / Math.tan((k.fov * Math.PI) / 360);
    k.position.set(v.c.x + d * Math.sin(y) * Math.cos(p), v.c.y - d * Math.cos(y) * Math.cos(p), v.c.z + d * Math.sin(p));
    k.lookAt(v.c);
    k.updateMatrixWorld();
  }
  // The height, as a dimension line at the side of the tree that you look at, with a tick at every joint
  function ruler(g, h) {
    const P = [0, 0, 0, 0, 0, h],
      T = 6;
    for (const z of g.userData.marks.concat(h)) {
      const s = z === 0 || z === h ? T : T * 0.55;
      P.push(-s, 0, z, s, 0, z);
    }
    return P;
  }

  // Drawing is asked for, never done at once: however many changes come in, there is one picture per screen refresh
  function ask(moving) {
    if (!due && ready)
      due = requestAnimationFrame(() => {
        due = 0;
        draw(moving);
      });
  }
  function draw(moving) {
    if (!tree || !view) return;
    place(cam, view, yaw, pitch);
    const show = apart < 0.02,
      dx = -wide * Math.cos(yaw),
      dy = -wide * Math.sin(yaw),
      up = 2 * Math.ceil((tall + 58 * tree.userData.n * apart + 14) / 12),
      t0 = performance.now();
    if (gl) {
      if (dimL) {
        dimL.visible = show;
        dimL.rotation.z = yaw;
        dimL.position.set(dx, dy, 0);
      }
      dimA.visible = !show;
      dimA.geometry.setDrawRange(0, up);
      ren.render(scene, cam);
      if (ren.getContext().isContextLost()) return toSoft();
    } else {
      const L = LOOK[dark()],
        w = box.clientWidth,
        h = box.clientHeight,
        most = moving ? 5e5 : 2.4e6,
        k = Math.min(moving ? 1 : 2, Math.sqrt(most / (w * h))) * (moving ? scale : 1),
        vp = new M().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).elements,
        over = [];
      if (show) {
        const c = Math.cos(yaw),
          s = Math.sin(yaw),
          P = ruler(tree, tall);
        for (let i = 0; i < P.length; i += 3) {
          const x = P[i];
          P[i] = x * c + dx;
          P[i + 1] = x * s + dy;
        }
        over.push({ p: P, c: L.dim, test: false });
      } else over.push({ p: DASH.slice(0, up * 3), c: L.dim, test: true });
      Soft.draw(cv, tree, vp, {
        w: Math.round(w * k),
        h: Math.round(h * k),
        line: Math.max(1, Math.round(k)),
        look: L,
        shadow: dark() ? 0.35 : 0.16,
        grid: gridOf(L),
        over,
      });
      const ms = performance.now() - t0;
      if (moving && ms > 45 && scale > 0.5) scale = Math.max(0.5, scale * 0.8);
      clearTimeout(rest);
      if (moving) rest = setTimeout(() => ask(), 160);
    }
    if (show) {
      const p = new THREE.Vector3(dx, dy, tall * 0.5).project(cam);
      tag.hidden = false;
      tag.style.transform = `translate(${(((p.x + 1) / 2) * box.clientWidth).toFixed(1)}px,${(((1 - p.y) / 2) * box.clientHeight).toFixed(1)}px) translate(-50%,-50%)`;
    } else tag.hidden = true;
  }
  const gridOf = L => [
    { p: GRID[0], c: L.grid, a: dark() ? 0.5 : 0.32 },
    { p: GRID[1], c: L.bold, a: 0.7 },
  ];
  function run() {
    // glide to the new view, and pull apart or put together
    cancelAnimationFrame(frame);
    const a0 = apart,
      c0 = view.c.clone(),
      r0 = view.r,
      turn = Math.abs(want - apart) > 0.01,
      T = calm() ? 1 : turn ? 1500 : 320,
      end = () => {
        apart = want;
        view = { c: goal.c.clone(), r: goal.r };
        pose();
        if (gl) ren.shadowMap.needsUpdate = true;
        ask();
      };
    let t0 = 0,
      last = 0,
      n = 0;
    if (T === 1) return end();
    const tick = now => {
      if (!t0) t0 = now;
      else if (gl && now - last > 70 && ++n > 3) {
        n = 0;
        slow++;
        scale = Math.max(0.5, scale * 0.7);
        size();
        if (slow > 3) toSoft();
      }
      last = now;
      const t = clamp((now - t0) / T);
      if (t >= 1) return end();
      apart = a0 + (want - a0) * t;
      const e = ease(clamp(t * 1.25));
      view.c.lerpVectors(c0, goal.c, e);
      view.r = r0 + (goal.r - r0) * e;
      if (turn) {
        pose();
        if (gl) ren.shadowMap.needsUpdate = true;
      }
      draw(true);
      frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
  }
  function light(b) {
    const h = b.max.z - b.min.z,
      r = Math.max(h, 420) * 0.75 + 160,
      c = sun.shadow.camera;
    c.left = c.bottom = -r;
    c.right = c.top = r;
    c.near = 100;
    c.far = 3200;
    c.updateProjectionMatrix();
    sun.target.position.set(0, 0, h / 2);
  }
  const say = (t, retry) => {
    note.hidden = !t;
    note.firstChild.textContent = t;
    note.lastChild.hidden = !retry;
  };
  async function show(p) {
    if (!p) return;
    plan = p;
    const my = ++token,
      s = p.s.style;
    if (!ready) ready = boot();
    if (!ready) return say("The 3D view can't run in this browser. Everything else on the page works.");
    const wait = setTimeout(() => my === token && say('Loading the 3D view'), 500);
    try {
      const K = await kit(s);
      if (my !== token) return;
      const g = build(K, s, p);
      pose(g, 0);
      const b = bounds(g);
      if (gl && tree) scene.remove(tree);
      tree = g;
      tall = p.tall;
      wide = Math.max(-b.min.x, b.max.x, 90) + 22;
      if (gl) {
        scene.add(g);
        if (dimL) {
          scene.remove(dimL);
          dimL.geometry.dispose();
        }
        dimL = new THREE.LineSegments(buf(ruler(g, tall)), lineM);
        scene.add(dimL);
        light(b);
        ren.shadowMap.needsUpdate = true;
      }
      tag.textContent = tall + ' mm';
      cv.setAttribute(
        'aria-label',
        `Your tree in 3D, ${tall} mm tall, with ${p.levels.length} level${p.levels.length > 1 ? 's' : ''}. Drag or use the arrow keys to turn it.`,
      );
      if (!still.hidden) {
        still.hidden = true;
        hint.hidden = false;
        btn.hidden = false;
      }
      say('');
      aim();
      run();
      if (!tries++) setTimeout(() => kit(s === 'round' ? 'blocky' : 'round').catch(() => {}), 1200);
    } catch (e) {
      if (my === token) say("The 3D view didn't load.", true);
    } finally {
      clearTimeout(wait);
    }
  }
  note.lastChild.onclick = () => {
    say('');
    show(plan);
  };
  // Pictures for the guide and the choices. They are drawn apart from the main view, so they can't disturb it.
  function picture(g, w, h, open, y, p, more) {
    // more: { grid, shadow, dark, frame: a view to reuse, type: picture format }
    const k = new THREE.PerspectiveCamera(20, w / h, 250, 9000),
      L = LOOK[more.dark ?? false],
      ss = 2;
    k.up.set(0, 0, 1);
    k.updateProjectionMatrix();
    const v = more.frame || frameOf(g, open, w / h, p);
    if (more.frame) pose(g, open);
    place(k, v, y, p);
    const vp = new M().multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse).elements;
    const big = Soft.draw(document.createElement('canvas'), g, vp, {
        w: w * ss,
        h: h * ss,
        line: ss,
        look: L,
        shadow: more.shadow ? 0.16 : 0,
        grid: more.grid
          ? [
              { p: GRID[0], c: L.grid, a: 0.32 },
              { p: GRID[1], c: L.bold, a: 0.7 },
            ]
          : [],
        over: open ? [{ p: DASH.slice(0, 6 * Math.ceil((v.b.max.z + 14) / 12)), c: L.dim, test: true }] : [],
      }),
      c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const x = c.getContext('2d');
    x.imageSmoothingQuality = 'high';
    if (more.fill) {
      x.fillStyle = more.fill;
      x.fillRect(0, 0, w, h);
    }
    x.drawImage(big, 0, 0, w, h);
    return c.toDataURL(more.type || 'image/png', 0.9);
  }
  // The guide's pictures: the finished tree, the tree pulled apart, and one for each level as the tree grows
  async function guide(p) {
    if (!ok) return null;
    const s = p.s.style,
      K = await kit(s),
      full = build(K, s, p),
      o = { grid: true, shadow: true },
      W = 480,
      H = 480,
      steps = [];
    const out = {
      whole: picture(full, 900, 1000, 0, 0.42, 0.24, o),
      apart: picture(build(K, s, p), 900, 1000, 1, 0.42, 0.24, o),
      steps,
    };
    for (let i = 0; i <= p.levels.length; i++) {
      steps.push(picture(build(K, s, p, i), W, H, 0, 0.42, 0.24, { shadow: true, type: 'image/webp', fill: '#eef0f2' }));
      await new Promise(r => setTimeout(r));
    }
    return out;
  }
  async function shot(p, open) {
    if (!ok) return null;
    const K = await kit(p.s.style);
    return picture(build(K, p.s.style, p), 900, 1000, open ? 1 : 0, 0.42, 0.24, { grid: true, shadow: true });
  }
  async function thumb(p, w = 400, h = 348) {
    if (!ok) return null;
    const K = await kit(p.s.style);
    return picture(build(K, p.s.style, p), w, h, 0, 0.42, 0.24, { shadow: true, dark: dark() });
  }
  // One piece, or a few, by name. Used to draw the small pictures.
  async function part(style, list, w = 440, h = 383, y = 0.42, x = 0.34) {
    const K = await kit(style),
      g = new THREE.Group();
    for (const [n, z = 0, deg = 0, X = 0] of list)
      meshes(K, style, n).forEach(q => {
        q.matrixAutoUpdate = false;
        Object.assign(q.userData, { m: at(z, deg, false, X), off: [0, 0, 0], n: 0, turn: 0 });
        g.add(q);
      });
    g.userData = { n: 1, marks: [0] };
    return picture(g, w, h, 0, y, x, {});
  }
  return {
    show,
    shot,
    thumb,
    part,
    guide,
    get mode() {
      return gl ? 'gl' : 'soft';
    },
    toSoft,
  };
})();
