// Shots: Speaking, scores.
(function () {
  const { C, SEC, clamp, ease, easeIO, back, mix, hexA, noise, txt, measure, wrapLines, wrap, rr, card, line, circle, arc, alpha, at, rise, pop, chip, check, cross, strike, mark, tick,
    path, pointAt, route, station, roundel, train, sign, screen, avatar, wave, count, icon } = K;
  const { def } = window.SHOTKIT;
  const ORDER = ['R', 'L', 'W', 'S'];
  const fmt = v => (Math.round(v * 1000) / 1000).toString();

  // ---------- Speaking ----------
  def('speaking-overview', { kicker: 'SPEAKING', title: 'The shortest section' }, (k, col) => {
    const y = 470, x0 = 220, x1 = 1700;
    route([[x0, y], [x1, y]], '#ddd4c2', 26);
    route([[x0, y], [x1, y]], col, 26, ease(k.S(0) / 1.4));
    const xs = []; for (let i = 0; i < 7; i++) xs.push(mix(320, 980, i / 6));
    const ys = []; for (let i = 0; i < 4; i++) ys.push(mix(1180, 1600, i / 3));
    const a2 = k.A(2);
    xs.forEach((x, i) => pop(ease((k.S(2) - i * .07) / .4), x, y, () => station(0, 0, { r: 15, color: col })));
    ys.forEach((x, i) => pop(ease((k.S(2) - .6 - i * .1) / .4), x, y, () => station(0, 0, { r: 22, color: col })));
    alpha(a2, () => { txt('Listen and Repeat × 7', 650, y - 70, { size: 32, weight: 600, family: 'sign', align: 'center' }); txt('听后复述 × 7', 650, y + 70, { size: 24, weight: 500, color: col, align: 'center' }); });
    alpha(k.A(2, .6, .6), () => { txt('Take an Interview × 4', 1390, y - 70, { size: 32, weight: 600, family: 'sign', align: 'center' }); txt('模拟面试 × 4', 1390, y + 70, { size: 24, weight: 500, color: col, align: 'center' }); });
    rise(k.A(1), () => { card(240, 680, 400, 140, { edge: col, edgeH: 8 }); txt('≈ 8 min', 272, 740, { size: 50, weight: 600, family: 'sign' }); txt('about eight minutes  ·  约 8 分钟', 272, 786, { size: 22, weight: 500, color: C.muted }); });
    rise(k.A(2), () => { card(700, 680, 400, 140, { edge: col, edgeH: 8 }); txt('11', 732, 740, { size: 50, weight: 600, family: 'sign' }); txt('responses  ·  11 次作答', 732, 786, { size: 22, weight: 500, color: C.muted }); });
    rise(k.A(3), () => { card(1160, 680, 520, 140, { fill: C.navy }); circle(1236, 750, 42, col); icon('mic', 1236, 750, 46, '#fff', 9); wave(1300, 750, 340, 60, '#fff', k.t, { n: 26, amp: .8 }); });
  });

  const SENTS = ['Turn left at the library.', 'The bookstore closes early on Fridays.', 'Students who register early can choose their seminar times.'];
  def('repeat', { kicker: 'SPEAKING · TASK 1', title: 'Listen and Repeat' }, (k, col) => {
    rise(k.A(0), () => {
      screen(200, 290, 1520, 580, { color: col, title: 'Speaking  ·  Listen and Repeat', counter: 'Sentence 3 of 7' });
    });
    // seven bars that grow longer, like the sentences
    for (let i = 0; i < 7; i++) {
      const a = ease((k.S(1) - i * .16) / .4), w = 180 + i * 118;
      if (a > 0) { rr(260, 390 + i * 44, w * a, 26, 13, i === 2 ? col : hexA(col, .25)); txt(i + 1, 240, 403 + i * 44, { size: 18, weight: 700, family: 'sign', color: C.faint, align: 'right' }); }
    }
    alpha(k.A(2), () => txt('usually longer each time  ·  通常一句比一句长', 260, 720, { size: 26, weight: 600, family: 'sign', color: C.muted }));
    rise(k.A(3), () => {
      card(1240, 380, 440, 210, {});
      icon('headphones', 1290, 430, 40, col, 9); txt('You hear', 1330, 430, { size: 22, weight: 700, family: 'sign', color: C.muted });
      wrap('“' + SENTS[1] + '”', 1280, 482, 380, 36, { size: 26, weight: 600, family: 'sign' });
      card(1240, 620, 440, 210, { stroke: col, lw: 3 });
      icon('mic', 1290, 670, 40, col, 9); txt('You say', 1330, 670, { size: 22, weight: 700, family: 'sign', color: C.muted });
      wave(1280, 750, 360, 60, col, k.t, { n: 26, upTo: ease((k.S(3) - .5) / 2.5) });
    });
  });

  def('repeat-tip', { kicker: 'SPEAKING · STRATEGY', title: 'Remember meaning, not sounds' }, (k, col) => {
    const sent = SENTS[2];
    alpha(k.A(0), () => {
      card(200, 300, 1520, 130, {});
      let x = 240; const chars = sent.split('');
      // jumbled letters fading: the wrong way
      txt('s-t-u-d-e-n-t-s-w-h-o-r-e-g-i-s-t-e-r…', 240, 366, { size: 34, weight: 500, family: 'serif', color: '#9a9283' });
      cross(1640, 366, 50, C.red, ease((k.S(0) - .3) / .5), 7);
    });
    const chunks = ['Students who register early', 'can choose', 'their seminar times.'];
    const stress = [[0, 'Stu'], [0, 'reg'], [0, 'ear'], [1, 'choose'], [2, 'sem'], [2, 'times']];
    rise(k.A(1), () => {
      card(200, 480, 1520, 330, { edge: col, edgeH: 8 });
      let x = 260;
      chunks.forEach((c, i) => {
        const w = measure(c, 46, 600, 'sign'), a = ease((k.S(1) - i * .35) / .5);
        alpha(a, () => { rr(x - 14, 580, w + 28, 92, 18, hexA(col, .1), col, 3); txt(c, x, 626, { size: 46, weight: 600, family: 'sign' }); });
        // stress dots above syllables
        stress.filter(s => s[0] === i).forEach(([_, syl]) => {
          const idx = c.indexOf(syl); if (idx < 0) return;
          const sx = x + measure(c.slice(0, idx), 46, 600, 'sign') + measure(syl, 46, 600, 'sign') / 2;
          const b = ease((k.S(2) - .2 - idx / 60) / .4); const pulse = 1 + .25 * Math.max(0, Math.sin(k.t * 5 - sx / 80));
          if (b > 0) circle(sx, 548, 9 * b * pulse, C.gold);
        });
        x += w + 60;
      });
      alpha(k.A(1), () => txt('chunks of meaning  ·  意群', 260, 730, { size: 26, weight: 600, family: 'sign', color: col }));
      alpha(k.A(2), () => { circle(720, 730, 9, C.gold); txt('stress & rhythm  ·  重音和节奏', 740, 730, { size: 26, weight: 600, family: 'sign', color: '#a77908' }); });
    });
  });

  const QS = ['Where do you usually study?', 'Why do you prefer that place?', 'How should a college help new students settle in?', 'Some say online classes will replace lectures. What do you think?'];
  def('interview', { kicker: 'SPEAKING · TASK 2', title: 'Take an Interview' }, (k, col) => {
    rise(k.A(0), () => {
      card(200, 300, 560, 540, { fill: C.navy });
      avatar(480, 500, 120, '#fff', { bg: 'rgba(255,255,255,.08)', hair: '#e6d8c0' });
      circle(720, 336, 8, C.red); txt('REC', 704, 336, { size: 16, weight: 700, family: 'sign', color: '#fff', align: 'right' });
      txt('Interviewer', 480, 690, { size: 30, weight: 600, family: 'sign', color: '#fff', align: 'center' });
      wave(320, 770, 320, 50, '#9fb3d9', k.t, { n: 24, amp: .7 });
    });
    QS.forEach((q, i) => rise(k.A(1 + Math.min(i, 2), .6, i === 3 ? .6 : i === 2 ? 0 : i * .4), () => {
      const y = 320 + i * 132, x = 840 + i * 40;
      card(x, y, 880 - i * 40, 108, { edge: col, edgeH: 6 });
      roundel(x + 54, y + 56, 28, col, i + 1, { sizeK: .9 });
      wrap(q, x + 106, y + (wrapLines(q, 700 - i * 40, 26, 600, 'sign').length > 1 ? 40 : 56), 700 - i * 40, 34, { size: 26, weight: 600, family: 'sign' });
    }));
    alpha(k.A(3), () => { line(1760, 820, 1760, 330, hexA(col, .6), 4); txt('harder', 1760, 300, { size: 20, weight: 700, family: 'sign', color: col, align: 'center' }); });
  });

  def('interview-tip', { kicker: 'SPEAKING · STRATEGY', title: 'Answer, reason, example' }, (k, col) => {
    rise(k.A(0), () => { card(200, 300, 1520, 100, {}); roundel(256, 350, 26, col, 2, { sizeK: .9 }); txt('Why do you prefer that place?', 300, 350, { size: 34, weight: 600, family: 'sign' }); });
    const blocks = [['ANSWER', 'I prefer the quiet floor of the library.', '直接回答', C.R], ['REASON', 'There are no distractions, so I focus for longer.', '给出理由', C.L], ['EXAMPLE', 'Last term I wrote a whole paper there in two evenings.', '举个例子', C.gold]];
    blocks.forEach(([t, s, z, c], i) => rise(k.A(i), () => {
      const x = 200 + i * 380, y = 450;
      card(x, y, 350, 300, { edge: c, edgeH: 10 });
      chip(t, x + 30, y + 54, c, { size: 18 });
      wrap(s, x + 30, y + 120, 295, 40, { size: 27, weight: 500 });
      txt(z, x + 30, y + 266, { size: 22, weight: 500, color: C.muted });
      if (i < 2) { line(x + 356, y + 150, x + 374, y + 150, '#bdb5a3', 4); }
    }));
    rise(k.A(3), () => {
      const cx = 1560, cy = 590, p = clamp(k.S(3) / 4);
      circle(cx, cy, 120, '#fff', '#e3dccb', 18);
      arc(cx, cy, 120, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * p, col, 18);
      icon('mic', cx, cy - 10, 70, col, 8);
      txt('keep going', cx, cy + 170, { size: 28, weight: 600, family: 'sign', align: 'center' });
      txt('说到时间结束', cx, cy + 206, { size: 22, weight: 500, color: C.muted, align: 'center' });
    });
  });

  def('ai-scored', { kicker: 'HOW RESPONSES ARE SCORED', title: 'Writing and Speaking are scored by AI', accent: C.slate }, (k, col) => {
    rise(k.A(0), () => {
      card(200, 330, 420, 200, { edge: C.W, edgeH: 8 }); icon('keyboard', 300, 430, 100, C.W, 7); txt('Writing', 380, 430, { size: 32, weight: 600, family: 'sign' });
      card(200, 580, 420, 200, { edge: C.S, edgeH: 8 }); wave(250, 680, 120, 60, C.S, k.t, { n: 10 }); txt('Speaking', 400, 680, { size: 32, weight: 600, family: 'sign' });
      const f = (k.t * .6) % 1;
      route([[620, 430], [760, 430], [820, 555], [880, 555]], C.W, 10, 1, { r: 40 }); route([[620, 680], [760, 680], [820, 555], [880, 555]], C.S, 10, 1, { r: 40 });
      pop(k.A(0, .6, .3), 960, 555, () => { circle(0, 0, 90, C.navy); icon('ai', 0, 0, 100, '#fff', 6); });
    });
    const feats = [['Fluency', '流利度', .82], ['Coherence', '连贯性', .74], ['Grammar', '语法', .78], ['Vocabulary', '词汇', .7]];
    feats.forEach(([l, z, v], i) => rise(k.A(1, .6, i * .25), () => {
      const y = 360 + i * 120;
      route([[1050, 555], [1120, 555], [1160, y + 40], [1200, y + 40]], '#cfc6b3', 6, 1, { r: 30 });
      card(1200, y, 520, 84, {});
      txt(l, 1230, y + 30, { size: 28, weight: 600, family: 'sign' }); txt(z, 1230, y + 62, { size: 20, weight: 500, color: C.muted });
      rr(1420, y + 34, 260, 16, 8, '#ece6da'); rr(1420, y + 34, 260 * v * ease((k.S(1) - .3 - i * .25) / .8), 16, 8, C.slate);
    }));
  });

  // ---------- scores ----------
  const BX0 = 300, BX1 = 1620, bx = v => mix(BX0, BX1, (v - 1) / 5);
  function scaleBar(y, o = {}) {
    line(BX0, y, BX1, y, '#cfc6b3', 14);
    if (o.p !== undefined) route([[BX0, y], [BX1, y]], C.gold, 14, o.p);
    for (let i = 0; i <= 10; i++) {
      const v = 1 + i * .5, whole = i % 2 === 0, on = o.p === undefined || (v - 1) / 5 <= o.p + 1e-6;
      if (whole) { circle(bx(v), y, 30, '#fff', on ? C.gold : '#cfc6b3', 7); txt(v, bx(v), y + 1, { size: 30, weight: 700, family: 'sign', align: 'center', color: on ? C.ink : C.faint }); }
      else circle(bx(v), y, 10, '#fff', on ? C.gold : '#cfc6b3', 5);
    }
  }
  def('band-scale', { kicker: 'THE SCORE SCALE', title: 'From 1 to 6, in half steps' }, (k, col) => {
    rise(k.A(0), () => scaleBar(520, { p: ease(k.S(0) / 2) }));
    alpha(k.A(1), () => {
      const v = 4.5;
      at(bx(v), 520, 1 + .1 * Math.sin(k.t * 4), 0, () => circle(0, 0, 18, null, C.gold, 4));
      chip('HALF STEPS  ·  以半分为单位', bx(4.5), 430, C.gold, { size: 18, align: 'center' });
      ['1', '1.5', '2', '2.5', '3', '3.5', '4', '4.5', '5', '5.5', '6'].forEach((s, i) => { if (i % 2) txt(s, bx(1 + i * .5), 580, { size: 20, weight: 600, family: 'sign', color: C.muted, align: 'center' }); });
    });
    rise(k.A(0, .6, .8), () => { ORDER.forEach((s, i) => { const x = 360 + i * 320; card(x, 680, 280, 110, { edge: SEC[s].c, edgeH: 8 }); icon(SEC[s].icon, x + 54, 738, 44, SEC[s].c, 8); txt(SEC[s].en, x + 94, 726, { size: 26, weight: 600, family: 'sign' }); txt('1 – 6', x + 94, 760, { size: 22, weight: 600, family: 'sign', color: C.muted }); }); });
  });

  function averageRow(k, y, vals, avg, rounded, a, b, c) {
    rise(a, () => {
      ORDER.forEach((s, i) => { const x = 220 + i * 190; card(x, y, 160, 130, { edge: SEC[s].c, edgeH: 8 }); txt(SEC[s].en, x + 80, y + 36, { size: 20, weight: 600, family: 'sign', color: C.muted, align: 'center' }); txt(vals[i], x + 80, y + 86, { size: 50, weight: 600, family: 'sign', align: 'center' }); });
    });
    alpha(b, () => { txt('→', 1010, y + 66, { size: 50, weight: 600, family: 'sign', color: C.faint, align: 'center' }); card(1060, y, 230, 130, {}); txt('average', 1175, y + 36, { size: 20, weight: 600, family: 'sign', color: C.muted, align: 'center' }); txt(fmt(avg), 1175, y + 86, { size: 50, weight: 600, family: 'sign', align: 'center' }); });
    alpha(c, () => { txt('→', 1340, y + 66, { size: 50, weight: 600, family: 'sign', color: C.faint, align: 'center' }); card(1390, y, 320, 130, { fill: C.navy }); txt('overall', 1550, y + 36, { size: 20, weight: 600, family: 'sign', color: '#c9cfdd', align: 'center' }); txt(rounded, 1550, y + 86, { size: 56, weight: 600, family: 'sign', color: '#ffd77a', align: 'center' }); });
  }
  def('overall-average', { kicker: 'THE OVERALL SCORE', title: 'Average the four, round to the nearest half' }, (k, col) => {
    // a mini number line showing the rounding
    rise(k.A(1), () => {
      const y = 380, x0 = 420, x1 = 1500, v0 = 4.75, v1 = 5.75, X = v => mix(x0, x1, (v - v0) / (v1 - v0));
      line(x0, y, x1, y, '#cfc6b3', 6);
      [5, 5.5].forEach(v => { circle(X(v), y, 18, '#fff', C.gold, 6); txt(v, X(v), y - 44, { size: 28, weight: 700, family: 'sign', align: 'center' }); });
      [5.25].forEach(v => { line(X(v), y - 16, X(v), y + 16, C.faint, 3); txt('5.25', X(v), y + 44, { size: 22, weight: 600, family: 'sign', color: C.muted, align: 'center' }); });
      const showA = k.step >= 2, showB = k.step >= 3;
      if (showA) { const q = easeIO((k.S(2) - .8) / .8); circle(mix(X(5.25), X(5.5), q), y, 11, C.R); }
      if (showB) { const q = easeIO((k.S(3) - .8) / .8); circle(mix(X(5.125), X(5), q), y, 11, C.pink); txt('5.125', X(5.125), y + 44, { size: 22, weight: 600, family: 'sign', color: C.pink, align: 'center' }); }
    });
    averageRow(k, 480, ['5.5', '5.5', '5', '5'], 5.25, '5.5', k.A(0), k.A(2), k.A(2, .6, .8));
    averageRow(k, 680, ['5.5', '5', '5', '5'], 5.125, '5', k.A(3, .6, 0), k.A(3, .6, .3), k.A(3, .6, .8));
  });

  const CEFR = [['A1', 1, 1.5, '#9aa3b5'], ['A2', 2, 2.5, '#7b9bc4'], ['B1', 3, 3.5, '#4fa3a5'], ['B2', 4, 4.5, '#2a6fdb'], ['C1', 5, 5.5, '#8e5bd8'], ['C2', 6, 6, '#d64570']];
  def('cefr', { kicker: 'CEFR LEVELS', title: 'Every score is a CEFR level' }, (k, col) => {
    rise(k.A(0), () => scaleBar(430, {}));
    CEFR.forEach(([lv, a, b, c], i) => {
      const hl = (k.step === 1 && lv === 'B2') || (k.step === 2 && lv === 'C1') || (k.step === 3 && lv === 'C2');
      const ap = ease((k.S(0) - .6 - i * .15) / .5);
      if (ap <= 0) return;
      alpha(ap, () => {
        const x0 = bx(a) - 46, x1 = (b === a ? bx(a) : bx(b)) + 46;
        const y = 530 + (hl ? -10 : 0);
        rr(x0, y, x1 - x0, 110, 18, hl ? c : hexA(c, .16), c, hl ? 0 : 3);
        txt(lv, (x0 + x1) / 2, y + 48, { size: 46, weight: 700, family: 'sign', color: hl ? '#fff' : c, align: 'center' });
        txt(b === a ? String(a) : a + '–' + b, (x0 + x1) / 2, y + 88, { size: 20, weight: 600, family: 'sign', color: hl ? '#fff' : C.muted, align: 'center' });
        line((x0 + x1) / 2, 470, (x0 + x1) / 2, y - 4, hexA(c, .6), 3, [4, 6]);
      });
    });
    alpha(k.A(0, .6, 1.6), () => { txt('Common European Framework of Reference for Languages', 960, 720, { size: 28, weight: 600, family: 'sign', color: C.muted, align: 'center' }); txt('欧洲语言共同参考框架', 960, 760, { size: 24, weight: 500, color: C.muted, align: 'center' }); });
    alpha(k.A(0, .6, 1.6), () => txt('Source: ETS, A banded score scale for the TOEFL iBT test (2026), Table 7', 960, 850, { size: 18, weight: 500, color: C.faint, align: 'center' }));
  });

  const OLD = [[4, '72–85'], [4.5, '86–94'], [5, '95–106'], [5.5, '107–113'], [6, '114–120']];
  def('old-scale', { kicker: 'THE OLD SCALE', title: '0–120, shown alongside until 2028' }, (k, col) => {
    rise(k.A(0), () => {
      card(200, 300, 620, 330, {});
      icon('cap', 270, 370, 60, C.ink, 8); txt('Admissions requirements', 320, 362, { size: 28, weight: 600, family: 'sign' });
      [['Engineering, MSc', 'TOEFL iBT 90'], ['Business, MBA', 'TOEFL iBT 100'], ['Nursing, BSc', 'TOEFL iBT 84']].forEach(([a, b], i) => { const y = 440 + i * 60; txt(a, 240, y, { size: 24, weight: 500, color: C.muted }); txt(b, 780, y, { size: 24, weight: 700, family: 'sign', align: 'right' }); });
      txt('example only  ·  仅为示例', 240, 600, { size: 18, weight: 500, color: C.faint });
    });
    rise(k.A(1), () => { card(200, 680, 620, 150, { fill: C.navy }); icon('calendar', 270, 755, 60, '#ffd77a', 8); txt('Until January 2028', 330, 738, { size: 34, weight: 600, family: 'sign', color: '#fff' }); txt('2028 年 1 月前：成绩单附旧分制对照', 330, 782, { size: 22, weight: 500, color: '#c9cfdd' }); });
    rise(k.A(2), () => {
      card(900, 300, 820, 530, {});
      txt('New overall', 960, 350, { size: 22, weight: 700, family: 'sign', color: C.muted }); txt('Old total range', 1660, 350, { size: 22, weight: 700, family: 'sign', color: C.muted, align: 'right' });
      OLD.forEach(([v, r], i) => { const y = 420 + i * 82, a = ease((k.S(2) - i * .18) / .5); alpha(a, () => { roundel(1000, y, 30, C.gold, v, { sizeK: .72 }); route([[1050, y], [mix(1050, 1480, a), y]], '#e7dfcd', 6); txt(r, 1660, y, { size: 36, weight: 600, family: 'sign', align: 'right' }); }); });
      txt('Source: ETS score scale report (2026), Table 6', 960, 815, { size: 16, weight: 500, color: C.faint });
    });
  });

  def('requirements', { kicker: 'NO PASS OR FAIL', title: 'Each program sets its own minimum' }, (k, col) => {
    rise(k.A(0), () => { card(200, 300, 420, 160, {}); txt('PASS / FAIL', 410, 382, { size: 44, weight: 700, family: 'sign', color: '#a39b8b', align: 'center' }); strike(250, 570, 384, C.red, ease((k.S(0) - .3) / .5), 7); });
    rise(k.A(1), () => {
      card(700, 300, 1020, 540, { edge: C.gold, edgeH: 8 });
      txt('Example program  ·  示例项目', 740, 350, { size: 24, weight: 600, family: 'sign', color: C.muted });
      const req = { overall: 5, sec: 4.5 }, me = [5, 5.5, 4, 5], ov = 5;
      const y0 = 780, hS = 66, X = i => 860 + i * 150;
      const all = [...me, ov];
      all.forEach((v, i) => {
        const isO = i === 4, c = isO ? C.navy : SEC[ORDER[i]].c, h = v * hS * ease((k.S(1) - i * .1) / .7);
        rr(X(i) - 45, y0 - h, 90, h, [10, 10, 0, 0], c);
        txt(isO ? 'Overall' : SEC[ORDER[i]].en, X(i), y0 + 30, { size: 20, weight: 600, family: 'sign', align: 'center' });
        alpha(ease((k.S(1) - .8) / .4), () => txt(v, X(i), y0 - v * hS - 22, { size: 26, weight: 700, family: 'sign', align: 'center' }));
      });
      const sy = y0 - req.sec * hS, oy = y0 - req.overall * hS;
      alpha(k.A(2), () => { line(790, sy, 1390, sy, C.red, 4, [10, 8]); line(1400, oy, 1520, oy, C.navy, 4, [10, 8]); line(1550, 380, 1600, 380, C.red, 4, [8, 6]); txt('each section ≥ 4.5', 1612, 380, { size: 20, weight: 700, family: 'sign', color: C.red }); line(1550, 420, 1600, 420, C.navy, 4, [8, 6]); txt('overall ≥ 5', 1612, 420, { size: 20, weight: 700, family: 'sign', color: C.navy }); });
      alpha(k.A(3), () => { tick(false, X(2), y0 - 4 * hS + 50, 44, k.A(3)); tick(true, X(4), y0 - 5 * hS + 50, 44, k.A(3)); });
    });
    rise(k.A(3), () => { card(200, 520, 420, 320, { fill: C.navy }); icon('search', 270, 590, 56, '#ffd77a', 8); txt('Check both', 320, 590, { size: 34, weight: 600, family: 'sign', color: '#fff' }); wrap('Overall and section minimums. Here, Writing at 4 misses the 4.5 bar.', 240, 670, 340, 38, { size: 24, weight: 500, color: '#c9cfdd' }); });
  });

  def('score-timing', { kicker: 'WHEN SCORES ARRIVE', title: 'From test day to two years' }, (k, col) => {
    const y = 480, x0 = 260, x1 = 1660;
    line(x0, y, x1, y, '#ddd4c2', 20);
    const stops = [[x0, 'Test ends', '考试结束', 0], [960, '+ 3 days', '约 3 天后', 1], [x1, '2 years', '两年有效', 2]];
    stops.forEach(([x, l, z, ci], i) => {
      if (i > 0) route([[stops[i - 1][0], y], [mix(stops[i - 1][0], x, ease(k.S(ci) / 1.2)), y]], C.gold, 20);
      pop(k.A(ci), x, y, () => station(0, 0, { r: 26, color: C.gold }));
      rise(k.A(ci), () => { txt(l, x, y - 70, { size: 34, weight: 600, family: 'sign', align: 'center' }); txt(z, x, y - 112, { size: 22, weight: 500, color: C.muted, align: 'center' }); });
    });
    rise(k.A(0), () => { card(x0 - 60, 580, 420, 230, {}); chip('UNOFFICIAL · 非官方', x0 + 150, 620, C.faint, { size: 16, align: 'center' }); [['R', 5], ['L', 4.5]].forEach(([s, v], i) => { const yy = 690 + i * 64; icon(SEC[s].icon, x0 - 10, yy, 40, SEC[s].c, 8); txt(SEC[s].en, x0 + 30, yy, { size: 28, weight: 600, family: 'sign' }); txt(v, x0 + 330, yy, { size: 34, weight: 600, family: 'sign', align: 'right' }); }); });
    rise(k.A(1), () => { card(750, 580, 420, 230, { edge: C.gold, edgeH: 8 }); chip('OFFICIAL · 官方', 960, 630, C.gold, { size: 16, align: 'center' }); txt('in your ETS account', 960, 700, { size: 28, weight: 600, family: 'sign', align: 'center' }); txt('全部四项 + 总分', 960, 750, { size: 24, weight: 500, color: C.muted, align: 'center' }); });
    rise(k.A(2), () => { card(x1 - 380, 580, 420, 230, { fill: C.navy }); icon('calendar', x1 - 290, 690, 70, '#ffd77a', 8); txt('valid for', x1 - 220, 670, { size: 26, weight: 500, color: '#c9cfdd' }); txt('2 years', x1 - 220, 716, { size: 44, weight: 600, family: 'sign', color: '#fff' }); });
  });

  def('mybest', { kicker: 'MYBEST SCORES', title: 'Your best section scores, combined' }, (k, col) => {
    const tests = [['Test 1  ·  March', [4.5, 5, 4, 4.5]], ['Test 2  ·  May', [5, 4.5, 4.5, 4]]];
    const best = [5, 5, 4.5, 4.5];
    tests.forEach(([nm, v], ti) => rise(k.A(0, .6, ti * .3), () => {
      const y = 320 + ti * 170;
      card(200, y, 1000, 140, {});
      txt(nm, 240, y + 70, { size: 28, weight: 600, family: 'sign' });
      v.forEach((s, i) => { const x = 560 + i * 160; const hl = k.step >= 1 && s === best[i] && !(ti === 1 && tests[0][1][i] === s); circle(x, y + 70, 46, hl ? hexA(SEC[ORDER[i]].c, .16) : '#f4f0e6', hl ? SEC[ORDER[i]].c : '#e3dccb', hl ? 5 : 2); txt(s, x, y + 72, { size: 32, weight: 600, family: 'sign', align: 'center' }); });
    }));
    ORDER.forEach((s, i) => alpha(k.A(0), () => txt(SEC[s].en, 560 + i * 160, 296, { size: 20, weight: 600, family: 'sign', color: SEC[s].c, align: 'center' })));
    rise(k.A(1, .6, .6), () => {
      const y = 660;
      card(200, y, 1000, 150, { fill: C.navy });
      txt('MyBest', 240, y + 60, { size: 36, weight: 600, family: 'sign', color: '#ffd77a' }); txt('最佳成绩组合', 240, y + 104, { size: 22, weight: 500, color: '#c9cfdd' });
      best.forEach((s, i) => { const x = 560 + i * 160, a = ease((k.S(1) - .8 - i * .15) / .4); pop(a, x, y + 75, () => { circle(0, 0, 50, SEC[ORDER[i]].c); txt(s, 0, 2, { size: 34, weight: 600, family: 'sign', color: '#fff', align: 'center' }); }); });
    });
    rise(k.A(2), () => { card(1260, 320, 460, 490, {}); icon('cap', 1490, 430, 100, C.ink, 7); txt('Accepted?', 1490, 540, { size: 38, weight: 600, family: 'sign', align: 'center' }); txt('Each school decides.', 1490, 600, { size: 26, weight: 500, color: C.muted, align: 'center' }); txt('由学校决定，请先确认', 1490, 644, { size: 24, weight: 500, color: C.muted, align: 'center' }); icon('search', 1490, 730, 60, C.gold, 8); });
  });

  def('free-reports', { kicker: 'SENDING SCORES', title: 'Four free score reports' }, (k, col) => {
    const cx = 520, cy = 570;
    pop(k.A(0), cx, cy, () => { circle(0, 0, 110, '#fff', C.gold, 8); icon('envelope-up', 0, 10, 120, C.gold, 7); });
    const unis = [['University A', 360], ['University B', 470], ['College C', 580], ['Institute D', 690]];
    unis.forEach(([n, y], i) => {
      const g = ease((k.S(0) - .4 - i * .2) / .9);
      route([[cx + 110, cy], [900, cy], [1000, y + 20], [1080, y + 20]], C.gold, 10, g, { r: 50 });
      if (g > .99) rise(1, () => { card(1080, y - 22, 560, 84, {}); icon('cap', 1130, y + 20, 44, C.ink, 8); txt(n, 1180, y + 20, { size: 28, weight: 600, family: 'sign' }); chip('FREE', 1600, y + 20, C.green, { size: 16, align: 'right' }); });
    });
    rise(k.A(1), () => { card(200, 760, 1440, 90, { fill: C.navy }); icon('calendar', 260, 805, 46, '#ffd77a', 8); txt('Have your list ready by test day  ·  考试当天前准备好院校名单', 310, 805, { size: 30, weight: 600, family: 'sign', color: '#fff' }); });
  });
})();
