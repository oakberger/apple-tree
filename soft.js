// Draws the tree without the graphics card: a plain triangle painter with a depth buffer. It makes the small pictures and the guide's
// pictures, and it takes over the main view wherever 3D graphics are missing, slow or lost, so the page always answers.
const Soft = (() => {
  let Z = new Float32Array(0),
    C = new Uint32Array(0),
    I = null, // which piece each pixel shows, kept only while a line drawing is made
    id = 0,
    W = 0,
    H = 0;
  const ramps = new Map(),
    SUN = [-0.363, -0.53, 0.767],
    RIM = [0.855, 0.366, 0.366];
  const lin = v => (v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)),
    srgb = v => (v <= 0.0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - 0.055),
    rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
  const pack = ([r, g, b], a = 1) =>
    ((Math.round(a * 255) << 24) | (Math.round(b * 255) << 16) | (Math.round(g * 255) << 8) | Math.round(r * 255)) >>> 0;
  // soft: how much of the light and shade is kept. 1 is the 3D view, less is flatter, like a drawing
  function ramp(hex, soft = 1) {
    const key = hex + soft;
    if (!ramps.has(key)) {
      const c = rgb(hex).map(lin),
        r = new Uint32Array(130);
      for (let i = 0; i < 130; i++) r[i] = pack(c.map(v => srgb(Math.min(1, (v * (85 + (Math.min(i, soft < 1 ? 85 : 130) - 85) * soft)) / 85))));
      ramps.set(key, r);
    }
    return ramps.get(key);
  }
  const mul = (a, b) => {
    const o = new Float64Array(16);
    for (let c = 0; c < 4; c++)
      for (let r = 0; r < 4; r++) {
        let s = 0;
        for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k];
        o[c * 4 + r] = s;
      }
    return o;
  };
  let X = new Float32Array(9000),
    Y = new Float32Array(9000),
    Q = new Float32Array(9000),
    S = new Float32Array(9000);
  function verts(m, p, n) {
    const N = p.length / 3;
    if (X.length < N) {
      X = new Float32Array(N);
      Y = new Float32Array(N);
      Q = new Float32Array(N);
      S = new Float32Array(N);
    }
    for (let i = 0, k = 0; i < N; i++, k += 3) {
      const x = p[k],
        y = p[k + 1],
        z = p[k + 2],
        w = 1 / (m[3] * x + m[7] * y + m[11] * z + m[15]);
      X[i] = ((m[0] * x + m[4] * y + m[8] * z + m[12]) * w + 1) * 0.5 * W;
      Y[i] = (1 - (m[1] * x + m[5] * y + m[9] * z + m[13]) * w) * 0.5 * H;
      Q[i] = w;
    }
  }
  function shade(m, n) {
    const N = n.length / 3;
    for (let i = 0, k = 0; i < N; i++, k += 3) {
      const a = n[k] / 127,
        b = n[k + 1] / 127,
        c = n[k + 2] / 127,
        x = m[0] * a + m[4] * b + m[8] * c,
        y = m[1] * a + m[5] * b + m[9] * c,
        z = m[2] * a + m[6] * b + m[10] * c,
        u = z * 0.5 + 0.5;
      S[i] =
        79 *
        (0.58 * (u + 0.64 * (1 - u)) +
          0.72 * Math.max(0, x * SUN[0] + y * SUN[1] + z * SUN[2]) +
          0.2 * Math.max(0, x * RIM[0] + y * RIM[1] + z * RIM[2]));
    }
  }
  function tris(T3, sign, R, flat) {
    for (let t = 0; t < T3.length; t += 3) {
      const a = T3[t],
        b = T3[t + 1],
        c = T3[t + 2],
        x0 = X[a],
        y0 = Y[a],
        dx1 = X[b] - x0,
        dy1 = Y[b] - y0,
        dx2 = X[c] - x0,
        dy2 = Y[c] - y0,
        area = dx1 * dy2 - dx2 * dy1;
      if (flat ? !area : area * sign >= 0) continue;
      const x1 = X[b],
        x2 = X[c],
        y1 = Y[b],
        y2 = Y[c],
        L = Math.max(0, Math.ceil(Math.min(x0, x1, x2) - 0.5)),
        E = Math.min(W - 1, Math.floor(Math.max(x0, x1, x2) - 0.5)),
        T = Math.max(0, Math.ceil(Math.min(y0, y1, y2) - 0.5)),
        B = Math.min(H - 1, Math.floor(Math.max(y0, y1, y2) - 0.5));
      if (L > E || T > B) continue;
      const k = 1 / area,
        ux = dy2 * k,
        uy = -dx2 * k,
        vx = -dy1 * k,
        vy = dx1 * k,
        q0 = Q[a],
        qu = Q[b] - q0,
        qv = Q[c] - q0,
        s0 = S[a],
        su = S[b] - s0,
        sv = S[c] - s0,
        qx = qu * ux + qv * vx,
        sx = su * ux + sv * vx;
      for (let y = T; y <= B; y++) {
        const py = y + 0.5 - y0;
        let u = (L + 0.5 - x0) * ux + py * uy,
          v = (L + 0.5 - x0) * vx + py * vy,
          q = q0 + u * qu + v * qv,
          s = s0 + u * su + v * sv,
          o = y * W + L;
        for (let x = L; x <= E; x++, o++, u += ux, v += vx, q += qx, s += sx)
          if (u >= 0 && v >= 0 && u + v <= 1) {
            if (flat) C[o] = flat;
            else if (q > Z[o]) {
              Z[o] = q;
              C[o] = R[s < 0 ? 0 : s > 129 ? 129 : s | 0];
              if (I) I[o] = id;
            }
          }
      }
    }
  }
  function lines(m, p, col, al, test, t = 1) {
    // blends a line, t pixels wide, over what is there
    const r = Math.round(col[0] * 255),
      g = Math.round(col[1] * 255),
      b = Math.round(col[2] * 255);
    verts(m, p);
    for (let i = 0; i < p.length / 3; i += 2) {
      const j = i + 1,
        dx = X[j] - X[i],
        dy = Y[j] - Y[i],
        n = Math.max(1, Math.ceil(Math.max(Math.abs(dx), Math.abs(dy)))),
        ax = dx / n,
        ay = dy / n,
        up = Math.abs(dx) >= Math.abs(dy),
        aq = (Q[j] - Q[i]) / n;
      let x = X[i],
        y = Y[i],
        q = Q[i];
      for (let k = 0; k < n; k++, x += ax, y += ay, q += aq) {
        for (let h = 0; h < t; h++) {
          const u = (up ? x : x + h - (t - 1) / 2) | 0,
            v = (up ? y + h - (t - 1) / 2 : y) | 0;
          if (u < 0 || v < 0 || u >= W || v >= H || x < 0 || y < 0) continue;
          const o = v * W + u;
          if (test && q * 1.0007 < Z[o]) continue;
          const c = C[o],
            A = c >>> 24,
            na = al * 255 + A * (1 - al),
            f = na ? (al * 255) / na : 0;
          C[o] =
            ((Math.round(na) << 24) |
              (Math.round(((c >> 16) & 255) * (1 - f) + b * f) << 16) |
              (Math.round(((c >> 8) & 255) * (1 - f) + g * f) << 8) |
              Math.round((c & 255) * (1 - f) + r * f)) >>>
            0;
        }
      }
    }
  }
  // Ink along every edge where one piece ends or steps back behind another. t: half width in pixels, step: how deep a step counts, in mm
  function ink(col, t, step) {
    const E = new Uint8Array(W * H),
      c = pack(col),
      disc = r => {
        const d = [];
        for (let y = -Math.ceil(r); y <= r; y++) for (let x = -Math.ceil(r); x <= r; x++) if (x * x + y * y <= r * r) d.push([x, y]);
        return d;
      };
    for (let y = 1; y < H - 1; y++)
      for (let x = 1, o = y * W + 1; x < W - 1; x++, o++) {
        const a = I[o],
          r = I[o + 1],
          d = I[o + W];
        if (a !== r || a !== d) E[o] = !a || !r || !d ? 2 : 1;
        else if (a) {
          const q = Z[o],
            k = step * q * q;
          if (
            (I[o - 1] === a && Math.abs(Z[o + 1] + Z[o - 1] - 2 * q) > k) ||
            (I[o - W] === a && Math.abs(Z[o + W] + Z[o - W] - 2 * q) > k)
          )
            E[o] = 1;
        }
      }
    const D = [null, disc(t * 0.7), disc(t)];
    for (let y = 1; y < H - 1; y++)
      for (let x = 1; x < W - 1; x++) {
        const e = E[y * W + x];
        if (e)
          for (const [u, v] of D[e]) {
            const X_ = x + u,
              Y_ = y + v;
            if (X_ >= 0 && Y_ >= 0 && X_ < W && Y_ < H) C[Y_ * W + X_] = c;
          }
      }
  }
  // tree: the pieces; vp: camera matrix; o: { w, h, look, shadow, grid, under } in real pixels
  function draw(cv, tree, vp, o) {
    const t = o.line || 1;
    W = o.w;
    H = o.h;
    if (cv.width !== W) cv.width = W;
    if (cv.height !== H) cv.height = H;
    const n = W * H;
    if (Z.length < n) {
      Z = new Float32Array(n);
      C = new Uint32Array(n);
    }
    Z.fill(0, 0, n);
    C.fill(0, 0, n);
    I = o.outline ? new Uint16Array(n) : null;
    id = 0;
    const list = tree.children.map(q => [q, mul(vp, q.matrix.elements)]);
    if (o.shadow) {
      const F = pack([0.05, 0.07, 0.09], o.shadow),
        P = [1, 0, 0, 0, 0, 1, 0, 0, -SUN[0] / SUN[2], -SUN[1] / SUN[2], 0, 0, 0, 0, 0, 1],
        fp = mul(vp, P);
      for (const [q] of list)
        if (q.isMesh) {
          verts(mul(fp, q.matrix.elements), q.geometry.attributes.position.array);
          tris(q.geometry.index.array, 1, null, F);
        }
    }
    for (const g of o.grid || []) lines(vp, g.p, rgb(g.c), g.a, false, t);
    for (const [q, m] of list)
      if (q.isMesh) {
        const e = q.matrix.elements,
          g = q.geometry;
        id++;
        verts(m, g.attributes.position.array);
        shade(e, g.attributes.normal.array);
        const d = e[0] * (e[5] * e[10] - e[6] * e[9]) - e[4] * (e[1] * e[10] - e[2] * e[9]) + e[8] * (e[1] * e[6] - e[2] * e[5]);
        tris(g.index.array, d < 0 ? -1 : 1, ramp(q.userData.tint || o.look[q.userData.c] || q.userData.c, o.soft));
      }
    const dark = rgb(o.look.line);
    for (const [q, m] of list) if (!q.isMesh) lines(m, q.geometry.attributes.position.array, dark, o.look.ink, true, t);
    if (o.outline) ink(dark, o.outline, o.step || 1.2);
    I = null;
    for (const g of o.over || []) lines(vp, g.p, rgb(g.c), 1, g.test, t);
    cv.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(C.buffer, 0, n * 4), W, H), 0, 0);
    return cv;
  }
  return { draw };
})();
