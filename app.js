{
  const $ = i => document.getElementById(i),
    esc = t => String(t).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`),
    STEPS = ['Style', 'Devices', 'Base', 'Add-ons', 'Print'],
    IDS = STEPS.map(x => x.toLowerCase()),
    // Line icons from lucide (ISC licence), all at one size and stroke
    ICON = Object.fromEntries(
      Object.entries({
        plus: '<path d="M5 12h14M12 5v14"/>',
        minus: '<path d="M5 12h14"/>',
        down: '<path d="m6 9 6 6 6-6"/>',
        get: '<path d="M12 15V3M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5"/>',
      }).map(([k, v]) => [k, `<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${v}</svg>`]),
    ),
    // A caption of one sentence carries no full stop
    cap = t => (/[.?!] /.test(t) ? t : t.replace(/\.$/, '')),
    grams = g => `${Math.round(g / 10) * 10} g`;
  const START = {
    step: 0,
    style: 'round',
    devices: [
      { type: 'iphone', model: 'iPhone 17', how: 'magsafe', cup: 'any', case: 0 },
      { type: 'airpods', model: 'AirPods Pro 3', how: 'magsafe', case: 0 },
      { type: 'watch' },
    ],
    ipad: false,
    base: 'shot',
    top: '',
    shape: 'straight',
    sides: [],
    spots: 0,
    extras: {},
  };
  const MAX = 8,
    SIDES = ['', 'top-pen-cup', 'top-hooks', 'top-fir', 'top-stepped-fir'];
  const SPARES = [
    ['*-magsafe-holder-right', 'MagSafe holder'],
    ['*-watch-holder-right', 'Watch holder'],
    ['*-double-level-75mm', 'Extra level, 2 sockets'],
    ['*-bend', 'Bend'],
  ];
  const TOPS = [
    ['', 'Key dish', 'Keys, rings, loose change'],
    ['top-pen-cup', 'Pen cup', 'Pens and scissors'],
    ['top-hooks', 'Twig hooks', 'Keys, lanyards, earphones'],
    ['top-charging-stand', 'Plug-in stand', 'One more phone, on a cable'],
    ['top-fir', 'Fir tree', 'Just for looks'],
    ['top-stepped-fir', 'Stepped fir', 'Just for looks'],
  ];
  const BASES = [
    [
      'roots',
      'Printed roots',
      'Nothing extra to buy, light and quick to print. Hold the trunk with your other hand when you take a device.',
      'roots',
    ],
    [
      'sand',
      'Filled with sand',
      'Heavier. Sand or fine gravel you may already have. You still need your other hand for the iPhone.',
      'weighted',
    ],
    ['shot', 'Filled with steel shot', '', 'weighted'],
  ];
  const CASES = [
    [0, 'No case'],
    [1, 'Thin, 1 mm'],
    [1.5, '1.5 mm'],
    [2, 'Normal, 2 mm'],
    [2.5, '2.5 mm'],
    [3, 'Thick, 3 mm'],
  ];
  let D,
    S,
    saver = null,
    busy = false,
    says = '',
    spares = false;
  const KEY = 'apple-tree-2',
    VERSION = '30 December 2026';
  const span = (a, b) => (b < 10 ? `${a.toFixed(1)}–${b.toFixed(1)} h` : `${Math.round(a)}–${Math.round(b)} h`);
  const info = d => (d.type === 'iphone' ? D.iphones : D.airpods).find(x => x.name === d.model);
  const whole = s =>
      Object.assign({}, s, { devices: s.devices.concat(Array.from({ length: s.spots }, () => ({ type: 'spare' }))) }),
    make = (x = {}) => Plan.make(D, whole(Object.assign({}, S, x)));
  const mine = () => {
    const m = new Map();
    S.devices
      .map(Plan.label)
      .concat(S.ipad ? ['iPad'] : [])
      .forEach(x => m.set(x, (m.get(x) || 0) + 1));
    return [...m].map(([x, n]) => (n > 1 ? `${n} × ${x}` : x)).join(', ');
  };
  const good = () => (S.devices.length || S.ipad) && !!Plan.layout(D, whole(S));
  const save = () => {
    try {
      localStorage.setItem(KEY, JSON.stringify(S));
    } catch (e) {}
  };

  function clean(s) {
    // keep only what the kit can build
    s = Object.assign({}, START, s);
    s.devices = (s.devices || []).filter(d => d.type === 'watch' || info(d)).slice(0, MAX);
    s.sides = (s.sides || []).filter(t => SIDES.includes(t));
    s.extras = s.extras || {};
    s.spots = Math.max(0, Math.min(MAX, s.spots | 0));
    for (const d of s.devices)
      if (d.type !== 'watch') {
        const m = info(d);
        if (!m.magsafe) d.how = 'cable';
        if (!m.fitted_cases_mm.includes(d.case)) d.case = 0;
      }
    s.step = Math.max(0, Math.min(4, s.step | 0));
    return s;
  }
  // A change that can't be built is taken back, with the reason
  function change(f, focus) {
    const old = JSON.stringify(S);
    f();
    S = clean(S);
    says = '';
    const w = S.devices.length || S.ipad ? Plan.why(D, whole(S)) : '';
    if (w) {
      S = JSON.parse(old);
      says =
        w === 'cables'
          ? `One trunk takes ${Plan.CABLES} cables, and this tree has them all. A second tree takes the rest.`
          : "That doesn't fit on this tree without two things touching. Take something else off first, or start a second tree.";
    }
    render(focus);
  }
  function go(n) {
    says = '';
    S.step = n;
    render();
    try {
      history.replaceState(null, '', '#' + IDS[n]);
    } catch (e) {}
    scrollTo(0, 0);
  }

  const card = (id, on, img, title, text, cls = '') =>
    `<button type="button" class="card ${cls}" id="${id}" aria-pressed="${on}"><img src="pics/${img}.webp" alt=""><b>${title}</b><span>${text}</span></button>`;
  const opt = (v, t, on, off) => `<option value="${esc(v)}"${on ? ' selected' : ''}${off ? ' disabled' : ''}>${esc(t)}</option>`;
  const seg = (id, items, now) =>
    `<div class="seg" role="group">${items.map(([v, t, off]) => `<button type="button" id="${id}-${v}" aria-pressed="${v === now}"${off ? ' disabled' : ''}>${t}</button>`).join('')}</div>`;

  const screens = [
    () =>
      `<div class="head intro"><h1>Apple Tree <span>3D printable charging stand</span></h1><p>Modular and customizable. Stack the levels you need for your iPhone, AirPods, Apple Watch and iPad, and swap or add pieces whenever you like. The cables run inside the trunk.</p><p>Design yours here, then download the print files and a picture manual.</p></div><section><h2>Pick a style</h2><div class="cards two">${card('s-round', S.style === 'round', 'style-round', 'Round', 'Turned and smooth')}${card('s-blocky', S.style === 'blocky', 'style-blocky', 'Blocky', 'Squares and steps')}</div></section>`,
    () => {
      const full = Plan.plugs(S) >= Plan.CABLES;
      const rows = S.devices
        .map((d, i) => {
          if (d.type === 'watch')
            return `<div class="dev"><div class="row"><h3>Apple Watch</h3><button type="button" class="x" id="d${i}-x" aria-label="Remove Apple Watch">Remove</button></div><p class="soft">It hangs on Apple's round Watch charger, with the band open or closed</p></div>`;
          const m = info(d),
            ip = d.type === 'iphone',
            all = ip ? D.iphones : D.airpods;
          let more = '';
          if (!m.magsafe) more += `<p class="soft">${m.name} can't hang on MagSafe here, so it gets a cable</p>`;
          else if (d.how === 'magsafe' && ip) more += `<p class="soft">In a case, it has to be a MagSafe one</p>`;
          else if (d.how === 'magsafe' && m.note) more += `<p class="soft">${esc(cap(m.note))}</p>`;
          if (d.how === 'cable' && ip) {
            more += seg(
              `d${i}-cup`,
              [
                ['any', 'Fits any iPhone'],
                ['fit', 'Exact fit'],
              ],
              d.cup || 'any',
            );
            more +=
              (d.cup || 'any') === 'any'
                ? `<p class="soft">${d.model === 'iPhone Duo' ? 'Takes the Duo closed and without a case' : 'With or without a case, up to 3 mm thick. Still fits after your next upgrade.'}</p>`
                : '';
          }
          if (d.how === 'cable' && (!ip || d.cup === 'fit'))
            more += `<label for="d${i}-case">Case thickness<select id="d${i}-case">${CASES.filter(c =>
              m.fitted_cases_mm.includes(c[0]),
            )
              .map(c => opt(c[0], c[1], c[0] === (d.case || 0)))
              .join('')}</select></label>`;
          return `<div class="dev"><div class="row"><select id="d${i}-model" aria-label="${ip ? 'iPhone' : 'AirPods'} model">${all.map(x => opt(x.name, x.name, x.name === d.model)).join('')}</select><button type="button" class="x" id="d${i}-x" aria-label="Remove ${esc(d.model)}">Remove</button></div>${seg(
            `d${i}-how`,
            [
              ['magsafe', 'MagSafe', !m.magsafe],
              ['cable', m.plug === 'Lightning' ? 'Lightning cable' : 'USB-C cable'],
            ],
            d.how,
          )}${more}</div>`;
        })
        .join('');
      const ipad = S.ipad
        ? `<div class="dev"><div class="row"><h3>iPad</h3><button type="button" class="x" id="ipad-x" aria-label="Remove iPad">Remove</button></div><p class="soft">Any size, up to 18 mm thick with its case. It leans on the back of the tree, screen facing backward, on a USB-C cable.</p></div>`
        : '';
      const msg =
        !S.devices.length && !S.ipad
          ? '<p class="note">Add at least one device</p>'
          : full && !says
            ? `<p class="note">That's ${Plan.CABLES} cables, all that one trunk takes</p>`
            : '';
      return `<div class="head"><h1>What do you charge?</h1><p>Add everything that should hang on the tree, up to ${Plan.CABLES} devices. It grows a level when it needs one.</p></div><div class="stack">${rows}${ipad}</div><div class="add"><button type="button" class="btn" id="add-iphone">${ICON.plus}iPhone</button><button type="button" class="btn" id="add-airpods">${ICON.plus}AirPods</button><button type="button" class="btn" id="add-watch">${ICON.plus}Watch</button><button type="button" class="btn" id="add-ipad"${S.ipad ? ' disabled' : ''}>${ICON.plus}iPad</button></div>${msg}`;
    },
    () => {
      const p = make(),
        one = p.tip.shot && p.tip.shot.worst >= 1.3 && !p.cable,
        tall = p.height > 330;
      return `<div class="head"><h1>What should it stand on?</h1><p>More weight means a steadier tree</p></div><div class="stack">${BASES.map(([v, t, x, i]) => card('b-' + v, S.base === v, `base-${S.style}-${i}`, t, (x && tall && v === 'roots' ? 'Nothing extra to buy. Your tree is tall, so on these it stands least steady of the three. Always hold the trunk.' : x) || (one ? 'The steadiest. Devices should come off with one hand. About 4.5 kg of steel shot and some rubber feet to buy.' : 'The steadiest. About 4.5 kg of steel shot and some rubber feet to buy. With your devices, still hold the trunk when you take one.'), 'wide')).join('')}</div>`;
    },
    () => {
      const p = make(),
        dish = Plan.dish(S),
        bend = p.shape === 'bend',
        name = v => TOPS.find(t => t[0] === v),
        pic = v => v || 'top-' + dish;
      const tops = TOPS.map(([v, t, x]) => card('t-' + (v || 'dish'), p.top === (v || dish), pic(v), t, x)).join('');
      const row = (kind, id, title, text, n, img) =>
        `<li>${img ? `<img src="pics/${img}.webp" alt="">` : '<i></i>'}<span><b>${title}</b>${text ? `<small>${text}</small>` : ''}</span><span class="step"><button type="button" id="${kind}-${id || 'dish'}-less" data-k="${kind}" data-id="${id}" data-d="-1" aria-label="One less: ${title}"${n ? '' : ' disabled'}>${ICON.minus}</button><output${n ? ' class="on"' : ''}>${n}</output><button type="button" id="${kind}-${id || 'dish'}-more" data-k="${kind}" data-id="${id}" data-d="1" aria-label="One more: ${title}">${ICON.plus}</button></span></li>`;
      const cnt = v => S.sides.filter(t => t === v).length,
        ex = v => S.extras[v] || 0;
      return `<div class="head"><h1>Add what you like</h1><p>Everything clicks on and off, so you can also print more later</p></div>
<section><h2>On top</h2>${bend ? '<p class="soft">The bend carries a key dish. Choose Straight for the other tops.</p>' : `<div class="cards three">${tops}</div>`}<div class="field"><span id="h-name">Shape of the trunk</span>${seg(
        'h',
        [
          ['straight', 'Straight'],
          ['bend', 'Bend'],
        ],
        p.shape,
      ).replace('role="group"', 'role="group" aria-labelledby="h-name"')}</div></section>
<section><h2>Side branches</h2><p class="soft">Each one slides into a socket on the trunk and carries a small top of its own</p><ul class="rows">${SIDES.map(v => row('side', v, name(v)[1], name(v)[2], cnt(v), pic(v))).join('')}</ul></section>
<section><h2>Room to grow</h2><ul class="rows">${row('spot', 'spot', 'Free spot', 'An empty socket with room for one more iPhone on MagSafe', S.spots, 'spot-' + S.style)}</ul></section>
<details id="spares"${spares ? ' open' : ''}><summary>Spares to swap in${ICON.down}</summary><p class="soft">Printed along with the tree, but not on it</p><ul class="rows">${TOPS.map(([v, t]) => row('extra', v, t, '', ex(v), pic(v))).join('')}${SPARES.map(([v, t]) => row('extra', v, t, '', ex(v), v.replace('*', 'part-' + S.style))).join('')}</ul></details>`;
    },
    () => {
      const p = make(),
        n = p.count;
      return `<div class="head"><h1>Your Apple Tree is ready to print</h1><p>${esc(mine())}</p></div>
<dl class="figs"><div><dt>Pieces</dt><dd>${n}</dd></div><div><dt>Height</dt><dd>${Math.round(p.tall)} mm</dd></div><div><dt>PETG</dt><dd>${grams(p.grams)}</dd></div><div><dt>Printing, fast to ordinary printer</dt><dd>${span(p.hours * 0.45, p.hours)}</dd></div></dl>
<p class="note"><b>Print the two click testers first.</b> This design is new and hasn't been test printed yet, so check that the click works on your printer before you print the rest.</p>
${p.one ? '' : `<p class="note"><b>This tree needs two hands.</b> Hold the trunk while you take a device off, or the tree can tip.${p.height > 330 ? ' It is a tall one, so keep it away from the edge of the desk.' : ''}</p>`}
<section><div class="acts"><button class="btn main" type="button" id="zip">Download everything</button><button class="btn" type="button" id="manual">Open the manual</button></div><p class="soft" id="zipmsg" role="status">One zip with every print file and the manual. The manual shows your tree step by step, in pictures.</p></section>
<section><h2>Print</h2><p class="soft">In PETG with a 0.4 mm nozzle, 0.2 mm layers, no supports, as the pieces lie in the files. Weight and time are for one piece, on a fast and on an ordinary printer. ${S.base === 'roots' ? (S.ipad ? 'A 140 × 130 mm bed is enough.' : 'A 140 × 120 mm bed is enough.') : 'The base needs a 180 × 180 mm bed.'}</p><ul class="list parts"><li class="hd" aria-hidden="true"><span>Qty</span><span>Piece</span><span>Weight</span><span>Time</span><span>File</span></li>${p.pieces.map(x => `<li><span class="n">${x.n}×</span><span class="t">${esc(x.name)}<small>${x.walls} walls, ${x.infill}% infill${x.brim ? ', <b>switch the brim on</b>' : ''}</small></span><span class="v">${x.g} g</span><span class="v">${span(x.h * 0.45, x.h)}</span><button type="button" class="get" data-f="${esc(x.id)}" aria-label="Download ${esc(x.name)}">${ICON.get}3MF</button></li>`).join('')}</ul></section>
<section><h2>Have ready</h2><ul class="list">${p.buy.map(x => `<li><span class="n">${x.n}×</span><span class="t">${esc(x.name)}<small>${esc(cap(x.note))}</small></span></li>`).join('')}</ul></section>
<p class="soft fine">Sizes, strength and steadiness come from drawings and simulation, not from a printed tree. An independent project, not made by or linked to Apple. Files of ${VERSION}.</p>
<p><button type="button" class="x" id="again">Start over with a new tree</button></p>`;
    },
  ];

  function render(focus) {
    const ok = good();
    if (!ok && S.step > 1) S.step = 1;
    $('nav').innerHTML = STEPS.map(
      (t, i) =>
        `<button type="button" id="n${i}" class="${i < S.step ? 'done' : ''}"${i === S.step ? ' aria-current="step"' : ''}${!ok && i > 1 ? ' disabled' : ''}>${t}</button>`,
    ).join('');
    $('panel').innerHTML = screens[S.step]();
    $('says').textContent = says;
    $('says').hidden = !says;
    $('back').hidden = !S.step;
    $('next').hidden = S.step === 4;
    $('next').disabled = S.step === 1 && !ok;
    $('next').textContent = S.step === 3 ? 'Get my files' : 'Next';
    if (focus) $(focus)?.focus({ preventScroll: true });
    save();
    later();
  }

  // The page answers a click at once. The 3D view and the small pictures follow, and a newer change replaces one that still waits.
  let turn = 0,
    shown = '';
  const keyOf = st =>
      JSON.stringify([st, S.devices.map(d => [Plan.kindOf(d), d.model]), S.ipad, S.base, S.top, S.shape, S.sides, S.spots]),
    small = new Map(),
    quiet = f => new Promise(r => setTimeout(r, f));
  // The title block in the corner of the drawing
  function plate(p) {
    $('plate').hidden = !p;
    if (!p) return;
    $('p-name').textContent = `Apple Tree, ${S.style}`;
    $('p-tall').textContent = `${Math.round(p.tall)} mm`;
    $('p-g').textContent = grams(p.grams);
    $('p-n').textContent = p.count;
  }
  async function later() {
    const my = ++turn;
    await quiet(0);
    if (my !== turn) return;
    if (!(S.devices.length || S.ipad)) return plate();
    try {
      const k = keyOf(S.style),
        p = make();
      if (p) {
        plate(p);
        if (k !== shown) {
          shown = k;
          Stage.show(p);
        }
      }
    } catch (e) {
      console.error(e);
    }
    if (S.step === 0)
      for (const st of ['round', 'blocky'])
        try {
          const k = keyOf(st) + document.documentElement.dataset.theme + matchMedia('(prefers-color-scheme:dark)').matches;
          if (!small.has(k)) {
            await quiet(450);
            if (my !== turn) return;
            const p = make({ style: st });
            if (p) small.set(k, await Stage.thumb(p));
          }
          const i = document.querySelector(`#s-${st} img`);
          if (my === turn && i && small.get(k)) i.src = small.get(k);
        } catch (e) {
          console.error(e);
        }
  }
  async function give(name, blob) {
    if (window.claude?.use) {
      saver = saver || (await window.claude.use('downloads'));
      if (!saver) throw Error('blocked');
      return saver.save({ filename: name, data: blob });
    }
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 6e4);
  }
  // Print files travel in packs: one for each fitted cup, and one each for the round, blocky and shared parts
  let lib;
  const jszip = () =>
    (lib =
      lib ||
      new Promise((ok, no) => {
        const e = document.createElement('script');
        e.src = 'jszip.min.js';
        e.onload = ok;
        e.onerror = () => {
          lib = null;
          no(Error('missing'));
        };
        document.head.append(e);
      }));
  const packs = {},
    packOf = id =>
      id.includes('-case-')
        ? id.replace(/-case-.*/, '')
        : /^(round|blocky)/.test(id)
          ? id.match(/^\w+/)[0] + '-parts'
          : 'shared-parts';
  const pack = k =>
    (packs[k] =
      packs[k] ||
      fetch(`packs/${k}.zip`)
        .then(r => {
          if (!r.ok) throw Error('missing');
          return r.arrayBuffer();
        })
        .then(async b => {
          await jszip();
          return JSZip.loadAsync(b);
        })
        .catch(e => {
          delete packs[k];
          throw e;
        }));
  const file = async id => {
    const f = (await pack(packOf(id))).file(id + '.3mf');
    if (!f) throw Error('missing');
    return f.async('arraybuffer');
  };
  const why = e =>
    e?.message === 'drawing'
      ? "The manual couldn't be drawn. Reload the page and try again."
      : /blocked|missing/.test(e?.message)
      ? "The files can't be downloaded from here. Ask whoever sent you this page to invite you to it, or to send you the files."
      : "The download didn't start. Try again.";
  // The manual is drawn from the visitor's own pieces, only when it is asked for
  let pen;
  const manual = async p => {
    if (typeof THREE === 'undefined') throw Error('drawing');
    await (pen =
      pen ||
      new Promise((ok, no) => {
        const e = document.createElement('script');
        e.src = 'manual.js';
        e.onload = ok;
        e.onerror = () => {
          pen = null;
          no(Error('drawing'));
        };
        document.head.append(e);
      }));
    try {
      return await Manual.book(p, mine(), VERSION);
    } catch (e) {
      console.error(e);
      throw Error('drawing');
    }
  };
  async function openManual() {
    const b = $('manual'),
      m = $('zipmsg'),
      box = $('book');
    b.disabled = true;
    b.textContent = 'Drawing the manual';
    try {
      await quiet(30);
      const html = await manual(make()),
        root = box.querySelector('div').shadowRoot || box.querySelector('div').attachShadow({ mode: 'open' });
      root.innerHTML = `<style>${Manual.CSS}</style><main class="book">${html}</main>`;
      box.showModal();
      box.scrollTop = 0;
    } catch (e) {
      m.textContent = why(e);
    }
    b.disabled = false;
    b.textContent = 'Open the manual';
  }
  async function zip() {
    if (busy) return;
    busy = true;
    const p = make(),
      b = $('zip'),
      m = $('zipmsg');
    b.disabled = true;
    try {
      await jszip();
      const z = new JSZip();
      let k = 0;
      m.textContent = 'Drawing the manual';
      await quiet(30);
      const html = await manual(p);
      z.file('1 Manual.html', await Manual.file(html));
      await Promise.all(
        p.pieces.map(async x => {
          z.file(`Print files/${x.n}x ${x.id}.3mf`, await file(x.id));
          m.textContent = `Packing ${++k} of ${p.pieces.length} files`;
        }),
      );
      await give(`apple-tree-${S.style}.zip`, await z.generateAsync({ type: 'blob' }));
      m.textContent = 'Done. Open the manual in the zip first.';
    } catch (e) {
      m.textContent = why(e);
    }
    b.disabled = false;
    busy = false;
  }

  document.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b || !D) return;
    const id = b.id,
      m = id.match(/^d(\d)-(x|how|cup)-?(.*)$/);
    if (b.dataset.k) {
      const { k, id: v } = b.dataset,
        d = +b.dataset.d;
      change(() => {
        if (k === 'spot') S.spots += d;
        else if (k === 'extra') S.extras = Object.assign({}, S.extras, { [v]: Math.max(0, Math.min(9, (S.extras[v] || 0) + d)) });
        else if (d > 0) S.sides = S.sides.concat(v);
        else {
          const i = S.sides.lastIndexOf(v);
          S.sides = S.sides.filter((_, j) => j !== i);
        }
      }, id);
      if (document.activeElement?.disabled || document.activeElement === document.body)
        $(id.replace('-less', '-more'))?.focus({ preventScroll: true });
    } else if (b.dataset.f) {
      file(b.dataset.f)
        .then(x => give(b.dataset.f + '.3mf', new Blob([x])))
        .catch(err => {
          $('zipmsg').textContent = why(err);
          $('zipmsg').scrollIntoView({ block: 'center' });
        });
    } else if (id === 'again') {
      S = clean(JSON.parse(JSON.stringify(START)));
      spares = false;
      go(0);
      $('n0')?.focus({ preventScroll: true });
    } else if (id === 'next') go(S.step + 1);
    else if (id === 'back') go(S.step - 1);
    else if (id === 'zip') zip();
    else if (id === 'manual') openManual();
    else if (id === 'book-x') $('book').close();
    else if (/^n\d$/.test(id)) go(+id[1]);
    else if (id.startsWith('s-')) change(() => (S.style = id.slice(2)), id);
    else if (id.startsWith('b-')) change(() => (S.base = id.slice(2)), id);
    else if (id.startsWith('t-')) change(() => (S.top = id === 't-dish' ? '' : id.slice(2)), id);
    else if (id.startsWith('h-')) change(() => (S.shape = id.slice(2)), id);
    else if (id === 'add-ipad') change(() => (S.ipad = true), 'next');
    else if (id === 'ipad-x') change(() => (S.ipad = false), 'add-ipad');
    else if (id.startsWith('add-'))
      change(() => {
        const t = id.slice(4),
          w = START.devices.find(d => d.type === t),
          last = S.devices.filter(d => d.type === t).pop();
        S.devices.push(Object.assign({}, last || w));
      }, id);
    else if (m)
      change(
        () => {
          const i = +m[1];
          if (m[2] === 'x') S.devices.splice(i, 1);
          else S.devices[i][m[2]] = m[3];
        },
        m[2] === 'x' ? 'next' : id,
      );
  });
  document.addEventListener('change', e => {
    const m = e.target.id.match(/^d(\d)-(model|case)$/);
    if (m)
      change(() => {
        const d = S.devices[+m[1]];
        d[m[2]] = m[2] === 'case' ? +e.target.value : e.target.value;
      }, e.target.id);
  });
  document.addEventListener(
    'toggle',
    e => {
      if (e.target.id === 'spares') spares = e.target.open;
    },
    true,
  );
  addEventListener('hashchange', () => {
    const n = IDS.indexOf(location.hash.slice(1));
    if (n >= 0 && S && n !== S.step) {
      S.step = n;
      render();
    }
  });

  async function start(kept) {
    try {
      for (const cache of ['default', 'reload']) {
        const r = await fetch('data.json', { cache });
        D = await r.json();
        if (D.pairs) break;
      }
      if (!D.pairs) throw Error('old');
    } catch (e) {
      $('panel').insertAdjacentHTML('beforeend', '<p class="note">The parts list didn\'t load. Reload the page.</p>');
      return;
    }
    let s = kept;
    if (!s)
      try {
        s = JSON.parse(localStorage.getItem(KEY));
      } catch (e) {}
    S = clean(JSON.parse(JSON.stringify(s && s.devices ? s : START)));
    const h = IDS.indexOf(location.hash.slice(1));
    if (h >= 0) S.step = h;
    try {
      window.claude?.hot?.snapshot(() => S);
    } catch (e) {}
    render();
  }
  window.claude?.hot?.ready ? window.claude.hot.ready(start) : start(window.claude?.hot?.data);
}
