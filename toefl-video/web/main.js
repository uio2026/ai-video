// Frame engine: map paper, the route strip in the header, chapter "next stop" cards,
// shot cross-fades and captions in the dark platform band at the bottom.
(function () {
  const { W, H, BAND, C, SEC, clamp, ease, mix, hexA, txt, rr, line, circle, icon, chip, alpha, at, measure, route, roundel, train } = K;
  const TL = window.TIMELINE;
  const canvas = document.getElementById('frame');
  const main = canvas.getContext('2d');
  const mkLayer = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
  const layers = [mkLayer(), mkLayer()];
  const enEl = document.querySelector('#subs .en'), zhEl = document.querySelector('#subs .zh'), subBox = document.getElementById('subs');
  const SCENE_SEC = { reading: 'R', listening: 'L', writing: 'W', speaking: 'S' };
  const SCENE_COL = { intro: C.navy, what: C.teal, shape: '#2b3a67', reading: C.R, listening: C.L, writing: C.W, speaking: C.S, scores: C.gold, prepare: C.pink, booking: C.slate, outro: C.navy };
  const SCENE_ICON = { what: 'globe', shape: 'clock', scores: 'target', prepare: 'calendar', booking: 'id' };
  window.SCENE_COL = SCENE_COL;
  window.MISSES = [];

  const states = [];
  for (const sc of TL.scenes) {
    if (sc.chapter) states.push({ type: 'chapter', scene: sc, start: sc.start });
    sc.lines.forEach((ln, i) => states.push({ type: 'shot', scene: sc, line: ln, start: (i === 0 && !sc.chapter) ? sc.start : ln.start }));
  }
  for (const s of TL.scenes.flatMap(sc => sc.lines)) if (!window.SHOTS[s.shot]) window.MISSES.push(s.shot);
  const chapters = TL.scenes.filter(s => s.chapter);

  // map paper: a faint grid, two soft "park" blobs and a river, slowly drifting
  function background(t, col) {
    const X = main; K.X = X;
    X.fillStyle = C.bg; X.fillRect(0, 0, W, H);
    const g = X.createRadialGradient(W * .7, H * .25, 0, W * .7, H * .25, 1100); g.addColorStop(0, 'rgba(255,253,246,.9)'); g.addColorStop(1, 'rgba(255,253,246,0)'); X.fillStyle = g; X.fillRect(0, 0, W, H);
    X.save();
    const off = (t * 3) % 60;
    X.strokeStyle = C.grid; X.lineWidth = 1;
    X.beginPath();
    for (let x = -off; x < W; x += 60) { X.moveTo(x, 0); X.lineTo(x, BAND); }
    for (let y = -off * .5; y < BAND; y += 60) { X.moveTo(0, y); X.lineTo(W, y); }
    X.globalAlpha = .55; X.stroke();
    X.globalAlpha = .45;
    X.fillStyle = '#dfe8d2'; X.beginPath(); X.ellipse(1640 + 30 * Math.sin(t * .03), 760, 260, 150, -.3, 0, Math.PI * 2); X.fill();
    X.fillStyle = '#d9e6ec'; X.beginPath(); X.moveTo(0, 820); X.bezierCurveTo(400, 760 + 20 * Math.sin(t * .05), 700, 900, 1100, 860); X.bezierCurveTo(1400, 830, 1600, 912, 1700, 912); X.lineTo(0, 912); X.fill();
    X.restore();
    // a thin wash of the chapter colour
    const rg = X.createRadialGradient(1500, 300, 0, 1500, 300, 900); rg.addColorStop(0, hexA(col, .07)); rg.addColorStop(1, hexA(col, 0)); X.fillStyle = rg; X.fillRect(0, 0, W, BAND);
    // the platform band for captions
    X.fillStyle = C.navy; X.fillRect(0, BAND, W, H - BAND);
    X.fillStyle = hexA(col, .9); X.fillRect(0, BAND, W, 5);
  }

  function header(t, scene) {
    K.X = main;
    txt('THE TOEFL, MAPPED', 60, 58, { size: 24, weight: 700, family: 'sign', color: C.ink, spacing: 3 });
    txt('托福考试路线图', 60 + measure('THE TOEFL, MAPPED', 24, 700, 'sign', 3) + 20, 58, { size: 21, weight: 500, color: C.muted });
    // route strip: one station per chapter, the train at the current time
    const x0 = 820, x1 = 1856, y = 58, T = TL.duration;
    const X = (tt) => mix(x0, x1, clamp(tt / T));
    line(x0, y, x1, y, '#d8d0bf', 8);
    const segs = TL.scenes;
    segs.forEach(sc => { const a = X(sc.start), b = X(Math.min(t, sc.end)); if (b > a) line(a, y, b, y, SCENE_COL[sc.id], 8); });
    chapters.forEach(sc => {
      const x = X(sc.start), on = t >= sc.start && t < sc.end, past = t >= sc.start;
      circle(x, y, on ? 17 : 12, '#fff', past ? SCENE_COL[sc.id] : '#cfc6b3', on ? 5 : 4);
      txt(String(+sc.chapter.num), x, y + 1, { size: on ? 17 : 13, weight: 700, family: 'sign', color: past ? C.ink : C.faint, align: 'center' });
    });
    circle(x1, y, 9, C.ink);
    const tx = X(t);
    if (!scene.chapter || t >= scene.lines[0].start - .1) train(tx, y - 26, 0, SCENE_COL[scene.id], .7);
    rr(60, 104, W - 120, 2, 1, 'rgba(29,36,51,.10)');
  }

  function cueStarts(ln) { return (ln.chunks || []).map((c, i) => i === 0 ? ln.start - .05 : c.s + .1); }

  function drawChapter(X, st, t) {
    const sc = st.scene, ch = sc.chapter, lt = t - st.start, col = SCENE_COL[sc.id];
    const sk = SCENE_SEC[sc.id];
    K.X = X;
    const a = ease(lt / .9), b = ease((lt - .3) / .8), c2 = ease((lt - .55) / .8);
    const cy = 500;
    route([[-40, cy], [W + 40, cy]], col, 34, a, { casing: '#fff' });
    // passing train
    const tr = mix(-80, 420, ease(lt / 1.4));
    alpha(1 - ease((lt - 1.2) / .6), () => train(tr, cy, 0, col, 2.1));
    K.X.save(); K.X.globalAlpha = Math.min(1, b * 1.4);
    at(420, cy, .6 + .4 * K.back(b), 0, () => roundel(0, 0, 150, col, ch.num, { sizeK: .78 }));
    K.X.restore();
    alpha(b, () => txt('NEXT STOP  ·  下一站', 640, cy - 150 + (1 - b) * 10, { size: 26, weight: 600, family: 'sign', color: C.muted, spacing: 4 }));
    alpha(b, () => txt(ch.en, 636, cy - 72 + (1 - b) * 14, { size: 92, weight: 600, family: 'sign', color: C.ink }));
    alpha(c2, () => txt(ch.zh, 642, cy + 96 + (1 - c2) * 12, { size: 50, weight: 600, color: col, spacing: 6 }));
    alpha(c2, () => {
      const ic = sk ? SEC[sk].icon : SCENE_ICON[sc.id];
      if (ic) { circle(1600, cy + 210, 64, '#fff', col, 6); icon(ic, 1600, cy + 210, 66, col, 8); }
    });
  }

  function drawShot(X, st, t) {
    const ln = st.line, shot = window.SHOTS[ln.shot]; K.X = X;
    if (!shot) { txt('missing shot ' + ln.shot, 200, 400, { size: 40, color: '#f33' }); return; }
    const starts = cueStarts(ln);
    const lt = t - st.start;
    const p = clamp((t - ln.start) / Math.max(.01, ln.end - ln.start));
    const k = {
      t, lt, p, n: starts.length, line: ln,
      A: (i, d = .6, off = 0) => i >= starts.length ? 0 : ease((t - starts[i] - off) / d),
      S: i => t - starts[Math.min(i, starts.length - 1)],
      step: starts.reduce((acc, s, i) => t >= s ? i : acc, 0),
      starts,
    };
    const sec = shot.sec || SCENE_SEC[st.scene.id];
    const col = sec ? SEC[sec].c : (shot.accent || SCENE_COL[st.scene.id]);
    X.save();
    const push = 1 + .012 * ease(p);
    X.translate(W / 2, 520); X.scale(push, push); X.translate(-W / 2, -520);
    if (!shot.bare) {
      const e = ease(lt / .6);
      alpha(e, () => {
        if (shot.kicker) chip(shot.kicker, 120, 172, col, { size: 17 });
        txt(shot.title, 118, 238 + (1 - e) * 12, { size: 54, weight: 600, family: 'sign', color: C.ink });
      });
    }
    shot.draw(k, col);
    X.restore();
  }

  function drawState(X, st, t) {
    X.setTransform(1, 0, 0, 1, 0, 0); X.clearRect(0, 0, W, H); X.globalAlpha = 1;
    // shots never draw into the caption band
    X.save(); X.beginPath(); X.rect(0, 110, W, BAND - 110); X.clip();
    if (st.type === 'chapter') drawChapter(X, st, t); else drawShot(X, st, t);
    X.restore();
  }

  function stateAt(t) { let i = 0; for (let j = 0; j < states.length; j++) if (states[j].start <= t) i = j; return i; }

  let lastEn = null;
  function subtitle(t) {
    let cue = null, ln = null;
    for (const sc of TL.scenes) for (const l of sc.lines) if (t >= l.chunks[0].s && t < l.chunks[l.chunks.length - 1].e) { ln = l; cue = l.chunks.find(c => t >= c.s && t < c.e); }
    if (!cue) { subBox.style.opacity = '0'; return; }
    if (lastEn !== cue.en) {
      lastEn = cue.en; enEl.textContent = cue.en; zhEl.textContent = cue.zh;
      // shrink a long phrase to stay on one line within 1700 px
      enEl.style.fontSize = '34px'; zhEl.style.fontSize = '31px';
      for (let s = 34; s > 26 && enEl.scrollWidth > 1700; s--) enEl.style.fontSize = s + 'px';
      for (let s = 31; s > 24 && zhEl.scrollWidth > 1700; s--) zhEl.style.fontSize = s + 'px';
    }
    const first = ln.chunks[0].s, last = ln.chunks[ln.chunks.length - 1].e;
    const fi = clamp((t - first) / .2), fo = clamp((last - t) / .25);
    const inner = ln.chunks.map(c => c.s).filter(s => s > first + .01);
    let dip = 1; for (const s of inner) dip = Math.min(dip, clamp(Math.abs(t - s) / .12) * .65 + .35);
    subBox.style.opacity = String(Math.min(ease(fi), ease(fo), dip));
  }

  function renderFrame(t) {
    const i = stateAt(t), st = states[i];
    const sc = st.scene;
    background(t, SCENE_COL[sc.id]);
    header(t, sc);
    const FADE = .5;
    const into = t - st.start;
    drawState(layers[0].getContext('2d'), st, t);
    if (i > 0 && into < FADE) {
      const prev = states[i - 1];
      drawState(layers[1].getContext('2d'), prev, Math.max(t, prev.line ? prev.line.end : t));
      main.globalAlpha = 1 - ease(into / (FADE * .6)); main.drawImage(layers[1], 0, 0);
      main.globalAlpha = ease((into - FADE * .2) / (FADE * .8)); main.drawImage(layers[0], 0, 0);
      main.globalAlpha = 1;
    } else main.drawImage(layers[0], 0, 0);
    subtitle(t);
  }

  window.DURATION = TL.duration;
  window.renderFrame = renderFrame;
  document.fonts.ready.then(() => { window.READY = true; renderFrame(0); });
})();
