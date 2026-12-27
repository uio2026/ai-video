// Shots: preparation, booking and test day, closing.
(function () {
  const { C, SEC, clamp, ease, easeIO, back, mix, hexA, noise, txt, measure, wrapLines, wrap, rr, card, line, circle, arc, alpha, at, rise, pop, chip, check, cross, strike, mark, tick,
    path, pointAt, route, station, roundel, train, sign, screen, avatar, wave, count, icon } = K;
  const { def } = window.SHOTKIT;
  const ORDER = ['R', 'L', 'W', 'S'];
  const P = C.pink;
  const STEPS = [['Set your target', '确定目标'], ['Find your start', '找到起点'], ['Plan backwards', '倒推计划'], ['Build the foundation', '打好基础'], ['Practice daily', '每天练习'], ['Rehearse', '模拟演练']];
  const RPTS = [[200, 760], [460, 760], [600, 620], [900, 620], [1040, 480], [1340, 480], [1480, 340], [1740, 340]];
  const RP = () => K.path(RPTS, 80);
  const STOPS = [[400, 760], [660, 620], [840, 620], [1100, 480], [1280, 480], [1560, 340]];

  // the six-step route, used small in every step shot
  function miniRoute(k, active, col = P) {
    const x0 = 1180, y = 196, sp = 82;
    line(x0, y, x0 + sp * 5, y, '#ddd4c2', 10);
    route([[x0, y], [x0 + sp * 5, y]], col, 10, active / 5);
    for (let i = 0; i < 6; i++) { const on = i <= active; circle(x0 + i * sp, y, i === active ? 22 : 16, '#fff', on ? col : '#cfc6b3', 5); txt(i + 1, x0 + i * sp, y + 1, { size: i === active ? 22 : 17, weight: 700, family: 'sign', align: 'center', color: on ? C.ink : C.faint }); }
  }

  def('prep-route', { kicker: 'HOW TO PREPARE', title: 'Six steps to your score' }, (k, col) => {
    const R = RP();
    const g = ease(k.S(0) / 2.4);
    route(R, '#ddd4c2', 24);
    const head = route(R, P, 24, g);
    alpha(k.A(0), () => station(200, 760, { r: 22, color: P, label: 'Today', sub: '今天', size: 28 }));
    STEPS.forEach(([l, z], i) => {
      const pt = { x: STOPS[i][0], y: STOPS[i][1] }, a = ease((k.S(1) - i * .2) / .5);
      pop(a, pt.x, pt.y, () => roundel(0, 0, 32, P, i + 1, { sizeK: .9 }));
      rise(a, () => { const up = i % 2 === 1; txt(l, pt.x, pt.y + (up ? -96 : 64), { size: 26, weight: 600, family: 'sign', align: 'center' }); txt(z, pt.x, pt.y + (up ? -62 : 98), { size: 20, weight: 500, color: C.muted, align: 'center' }); });
    });
    pop(k.A(1, .6, 1.3), 1740, 340, () => { station(0, 0, { r: 26, inter: true }); circle(0, -96, 50, C.gold); icon('target', 0, -96, 56, '#fff', 8); });
    alpha(k.A(1, .6, 1.3), () => txt('Target score', 1740, 410, { size: 28, weight: 600, family: 'sign', align: 'center' }));
    if (g > 0 && g < 1) train(head.x, head.y, head.ang, P, 1.1);
  });

  def('step-target', { kicker: 'STEP 1', title: 'Set your target' }, (k, col) => {
    miniRoute(k, 0);
    const progs = [['University A · MSc', 5, [4.5, 4.5, 4.5, 4.5]], ['University B · MSc', 5, [5, 4.5, 4.5, 4]], ['University C · MSc', 4.5, [4.5, 4.5, 5, 4.5]]];
    const X = [700, 900, 1060, 1220, 1380];
    rise(k.A(1), () => {
      card(200, 300, 1300, 470, {});
      txt('Program', 240, 350, { size: 22, weight: 700, family: 'sign', color: C.muted });
      ['Overall', ...ORDER.map(s => SEC[s].en)].forEach((h, i) => txt(h, X[i], 350, { size: 22, weight: 700, family: 'sign', color: i ? SEC[ORDER[i - 1]].c : C.ink, align: 'center' }));
      progs.forEach(([n, o, s], r) => { const y = 430 + r * 90, a = ease((k.S(1) - .3 - r * .3) / .5); alpha(a, () => { txt(n, 240, y, { size: 28, weight: 600, family: 'sign' }); [o, ...s].forEach((v, i) => txt(v, X[i], y, { size: 32, weight: 600, family: 'sign', align: 'center' })); line(230, y + 45, 1470, y + 45, '#ece6da', 2); }); });
      txt('example requirements  ·  示例要求', 240, 740, { size: 18, weight: 500, color: C.faint });
    });
    const top = [5, 5, 4.5, 5, 4.5];
    alpha(k.A(2), () => {
      top.forEach((v, i) => {
        // ring the highest number in each column
        const rIdx = progs.findIndex(p => [p[1], ...p[2]][i] === v);
        circle(X[i], 430 + rIdx * 90, 34, null, C.gold, 4);
      });
    });
    rise(k.A(2, .6, .5), () => {
      card(200, 790, 1300, 90, { fill: C.navy });
      txt('Your target', 240, 835, { size: 30, weight: 600, family: 'sign', color: '#ffd77a' });
      top.forEach((v, i) => txt(v, X[i], 835, { size: 36, weight: 600, family: 'sign', color: '#fff', align: 'center' }));
    });
    rise(k.A(0), () => { card(1560, 300, 160, 160, {}); icon('target', 1640, 380, 90, P, 8); });
  });

  def('step-diagnose', { kicker: 'STEP 2', title: 'Find your starting point' }, (k, col) => {
    miniRoute(k, 1);
    rise(k.A(1), () => { card(200, 300, 420, 540, { edge: P, edgeH: 8 }); icon('sheet', 410, 430, 120, C.ink, 6); icon('clock', 470, 480, 56, P, 8); txt('Official sample test', 410, 600, { size: 30, weight: 600, family: 'sign', align: 'center' }); txt('ETS 官方样题', 410, 640, { size: 24, weight: 500, color: C.muted, align: 'center' }); txt('timed, in one go', 410, 700, { size: 24, weight: 600, family: 'sign', color: P, align: 'center' }); txt('限时完成', 410, 736, { size: 22, weight: 500, color: C.muted, align: 'center' }); });
    const me = [4.5, 4, 4, 4.5], tgt = [5, 5, 4.5, 5];
    const y0 = 780, h = 70, X = i => 800 + i * 230;
    alpha(k.A(1, .6, .4), () => {
      card(680, 300, 1040, 540, {});
      me.forEach((v, i) => {
        const c = SEC[ORDER[i]].c, hh = v * h * ease((k.S(1) - .4 - i * .12) / .7);
        rr(X(i) - 55, y0 - hh, 110, hh, [10, 10, 0, 0], c);
        line(X(i) - 80, y0 - tgt[i] * h, X(i) + 80, y0 - tgt[i] * h, C.ink, 4, [8, 6]);
        txt(SEC[ORDER[i]].en, X(i), y0 + 30, { size: 22, weight: 600, family: 'sign', align: 'center' });
        alpha(ease((k.S(1) - 1.2) / .4), () => txt(v, X(i), y0 - v * h + 30, { size: 28, weight: 700, family: 'sign', align: 'center', color: '#fff' }));
      });
      txt('- - target  ·  目标', 720, 340, { size: 20, weight: 600, family: 'sign', color: C.muted });
    });
    alpha(k.A(2), () => {
      const i = 1; const yA = y0 - me[i] * h, yB = y0 - tgt[i] * h;
      line(X(i) + 90, yA, X(i) + 90, yB, C.red, 5);
      chip('FURTHEST: 1 BAND', X(i), yB - 44, C.red, { size: 16, align: 'center' });
    });
  });

  def('step-plan', { kicker: 'STEP 3', title: 'Plan backwards from test day' }, (k, col) => {
    miniRoute(k, 2);
    const weeks = 8, x0 = 260, w = 160, y0 = 360;
    // week columns appear from the right (test day) back to today
    for (let i = 0; i < weeks; i++) {
      const j = weeks - 1 - i, a = ease((k.S(0) - .2 - i * .12) / .4);
      alpha(a, () => {
        const x = x0 + j * (w + 12);
        card(x, y0, w, 420, { r: 12 });
        txt('Week ' + (j + 1), x + w / 2, y0 + 34, { size: 20, weight: 700, family: 'sign', color: C.muted, align: 'center' });
        // blocks: listening (weakest) gets the most
        const mixs = [['L', 3], ['R', 1], ['W', 1.4], ['S', 1]];
        let yy = y0 + 64; const tot = 6.4, H = 330;
        const b = ease((k.S(2) - .2 - j * .05) / .5);
        mixs.forEach(([s, v]) => { const hh = H * v / tot; rr(x + 14, yy, w - 28, hh - 6, 6, b > 0 ? hexA(SEC[s].c, .2 + .7 * b) : '#ece6da'); yy += hh; });
      });
    }
    pop(k.A(0), x0 + weeks * (w + 12) + 80, y0 + 210, () => { circle(0, 0, 66, C.navy); icon('target', 0, 0, 70, '#ffd77a', 8); });
    alpha(k.A(0), () => txt('Test day', x0 + weeks * (w + 12) + 80, y0 + 310, { size: 26, weight: 600, family: 'sign', align: 'center' }));
    alpha(k.A(0), () => { line(x0 + weeks * (w + 12) - 10, y0 - 30, x0, y0 - 30, P, 4); circle(x0, y0 - 30, 8, P); txt('← plan backwards  ·  倒推', x0 + 600, y0 - 54, { size: 22, weight: 600, family: 'sign', color: P, align: 'center' }); });
    rise(k.A(1), () => txt('several weeks to a few months  ·  几周到几个月', x0, 830, { size: 26, weight: 600, family: 'sign', color: C.muted }));
    alpha(k.A(2), () => chip('MOST TIME → WEAKEST SECTION (HERE: LISTENING)', 1700, 830, SEC.L.c, { size: 16, align: 'right' }));
  });

  def('step-foundation', { kicker: 'STEP 4', title: 'Words in context, not in lists' }, (k, col) => {
    miniRoute(k, 3);
    rise(k.A(1), () => {
      ['R', 'W'].forEach((s, i) => { const x = 200 + i * 520; card(x, 300, 480, 110, { edge: SEC[s].c, edgeH: 8 }); icon(SEC[s].icon, x + 54, 358, 44, SEC[s].c, 8); txt(i ? 'Build a Sentence' : 'Complete the Words', x + 96, 358, { size: 30, weight: 600, family: 'sign' }); });
      ['vocabulary', 'spelling', 'grammar'].forEach((w, i) => chip(w.toUpperCase(), 1290 + i * 0, 320 + i * 44, C.gold, { size: 16, solid: false }));
    });
    rise(k.A(2), () => {
      card(200, 460, 560, 400, { fill: '#f1ece1' });
      txt('WORD LIST', 480, 510, { size: 24, weight: 700, family: 'sign', color: '#8b8170', align: 'center', spacing: 2 });
      ['significant', 'conduct', 'decline', 'assume', 'consequence'].forEach((w, i) => txt(w + '  —  ……', 260, 570 + i * 54, { size: 28, weight: 500, color: '#8b8170' }));
      cross(700, 520, 40, C.red, ease((k.S(2) - .3) / .5), 6);
    });
    const phr = [['conduct', ' research on sleep'], ['a significant', ' increase in sales'], ['sales', ' declined sharply'], ['as a', ' consequence of the storm']];
    phr.forEach(([a, b], i) => rise(k.A(2, .5, .5 + i * .25), () => {
      const y = 480 + i * 96;
      card(820, y, 900, 80, { edge: P, edgeH: 6 });
      txt(a, 860, y + 42, { size: 32, weight: 700, family: 'sign', color: P });
      txt(b, 860 + measure(a, 32, 700, 'sign'), y + 42, { size: 32, weight: 500, family: 'sign' });
    }));
  });

  def('step-daily', { kicker: 'STEP 5', title: 'A little of every skill, every day' }, (k, col) => {
    miniRoute(k, 4);
    const rows = [['R', 'Read a short article', '读一篇短文章', '15 min', 1], ['L', 'Listen and take notes', '听讲座或播客并记笔记', '20 min', 2], ['W', 'Write one task with a timer', '限时写一篇', '20 min', 3], ['S', 'Shadow, then record answers', '跟读，录下回答', '15 min', 4]];
    rise(k.A(0), () => { card(200, 290, 1520, 70, { fill: C.navy }); txt('DAILY ROUTE  ·  每日路线', 240, 326, { size: 24, weight: 700, family: 'sign', color: '#fff', spacing: 2 }); txt('≈ 70 min', 1680, 326, { size: 26, weight: 600, family: 'sign', color: '#ffd77a', align: 'right' }); });
    route([[260, 400], [260, 820]], '#ddd4c2', 14);
    rows.forEach(([s, l, z, m, ci], i) => {
      const y = 430 + i * 112, a = k.A(ci), c = SEC[s].c;
      if (a > 0) route([[260, 400], [260, mix(400, y + 10, 1)]], c, 14, 1);
      pop(a, 260, y + 10, () => { circle(0, 0, 36, '#fff', c, 8); icon(SEC[s].icon, 0, 0, 38, c, 9); });
      rise(a, () => { card(330, y - 34, 1390, 88, {}); txt(l, 370, y + 2, { size: 32, weight: 600, family: 'sign' }); txt(z, 370 + measure(l, 32, 600, 'sign') + 24, y + 4, { size: 24, weight: 500, color: C.muted }); chip(m, 1680, y + 10, c, { size: 18, align: 'right' }); check(1500, y + 10, 36, C.green, ease((k.S(ci) - .5) / .4), 6); });
    });
  });

  def('shadowing', { kicker: 'STEP 5 · SHADOWING', title: 'Repeat right behind the speaker' }, (k, col) => {
    miniRoute(k, 4);
    const phr = ['Students who register early', 'can choose', 'their seminar times.'];
    rise(k.A(0), () => {
      card(200, 300, 1520, 420, {});
      avatar(290, 410, 46, C.L); txt('Speaker', 290, 486, { size: 20, weight: 600, family: 'sign', align: 'center', color: C.muted });
      avatar(290, 600, 46, P); txt('You', 290, 676, { size: 20, weight: 600, family: 'sign', align: 'center', color: C.muted });
      const T = (k.S(0) * .9) % 4.5;
      phr.forEach((p, i) => {
        const x = 400 + i * 440, w = 400;
        const a1 = clamp((T - i * 1.2) / 1), a2 = clamp((T - i * 1.2 - .45) / 1);
        rr(x, 380, w, 60, 12, hexA(C.L, .1)); wave(x + 10, 410, (w - 20), 46, C.L, k.t + i, { n: 24, upTo: a1 });
        rr(x + 50, 570, w, 60, 12, hexA(P, .1)); wave(x + 60, 600, (w - 20), 46, P, k.t + i + 2, { n: 24, upTo: a2 });
        txt(p, x + w / 2, 500, { size: 24, weight: 600, family: 'sign', align: 'center', color: C.muted });
      });
      txt('a beat behind  ·  慢半拍紧跟', 1660, 680, { size: 22, weight: 600, family: 'sign', color: P, align: 'right' });
    });
    rise(k.A(1), () => { card(200, 760, 740, 100, { edge: SEC.S.c, edgeH: 6 }); icon('repeat', 260, 812, 46, SEC.S.c, 8); txt('Direct training: Listen and Repeat', 310, 812, { size: 28, weight: 600, family: 'sign' }); });
    rise(k.A(2), () => { card(980, 760, 740, 100, { edge: SEC.S.c, edgeH: 6 }); icon('mic', 1040, 812, 46, SEC.S.c, 8); txt('Better rhythm in the interview', 1090, 812, { size: 28, weight: 600, family: 'sign' }); });
  });

  def('step-mock', { kicker: 'STEP 6', title: 'Rehearse the real thing' }, (k, col) => {
    miniRoute(k, 5);
    rise(k.A(1), () => {
      const mins = [30, 29, 23, 8], x0 = 200, scale = 1000 / 90; let x = x0;
      ORDER.forEach((s, i) => { const w = mins[i] * scale; rr(x, 330, w - 6, 70, 12, SEC[s].c); if (w > 150) txt(SEC[s].en, x + 18, 366, { size: 24, weight: 600, family: 'sign', color: '#fff' }); x += w; });
      txt('Full test, one sitting  ·  一次做完整套', x0, 450, { size: 28, weight: 600, family: 'sign' });
    });
    pop(k.A(2), 1300, 366, () => { circle(0, 0, 50, '#fff', C.red, 5); icon('cup', 0, 4, 52, C.ink, 8); cross(0, 0, 66, C.red, 1, 7); });
    alpha(k.A(2), () => txt('no breaks', 1300, 440, { size: 24, weight: 600, family: 'sign', color: C.red, align: 'center' }));
    rise(k.A(3), () => {
      card(200, 500, 1520, 360, { fill: '#fffef6' });
      txt('MISTAKE LOG  ·  错题记录', 240, 546, { size: 24, weight: 700, family: 'sign', color: C.muted, spacing: 2 });
      const head = ['Section', 'Question', 'My answer', 'Why I missed it'];
      const hx = [240, 460, 700, 960];
      head.forEach((h, i) => txt(h, hx[i], 596, { size: 20, weight: 700, family: 'sign', color: C.faint }));
      const rows = [['R', 'Complete the Words #4', 'returned', 'word form: needed -s'], ['L', 'Conversation Q2', 'B', 'missed “however”'], ['W', 'Discussion', '84 words', 'no specific example']];
      rows.forEach((r, i) => { const a = ease((k.S(3) - .4 - i * .35) / .4); alpha(a, () => { const y = 650 + i * 64; circle(hx[0] + 12, y, 12, SEC[r[0]].c); txt(SEC[r[0]].en, hx[0] + 34, y, { size: 22, weight: 600, family: 'sign' }); txt(r[1], hx[1], y, { size: 22, weight: 500 }); txt(r[2], hx[2], y, { size: 22, weight: 500, family: 'serif', color: C.red }); txt(r[3], hx[3], y, { size: 22, weight: 600, family: 'serif', color: C.ink }); line(230, y + 32, 1690, y + 32, '#ece6da', 2); }); });
    });
  });

  def('mistake-log', { kicker: 'STEP 6 · YOUR LOG', title: 'A few patterns cost most points' }, (k, col) => {
    miniRoute(k, 5);
    const data = [['Word forms (-s, -ed, -ly)', 14, C.R], ['Missed signal words', 11, C.L], ['Too few examples', 8, C.W], ['Indirect question order', 4, C.W], ['Running out of time', 3, C.S], ['Other', 2, C.faint]];
    const max = 14;
    data.forEach(([l, v, c], i) => rise(k.A(0, .5, i * .12), () => {
      const y = 330 + i * 86, w = 900 * v / max * ease((k.S(0) - i * .12) / .8);
      txt(l, 640, y + 26, { size: 28, weight: 600, family: 'sign', align: 'right', color: i < 3 ? C.ink : C.muted });
      rr(670, y, w, 52, 10, i < 3 && k.A(1) > 0 ? c : hexA(c, .35));
      txt(v, 690 + w, y + 27, { size: 26, weight: 700, family: 'sign', color: C.muted });
    }));
    alpha(k.A(1), () => { rr(180, 316, 1560, 3 * 86 - 6, 16, null, C.gold, 4); chip('TOP 3 ≈ 79% OF LOST POINTS', 1700, 300, C.gold, { size: 17, align: 'right' }); });
  });

  // ---------- booking and test day ----------
  def('register', { kicker: 'BOOKING', title: 'Register in your ETS account' }, (k, col) => {
    rise(k.A(0), () => {
      card(200, 300, 620, 540, { edge: col, edgeH: 10 });
      txt('Register', 250, 370, { size: 40, weight: 600, family: 'sign' });
      [['Test', 'TOEFL iBT'], ['Format', 'Test center  /  Home Edition'], ['Location', 'Your city'], ['Date', 'Choose a date']].forEach(([a, b], i) => { const y = 450 + i * 84; txt(a, 250, y - 20, { size: 18, weight: 700, family: 'sign', color: C.muted }); rr(250, y - 2, 520, 50, 10, '#f7f4ec', '#e3dccb', 2); txt(b, 270, y + 24, { size: 22, weight: 500 }); });
    });
    rise(k.A(1), () => { card(880, 300, 840, 220, {}); icon('globe', 960, 410, 80, col, 7); txt('Fee: depends on where you test', 1030, 390, { size: 32, weight: 600, family: 'sign' }); txt('费用因考试地点而异，以官网为准', 1030, 436, { size: 24, weight: 500, color: C.muted }); });
    rise(k.A(2), () => {
      card(880, 560, 840, 280, {});
      txt('Appointments up to 6 days a week', 920, 610, { size: 30, weight: 600, family: 'sign' });
      txt('每周最多 6 天可预约', 920, 650, { size: 22, weight: 500, color: C.muted });
      for (let i = 0; i < 7; i++) { const x = 920 + i * 110, on = i < 6, a = ease((k.S(2) - i * .08) / .3); alpha(a, () => { rr(x, 690, 92, 110, 12, on ? hexA(col, .15) : '#f1ece1', on ? col : '#e3dccb', 2); if (on) check(x + 46, 745, 40, col, 1, 6); else txt('–', x + 46, 745, { size: 40, weight: 600, color: C.faint, align: 'center' }); }); }
    });
  });

  def('id', { kicker: 'YOUR ID', title: 'Original, physical, valid, exact' }, (k, col) => {
    rise(k.A(0), () => {
      card(200, 320, 760, 460, { r: 26 });
      rr(200, 320, 760, 80, [26, 26, 0, 0], col);
      txt('PASSPORT / NATIONAL ID', 240, 362, { size: 24, weight: 700, family: 'sign', color: '#fff', spacing: 2 });
      rr(240, 440, 220, 270, 14, '#ece6da'); avatar(350, 570, 90, '#9aa3b5', { bg: '#ece6da' });
      [['Surname', 'CHEN'], ['Given names', 'LI NA'], ['Date of birth', '14 MAR 2003'], ['Expires', '22 AUG 2031']].forEach(([a, b], i) => { const y = 470 + i * 64; txt(a, 500, y, { size: 18, weight: 600, family: 'sign', color: C.muted }); txt(b, 500, y + 28, { size: 28, weight: 600, family: 'sign' }); });
    });
    const checks = [['Original', '原件', 0], ['Physical', '实体证件', 0], ['Valid', '在有效期内', 0], ['Name matches exactly', '姓名完全一致', 1]];
    checks.forEach(([l, z, ci], i) => rise(k.A(ci, .5, ci ? 0 : i * .3), () => { const y = 340 + i * 110; card(1020, y, 700, 90, {}); tick(true, 1070, y + 45, 50, ease((k.S(ci) - (ci ? 0 : i * .3) - .2) / .4)); txt(l, 1115, y + 36, { size: 30, weight: 600, family: 'sign' }); txt(z, 1115, y + 68, { size: 20, weight: 500, color: C.muted }); }));
    rise(k.A(1), () => {
      card(200, 800, 1520, 70, { fill: C.navy });
      txt('Registration:', 240, 836, { size: 24, weight: 600, family: 'sign', color: '#c9cfdd' });
      txt('CHEN  LI NA', 420, 836, { size: 28, weight: 700, family: 'sign', color: '#ffd77a' });
      txt('=  ID', 620, 836, { size: 28, weight: 700, family: 'sign', color: '#fff' });
    });
  });

  def('home-check', { kicker: 'HOME EDITION', title: 'Check your setup in advance' }, (k, col) => {
    const items = [['laptop', 'Computer', '电脑'], ['camera', 'Camera', '摄像头'], ['mic', 'Microphone', '麦克风'], ['house', 'Quiet room', '安静的房间']];
    items.forEach(([ic, l, z], i) => rise(k.A(1, .5, i * .25), () => { const x = 200 + i * 290; card(x, 320, 260, 300, {}); circle(x + 130, 420, 64, hexA(col, .12)); icon(ic, x + 130, 420, 70, col, 8); txt(l, x + 130, 530, { size: 28, weight: 600, family: 'sign', align: 'center' }); txt(z, x + 130, 566, { size: 22, weight: 500, color: C.muted, align: 'center' }); tick(true, x + 220, 350, 40, ease((k.S(1) - .6 - i * .25) / .4)); }));
        const no = [['phone', 'Phones', '手机'], ['headphones', 'Headphones', '耳机']];
    no.forEach(([ic, l, z], i) => rise(k.A(2, .5, i * .3), () => { const x = 1400, y = 320 + i * 160; card(x, y, 320, 140, { stroke: hexA(C.red, .5) }); icon(ic, x + 70, y + 70, 62, C.ink, 8); cross(x + 70, y + 70, 80, C.red, ease((k.S(2) - .2 - i * .3) / .4), 7); txt(l, x + 140, y + 56, { size: 28, weight: 600, family: 'sign' }); txt(z + ' · 不允许', x + 140, y + 92, { size: 20, weight: 500, color: C.red }); }));
    rise(k.A(1, .6, 1.2), () => { card(200, 680, 1520, 120, { fill: C.navy }); icon('calendar', 270, 740, 56, '#ffd77a', 8); txt('Test it well before test day', 330, 724, { size: 32, weight: 600, family: 'sign', color: '#fff' }); txt('考试前务必提前测试设备与环境', 330, 764, { size: 22, weight: 500, color: '#c9cfdd' }); });
  });

  def('retake', { kicker: 'RETAKES', title: 'Not more than once in any three days' }, (k, col) => {
    rise(k.A(1), () => { card(200, 300, 520, 160, {}); icon('repeat', 270, 380, 64, col, 8); txt('As often as you like', 330, 366, { size: 32, weight: 600, family: 'sign' }); txt('次数不限', 330, 408, { size: 22, weight: 500, color: C.muted }); });
    rise(k.A(2), () => {
      card(780, 300, 940, 330, {});
      const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
      days.forEach((d, i) => {
        const x = 820 + i * 126, a = ease((k.S(2) - i * .1) / .3);
        alpha(a, () => {
          const state = i === 0 ? 'test' : i < 3 ? 'wait' : 'ok';
          rr(x, 360, 110, 220, 14, state === 'test' ? col : state === 'wait' ? '#f1ece1' : hexA(C.green, .1), state === 'ok' ? C.green : null, 2);
          txt(d, x + 55, 395, { size: 22, weight: 700, family: 'sign', color: state === 'test' ? '#fff' : C.muted, align: 'center' });
          if (state === 'test') icon('sheet', x + 55, 480, 60, '#fff', 7);
          if (state === 'wait') icon('lock', x + 55, 480, 48, '#b8b0a0', 7);
          if (state === 'ok') check(x + 55, 480, 44, C.green, 1, 6);
          txt(state === 'test' ? 'test' : state === 'wait' ? 'wait' : 'open', x + 55, 550, { size: 20, weight: 600, family: 'sign', color: state === 'test' ? '#fff' : state === 'ok' ? C.green : C.faint, align: 'center' });
        });
      });
      alpha(ease((k.S(2) - .9) / .4), () => { line(826, 610, 1194, 610, col, 4); txt('3-day window  ·  三天内最多一次', 1010, 640 - 0, { size: 20, weight: 600, family: 'sign', color: col, align: 'center' }); });
    });
    rise(k.A(3), () => { card(200, 680, 1520, 140, { edge: C.gold, edgeH: 8 }); icon('calendar', 280, 755, 64, C.gold, 8); txt('Leave time before your deadlines', 350, 736, { size: 34, weight: 600, family: 'sign' }); txt('scores arrive ≈ 3 days after each test  ·  每次成绩约 3 天后出', 350, 780, { size: 24, weight: 500, color: C.muted }); });
    rise(k.A(0), () => { /* opening phrase: title carries it */ });
  });

  def('on-the-day', { kicker: 'TEST DAY', title: 'Calm, early, steady' }, (k, col) => {
    const items = [['moon', 'Sleep well', '睡好觉', 0], ['clock', 'Arrive early', '早点到', 0], ['eye', 'Read directions once', '说明读一遍', 1], ['target', 'Keep a steady pace', '节奏稳定', 2]];
    items.forEach(([ic, l, z, ci], i) => rise(k.A(ci, .5, ci === 0 ? i * .5 : 0), () => { const x = 200 + i * 390; card(x, 310, 350, 260, {}); circle(x + 175, 400, 58, hexA(col, .12)); icon(ic, x + 175, 400, 62, col, 8); txt(l, x + 175, 500, { size: 28, weight: 600, family: 'sign', align: 'center' }); txt(z, x + 175, 536, { size: 22, weight: 500, color: C.muted, align: 'center' }); }));
    rise(k.A(3), () => {
      card(200, 620, 1520, 230, {});
      for (let i = 0; i < 40; i++) { const x = 250 + (i % 20) * 72, y = 690 + Math.floor(i / 20) * 70, hard = i === 13; circle(x, y, hard ? 20 : 16, hard ? C.red : hexA(C.green, .75)); }
      txt('One hard question is never the whole test.', 960, 832, { size: 28, weight: 600, family: 'sign', align: 'center' });
    });
  });

  // ---------- closing ----------
  def('route-recap', { bare: true }, (k, col) => {
    const pts = [[200, 700], [520, 700], [700, 520], [1100, 520], [1280, 340], [1720, 340]];
    const R = K.path(pts, 90);
    route(R, '#ddd4c2', 24);
    const g = ease(k.S(0) / 1.6) * .5 + ease(k.S(3) / 2) * .5;
    // four short parallel stripes inside the main line: the sections
    const segs = [[.06, .2, 'R'], [.2, .34, 'L'], [.34, .44, 'W'], [.44, .5, 'S']];
    segs.forEach(([a, b, s]) => { const pa = ease((k.S(1) - a * 2) / .6); if (pa > 0) { const sub = []; for (let d = a; d <= b + 1e-6; d += .005) { const p = pointAt(R, R.len * d); sub.push([p.x, p.y]); } route(sub, SEC[s].c, 24, pa, { r: 1 }); } });
    const head = route(R, C.navy, 10, g);
    station(200, 700, { r: 22, color: C.navy, label: 'You, today', sub: '现在的你', size: 28 });
    const mid = pointAt(R, R.len * .62);
    pop(k.A(2), mid.x, mid.y, () => { roundel(0, 0, 40, C.gold, '1–6', { sizeK: .55 }); });
    alpha(k.A(2), () => txt('your score', mid.x, mid.y + 70, { size: 24, weight: 600, family: 'sign', align: 'center' }));
    pop(k.A(3), 1720, 340, () => { station(0, 0, { r: 24, color: C.navy }); circle(0, -100, 52, '#fff', C.navy, 5); icon('cap', 0, -100, 60, C.navy, 8); });
    alpha(k.A(3), () => txt('Your university', 1720, 400, { size: 30, weight: 600, family: 'sign', align: 'center' }));
    alpha(k.A(3), () => { chip('A PLAN THAT STARTS TODAY', 1720, 470, C.pink, { size: 18, align: 'center' }); });
    if (g > 0 && g < .999) train(head.x, head.y, head.ang, C.navy, 1.1);
    if (g >= .999) train(1720 - 60, 340, 0, C.navy, 1.1);
  });

  def('check-ets', { kicker: 'BEFORE YOU BOOK', title: 'Check the official pages', accent: C.navy }, (k, col) => {
    rise(k.A(0), () => { card(200, 320, 520, 300, {}); icon('calendar', 300, 420, 72, C.navy, 7); txt('Rules and fees', 370, 404, { size: 32, weight: 600, family: 'sign' }); txt('can change', 370, 444, { size: 32, weight: 600, family: 'sign', color: C.muted }); txt('规则和费用会变化', 250, 560, { size: 24, weight: 500, color: C.muted }); });
    rise(k.A(1), () => {
      card(780, 320, 940, 300, {});
      rr(780, 320, 940, 64, [18, 18, 0, 0], '#ece6da');
      [C.red, C.gold, C.green].forEach((c, i) => circle(816 + i * 30, 352, 9, c));
      rr(920, 336, 760, 34, 17, '#fff'); icon('lock', 944, 353, 20, C.muted, 10); txt('ets.org/toefl', 964, 354, { size: 22, weight: 600, family: 'sign', color: C.ink });
      txt('TOEFL iBT', 830, 450, { size: 44, weight: 600, family: 'sign' });
      txt('Test content  ·  Scores  ·  Register  ·  Prepare', 830, 510, { size: 26, weight: 500, color: C.muted });
      txt('官方托福页面', 830, 560, { size: 24, weight: 500, color: C.muted });
    });
    pop(k.A(2), 960, 760, () => { sign('Good luck!  ·  祝你好运！', 0, 0, { size: 44, align: 'center', color: C.gold }); });
  });

  def('credit', { bare: true }, (k, col) => {
    const y = 470;
    route([[-40, y], [1960, y]], '#ddd4c2', 26);
    const segs = [['R', 0, .25], ['L', .25, .5], ['W', .5, .75], ['S', .75, 1]];
    segs.forEach(([s, a, b]) => { const p = ease((k.S(0) - a * 1.2) / .5); if (p > 0) route([[mix(-40, 1960, a), y], [mix(mix(-40, 1960, a), mix(-40, 1960, b), p), y]], SEC[s].c, 26); });
    rise(k.A(0), () => {
      txt('THE TOEFL, MAPPED', 960, 290, { size: 70, weight: 700, family: 'sign', align: 'center', spacing: 4 });
      txt('托福考试路线图', 960, 370, { size: 40, weight: 600, align: 'center', color: C.muted, spacing: 8 });
      txt('Created by Uio and Claude Code', 960, 590, { size: 40, weight: 600, family: 'sign', align: 'center' });
      txt('本视频由 Uio 和 Claude Code 制作', 960, 646, { size: 28, weight: 500, align: 'center', color: C.muted });
    });
    pop(k.A(1), 960, y, () => { circle(0, 0, 44, '#fff', C.navy, 10); circle(0, 0, 14, C.navy); });
    rise(k.A(1), () => txt('Thanks for watching!  ·  感谢观看！', 960, 760, { size: 36, weight: 600, family: 'sign', align: 'center', color: C.navy }));
    alpha(k.A(1, .6, .8), () => txt('Independent educational film. Not made or endorsed by ETS. Facts checked December 2026.', 960, 850, { size: 20, weight: 500, align: 'center', color: C.faint }));
  });
})();
