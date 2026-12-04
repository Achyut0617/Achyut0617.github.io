// Edge inference lab: a tiny pose classifier that really runs, with live weight quantization.
(() => {
  const cv = document.getElementById('lab');
  if (!cv) return;
  const ctx = cv.getContext('2d');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const LAYERS = [6, 10, 8, 4];
  const LABELS = ['knee extension', 'bicep curl', 'sit-to-stand', 'rest'];
  const SHORT = ['knee ext.', 'curl', 'sit-stand', 'rest'];
  const C = { cyan: '#63C7D6', violet: '#B79CF0', needle: '#F2B544', ink: '#E6EEF2', dim: '#93A5B3', rule: '#253847' };

  // Seeded weights so every visitor sees the same network.
  let seed = 20260424;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(2 * Math.PI * rnd());
  const base = [];
  for (let l = 0; l < LAYERS.length - 1; l++) {
    const n = LAYERS[l], m = LAYERS[l + 1], s = 1.6 / Math.sqrt(n);
    base.push({ W: Array.from({ length: m }, () => Array.from({ length: n }, () => gauss() * s)),
                b: Array.from({ length: m }, () => gauss() * 0.15) });
  }
  const PARAMS = base.reduce((a, L) => a + L.W.length * L.W[0].length + L.b.length, 0);

  function fp16(x) {
    if (x === 0) return 0;
    const e = Math.floor(Math.log2(Math.abs(x)));
    const step = Math.pow(2, e - 10);
    return Math.round(x / step) * step;
  }
  function quantize(bits) {
    return base.map(L => {
      if (bits === 32) return L;
      if (bits === 16) return { W: L.W.map(r => r.map(fp16)), b: L.b.map(fp16) };
      const qmax = Math.pow(2, bits - 1) - 1;
      const all = L.W.flat();
      const scale = Math.max(...all.map(Math.abs)) / qmax;
      const q = v => Math.max(-qmax - 1, Math.min(qmax, Math.round(v / scale))) * scale;
      return { W: L.W.map(r => r.map(q)), b: L.b.map(fp16) };
    });
  }
  function forward(net, x) {
    const acts = [x];
    let a = x;
    net.forEach((L, i) => {
      const z = L.W.map((row, j) => row.reduce((s, w, k) => s + w * a[k], L.b[j]));
      if (i < net.length - 1) a = z.map(Math.tanh);
      else { const mx = Math.max(...z); const e = z.map(v => Math.exp(v - mx)); const s = e.reduce((p, q) => p + q, 0); a = e.map(v => v / s); }
      acts.push(a);
    });
    return acts;
  }

  let bits = 32, net = base;
  let px = 0.35, py = 0.45, vx = 0, vy = 0, lastInput = -1e9, t = 0;
  let w = 0, h = 0, pos = [], pulses = [];

  function size() {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    w = cv.clientWidth; h = cv.clientHeight;
    cv.width = w * dpr; cv.height = h * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const left = 34, right = w - Math.min(190, w * 0.36), top = 26, bottom = h - 26;
    pos = LAYERS.map((n, l) => Array.from({ length: n }, (_, i) => ({
      x: left + (right - left) * l / (LAYERS.length - 1),
      y: top + (bottom - top) * (n === 1 ? 0.5 : i / (n - 1)) })));
  }
  function inputs() {
    const x = px * 2 - 1, y = py * 2 - 1;
    return [x, y, Math.max(-1, Math.min(1, vx * 8)), Math.max(-1, Math.min(1, vy * 8)), Math.sin(Math.PI * x), Math.cos(Math.PI * y)];
  }

  const roMem = document.getElementById('ro-mem'), roDrift = document.getElementById('ro-drift'), roTop = document.getElementById('ro-top');
  function fmtBytes(b) { return b >= 1024 ? (b / 1024).toFixed(2) + ' KB' : Math.round(b) + ' B'; }

  function draw() {
    const x = inputs();
    const acts = forward(net, x);
    const ref = forward(base, x)[LAYERS.length - 1];
    const out = acts[LAYERS.length - 1];
    ctx.clearRect(0, 0, w, h);

    // edges
    net.forEach((L, l) => {
      L.W.forEach((row, j) => row.forEach((wt, k) => {
        const a = pos[l][k], b = pos[l + 1][j];
        const mag = Math.min(1, Math.abs(wt) * 0.9);
        if (mag < 0.02) return;
        ctx.strokeStyle = wt > 0 ? `rgba(99,199,214,${0.08 + mag * 0.5})` : `rgba(183,156,240,${0.08 + mag * 0.5})`;
        ctx.lineWidth = 0.5 + mag * 1.6;
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      }));
    });

    // pulses travel along strong, active edges
    if (!reduce) {
      if (pulses.length < 46 && Math.random() < 0.9) {
        const l = Math.floor(Math.random() * net.length);
        const j = Math.floor(Math.random() * LAYERS[l + 1]), k = Math.floor(Math.random() * LAYERS[l]);
        const strength = Math.abs(net[l].W[j][k] * acts[l][k]);
        if (strength > 0.25) pulses.push({ l, j, k, p: 0, s: Math.min(1, strength) });
      }
      pulses = pulses.filter(P => (P.p += 0.025) < 1);
      pulses.forEach(P => {
        const a = pos[P.l][P.k], b = pos[P.l + 1][P.j];
        ctx.fillStyle = C.needle; ctx.globalAlpha = 0.35 + P.s * 0.65;
        ctx.beginPath(); ctx.arc(a.x + (b.x - a.x) * P.p, a.y + (b.y - a.y) * P.p, 1.6 + P.s * 1.6, 0, 7); ctx.fill();
      });
      ctx.globalAlpha = 1;
    }

    // nodes
    acts.forEach((layer, l) => layer.forEach((v, i) => {
      const p = pos[l][i];
      const mag = l === LAYERS.length - 1 ? v : Math.abs(v);
      ctx.fillStyle = '#0F1922'; ctx.strokeStyle = l === LAYERS.length - 1 ? C.needle : C.dim;
      ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.arc(p.x, p.y, 7, 0, 7); ctx.fill(); ctx.stroke();
      ctx.fillStyle = l === 0 ? C.cyan : C.needle; ctx.globalAlpha = 0.15 + 0.85 * Math.min(1, mag);
      ctx.beginPath(); ctx.arc(p.x, p.y, 5, 0, 7); ctx.fill(); ctx.globalAlpha = 1;
    }));

    // output bars with FP32 reference
    const outPos = pos[LAYERS.length - 1], bx = outPos[0].x + 16, bw = w - bx - 14;
    let top = 0;
    out.forEach((v, i) => {
      if (v > out[top]) top = i;
      const y = outPos[i].y;
      ctx.fillStyle = C.rule; ctx.fillRect(bx, y + 3, bw, 5);
      ctx.fillStyle = C.needle; ctx.fillRect(bx, y + 3, bw * v, 5);
      ctx.strokeStyle = C.ink; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(bx + bw * ref[i], y); ctx.lineTo(bx + bw * ref[i], y + 11); ctx.stroke();
      ctx.fillStyle = i === top ? C.ink : C.dim; ctx.font = (w < 480 ? '10.5px' : '12px') + ' "IBM Plex Mono", monospace';
      ctx.fillText(`${(w < 480 ? SHORT : LABELS)[i]} ${(v * 100).toFixed(1)}%`, bx, y - 4);
    });

    // input probe
    const tv = out.reduce((s, v, i) => s + Math.abs(v - ref[i]), 0) / 2;
    roMem.textContent = `${PARAMS} × ${bits}-bit = ${fmtBytes(PARAMS * bits / 8)}`;
    roDrift.textContent = bits === 32 ? '0.00%' : (tv * 100).toFixed(2) + '%';
    roDrift.className = tv > 0.05 ? 'warn' : '';
    roTop.textContent = LABELS[top];
  }

  function frame() {
    t += 1;
    if (performance.now() - lastInput > 2500) { // idle: trace a slow figure-eight
      const nx = 0.5 + 0.38 * Math.sin(t * 0.004), ny = 0.5 + 0.34 * Math.sin(t * 0.008);
      vx = nx - px; vy = ny - py; px = nx; py = ny;
    } else { vx *= 0.92; vy *= 0.92; }
    draw();
    if (!reduce) requestAnimationFrame(frame);
  }

  function point(e) {
    const r = cv.getBoundingClientRect();
    const nx = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width));
    const ny = Math.max(0, Math.min(1, (e.clientY - r.top) / r.height));
    vx = nx - px; vy = ny - py; px = nx; py = ny; lastInput = performance.now();
    if (reduce) draw();
  }
  // Keyboard: arrow keys move the input point, so the lab works without a mouse.
  cv.tabIndex = 0;
  cv.setAttribute('role', 'application');
  cv.setAttribute('aria-label', 'Neural network input. Use arrow keys to move the input point.');
  cv.addEventListener('keydown', e => {
    const d = { ArrowLeft: [-0.05, 0], ArrowRight: [0.05, 0], ArrowUp: [0, -0.05], ArrowDown: [0, 0.05] }[e.key];
    if (!d) return;
    e.preventDefault();
    const nx = Math.max(0, Math.min(1, px + d[0])), ny = Math.max(0, Math.min(1, py + d[1]));
    vx = nx - px; vy = ny - py; px = nx; py = ny; lastInput = performance.now();
    if (reduce) draw();
  });
  cv.addEventListener('pointermove', point);
  cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); point(e); });

  document.querySelectorAll('.seg button').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.seg button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    bits = Number(b.dataset.bits); net = quantize(bits); draw();
  }));
  addEventListener('resize', () => { size(); draw(); });
  size(); draw();
  if (!reduce) requestAnimationFrame(frame);
})();
