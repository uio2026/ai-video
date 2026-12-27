// Shots: opening, what TOEFL is, the shape of the test.
(function () {
  const S = window.SHOTS = window.SHOTS || {};
  const { W, C, SEC, clamp, ease, easeIO, back, mix, hexA, noise, txt, measure, wrap, rr, card, line, circle, arc, alpha, at, rise, pop, chip, check, cross, strike, mark, tick,
    path, pointAt, route, station, roundel, train, sign, screen, avatar, wave, count, icon } = K;
  const def = (id, meta, draw) => { S[id] = Object.assign({}, meta, { draw }); };
  window.SHOTKIT = { def };
  const ORDER = ['R', 'L', 'W', 'S'];

  // ---------- intro ----------
  def('route-open', { bare: true }, (k) => {
    const pts = [[200, 760], [560, 760], [760, 560], [1160, 560], [1360, 360], [1720, 360]];
    const P = path(pts, 90);
    const grow = easeIO(k.S(0) / 3.4) * .5 + easeIO(k.S(1) / 3) * .5;
    // faint other lines on the map
    alpha(.5, () => {
      route([[140, 300], [520, 300], [700, 480], [700, 860]], '#d6cdb9', 14, 1);
      route([[1000, 860], [1000, 700], [1200, 500], [1200, 160]], '#d6cdb9', 14, 1);
      route([[1400, 860], [1500, 760], [1820, 760]], '#d6cdb9', 14, 1);
    });
    const head = route(P, C.navy, 20, grow, { casing: '#fff' });
    pop(k.A(0), 200, 760, () => station(0, 0, { r: 22, color: C.navy, label: 'You, today', sub: '现在的你', pos: 'below', size: 30 }));
    pop(k.A(1, .6, .8), 1720, 360, () => { station(0, 0, { r: 22, color: C.navy }); circle(0, -96, 50, '#fff', C.navy, 5); icon('cap', 0, -96, 58, C.navy, 8); txt('Your university', 0, 58, { size: 30, weight: 600, family: 'sign', align: 'center' }); txt('你想去的大学', 0, 94, { size: 22, weight: 500, color: C.muted, align: 'center' }); });
    // the interchange: TOEFL, ringed in the four section colours
    const a2 = k.A(2, .7);
    if (a2 > 0) {
      const m = pointAt(P, P.len * .5);
      pop(a2, m.x, m.y, () => {
        ORDER.forEach((s, i) => arc(0, 0, 40, -Math.PI / 2 + i * Math.PI / 2 + .06, -Math.PI / 2 + (i + 1) * Math.PI / 2 - .06, SEC[s].c, 14));
        circle(0, 0, 30, '#fff');
        sign('TOEFL', 0, -112, { size: 44, align: 'center' });
        txt('托福', 0, 82, { size: 30, weight: 700, color: C.ink, align: 'center' });
      });
    }
    if (grow > .01 && grow < .999) train(head.x, head.y, head.ang, C.navy, 1.1);
    else if (grow >= .999) { const h = pointAt(P, P.len * (.5 + .5 * ease((k.S(2) - .3) / 2.4))); train(h.x, h.y, h.ang, C.navy, 1.1); }
  });

  def('numbers-open', { bare: true }, (k) => {
    const cy = 500;
    // four sections: four coloured line stubs
    rise(k.A(0), () => {
      ORDER.forEach((s, i) => { const y = cy - 120 + i * 80; route([[230, y], [520, y]], SEC[s].c, 22, ease((k.S(0) - i * .12) / .6)); station(520, y, { r: 15, color: SEC[s].c, label: SEC[s].en, pos: 'right', size: 28 }); });
      txt('4 sections', 230, cy + 230, { size: 40, weight: 600, family: 'sign' }); txt('四个部分', 230, cy + 280, { size: 26, weight: 500, color: C.muted });
    });
    rise(k.A(1), () => {
      const cx = 960, r = 150, sw = ease(k.S(1) / 1.6) * (115 / 120);
      circle(cx, cy - 20, r, '#fff', '#e0d8c6', 4);
      arc(cx, cy - 20, r - 28, -Math.PI / 2, -Math.PI / 2 + sw * Math.PI * 2, C.navy, 22);
      txt('< 2 h', cx, cy - 20, { size: 72, weight: 600, family: 'sign', align: 'center' });
      txt('Just under two hours', cx, cy + 230, { size: 34, weight: 600, family: 'sign', align: 'center' }); txt('不到两小时', cx, cy + 280, { size: 26, weight: 500, color: C.muted, align: 'center' });
    });
    rise(k.A(2), () => {
      const x0 = 1340, sp = 74, settle = ease(k.S(2) / 1.6);
      line(x0, cy - 20, x0 + sp * 5, cy - 20, '#d6cdb9', 10);
      route([[x0, cy - 20], [x0 + sp * 5, cy - 20]], C.gold, 10, settle);
      for (let i = 0; i < 6; i++) { const on = settle * 5 >= i - .01; circle(x0 + i * sp, cy - 20, 24, '#fff', on ? C.gold : '#d6cdb9', 6); txt(i + 1, x0 + i * sp, cy - 19, { size: 24, weight: 700, family: 'sign', align: 'center', color: on ? C.ink : C.faint }); }
      txt('One score, 1 to 6', x0 + sp * 2.5, cy + 230, { size: 34, weight: 600, family: 'sign', align: 'center' }); txt('一个 1–6 分的分数', x0 + sp * 2.5, cy + 280, { size: 26, weight: 500, color: C.muted, align: 'center' });
    });
  });

  def('route-plan', { kicker: 'IN THIS VIDEO', title: 'The whole route, stop by stop' }, (k) => {
    const st = [{ l: 'What the test is', z: '考试是什么', c: C.teal }, { l: 'Each section', z: '每个部分', c: C.R }, { l: 'Scoring', z: '评分', c: C.gold }, { l: 'Preparing', z: '备考', c: C.pink }];
    const xs = [360, 760, 1160, 1560], y = 560;
    line(220, y, 1700, y, '#ddd4c2', 22);
    st.forEach((s, i) => {
      const a = k.A(i + 1), g = ease(k.S(i + 1) / .8);
      const from = i ? xs[i - 1] : 220;
      if (a > 0) route([[from, y], [mix(from, xs[i], g), y]], s.c, 22);
      pop(a, xs[i], y, () => { roundel(0, 0, 44, s.c, i + 1, { sizeK: .8 }); });
      rise(a, () => { txt(s.l, xs[i], y + 98, { size: 34, weight: 600, family: 'sign', align: 'center' }); txt(s.z, xs[i], y + 144, { size: 24, weight: 500, color: C.muted, align: 'center' }); });
    });
    const tp = k.step >= 1 ? mix(220, xs[Math.min(3, k.step - 1)], 1) : 220;
    alpha(k.A(0), () => train(tp, y - 64, 0, C.navy, 1.2));
  });

  // ---------- what TOEFL is ----------
  def('ets', { kicker: 'WHAT IT IS', title: 'Test of English as a Foreign Language' }, (k) => {
    const words = ['Test', 'of English', 'as a', 'Foreign', 'Language'];
    const lets = ['T', 'O', 'E', 'F', 'L'];
    lets.forEach((l, i) => {
      const x = 330 + i * 300, a = k.A(0, .5, i * .14);
      pop(a, x, 430, () => { roundel(0, 0, 76, C.teal, l, { sizeK: .9 }); });
      alpha(ease((k.S(0) - .8 - i * .15) / .5), () => txt(words[i], x, 550, { size: 30, weight: 600, family: 'sign', align: 'center', color: C.ink }));
    });
    rise(k.A(1), () => {
      card(330, 650, 600, 170, { edge: C.teal });
      txt('ETS', 380, 728, { size: 78, weight: 700, family: 'sign', color: C.ink });
      txt('makes the test', 560, 712, { size: 30, weight: 600, family: 'sign', color: C.ink });
      txt('研发并主办托福', 560, 756, { size: 24, weight: 500, color: C.muted });
    });
    rise(k.A(2), () => {
      card(990, 650, 600, 170, {});
      icon('building', 1060, 735, 70, C.teal, 8);
      txt('Non-profit', 1130, 712, { size: 32, weight: 600, family: 'sign' });
      txt('Princeton, New Jersey, USA', 1130, 756, { size: 24, weight: 500, color: C.muted });
    });
  });

  def('history', { kicker: 'A SHORT HISTORY', title: 'Sixty years of TOEFL' }, (k) => {
    const y = 560, x0 = 220, x1 = 1700;
    const yr = v => mix(x0, x1, (v - 1960) / (2030 - 1960));
    line(x0, y, x1, y, '#ddd4c2', 18);
    route([[x0, y], [mix(x0, yr(2005), ease(k.S(0) / 1.4)), y]], '#9aa3b5', 18);
    if (k.A(1) > 0) route([[yr(2005), y], [mix(yr(2005), x1, ease(k.S(1) / 1.6)), y]], C.teal, 18);
    for (let d = 1960; d <= 2030; d += 10) txt(d, yr(d), y + 46, { size: 20, weight: 500, family: 'sign', color: C.faint, align: 'center' });
    const stops = [{ v: 1964, l: '1964', s: 'The first TOEFL', z: '首次托福考试', ic: 'sheet', a: k.A(0) }, { v: 2005, l: '2005', s: 'TOEFL iBT, online', z: '托福 iBT（网考）', ic: 'monitor', a: k.A(2) }, { v: 2026, l: '2026', s: 'The new format', z: '新版考试', ic: 'star', a: k.A(3) }];
    stops.forEach((s, i) => {
      pop(s.a, yr(s.v), y, () => station(0, 0, { r: 22, color: i ? C.teal : '#7c8598' }));
      rise(s.a, () => {
        const up = i % 2 === 0, cy = up ? y - 170 : y + 170;
        line(yr(s.v), y + (up ? -26 : 26), yr(s.v), cy + (up ? 60 : -60), '#cfc6b3', 3, [6, 8]);
        card(yr(s.v) - 170, cy - 60, 340, 120, { edge: i ? C.teal : '#7c8598' });
        icon(s.ic, yr(s.v) - 116, cy + 2, 56, i ? C.teal : '#7c8598', 8);
        txt(s.l, yr(s.v) - 70, cy - 16, { size: 38, weight: 700, family: 'sign' });
        txt(s.s, yr(s.v) - 70, cy + 22, { size: 22, weight: 600, color: C.ink, max: 230 });
      });
    });
    alpha(k.A(3), () => { const xx = mix(yr(2005), x1, .5); chip('THE VERSION MOST PEOPLE TAKE', (yr(2005) + x1) / 2 + 40, y - 58, C.teal, { size: 16, align: 'center' }); });
  });

  def('accept', { kicker: 'WHO ACCEPTS IT', title: 'Recognized around the world' }, (k) => {
    const cx = 520, cy = 600, R = 230, rot = k.t * .1;
    const proj = (la, lo) => { la *= Math.PI / 180; lo = lo * Math.PI / 180 + rot; return [cx + R * Math.cos(la) * Math.sin(lo), cy - R * Math.sin(la), Math.cos(la) * Math.cos(lo)]; };
    alpha(k.A(0), () => {
      circle(cx, cy, R, '#fff', '#d9d0bd', 3);
      for (let la = -75; la <= 75; la += 15) for (let lo = 0; lo < 360; lo += 9) { const [x, y, z] = proj(la, lo); if (z > 0) circle(x, y, 2.2, hexA('#8d97aa', .15 + .45 * z)); }
      const cities = [[51, 0], [-34, 151], [43, -79], [40, 116], [28, 77], [6, 3], [-23, -46], [25, 55], [-37, 175], [41, -74], [14, 121], [-1, 37], [52, 13], [1, 104], [35, 139], [19, -99], [-26, 28], [60, 25], [37, 127], [30, 31], [48, 2], [-12, -77], [33, -118], [45, -73]];
      cities.forEach((c, i) => { const [x, y, z] = proj(c[0], c[1]); const a = ease((k.S(0) - .2 - i * .07) / .4); if (z > 0) { circle(x, y, 8 * a, hexA(C.teal, .9 * z)); circle(x, y, 18 * a, null, hexA(C.teal, .35 * z), 2); } });
    });
    const g = ease(k.S(0) / 2);
    rise(k.A(0), () => {
      txt(count(Math.round(13500 * g / 100) * 100) + '+', 900, 410, { size: 104, weight: 600, family: 'sign' });
      txt('institutions  ·  机构', 906, 476, { size: 28, weight: 600, color: C.muted });
      txt(Math.round(160 * g) + '+', 1460, 410, { size: 104, weight: 600, family: 'sign' });
      txt('countries  ·  国家和地区', 1466, 476, { size: 28, weight: 600, color: C.muted });
    });
    rise(k.A(1), () => { card(900, 560, 840, 120, { edge: C.teal }); icon('cap', 970, 622, 64, C.teal, 8); txt('Mostly universities', 1040, 606, { size: 36, weight: 600, family: 'sign' }); txt('大多数是大学', 1040, 648, { size: 24, weight: 500, color: C.muted }); });
    rise(k.A(2), () => { card(900, 710, 840, 120, {}); icon('book', 970, 772, 60, C.ink, 8); txt('Is your English ready for the degree?', 1040, 756, { size: 32, weight: 600, family: 'sign', max: 680 }); txt('你的英语能否应对英语授课？', 1040, 798, { size: 24, weight: 500, color: C.muted }); });
  });

  def('two-ways', { kicker: 'TWO WAYS TO TAKE IT', title: 'Test center or Home Edition' }, (k) => {
    const L = (x, a, label, zh, draw) => rise(a, () => { card(x, 330, 700, 500, {}); draw(x); txt(label, x + 350, 740, { size: 38, weight: 600, family: 'sign', align: 'center' }); txt(zh, x + 350, 788, { size: 26, weight: 500, color: C.muted, align: 'center' }); });
    L(200, k.A(0), 'At a test center', '在考点考试', x => {
      for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) { const bx = x + 140 + c * 150, by = 420 + r * 130; icon('monitor', bx, by, 90, C.teal, 7); avatar(bx, by + 72, 22, '#7c8598'); }
    });
    L(1020, k.A(1), 'At home', '在家考试（家考）', x => {
      icon('house', x + 350, 470, 230, '#cfc6b3', 4);
      icon('laptop', x + 350, 530, 110, C.teal, 7);
    });
    rise(k.A(2), () => {
      const bx = 1600, by = 420;
      card(bx - 10, by - 70, 160, 130, { fill: C.navy });
      avatar(bx + 70, by - 10, 40, '#fff', { bg: 'rgba(255,255,255,.12)' });
      circle(bx + 130, by - 55, 7, C.red);
      txt('LIVE', bx + 112, by - 55, { size: 13, weight: 700, family: 'sign', color: '#fff', align: 'right' });
      txt('Live human proctor', bx + 70, by + 88, { size: 22, weight: 600, family: 'sign', align: 'center' });
    });
  });

  def('update-2026', { kicker: 'WHAT CHANGED', title: 'January 21, 2026: a new TOEFL' }, (k) => {
    pop(k.A(0), 380, 560, () => {
      card(-150, -170, 300, 340, { r: 22 });
      rr(-150, -170, 300, 90, [22, 22, 0, 0], C.red);
      txt('JANUARY', 0, -124, { size: 30, weight: 700, family: 'sign', color: '#fff', align: 'center', spacing: 4 });
      txt('21', 0, 10, { size: 150, weight: 600, family: 'sign', align: 'center' });
      txt('2026', 0, 120, { size: 38, weight: 600, family: 'sign', color: C.muted, align: 'center' });
    });
    const items = [['New, shorter tasks', '更短的新题型', 'star', C.teal], ['Adaptive Reading & Listening', '阅读和听力自适应', 'target', C.R], ['A new 1–6 score scale', '新的 1–6 分制', 'calendar', C.gold]];
    items.forEach(([l, z, ic, c], i) => rise(k.A(i + 1), () => {
      const y = 360 + i * 170;
      card(700, y, 1000, 140, { edge: c, edgeH: 8 });
      circle(780, y + 72, 44, hexA(c, .12));
      if (i === 2) { txt('1–6', 780, y + 74, { size: 34, weight: 700, family: 'sign', color: c, align: 'center' }); } else icon(ic, 780, y + 72, 52, c, 8);
      txt(l, 860, y + 56, { size: 38, weight: 600, family: 'sign' }); txt(z, 860, y + 100, { size: 26, weight: 500, color: C.muted });
    }));
  });

  def('check-old', { kicker: 'A WARNING', title: 'Use materials for the 2026 test' }, (k) => {
    rise(k.A(0), () => {
      card(260, 330, 520, 500, { fill: '#ebe3d1', r: 12 });
      rr(260, 330, 40, 500, [12, 0, 0, 12], '#c8bda4');
      txt('TOEFL PREP', 540, 410, { size: 40, weight: 700, family: 'sign', color: '#8b8170', align: 'center', spacing: 3 });
      txt('older edition', 540, 456, { size: 24, weight: 500, color: '#8b8170', align: 'center' });
      const rows = ['Long reading passages', 'Integrated speaking', 'Integrated writing'];
      rows.forEach((r, i) => { const y = 560 + i * 74; txt(r, 340, y, { size: 30, weight: 600, family: 'sign', color: '#6e6656' }); strike(334, 340 + measure(r, 30, 600, 'sign') + 8, y, C.red, ease((k.S(2) - i * .2) / .5), 5); });
      alpha(k.A(1), () => rows.forEach((r, i) => mark(330, 538 + i * 74, measure(r, 30, 600, 'sign') + 20, 44, C.gold, ease((k.S(1) - i * .2) / .5), .25)));
    });
    rise(k.A(3), () => {
      card(1000, 330, 620, 500, { r: 12, edge: C.teal, edgeH: 14 });
      txt('2026 FORMAT', 1310, 420, { size: 44, weight: 700, family: 'sign', color: C.ink, align: 'center', spacing: 3 });
      ORDER.forEach((s, i) => { const y = 520 + i * 70; circle(1100, y, 20, SEC[s].c); icon(SEC[s].icon, 1100, y, 24, '#fff', 10); txt(SEC[s].en, 1140, y, { size: 30, weight: 600, family: 'sign' }); check(1540, y, 34, C.green, ease((k.S(3) - .3 - i * .15) / .4), 6); });
    });
  });

  // ---------- the shape of the test ----------
  function sectionLine(k, y, opts = {}) {
    const xs = [360, 760, 1160, 1560];
    route([[200, y], [1720, y]], '#ddd4c2', 26);
    for (let i = 0; i < 4; i++) {
      const a = opts.all ? 1 : k.A(i + 1);
      if (a > 0) route([[i ? xs[i - 1] + 60 : 200, y], [mix(i ? xs[i - 1] + 60 : 200, xs[i] + 60, ease(opts.all ? 1 : k.S(i + 1) / .6)), y]], SEC[ORDER[i]].c, 26);
    }
    return xs;
  }
  def('four-stations', { kicker: 'FOUR SECTIONS', title: 'One line, four stations' }, (k) => {
    const y = 560, xs = sectionLine(k, y);
    ORDER.forEach((s, i) => {
      const a = k.A(i + 1);
      pop(Math.max(a, k.A(0) * .35), xs[i], y, () => { circle(0, 0, 58, '#fff', a > .5 ? SEC[s].c : '#cfc6b3', 10); icon(SEC[s].icon, 0, 0, 56, a > .5 ? SEC[s].c : '#b8b0a0', 8); });
      rise(a, () => { txt(SEC[s].en, xs[i], y + 112, { size: 40, weight: 600, family: 'sign', align: 'center' }); txt(SEC[s].zh, xs[i], y + 158, { size: 28, weight: 500, color: SEC[s].c, align: 'center' }); });
      alpha(a, () => txt(String(i + 1), xs[i], y - 106, { size: 30, weight: 700, family: 'sign', color: C.faint, align: 'center' }));
    });
    const tp = mix(200, xs[Math.max(0, k.step - 1)], k.step ? 1 : 0);
    alpha(k.A(0), () => train(k.step ? xs[k.step - 1] + 0 : 200, y - 92 + 0, 0, k.step ? SEC[ORDER[k.step - 1]].c : C.navy, 1.3));
  });

  def('timing', { kicker: 'HOW LONG', title: 'About ninety minutes of timed work' }, (k) => {
    const mins = [30, 29, 23, 8], x0 = 200, x1 = 1720, y = 450, scale = (x1 - x0) / 150;
    let x = x0;
    ORDER.forEach((s, i) => {
      const w = mins[i] * scale, a = ease((k.S(0) - i * .25) / .6);
      if (a > 0) {
        rr(x, y - 40, w * a - 6, 80, 12, SEC[s].c);
        if (a > .8 && w > 150) { txt(SEC[s].en, x + 18, y - 6, { size: 24, weight: 600, family: 'sign', color: '#fff', max: w - 30 }); txt('≈' + mins[i] + ' min', x + 18, y + 22, { size: 20, weight: 500, family: 'sign', color: 'rgba(255,255,255,.88)' }); }
        else if (a > .8) { icon(SEC[s].icon, x + w / 2 - 3, y, 34, '#fff', 10); txt(SEC[s].en + ' ≈' + mins[i] + ' min', x + w / 2, y + 66, { size: 20, weight: 600, family: 'sign', color: SEC[s].c, align: 'center' }); }
      }
      x += w;
    });
    alpha(ease((k.S(0) - 1.2) / .6), () => { txt('≈ 90 min', x0 + 90 * scale, y - 76, { size: 34, weight: 700, family: 'sign', align: 'right' }); });
    // directions
    const a1 = k.A(1);
    if (a1 > 0) { rr(x0 + 90 * scale, y - 40, 26 * scale * a1, 80, 12, 'repeating-linear-gradient' && hexA(C.navy, .18)); alpha(a1, () => txt('+ directions', x0 + 90 * scale + 20, y + 2, { size: 22, weight: 600, family: 'sign', color: C.navy })); }
    rise(a1, () => { const xx = x0 + 116 * scale; line(xx, y - 70, xx, y + 120, C.navy, 3, [6, 6]); txt('just under 2 h', xx, y + 150, { size: 30, weight: 600, family: 'sign', align: 'center' }); txt('不到两小时', xx, y + 188, { size: 22, weight: 500, color: C.muted, align: 'center' }); });
    rise(k.A(2), () => {
      card(200, 690, 1520, 150, { edge: C.gold });
      icon('clock', 290, 768, 74, C.gold, 8);
      txt('Plan for about 2½ hours', 370, 748, { size: 40, weight: 600, family: 'sign' });
      txt('including about 30 minutes for check-in  ·  含约 30 分钟签到', 372, 794, { size: 26, weight: 500, color: C.muted });
    });
  });

  def('no-break', { kicker: 'NO SCHEDULED BREAK', title: 'One sitting, start to finish' }, (k) => {
    const y = 470, xs = [360, 760, 1160, 1560];
    route([[200, y], [1720, y]], '#ddd4c2', 22);
    ORDER.forEach((s, i) => { route([[i ? xs[i - 1] + 60 : 200, y], [xs[i] + 60, y]], SEC[s].c, 22, ease(k.S(0) / .8)); station(xs[i], y, { r: 20, color: SEC[s].c }); });
    pop(k.A(0, .6, .6), 960, y - 130, () => { circle(0, 0, 58, '#fff', C.red, 6); icon('cup', 0, 4, 60, C.ink, 8); cross(0, 0, 76, C.red, 1, 8); });
    alpha(k.A(0, .6, .6), () => txt('no break  ·  无休息', 960, y - 210, { size: 26, weight: 600, family: 'sign', color: C.red, align: 'center' }));
    const tips = [['moon', 'Arrive rested', '养足精神', 1], ['food', 'Eat before', '考前吃饭', 2], ['water', 'Drink before', '考前喝水', 2]];
    tips.forEach(([ic, l, z, ci], i) => rise(k.A(ci, .6, i === 2 ? .3 : 0), () => { const x = 380 + i * 460; card(x, 620, 380, 200, {}); circle(x + 80, 720, 50, hexA(C.navy, .08)); icon(ic, x + 80, 720, 60, C.navy, 8); txt(l, x + 150, 700, { size: 32, weight: 600, family: 'sign' }); txt(z, x + 150, 742, { size: 24, weight: 500, color: C.muted }); }));
  });

  function junction(k, opt) {
    const y0 = 560, xs = 260, xj = 900, xe = 1650;
    const up = [[xj, y0], [1040, y0 - 150], [xe, y0 - 150]], dn = [[xj, y0], [1040, y0 + 150], [xe, y0 + 150]];
    const g0 = opt.g0, gu = opt.gu, gd = opt.gd;
    route([[xs, y0], [xj, y0]], '#ddd4c2', 26); route(up, '#ddd4c2', 26, 1, { r: 120 }); route(dn, '#ddd4c2', 26, 1, { r: 120 });
    route([[xs, y0], [xj, y0]], opt.col, 26, g0);
    route(up, opt.colU || opt.col, 26, gu, { r: 120 }); route(dn, opt.colD || opt.col, 26, gd, { r: 120 });
    return { y0, xs, xj, xe, up, dn };
  }
  def('adaptive', { kicker: 'ADAPTIVE: READING & LISTENING', title: 'Two stages, two possible routes' }, (k) => {
    const g0 = ease(k.S(0) / 1.2), gb = ease(k.S(2) / 1.4);
    const J = junction(k, { col: C.R, g0, gu: gb, gd: gb, colU: '#1d4fa8', colD: '#6fa3f0' });
    alpha(k.A(0), () => { station(J.xs, J.y0, { r: 22, color: C.R, label: 'Start', pos: 'below', size: 26 }); });
    rise(k.A(1), () => { sign('Module 1  ·  same kind for everyone', 580, J.y0 - 70, { size: 26, align: 'center', color: C.R }); txt('第一模块：所有人同类', 580, J.y0 + 70, { size: 24, weight: 500, color: C.muted, align: 'center' }); });
    pop(k.A(1, .6, .4), J.xj, J.y0, () => station(0, 0, { r: 28, inter: true }));
    rise(k.A(2, .6, .6), () => {
      station(J.xe, J.y0 - 150, { r: 22, color: '#1d4fa8' }); station(J.xe, J.y0 + 150, { r: 22, color: '#6fa3f0' });
      txt('Harder module 2', J.xe - 30, J.y0 - 210, { size: 30, weight: 600, family: 'sign', align: 'right' }); txt('更难的第二模块', J.xe - 30, J.y0 - 252, { size: 22, weight: 500, color: C.muted, align: 'right' });
      txt('Easier module 2', J.xe - 30, J.y0 + 210, { size: 30, weight: 600, family: 'sign', align: 'right' }); txt('更简单的第二模块', J.xe - 30, J.y0 + 252, { size: 22, weight: 500, color: C.muted, align: 'right' });
    });
    // the train: along module 1, waits at the junction, then takes the upper branch
    const P0 = path([[J.xs, J.y0], [J.xj, J.y0]]), PU = path(J.up, 120);
    let h;
    if (k.step < 2) h = pointAt(P0, P0.len * g0); else h = pointAt(PU, PU.len * ease((k.S(2) - .4) / 1.8));
    if (k.A(0) > 0) train(h.x, h.y, h.ang, C.navy, 1.2);
  });

  def('adaptive-tip', { kicker: 'WHAT IT MEANS FOR YOU', title: 'You won’t know your route' }, (k) => {
    const J = junction(k, { col: C.R, g0: 1, gu: 1, gd: 1, colU: '#1d4fa8', colD: '#6fa3f0' });
    station(J.xs, J.y0, { r: 22, color: C.R }); station(J.xj, J.y0, { r: 28, inter: true });
    // fog over both branches
    const fog = k.A(0);
    alpha(fog * .92, () => { const X = K.X; const g = X.createLinearGradient(J.xj + 40, 0, J.xe + 60, 0); g.addColorStop(0, 'rgba(243,238,227,0)'); g.addColorStop(.25, 'rgba(243,238,227,1)'); g.addColorStop(1, 'rgba(243,238,227,1)'); X.fillStyle = g; X.fillRect(J.xj + 40, J.y0 - 260, J.xe - J.xj + 80, 520); });
    pop(k.A(0, .6, .4), 1360, J.y0, () => { circle(0, 0, 70, '#fff', '#cfc6b3', 5); txt('?', 0, 4, { size: 90, weight: 600, family: 'sign', color: C.faint, align: 'center' }); });
    alpha(k.A(1), () => txt('and you don’t need to  ·  也不需要知道', 1360, J.y0 + 120, { size: 26, weight: 600, family: 'sign', color: C.muted, align: 'center' }));
    rise(k.A(2), () => { card(260, 760, 1400, 100, { edge: C.R, edgeH: 8 }); icon('target', 330, 812, 52, C.R, 8); txt('Give every question your best', 390, 812, { size: 36, weight: 600, family: 'sign' }); });
    alpha(k.A(3), () => { const X = K.X; X.save(); circle(580, J.y0, 150, null, C.gold, 6); X.restore(); chip('ESPECIALLY MODULE 1', 580, J.y0 - 180, C.gold, { size: 18, align: 'center' }); });
  });

  def('linear', { kicker: 'WRITING & SPEAKING', title: 'The same tasks for everyone' }, (k) => {
    const rows = [['W', 380], ['S', 600]];
    rows.forEach(([s, y], ri) => {
      route([[200, y], [1300, y]], SEC[s].c, 22, ease((k.S(0) - ri * .3) / 1));
      const n = s === 'W' ? 12 : 11;
      for (let i = 0; i < n; i++) alpha(ease((k.S(0) - .4 - ri * .3 - i * .05) / .3), () => station(260 + i * 92, y, { r: 13, color: SEC[s].c }));
      alpha(k.A(0), () => { txt(SEC[s].en, 200, y - 52, { size: 30, weight: 600, family: 'sign' }); txt((s === 'W' ? 12 : 11) + ' tasks', 1300, y - 52, { size: 24, weight: 600, family: 'sign', color: C.muted, align: 'right' }); });
    });
    rise(k.A(1), () => { for (let i = 0; i < 5; i++) avatar(300 + i * 90, 790, 34, ['#7c8598', '#b07a5a', '#5a7cb0', '#8a6bb0', '#5aa08a'][i]); txt('= same set  ·  同一组任务', 760, 790, { size: 28, weight: 600, family: 'sign', color: C.muted }); });
    pop(k.A(2), 1530, 380, () => { circle(0, 0, 86, '#fff', SEC.W.c, 6); icon('keyboard', 0, 0, 100, SEC.W.c, 7); });
    alpha(k.A(2), () => txt('typed', 1530, 500, { size: 28, weight: 600, family: 'sign', align: 'center' }));
    pop(k.A(3), 1530, 640, () => { circle(0, 0, 86, '#fff', SEC.S.c, 6); icon('mic', 0, 0, 90, SEC.S.c, 8); });
    alpha(k.A(3), () => { txt('spoken', 1530, 760, { size: 28, weight: 600, family: 'sign', align: 'center' }); wave(1640, 640, 160, 60, SEC.S.c, k.t, { n: 14 }); });
  });

  def('notes', { kicker: 'NOTE-TAKING', title: 'Notes are allowed in every section' }, (k) => {
    rise(k.A(0), () => { ORDER.forEach((s, i) => { const x = 300 + i * 180; circle(x, 380, 46, hexA(SEC[s].c, .12)); icon(SEC[s].icon, x, 380, 50, SEC[s].c, 8); check(x + 40, 420, 30, C.green, ease((k.S(0) - .4 - i * .12) / .4), 6); }); });
    const opts = [['At a test center', '考点：发放纸和铅笔', 'pencil', 'sheet', 1], ['At home', '家考：小白板', 'board', null, 2], ['At home', '家考：透明保护套里的纸', 'sheet', null, 3]];
    opts.forEach(([l, z, ic1, ic2, ci], i) => rise(k.A(ci), () => {
      const x = 220 + i * 520;
      card(x, 500, 460, 320, {});
      if (ic2) { icon(ic2, x + 190, 630, 120, C.navy, 6); icon(ic1, x + 290, 640, 90, C.gold, 8); }
      else if (i === 2) { rr(x + 160, 560, 140, 170, 10, 'rgba(160,200,230,.25)', '#8fb6d6', 4); icon('sheet', x + 230, 645, 110, C.navy, 6); }
      else icon(ic1, x + 230, 640, 150, C.navy, 6);
      txt(l, x + 230, 760, { size: 30, weight: 600, family: 'sign', align: 'center' });
      txt(z, x + 230, 796, { size: 22, weight: 500, color: C.muted, align: 'center' });
    }));
  });
})();
