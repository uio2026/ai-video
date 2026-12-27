// Drawing kit for a transit-map film: cream map paper, one coloured line per section,
// stations, signs, a test-screen window and simple line icons.
(function () {
  const W = 1920, H = 1080, BAND = 912;
  const SIGN = 'Bahnschrift,"DIN Alternate","Segoe UI","Helvetica Neue",Arial,"Microsoft YaHei",sans-serif';
  const SANS = '"Segoe UI","Helvetica Neue",Arial,"Microsoft YaHei","PingFang SC",sans-serif';
  const SERIF = 'Georgia,"Times New Roman","Microsoft YaHei",serif';
  const C = {
    bg: '#f3eee3', paper: '#fffdf8', ink: '#1d2433', muted: '#6b7385', faint: '#b8b0a0', grid: '#e6dfcf',
    navy: '#172038', R: '#2a6fdb', L: '#12a37a', W: '#ef6a32', S: '#8e5bd8', gold: '#e0a21b', red: '#d8433b', green: '#22a55b',
    teal: '#1b8a9a', pink: '#d64570', slate: '#4f6d7a', blue: '#2a6fdb',
  };
  const SEC = { R: { c: C.R, en: 'Reading', zh: '阅读', icon: 'book' }, L: { c: C.L, en: 'Listening', zh: '听力', icon: 'headphones' },
    W: { c: C.W, en: 'Writing', zh: '写作', icon: 'pen' }, S: { c: C.S, en: 'Speaking', zh: '口语', icon: 'mic' } };

  const K = { X: null };
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ease = v => { v = clamp(v); return 1 - Math.pow(1 - v, 3); };
  const easeIO = v => { v = clamp(v); return v < .5 ? 4 * v * v * v : 1 - Math.pow(-2 * v + 2, 3) / 2; };
  const back = v => { v = clamp(v); const c1 = 1.6, c3 = c1 + 1; return 1 + c3 * Math.pow(v - 1, 3) + c1 * Math.pow(v - 1, 2); };
  const mix = (a, b, p) => a + (b - a) * p;
  const hexA = (hex, a) => hex + Math.round(clamp(a) * 255).toString(16).padStart(2, '0');
  const noise = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

  const FAM = { sign: SIGN, serif: SERIF, sans: SANS };
  function font(size, weight = 600, family = 'sans') { K.X.font = `${weight} ${size}px ${FAM[family] || family}`; }
  function txt(s, x, y, o = {}) {
    const X = K.X; X.save();
    if (o.alpha !== undefined) X.globalAlpha *= o.alpha;
    font(o.size || 28, o.weight || 600, o.family || 'sans');
    X.fillStyle = o.color || C.ink; X.textAlign = o.align || 'left'; X.textBaseline = o.base || 'middle';
    if (o.spacing) X.letterSpacing = o.spacing + 'px';
    if (o.max) X.fillText(String(s), x, y, o.max); else X.fillText(String(s), x, y);
    X.restore();
  }
  function measure(s, size, weight = 600, family = 'sans', spacing = 0) {
    font(size, weight, family); K.X.save(); if (spacing) K.X.letterSpacing = spacing + 'px';
    const w = K.X.measureText(String(s)).width; K.X.restore(); return w;
  }
  function wrapLines(s, maxW, size, weight = 500, family = 'sans') {
    font(size, weight, family);
    const words = String(s).split(' '); const lines = []; let cur = '';
    for (const w of words) { const t = cur ? cur + ' ' + w : w; if (K.X.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; }
    if (cur) lines.push(cur);
    return lines;
  }
  function wrap(s, x, y, maxW, lh, o = {}) {
    const lines = wrapLines(s, maxW, o.size || 26, o.weight || 500, o.family || 'sans');
    lines.forEach((l, i) => txt(l, x, y + i * lh, o));
    return lines.length;
  }
  function rr(x, y, w, h, r, fill, stroke, lw = 2) {
    const X = K.X; X.beginPath(); X.roundRect(x, y, w, h, r);
    if (fill) { X.fillStyle = fill; X.fill(); }
    if (stroke) { X.strokeStyle = stroke; X.lineWidth = lw; X.stroke(); }
  }
  function shadowed(fn, blur = 30, dy = 10, a = .16) { const X = K.X; X.save(); X.shadowColor = `rgba(40,30,10,${a})`; X.shadowBlur = blur; X.shadowOffsetY = dy; fn(); X.restore(); }
  function card(x, y, w, h, o = {}) {
    shadowed(() => rr(x, y, w, h, o.r ?? 18, o.fill || C.paper), o.blur ?? 28, o.lift ?? 10, o.shadow ?? .14);
    if (o.stroke) rr(x, y, w, h, o.r ?? 18, null, o.stroke, o.lw || 2);
    if (o.edge) { K.X.save(); K.X.beginPath(); K.X.roundRect(x, y, w, h, o.r ?? 18); K.X.clip(); K.X.fillStyle = o.edge; K.X.fillRect(x, y, w, o.edgeH || 10); K.X.restore(); }
  }
  function line(x1, y1, x2, y2, color, w = 2, dash) {
    const X = K.X; X.save(); X.beginPath(); X.moveTo(x1, y1); X.lineTo(x2, y2);
    X.strokeStyle = color; X.lineWidth = w; X.lineCap = 'round'; if (dash) X.setLineDash(dash); X.stroke(); X.restore();
  }
  function circle(x, y, r, fill, stroke, lw = 2) {
    const X = K.X; X.beginPath(); X.arc(x, y, Math.max(0, r), 0, Math.PI * 2);
    if (fill) { X.fillStyle = fill; X.fill(); } if (stroke) { X.strokeStyle = stroke; X.lineWidth = lw; X.stroke(); }
  }
  function arc(x, y, r, a0, a1, color, w) { const X = K.X; X.save(); X.beginPath(); X.arc(x, y, r, a0, a1); X.strokeStyle = color; X.lineWidth = w; X.lineCap = 'round'; X.stroke(); X.restore(); }
  function alpha(a, fn) { const X = K.X; X.save(); X.globalAlpha *= clamp(a); if (a > 0.001) fn(); X.restore(); }
  function at(x, y, s, rot, fn) { const X = K.X; X.save(); X.translate(x, y); if (rot) X.rotate(rot); if (s !== 1) X.scale(s, s); fn(); X.restore(); }
  function rise(a, fn, dy = 24) { if (a <= 0.001) return; alpha(a, () => { K.X.save(); K.X.translate(0, (1 - a) * dy); fn(); K.X.restore(); }); }
  function pop(a, x, y, fn) { if (a <= 0.001) return; alpha(Math.min(1, a * 1.7), () => at(x, y, .55 + .45 * back(a), 0, fn)); }

  function chip(label, x, y, color, o = {}) {
    const size = o.size || 20; const w = measure(label, size, 700, o.family || 'sign', o.spacing || 1.5) + size * 1.5; const h = size * 1.85;
    const x0 = o.align === 'center' ? x - w / 2 : o.align === 'right' ? x - w : x;
    rr(x0, y - h / 2, w, h, h / 2, o.solid === false ? hexA(color, .12) : color, o.solid === false ? color : null, 2);
    txt(label, x0 + w / 2, y + 1, { size, weight: 700, family: o.family || 'sign', color: o.solid === false ? color : (o.text || '#fff'), align: 'center', spacing: o.spacing || 1.5 });
    return w;
  }
  function check(x, y, s, color, p = 1, w = 6) {
    const X = K.X; if (p <= 0) return; X.save(); X.beginPath();
    const pts = [[-.5, 0], [-.15, .35], [.55, -.4]]; const L1 = .5, L2 = 1.06, total = L1 + L2, d = clamp(p) * total;
    X.moveTo(x + pts[0][0] * s, y + pts[0][1] * s);
    if (d <= L1) { const q = d / L1; X.lineTo(x + mix(pts[0][0], pts[1][0], q) * s, y + mix(pts[0][1], pts[1][1], q) * s); }
    else { X.lineTo(x + pts[1][0] * s, y + pts[1][1] * s); const q = (d - L1) / L2; X.lineTo(x + mix(pts[1][0], pts[2][0], q) * s, y + mix(pts[1][1], pts[2][1], q) * s); }
    X.strokeStyle = color; X.lineWidth = w; X.lineCap = 'round'; X.lineJoin = 'round'; X.stroke(); X.restore();
  }
  function cross(x, y, s, color, p = 1, w = 6) {
    if (p <= 0) return; const a = clamp(p * 2), b = clamp(p * 2 - 1);
    line(x - s / 2, y - s / 2, x - s / 2 + s * a, y - s / 2 + s * a, color, w);
    if (b > 0) line(x + s / 2, y - s / 2, x + s / 2 - s * b, y - s / 2 + s * b, color, w);
  }
  function strike(x1, x2, y, color, p, w = 5) { if (p > 0) line(x1, y, mix(x1, x2, clamp(p)), y, color, w); }
  function mark(x, y, w, h, color, p, a = .32) { if (p > 0) rr(x, y, w * clamp(p), h, 5, hexA(color, a)); }
  function tick(ok, x, y, s, p) { if (p <= 0) return; circle(x, y, s * .62 * clamp(p * 2), ok ? C.green : C.red); if (ok) check(x, y + 1, s * .62, '#fff', p * 1.4 - .3, s * .11); else cross(x, y, s * .45, '#fff', p * 1.4 - .3, s * .11); }

  // ---------- transit-map pieces ----------
  // A polyline with rounded corners, sampled into points with running lengths.
  function path(pts, r = 60) {
    const out = [];
    const push = (x, y) => { const l = out.length ? out[out.length - 1] : null; out.push({ x, y, d: l ? l.d + Math.hypot(x - l.x, y - l.y) : 0 }); };
    push(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) {
      const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
      if (i < pts.length - 1) {
        const [x2, y2] = pts[i + 1];
        const l1 = Math.hypot(x1 - x0, y1 - y0), l2 = Math.hypot(x2 - x1, y2 - y1);
        const rr2 = Math.min(r, l1 / 2, l2 / 2);
        const ax = x1 - (x1 - x0) / l1 * rr2, ay = y1 - (y1 - y0) / l1 * rr2;
        const bx = x1 + (x2 - x1) / l2 * rr2, by = y1 + (y2 - y1) / l2 * rr2;
        push(ax, ay);
        for (let s = 1; s <= 10; s++) { const q = s / 10; const u = 1 - q; push(u * u * ax + 2 * u * q * x1 + q * q * bx, u * u * ay + 2 * u * q * y1 + q * q * by); }
      } else push(x1, y1);
    }
    out.len = out[out.length - 1].d;
    return out;
  }
  function pointAt(P, d) {
    d = clamp(d, 0, P.len);
    for (let i = 1; i < P.length; i++) if (P[i].d >= d) {
      const a = P[i - 1], b = P[i], q = (d - a.d) / Math.max(1e-6, b.d - a.d);
      return { x: mix(a.x, b.x, q), y: mix(a.y, b.y, q), ang: Math.atan2(b.y - a.y, b.x - a.x) };
    }
    const b = P[P.length - 1], a = P[P.length - 2]; return { x: b.x, y: b.y, ang: Math.atan2(b.y - a.y, b.x - a.x) };
  }
  // Draw a route (array of [x,y] or a sampled path) up to fraction p. Returns the head point.
  function route(pts, color, w = 18, p = 1, o = {}) {
    const P = pts.len !== undefined ? pts : path(pts, o.r ?? 60);
    const X = K.X, d = P.len * clamp(p);
    if (d <= 0.5) return pointAt(P, 0);
    X.save(); X.beginPath(); X.moveTo(P[0].x, P[0].y);
    for (let i = 1; i < P.length; i++) { if (P[i].d >= d) { const h = pointAt(P, d); X.lineTo(h.x, h.y); break; } X.lineTo(P[i].x, P[i].y); }
    X.lineCap = 'round'; X.lineJoin = 'round';
    if (o.casing) { X.strokeStyle = o.casing; X.lineWidth = w + 8; X.stroke(); }
    X.strokeStyle = color; X.lineWidth = w; if (o.dash) X.setLineDash(o.dash); X.stroke(); X.restore();
    return pointAt(P, d);
  }
  function station(x, y, o = {}) {
    const r = o.r ?? 16, col = o.color || C.ink;
    if (o.inter) { circle(x, y, r, '#fff', C.ink, o.lw ?? Math.max(4, r * .3)); }
    else { circle(x, y, r, '#fff', col, o.lw ?? Math.max(4, r * .36)); }
    if (o.fill) circle(x, y, r * .45, o.fill);
    if (o.label) {
      const pos = o.pos || 'below', gap = r + (o.gap ?? 16), size = o.size || 26;
      const lx = pos === 'right' ? x + gap : pos === 'left' ? x - gap : x;
      const ly = pos === 'below' ? y + gap + size * .55 : pos === 'above' ? y - gap - size * .55 : y;
      const al = pos === 'right' ? 'left' : pos === 'left' ? 'right' : 'center';
      txt(o.label, lx, ly, { size, weight: o.weight || 600, family: 'sign', color: o.labelColor || C.ink, align: al });
      if (o.sub) txt(o.sub, lx, ly + size * 1.05, { size: size * .72, weight: 500, color: o.subColor || C.muted, align: al });
    }
  }
  function roundel(x, y, r, color, label, o = {}) {
    circle(x, y, r, '#fff', color, r * .2);
    if (label !== undefined) txt(label, x, y + r * .04, { size: r * (o.sizeK || .9), weight: 600, family: 'sign', color: o.text || C.ink, align: 'center' });
  }
  function train(x, y, ang, color, s = 1) {
    at(x, y, s, ang, () => { shadowed(() => rr(-26, -11, 52, 22, 11, '#fff', color, 4), 10, 3, .2); rr(8, -5, 10, 10, 3, color); rr(-6, -5, 10, 10, 3, hexA(color, .5)); });
  }
  function sign(label, x, y, o = {}) {
    const size = o.size || 30, padX = size * .7, w = (o.w || measure(label, size, 600, 'sign') + padX * 2), h = size * 1.9;
    const x0 = o.align === 'center' ? x - w / 2 : o.align === 'right' ? x - w : x;
    shadowed(() => rr(x0, y - h / 2, w, h, size * .35, o.bg || C.navy), 16, 6, .2);
    if (o.color) rr(x0, y + h / 2 - 7, w, 7, [0, 0, size * .35, size * .35], o.color);
    txt(label, x0 + w / 2, y - (o.color ? 3 : 0), { size, weight: 600, family: 'sign', color: o.text || '#fff', align: 'center' });
    return w;
  }
  // A simplified test screen: title bar with the section, question counter and a clock.
  function screen(x, y, w, h, o = {}) {
    const col = o.color || C.ink;
    card(x, y, w, h, { r: 16, blur: 40, lift: 16, shadow: .2 });
    K.X.save(); K.X.beginPath(); K.X.roundRect(x, y, w, h, 16); K.X.clip();
    K.X.fillStyle = col; K.X.fillRect(x, y, w, 58);
    K.X.restore();
    txt(o.title || '', x + 26, y + 30, { size: 22, weight: 600, family: 'sign', color: '#fff' });
    if (o.counter) txt(o.counter, x + w - (o.clock ? 150 : 26), y + 30, { size: 19, weight: 500, family: 'sign', color: 'rgba(255,255,255,.85)', align: 'right' });
    if (o.clock) { rr(x + w - 126, y + 13, 104, 34, 17, 'rgba(255,255,255,.18)'); icon('clock', x + w - 104, y + 30, 22, '#fff', 10); txt(o.clock, x + w - 86, y + 31, { size: 20, weight: 600, family: 'sign', color: '#fff' }); }
  }
  function avatar(x, y, r, color, o = {}) {
    circle(x, y, r, o.bg || hexA(color, .16));
    K.X.save(); K.X.beginPath(); K.X.arc(x, y, r, 0, Math.PI * 2); K.X.clip();
    circle(x, y - r * .18, r * .36, color);
    K.X.beginPath(); K.X.ellipse(x, y + r * .78, r * .66, r * .52, 0, 0, Math.PI * 2); K.X.fillStyle = color; K.X.fill();
    if (o.hair) { K.X.beginPath(); K.X.arc(x, y - r * .26, r * .38, Math.PI * 1.05, Math.PI * 1.95); K.X.lineWidth = r * .14; K.X.strokeStyle = o.hair; K.X.stroke(); }
    K.X.restore();
    if (o.ring) circle(x, y, r, null, o.ring, 4);
  }
  function wave(x, y, w, h, color, t, o = {}) {
    const n = o.n || Math.floor(w / 9), bw = w / n;
    for (let i = 0; i < n; i++) {
      const env = o.env ? o.env(i / n) : 1;
      const a = (.25 + .75 * Math.abs(Math.sin(i * 1.7 + t * 6.3) * Math.sin(i * .43 + t * 2.1))) * env * (o.amp ?? 1);
      const bh = Math.max(3, h * a);
      rr(x + i * bw + bw * .2, y - bh / 2, bw * .6, bh, bw * .3, (o.upTo !== undefined && i / n > o.upTo) ? hexA(color, .22) : color);
    }
  }
  function count(v, d = 0) { return v.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }); }

  // Simple line icons, centred at (x, y) in a box of size s.
  function icon(name, x, y, s, color, lw) {
    const X = K.X; X.save(); X.translate(x, y); X.scale(s / 100, s / 100);
    X.strokeStyle = color; X.fillStyle = color; X.lineWidth = lw || 7; X.lineCap = 'round'; X.lineJoin = 'round';
    const P = () => X.beginPath(), St = () => X.stroke(), F = () => X.fill();
    const R = (x0, y0, w, h, r) => { P(); X.roundRect(x0, y0, w, h, r); St(); };
    switch (name) {
      case 'headphones': P(); X.arc(0, 5, 36, Math.PI, 0); St(); P(); X.roundRect(-44, 2, 18, 36, 7); F(); P(); X.roundRect(26, 2, 18, 36, 7); F(); break;
      case 'book': P(); X.moveTo(0, -26); X.quadraticCurveTo(-22, -36, -44, -30); X.lineTo(-44, 32); X.quadraticCurveTo(-22, 26, 0, 36); X.quadraticCurveTo(22, 26, 44, 32); X.lineTo(44, -30); X.quadraticCurveTo(22, -36, 0, -26); X.lineTo(0, 36); St(); break;
      case 'pen': X.rotate(.7); R(-9, -44, 18, 70, 4); P(); X.moveTo(-9, 26); X.lineTo(0, 44); X.lineTo(9, 26); St(); P(); X.moveTo(-9, -30); X.lineTo(9, -30); St(); break;
      case 'mic': R(-14, -42, 28, 52, 14); P(); X.arc(0, -4, 26, .15, Math.PI - .15); St(); P(); X.moveTo(0, 22); X.lineTo(0, 40); X.moveTo(-16, 40); X.lineTo(16, 40); St(); break;
      case 'clock': P(); X.arc(0, 0, 40, 0, Math.PI * 2); St(); P(); X.moveTo(0, -24); X.lineTo(0, 0); X.lineTo(17, 12); St(); break;
      case 'cap': P(); X.moveTo(-48, -6); X.lineTo(0, -28); X.lineTo(48, -6); X.lineTo(0, 16); X.closePath(); St(); P(); X.moveTo(-28, 4); X.lineTo(-28, 26); X.quadraticCurveTo(0, 42, 28, 26); X.lineTo(28, 4); St(); P(); X.moveTo(42, -3); X.lineTo(42, 24); St(); break;
      case 'person': P(); X.arc(0, -20, 16, 0, Math.PI * 2); St(); P(); X.moveTo(-30, 40); X.quadraticCurveTo(-30, 6, 0, 6); X.quadraticCurveTo(30, 6, 30, 40); St(); break;
      case 'globe': P(); X.arc(0, 0, 40, 0, Math.PI * 2); St(); P(); X.ellipse(0, 0, 17, 40, 0, 0, Math.PI * 2); St(); P(); X.moveTo(-40, 0); X.lineTo(40, 0); St(); break;
      case 'building': P(); X.moveTo(-46, -12); X.lineTo(0, -40); X.lineTo(46, -12); X.closePath(); St(); for (const cx of [-30, -10, 10, 30]) { P(); X.moveTo(cx, -6); X.lineTo(cx, 26); St(); } P(); X.moveTo(-48, 36); X.lineTo(48, 36); St(); break;
      case 'house': P(); X.moveTo(-44, -4); X.lineTo(0, -40); X.lineTo(44, -4); St(); R(-32, -10, 64, 50, 4); R(-10, 14, 20, 26, 3); break;
      case 'monitor': R(-46, -36, 92, 60, 6); P(); X.moveTo(-16, 40); X.lineTo(16, 40); X.moveTo(0, 24); X.lineTo(0, 40); St(); break;
      case 'laptop': R(-36, -32, 72, 48, 5); P(); X.moveTo(-48, 26); X.lineTo(48, 26); St(); break;
      case 'id': R(-46, -30, 92, 60, 8); P(); X.arc(-22, -6, 10, 0, Math.PI * 2); St(); P(); X.moveTo(-36, 18); X.quadraticCurveTo(-22, 2, -8, 18); St(); P(); X.moveTo(6, -10); X.lineTo(34, -10); X.moveTo(6, 6); X.lineTo(28, 6); St(); break;
      case 'phone': R(-22, -42, 44, 84, 9); P(); X.arc(0, 30, 4, 0, Math.PI * 2); F(); break;
      case 'calendar': R(-40, -30, 80, 70, 8); P(); X.moveTo(-40, -10); X.lineTo(40, -10); X.moveTo(-20, -40); X.lineTo(-20, -22); X.moveTo(20, -40); X.lineTo(20, -22); St(); break;
      case 'cup': P(); X.moveTo(-30, -20); X.lineTo(-24, 34); X.lineTo(20, 34); X.lineTo(26, -20); X.closePath(); St(); P(); X.arc(32, 2, 12, -1.3, 1.3); St(); P(); X.moveTo(-10, -42); X.quadraticCurveTo(-2, -34, -10, -28); X.moveTo(8, -42); X.quadraticCurveTo(16, -34, 8, -28); St(); break;
      case 'pencil': X.rotate(-.75); R(-10, -46, 20, 74, 3); P(); X.moveTo(-10, 28); X.lineTo(0, 46); X.lineTo(10, 28); St(); break;
      case 'board': R(-46, -34, 92, 62, 6); P(); X.moveTo(-26, -12); X.lineTo(10, -12); X.moveTo(-26, 6); X.lineTo(22, 6); St(); P(); X.moveTo(-20, 28); X.lineTo(-30, 44); X.moveTo(20, 28); X.lineTo(30, 44); St(); break;
      case 'sheet': R(-30, -42, 60, 84, 6); P(); X.moveTo(-16, -20); X.lineTo(16, -20); X.moveTo(-16, -4); X.lineTo(16, -4); X.moveTo(-16, 12); X.lineTo(6, 12); St(); break;
      case 'mail': R(-46, -30, 92, 60, 7); P(); X.moveTo(-44, -26); X.lineTo(0, 6); X.lineTo(44, -26); St(); break;
      case 'chat': R(-44, -36, 88, 58, 16); P(); X.moveTo(-18, 22); X.lineTo(-28, 40); X.lineTo(2, 22); St(); break;
      case 'megaphone': P(); X.moveTo(-34, -12); X.lineTo(20, -36); X.lineTo(20, 36); X.lineTo(-34, 12); X.closePath(); St(); P(); X.moveTo(-34, -12); X.lineTo(-44, -12); X.lineTo(-44, 12); X.lineTo(-34, 12); St(); P(); X.moveTo(-26, 14); X.lineTo(-18, 38); St(); P(); X.moveTo(32, -12); X.lineTo(42, -16); X.moveTo(32, 12); X.lineTo(42, 16); St(); break;
      case 'lecture': R(-46, -38, 64, 44, 4); P(); X.arc(32, -6, 9, 0, Math.PI * 2); St(); P(); X.moveTo(18, 40); X.quadraticCurveTo(18, 10, 32, 10); X.quadraticCurveTo(46, 10, 46, 40); St(); P(); X.moveTo(-34, -24); X.lineTo(4, -24); X.moveTo(-34, -10); X.lineTo(-6, -10); St(); break;
      case 'moon': P(); X.arc(0, 0, 36, .9, Math.PI * 2 - .9 + Math.PI * 0); X.arc(18, -12, 30, Math.PI * 2 - 1.1, 1.6, true); St(); break;
      case 'camera': R(-44, -26, 88, 58, 9); P(); X.arc(0, 4, 17, 0, Math.PI * 2); St(); P(); X.moveTo(-16, -26); X.lineTo(-10, -38); X.lineTo(10, -38); X.lineTo(16, -26); St(); break;
      case 'keyboard': R(-48, -24, 96, 48, 7); for (let r = 0; r < 2; r++) for (let c = 0; c < 6; c++) { P(); X.arc(-34 + c * 13.6, -8 + r * 14, 2.5, 0, Math.PI * 2); F(); } P(); X.moveTo(-22, 14); X.lineTo(22, 14); St(); break;
      case 'target': for (const r of [40, 26, 12]) { P(); X.arc(0, 0, r, 0, Math.PI * 2); St(); } break;
      case 'star': P(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 18 : 42; X.lineTo(Math.cos(a) * r, Math.sin(a) * r); } X.closePath(); St(); break;
      case 'water': P(); X.moveTo(0, -42); X.bezierCurveTo(26, -10, 32, 6, 32, 14); X.arc(0, 14, 32, 0, Math.PI); X.bezierCurveTo(-32, 6, -26, -10, 0, -42); St(); break;
      case 'food': P(); X.arc(0, 8, 36, 0, Math.PI); X.closePath(); St(); P(); X.moveTo(-14, -6); X.quadraticCurveTo(-20, -22, -12, -36); X.moveTo(8, -6); X.quadraticCurveTo(2, -22, 10, -36); St(); break;
      case 'envelope-up': R(-46, -24, 92, 56, 6); P(); X.moveTo(-44, -20); X.lineTo(0, 10); X.lineTo(44, -20); St(); P(); X.moveTo(0, -30); X.lineTo(0, -52); X.moveTo(-10, -42); X.lineTo(0, -52); X.lineTo(10, -42); St(); break;
      case 'lock': R(-30, -6, 60, 46, 7); P(); X.moveTo(-18, -6); X.lineTo(-18, -20); X.arc(0, -20, 18, Math.PI, 0); X.lineTo(18, -6); St(); break;
      case 'eye': P(); X.moveTo(-46, 0); X.quadraticCurveTo(0, -42, 46, 0); X.quadraticCurveTo(0, 42, -46, 0); St(); P(); X.arc(0, 0, 13, 0, Math.PI * 2); F(); break;
      case 'repeat': P(); X.arc(0, 0, 34, -Math.PI * .9, Math.PI * .55); St(); P(); X.moveTo(-36, -30); X.lineTo(-32, -8); X.lineTo(-12, -14); St(); break;
      case 'play': P(); X.moveTo(-22, -32); X.lineTo(34, 0); X.lineTo(-22, 32); X.closePath(); F(); break;
      case 'search': P(); X.arc(-8, -8, 26, 0, Math.PI * 2); St(); P(); X.moveTo(12, 12); X.lineTo(38, 38); St(); break;
      case 'log': R(-34, -42, 68, 84, 6); P(); for (let i = 0; i < 4; i++) { X.moveTo(-20, -24 + i * 16); X.lineTo(20, -24 + i * 16); } St(); break;
      case 'ai': R(-34, -34, 68, 68, 10); for (const d of [-18, 0, 18]) { P(); X.moveTo(d, -34); X.lineTo(d, -46); X.moveTo(d, 34); X.lineTo(d, 46); X.moveTo(-34, d); X.lineTo(-46, d); X.moveTo(34, d); X.lineTo(46, d); St(); } X.font = '700 30px Bahnschrift, Arial'; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText('AI', 0, 2); break;
    }
    X.restore();
  }

  window.K = Object.assign(K, { W, H, BAND, C, SEC, SIGN, SANS, SERIF, clamp, ease, easeIO, back, mix, hexA, noise, font, txt, measure, wrapLines, wrap, rr, shadowed, card,
    line, circle, arc, alpha, at, rise, pop, chip, check, cross, strike, mark, tick, path, pointAt, route, station, roundel, train, sign, screen, avatar, wave, count, icon });
})();
