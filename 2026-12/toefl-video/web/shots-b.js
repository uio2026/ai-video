// Shots: Reading, Listening, Writing.
(function () {
  const { C, SEC, clamp, ease, easeIO, back, mix, hexA, noise, txt, measure, wrapLines, wrap, rr, card, line, circle, arc, alpha, at, rise, pop, chip, check, cross, strike, mark, tick,
    path, pointAt, route, station, roundel, train, sign, screen, avatar, wave, count, icon } = K;
  const { def } = window.SHOTKIT;

  // A section's own line with its task stations, used for each overview.
  function sectionMap(k, sec, tasks, o = {}) {
    const col = SEC[sec].c, y = o.y || 520, x0 = 220, x1 = 1700;
    const g = ease(k.S(o.lineCue || 0) / 1.4);
    route([[x0, y], [x1, y]], '#ddd4c2', 26);
    route([[x0, y], [x1, y]], col, 26, g);
    const xs = tasks.map((_, i) => mix(x0 + 220, x1 - 220, tasks.length === 1 ? .5 : i / (tasks.length - 1)));
    tasks.forEach((tk, i) => {
      const a = ease((k.S(o.taskCue || 0) - .3 - i * .25) / .5);
      pop(a, xs[i], y, () => station(0, 0, { r: 26, color: col }));
      rise(a, () => { const up = i % 2 === 0; const ty = up ? y - 70 : y + 76; txt(tk[0], xs[i], ty, { size: 32, weight: 600, family: 'sign', align: 'center' }); txt(tk[1], xs[i], ty + (up ? -40 : 40), { size: 24, weight: 500, color: col, align: 'center' }); });
    });
    return xs;
  }
  function stat(a, x, y, big, small, col) { rise(a, () => { card(x, y, 400, 130, { edge: col, edgeH: 8 }); txt(big, x + 32, y + 58, { size: 48, weight: 600, family: 'sign' }); txt(small, x + 32, y + 100, { size: 22, weight: 500, color: C.muted }); }); }

  // ---------- Reading ----------
  def('reading-overview', { kicker: 'READING', title: 'Three kinds of reading task' }, (k, col) => {
    sectionMap(k, 'R', [['Complete the Words', '单词补全'], ['Read in Daily Life', '日常阅读'], ['Read an Academic Passage', '学术文章阅读']], { y: 480, taskCue: 2 });
    stat(k.A(0), 420, 690, '≈ 50', 'questions  ·  约 50 题', col);
    stat(k.A(1), 1100, 690, '≈ 30 min', 'roughly half an hour  ·  约半小时', col);
  });

  // the Complete the Words demo paragraph: [text, missingStart] pairs; "_" shows missing letters
  const CTW = [['Honeybees', 0], ['share', 0], ['news', 0], ['about', 0], ['food', 0], ['by', 0], ['dancing.', 4], ['A', 0], ['forager', 0], ['that', 0], ['returns', 4], ['to', 0], ['the', 0], ['hive', 0], ['moves', 3], ['in', 0], ['a', 0], ['figure-eight,', 0], ['and', 0], ['the', 0], ['angle', 0], ['of', 0], ['its', 0], ['dance', 0], ['shows', 0], ['the', 0], ['direction', 5], ['of', 0], ['the', 0], ['flowers.', 0], ['Other', 0], ['bees', 0], ['quickly', 4], ['learn', 0], ['where', 0], ['to', 0], ['fly.', 0]];
  function ctwPara(x, y, maxW, fill, o = {}) {
    // fill: 0..1 how many blanks are completed (in order)
    const size = o.size || 34, lh = size * 1.75; let cx = x, cy = y; let bi = 0; const nB = CTW.filter(w => w[1]).length;
    const boxes = [];
    for (const [w, miss] of CTW) {
      const ww = measure(w + ' ', size, 500, 'sans');
      if (cx + ww - x > maxW) { cx = x; cy += lh; }
      if (miss) {
        const punct = /[.,]$/.test(w) ? w.slice(-1) : '';
        const core = punct ? w.slice(0, -1) : w;
        const keep = core.slice(0, core.length - miss), gone = core.slice(core.length - miss);
        txt(keep, cx, cy, { size, weight: 500, color: C.ink });
        const kx = cx + measure(keep, size, 500);
        const gw = measure(gone, size, 700) + 10;
        const done = clamp(fill * nB - bi);
        rr(kx, cy - size * .62, gw, size * 1.24, 6, done >= 1 ? hexA(C.R, .12) : '#eef2fb', hexA(C.R, done > 0 ? .9 : .5), 2);
        const shown = Math.floor(done * gone.length + .0001);
        txt(gone.slice(0, shown), kx + 3, cy, { size, weight: 700, color: C.R });
        if (done < 1) for (let j = shown; j < gone.length; j++) txt('_', kx + 3 + measure(gone.slice(0, j), size, 700), cy + 2, { size, weight: 400, color: C.faint });
        boxes.push({ x: kx, y: cy, w: gw, word: w, keep, gone });
        txt(punct, kx + gw, cy, { size, weight: 500 });
        cx = kx + gw + measure(punct + ' ', size, 500);
        bi++;
      } else { txt(w, cx, cy, { size, weight: 500, color: C.ink }); cx += ww; }
    }
    return boxes;
  }
  def('ctw-demo', { kicker: 'READING · TASK 1', title: 'Complete the Words' }, (k, col) => {
    rise(k.A(0), () => {
      screen(260, 300, 1400, 560, { color: col, title: 'Reading  ·  Complete the Words', counter: 'Questions 1–6', clock: '05:12' });
      txt('Fill in the missing letters in the paragraph.', 310, 400, { size: 26, weight: 500, color: C.muted });
      const fill = k.step >= 2 ? ease(k.S(2) / 2.6) : 0;
      ctwPara(310, 500, 1320, fill, { size: 44 });
    });
  });
  def('ctw-tip', { kicker: 'READING · STRATEGY', title: 'Grammar gives the form, meaning gives the word' }, (k, col) => {
    const ex = [['by danc', 'ing', '-ing after “by”', 'by + 动名词', 1], ['A forager that return', 's', 'he / she / it: -s', '第三人称单数', 1], ['Other bees quick', 'ly', 'adverb: how they learn', '副词修饰动词', 2], ['the direc', 'tion', 'a noun after “the”', '“the” 后接名词', 3]];
    alpha(k.A(0), () => { card(200, 300, 1520, 90, {}); txt('Read the whole sentence, not just the gap.', 240, 346, { size: 32, weight: 600, family: 'sign' }); txt('读完整个句子，而不只是空格', 1680, 346, { size: 24, weight: 500, color: C.muted, align: 'right' }); });
    ex.forEach(([pre, end, why, zh, ci], i) => rise(k.A(ci, .6, i === 1 ? .35 : 0), () => {
      const y = 450 + i * 105;
      txt(pre, 240, y, { size: 38, weight: 500 });
      const w = measure(pre, 38, 500);
      rr(240 + w + 2, y - 26, measure(end, 38, 700) + 10, 52, 6, hexA(col, .12), col, 2);
      txt(end, 246 + w, y, { size: 38, weight: 700, color: col });
      line(800, y, 900, y, '#cfc6b3', 3, [4, 6]);
      chip(i === 3 ? 'MEANING' : 'GRAMMAR', 920, y, i === 3 ? C.gold : col, { size: 16 });
      txt(why, 1080, y - 2, { size: 30, weight: 600, family: 'sign' });
      txt(zh, 1680, y, { size: 24, weight: 500, color: C.muted, align: 'right' });
    }));
  });

  function notice(x, y, w, h, o = {}) {
    card(x, y, w, h, { edge: o.color || C.gold, edgeH: 12 });
    txt(o.head, x + 30, y + 58, { size: 30, weight: 700, family: 'sign' });
    (o.lines || []).forEach((l, i) => txt(l, x + 30, y + 110 + i * 44, { size: 26, weight: 500, color: C.ink, max: w - 60 }));
  }
  def('daily-life', { kicker: 'READING · TASK 2', title: 'Read in Daily Life' }, (k, col) => {
    rise(k.A(1, .6, 0), () => notice(200, 330, 470, 400, { head: 'LIBRARY NOTICE', color: C.gold, lines: ['From Monday 3 March,', 'the main library opens', 'at 9 a.m. on Saturdays', '(not 8 a.m.) while the', 'entrance is repaired.'] }));
    rise(k.A(1, .6, .3), () => {
      card(725, 330, 470, 400, {});
      avatar(785, 390, 30, C.R);
      txt('Maya', 830, 380, { size: 26, weight: 700, family: 'sign' }); txt('Text message', 830, 410, { size: 18, weight: 500, color: C.muted });
      rr(760, 460, 400, 120, 22, '#eef2fb'); wrap('Study group moved to Room 214, same time. Bring the lab sheet!', 785, 500, 360, 36, { size: 24, weight: 500 });
      rr(840, 600, 320, 80, 22, C.R); txt('Got it, see you there.', 865, 640, { size: 24, weight: 500, color: '#fff' });
    });
    rise(k.A(1, .6, .6), () => {
      card(1250, 330, 470, 400, {});
      avatar(1305, 390, 30, C.L); txt('Campus Bikes', 1350, 380, { size: 26, weight: 700, family: 'sign' }); txt('Post · 2 h', 1350, 410, { size: 18, weight: 500, color: C.muted });
      wrap('Free bike tune-ups this Thursday by the student center. First come, first served!', 1280, 480, 410, 38, { size: 25, weight: 500 });
      rr(1280, 640, 410, 56, 10, hexA(C.L, .12)); txt('♥ 128     ↻ 24', 1300, 668, { size: 22, weight: 600, family: 'sign', color: C.L });
    });
    alpha(k.A(2), () => { [0, 1, 2].forEach(i => { const x = 435 + i * 525; chip(i === 1 ? '3 QUESTIONS' : '2 QUESTIONS', x, 790, col, { size: 18, align: 'center' }); }); txt('each text: 2–3 questions  ·  每篇 2–3 题', 960, 850, { size: 26, weight: 600, family: 'sign', color: C.muted, align: 'center' }); });
  });

  def('daily-tip', { kicker: 'READING · STRATEGY', title: 'Question first, then scan' }, (k, col) => {
    rise(k.A(0), () => {
      card(200, 330, 640, 240, { edge: col, edgeH: 8 });
      chip('1  READ THE QUESTION', 230, 380, col, { size: 17 });
      wrap('From March 3, when does the library open on Saturdays?', 230, 448, 580, 44, { size: 30, weight: 600, family: 'sign' });
    });
    rise(k.A(1), () => {
      const X0 = 1000;
      notice(X0, 330, 720, 400, { head: 'LIBRARY NOTICE', color: C.gold, lines: ['From Monday 3 March,', 'the main library opens', 'at 9 a.m. on Saturdays', '(not 8 a.m.) while the', 'entrance is repaired.'] });
      chip('2  SCAN', X0 + 520, 388, col, { size: 17 });
      // a scanning beam that settles on the answer
      const sY = mix(440, 528, ease(k.S(1) / 1.4));
      alpha(1 - ease((k.S(1) - 1.4) / .5), () => rr(X0 + 20, sY - 24, 680, 48, 8, hexA(col, .15)));
      mark(X0 + 24, 506, 186, 44, C.gold, ease((k.S(1) - 1.4) / .5), .45);
      line(840, 450, X0 - 10, 520, col, 3, [6, 8]);
    });
    const tags = [['a time', '时间', 'clock'], ['a place', '地点', 'building'], ['a reason', '原因', 'search']];
    tags.forEach(([l, z, ic], i) => rise(k.A(2, .5, i * .3), () => { const x = 200 + i * 220; card(x, 620, 200, 190, {}); icon(ic, x + 100, 690, 56, col, 8); txt(l, x + 100, 760, { size: 26, weight: 600, family: 'sign', align: 'center' }); txt(z, x + 100, 792, { size: 20, weight: 500, color: C.muted, align: 'center' }); }));
  });

  const PASSAGE = 'Some deserts bloom only once in a decade. Seeds of desert annuals can lie in the soil for years, protected by hard coats that resist drying. A light shower is not enough to wake them: many contain chemicals that must first be washed away by heavy rain. This delay works as a safeguard. A seed that sprouted after a brief storm would probably die before it could flower, but one that waits for a soaking has enough water to complete its life cycle in a few weeks. When conditions are right, millions of seeds respond together, and the desert floor is briefly covered in color.';
  function passage(x, y, w, k, o = {}) {
    const lines = wrapLines(PASSAGE, w, 27, 500);
    lines.forEach((l, i) => txt(l, x, y + i * 42, { size: 27, weight: 500, color: C.ink, alpha: o.dim ? o.dim(i) : 1 }));
    return lines;
  }
  def('academic-passage', { kicker: 'READING · TASK 3', title: 'Read an Academic Passage' }, (k, col) => {
    rise(k.A(0), () => {
      screen(200, 290, 1060, 580, { color: col, title: 'Reading  ·  Academic Passage', counter: 'Question 1 of 5' });
      txt('Why Deserts Bloom', 240, 386, { size: 32, weight: 700, family: 'sign' });
      passage(240, 440, 980, k);
    });
    rise(k.A(1), () => {
      const n = PASSAGE.split(' ').length, c = Math.round(n * ease(k.S(1) / 1.4));
      card(1320, 300, 400, 170, { edge: col, edgeH: 8 });
      txt(c + ' words', 1352, 370, { size: 50, weight: 600, family: 'sign' }); txt('up to about 200  ·  最多约 200 词', 1352, 426, { size: 22, weight: 500, color: C.muted });
    });
    rise(k.A(2), () => { card(1320, 500, 400, 170, {}); icon('cap', 1390, 585, 64, col, 8); txt('like a page', 1450, 566, { size: 30, weight: 600, family: 'sign' }); txt('from a course', 1450, 604, { size: 30, weight: 600, family: 'sign' }); });
  });

  def('academic-tip', { kicker: 'READING · STRATEGY', title: 'What the questions ask' }, (k, col) => {
    const lines = wrapLines(PASSAGE, 900, 25, 500);
    card(200, 290, 960, 590, {});
    lines.forEach((l, i) => txt(l, 230, 330 + i * 40, { size: 25, weight: 500 }));
    // highlights mapped to question types (line index, from char, length in px fraction)
    const hl = [[0, 0, .62, C.R, 0], [1, 0, .95, C.gold, 0], [5, .15, .85, C.pink, 1], [6, 0, .9, C.L, 2]];
    hl.forEach(([li, f0, f1, c, ci], i) => mark(230 + 900 * f0 * 0, 330 + li * 40 - 18, 900 * (f1 - f0 * 0), 36, c, ease((k.S(ci) - i * .2) / .6), .28));
    const qs = [['Main idea', '主旨', C.R, 0], ['Key details', '关键细节', C.gold, 0], ['What is implied', '隐含意思', C.pink, 1], ['How ideas connect', '观点联系', C.L, 2]];
    qs.forEach(([l, z, c, ci], i) => rise(k.A(ci, .6, i === 1 ? .3 : 0), () => { const y = 310 + i * 112; card(1220, y, 500, 92, { edge: c, edgeH: 8 }); txt(l, 1250, y + 44, { size: 30, weight: 600, family: 'sign' }); txt(z, 1690, y + 48, { size: 22, weight: 500, color: C.muted, align: 'right' }); }));
    rise(k.A(3), () => { card(1220, 770, 500, 100, { fill: C.navy }); icon('eye', 1275, 820, 52, '#fff', 8); txt('The text stays on screen', 1320, 806, { size: 26, weight: 600, family: 'sign', color: '#fff' }); txt('原文一直显示，可随时核对', 1320, 840, { size: 20, weight: 500, color: '#c9cfdd' }); });
  });

  // ---------- Listening ----------
  def('listening-overview', { kicker: 'LISTENING', title: 'Four kinds of recording' }, (k, col) => {
    sectionMap(k, 'L', [['Choose a Response', '选择回应'], ['Conversation', '对话'], ['Announcement', '通知'], ['Academic Talk', '学术讲座']], { y: 470, taskCue: 0 });
    stat(k.A(0, .6, .6), 240, 700, '≈ 47', 'questions  ·  约 47 题', col);
    stat(k.A(0, .6, 1), 700, 700, '≈ 30 min', 'roughly half an hour  ·  约半小时', col);
    rise(k.A(1), () => { card(1180, 700, 500, 130, { fill: C.navy }); circle(1250, 765, 34, col); icon('play', 1254, 765, 34, '#fff'); txt('Plays only once', 1310, 748, { size: 32, weight: 600, family: 'sign', color: '#fff' }); txt('每段录音只播放一次', 1310, 790, { size: 22, weight: 500, color: '#c9cfdd' }); });
  });

  const OPTS = [['A', 'Yes, it was on Tuesday.'], ['B', 'Sure, I’ll bring them tomorrow.'], ['C', 'I don’t mind the lecture.']];
  function responseCard(k, col, o = {}) {
    screen(200, 290, 1520, 580, { color: col, title: 'Listening  ·  Choose a Response', counter: 'Question 3 of 47' });
    avatar(330, 440, 66, col, { hair: '#3a2a1f' });
    const heard = o.heard ?? 1;
    wave(430, 440, 360, 70, col, k.t, { n: 30, upTo: heard, amp: heard < 1 ? 1 : .35 });
    alpha(o.showLine ?? 1, () => { rr(830, 395, 840, 90, 20, '#eefaf5'); txt('“Would you mind if I borrowed your notes from Tuesday?”', 860, 441, { size: 28, weight: 600, family: 'sign', max: 790 }); });
    OPTS.forEach(([L, s], i) => {
      const y = 580 + i * 92, a = o.optA ? o.optA(i) : 1;
      alpha(a, () => {
        const pick = o.pick === i, trap = o.trap === i;
        rr(300, y - 36, 1320, 72, 14, pick ? hexA(C.green, .12) : trap ? hexA(C.red, .08) : '#f7f4ec', pick ? C.green : trap ? C.red : '#e3dccb', 2);
        circle(345, y, 22, pick ? C.green : '#fff', pick ? C.green : '#bdb5a3', 3); txt(L, 345, y + 1, { size: 22, weight: 700, family: 'sign', align: 'center', color: pick ? '#fff' : C.ink });
        txt(s, 390, y, { size: 30, weight: 500 });
        if (o.decor) o.decor(i, y);
      });
    });
  }
  def('choose-response', { kicker: 'LISTENING · TASK 1', title: 'Listen and Choose a Response' }, (k, col) => {
    rise(k.A(0), () => responseCard(k, col, { heard: k.step >= 1 ? ease(k.S(1) / 2) : 0, showLine: k.A(1, .6, .8), optA: i => k.A(2, .5, i * .2), pick: k.S(2) > 1.6 ? 1 : -1 }));
  });
  def('response-tip', { kicker: 'LISTENING · STRATEGY', title: 'Beware the echo' }, (k, col) => {
    responseCard(k, col, { heard: 1, pick: k.A(2) > .5 ? 1 : -1, trap: k.A(0) > .3 ? 0 : -1, decor: (i, y) => {
      if (i === 0) { mark(390 + measure('Yes, it was on ', 30, 500), y - 22, measure('Tuesday', 30, 500), 44, C.red, k.A(0), .25); if (k.A(1) > 0) chip('TRAP · 陷阱', 1500, y, C.red, { size: 17, align: 'center' }); }
      if (i === 2) mark(390 + measure('I don’t mind the ', 30, 500), y - 22, measure('lecture', 30, 500), 44, C.red, k.A(0, .6, .3), .18);
      if (i === 1 && k.A(2) > 0) chip('FITS THE PURPOSE', 1490, y, C.green, { size: 16, align: 'center' });
    } });
    alpha(k.A(0), () => { mark(860 + measure('“Would you mind if I borrowed your notes from ', 28, 600, 'sign'), 418, measure('Tuesday', 28, 600, 'sign'), 44, C.red, 1, .22); });
  });

  def('longer-listening', { kicker: 'LISTENING · TASKS 2–4', title: 'Longer recordings' }, (k, col) => {
    const items = [['Conversation', 'about campus life', '校园生活对话', 1], ['Announcement', 'in a class or on campus', '课堂或校园通知', 2], ['Academic Talk', 'by a professor', '教授的学术讲座', 3]];
    items.forEach(([l, s, z, ci], i) => rise(k.A(ci), () => {
      const x = 200 + i * 520, y = 320;
      card(x, y, 480, 520, { edge: col, edgeH: 10 });
      const cx = x + 240;
      if (i === 0) { avatar(cx - 80, y + 150, 56, col, { hair: '#3a2a1f' }); avatar(cx + 80, y + 150, 56, '#7c8598'); rr(cx - 150, y + 60, 90, 40, 14, hexA(col, .14)); rr(cx + 70, y + 54, 90, 40, 14, '#ece6da'); }
      if (i === 1) { circle(cx, y + 150, 80, hexA(col, .12)); icon('megaphone', cx, y + 150, 100, col, 7); }
      if (i === 2) { icon('lecture', cx, y + 150, 160, col, 5); }
      wave(x + 50, y + 290, 380, 60, col, k.t + i, { n: 26, amp: .8 });
      txt(l, cx, y + 380, { size: 38, weight: 600, family: 'sign', align: 'center' });
      txt(s, cx, y + 424, { size: 26, weight: 500, color: C.muted, align: 'center' });
      txt(z, cx, y + 464, { size: 22, weight: 500, color: col, align: 'center' });
    }));
  });

  def('notes-tip', { kicker: 'LISTENING · STRATEGY', title: 'Short notes, strong signals' }, (k, col) => {
    rise(k.A(0), () => {
      card(200, 300, 700, 560, { fill: '#fffef6' });
      for (let i = 0; i < 9; i++) line(230, 380 + i * 52, 870, 380 + i * 52, '#dfe7f2', 2);
      line(290, 310, 290, 850, '#f1b8b0', 2);
      const rows = [['who', 'Prof. + student'], ['what', 'lab report late'], ['why', 'equipment broke'], ['next', '→ email TA, Fri']];
      rows.forEach(([a, b], i) => { const p = ease((k.S(1) - i * .35) / .5); alpha(p, () => { txt(a, 306, 370 + i * 104, { size: 30, weight: 700, family: 'sign', color: col }); txt(b.slice(0, Math.ceil(b.length * p)), 420, 370 + i * 104, { size: 32, weight: 500, family: 'serif', color: C.ink }); }); });
    });
    const sigs = [['however', 'a contrast  ·  转折'], ['the main reason', 'a cause  ·  原因'], ['so what this means is', 'the point  ·  要点']];
    sigs.forEach(([s, m], i) => rise(k.A(2 + (i === 2 ? 1 : 0), .6, i === 1 ? .5 : 0), () => {
      const y = 340 + i * 170;
      card(980, y, 740, 140, { edge: C.gold, edgeH: 8 });
      txt('“' + s + '”', 1020, y + 60, { size: 38, weight: 600, family: 'sign' });
      txt(m, 1020, y + 104, { size: 24, weight: 500, color: C.muted });
      icon('headphones', 1660, y + 72, 44, col, 8);
    }));
  });

  def('accents', { kicker: 'LISTENING · VOICES', title: 'Accents from around the English-speaking world' }, (k, col) => {
    const xs = [440, 960, 1480];
    const acc = [['North American', '北美', '#2a6fdb'], ['British', '英国', '#d8433b'], ['Australian', '澳大利亚', '#e0a21b']];
    acc.forEach(([l, z, c], i) => rise(k.A(0, .6, i * .25), () => {
      card(xs[i] - 220, 320, 440, 360, {});
      avatar(xs[i], 430, 70, c, { hair: i === 1 ? '#6b4a2b' : i === 2 ? '#c98e4a' : '#2a1f18' });
      wave(xs[i] - 160, 560, 320, 60, c, k.t * (1 + i * .2) + i, { n: 22 });
      txt(l, xs[i], 640, { size: 32, weight: 600, family: 'sign', align: 'center' });
      txt(z, xs[i], 676 - 2, { size: 22, weight: 500, color: C.muted, align: 'center' });
    }));
    rise(k.A(1), () => { card(440, 740, 1040, 100, { edge: col, edgeH: 8 }); icon('repeat', 510, 792, 48, col, 8); txt('Practice with all of them  ·  各种口音都要练', 560, 792, { size: 32, weight: 600, family: 'sign' }); });
  });

  // ---------- Writing ----------
  def('writing-overview', { kicker: 'WRITING', title: 'Twelve tasks in about 23 minutes' }, (k, col) => {
    const y = 500, x0 = 220, x1 = 1700;
    route([[x0, y], [x1, y]], '#ddd4c2', 26);
    route([[x0, y], [x1, y]], col, 26, ease(k.S(0) / 1.4));
    const xs = [];
    for (let i = 0; i < 10; i++) xs.push(mix(320, 1060, i / 9));
    xs.forEach((x, i) => pop(ease((k.S(2) - i * .07) / .4), x, y, () => station(0, 0, { r: 15, color: col })));
    alpha(k.A(2), () => { txt('Build a Sentence × 10', 690, y - 70, { size: 32, weight: 600, family: 'sign', align: 'center' }); txt('连词成句 × 10', 690, y + 70, { size: 24, weight: 500, color: col, align: 'center' }); });
    pop(k.A(2, .5, .9), 1300, y, () => station(0, 0, { r: 28, color: col }));
    alpha(k.A(2, .5, .9), () => { icon('mail', 1300, y - 90, 56, col, 8); txt('Write an Email', 1300, y + 70, { size: 30, weight: 600, family: 'sign', align: 'center' }); txt('写邮件', 1300, y + 108, { size: 22, weight: 500, color: col, align: 'center' }); });
    pop(k.A(2, .5, 1.3), 1580, y, () => station(0, 0, { r: 28, color: col }));
    alpha(k.A(2, .5, 1.3), () => { icon('chat', 1580, y - 90, 56, col, 8); txt('Academic Discussion', 1580, y + 70, { size: 30, weight: 600, family: 'sign', align: 'center' }); txt('学术讨论写作', 1580, y + 108, { size: 22, weight: 500, color: col, align: 'center' }); });
    stat(k.A(0), 420, 700, '≈ 23 min', 'about 23 minutes  ·  约 23 分钟', col);
    stat(k.A(1), 1100, 700, '12 tasks', 'twelve tasks  ·  12 道题', col);
  });

  const TILES = ['the lab', 'could you', 'is', 'tell me', 'where'];
  const ORDERED = ['could you', 'tell me', 'where', 'the lab', 'is'];
  function tiles(k, col, prog, y = 640) {
    const size = 38, pad = 30, gap = 22;
    const ws = TILES.map(t => measure(t, size, 600, 'sign') + pad * 2);
    K.lastTileW = ws;
    const start = (arr) => { const tot = arr.reduce((s, t) => s + ws[TILES.indexOf(t)] + gap, -gap); let x = 960 - tot / 2; const pos = {}; arr.forEach(t => { pos[t] = x; x += ws[TILES.indexOf(t)] + gap; }); return pos; };
    const A = start(TILES), B = start(ORDERED);
    TILES.forEach((t, i) => {
      const order = ORDERED.indexOf(t), q = easeIO(clamp(prog * 1.6 - order * .15));
      const x = mix(A[t], B[t], q), yy = mix(y, y - 200, q) - Math.sin(q * Math.PI) * 50;
      card(x, yy - 38, ws[i], 76, { r: 14, fill: q > .99 ? hexA(col, .1) : '#fff', stroke: q > .99 ? col : '#d8d0bf', lw: 3, blur: 14, lift: 5 });
      txt(t, x + ws[i] / 2, yy, { size, weight: 600, family: 'sign', align: 'center', color: C.ink });
    });
    return B;
  }
  def('build-sentence', { kicker: 'WRITING · TASK 1', title: 'Build a Sentence' }, (k, col) => {
    rise(k.A(0), () => {
      screen(200, 290, 1520, 580, { color: col, title: 'Writing  ·  Build a Sentence', counter: 'Question 4 of 10' });
      avatar(300, 400, 40, '#7c8598'); rr(360, 365, 620, 70, 18, '#f3efe6'); txt('I’m new here and I’m looking for the lab.', 385, 400, { size: 26, weight: 500 });
      avatar(1620, 520, 40, col); rr(330, 480, 1220, 80, 18, hexA(col, .08), hexA(col, .4), 2);
      const prog = ease(k.S(1) / 2.4);
      const B = tiles(k, col, prog, 730);
      const qx = B['is'] + measure('is', 38, 600, 'sign') + 60 + 18;
      alpha(ease((k.S(2) - .4) / .5), () => txt('?', qx, 530, { size: 48, weight: 700, family: 'sign', color: col }));
    });
  });
  def('build-tip', { kicker: 'WRITING · STRATEGY', title: 'Indirect questions keep statement order' }, (k, col) => {
    rise(k.A(0), () => { card(200, 300, 1520, 100, {}); txt('Could you tell me …', 240, 350, { size: 38, weight: 600, family: 'sign' }); txt('间接疑问句：用陈述句语序', 1680, 350, { size: 26, weight: 500, color: C.muted, align: 'right' }); });
    rise(k.A(1), () => {
      card(200, 450, 740, 300, { stroke: hexA(C.red, .5) });
      txt('where is the lab?', 570, 590, { size: 52, weight: 600, family: 'sign', align: 'center', color: '#8a8478' });
      strike(380, 760, 592, C.red, ease((k.S(1) - .4) / .4), 6);
      tick(false, 570, 690, 60, ease((k.S(1) - .6) / .4));
    });
    rise(k.A(2), () => {
      card(980, 450, 740, 300, { stroke: hexA(C.green, .6) });
      const q = easeIO((k.S(2) - .2) / 1);
      const base = 1350 - measure('where the lab is.', 52, 600, 'sign') / 2;
      txt('where', base, 590, { size: 52, weight: 600, family: 'sign' });
      const wW = measure('where ', 52, 600, 'sign'), tlW = measure('the lab ', 52, 600, 'sign'), isW = measure('is ', 52, 600, 'sign');
      txt('the lab', base + wW + mix(isW, 0, q), 590 + Math.sin(q * Math.PI) * 30, { size: 52, weight: 600, family: 'sign', color: col });
      txt('is', base + wW + mix(0, tlW, q), 590 - Math.sin(q * Math.PI) * 40, { size: 52, weight: 600, family: 'sign', color: C.gold });
      tick(true, 1350, 690, 60, ease((k.S(2) - 1.1) / .4));
    });
  });

  function emailWin(k, col, x, y, w, h) {
    screen(x, y, w, h, { color: col, title: 'Writing  ·  Write an Email', counter: 'Question 11' });
  }
  const POINTS = ['explain why you missed the field trip', 'ask how to make up the work', 'suggest a time to meet'];
  def('email', { kicker: 'WRITING · TASK 2', title: 'Write an Email' }, (k, col) => {
    rise(k.A(0), () => {
      emailWin(k, col, 200, 290, 1520, 580);
      txt('You missed a required field trip for your biology class. Write an email to Professor Lin.', 240, 390, { size: 26, weight: 500, max: 1440 });
      txt('In your email, do the following:', 240, 440, { size: 26, weight: 600, family: 'sign' });
      POINTS.forEach((p, i) => alpha(k.A(1, .5, i * .25), () => { circle(262, 494 + i * 50, 7, col); txt(p, 284, 494 + i * 50, { size: 26, weight: 500 }); }));
      rr(240, 660, 1440, 180, 12, '#faf8f2', '#e3dccb', 2);
      txt('To: Professor Lin', 268, 696, { size: 22, weight: 600, family: 'sign', color: C.muted });
      txt('Subject: Missed field trip', 268, 730, { size: 22, weight: 600, family: 'sign', color: C.muted });
      if (Math.floor(k.t * 2) % 2) line(270, 790, 270, 820, C.ink, 2);
    });
    const kinds = [['Request', '请求'], ['Information', '信息'], ['Solve a problem', '解决问题']];
    kinds.forEach(([l, z], i) => rise(k.A(2, .5, i * .3), () => chip(l.toUpperCase() + '  ' + z, 1480, 494 + i * 56, i === 2 ? C.gold : col, { size: 18, align: 'center' })));
  });
  def('email-tip', { kicker: 'WRITING · STRATEGY', title: 'Cover every point, in order' }, (k, col) => {
    card(200, 290, 620, 580, {});
    txt('THE TASK', 236, 340, { size: 22, weight: 700, family: 'sign', color: C.muted, spacing: 2 });
    POINTS.forEach((p, i) => { const y = 410 + i * 120; rr(230, y - 40, 560, 96, 12, '#f7f4ec'); wrap(p, 270, y - 6, 420, 34, { size: 26, weight: 600, family: 'sign' }); check(745, y + 6, 40, C.green, ease((k.S(0) - .4 - i * .45) / .4), 7); });
    card(880, 290, 840, 580, { edge: col, edgeH: 8 });
    const body = [['Dear Professor Lin,', 'opening', 2], ['I’m writing about the field trip on Friday.', 'purpose', 2], ['I missed it because I was ill with a fever.', 'point 1', 1], ['Could I make up the work with a short report?', 'point 2', 1], ['I’m free on Tuesday or Wednesday afternoon.', 'point 3', 1], ['Thank you for your help. Best regards, Ana', 'closing', 2]];
    body.forEach(([s, tag, ci], i) => { const a = k.A(ci, .5, (ci === 1 ? (i - 2) * .35 : i === 5 ? .8 : i * .25)); rise(a, () => { const y = 360 + i * 82; txt(s, 920, y, { size: 25, weight: 500, max: 620 }); chip(tag.toUpperCase(), 1690, y, tag.startsWith('point') ? C.green : col, { size: 14, align: 'right', solid: false }); }); });
    alpha(k.A(1), () => { for (let i = 0; i < 3; i++) line(790, 416 + i * 120, 905, 524 + i * 82, hexA(C.green, .5), 2, [5, 7]); });
  });

  function post(x, y, w, who, role, text, color, o = {}) {
    const lines = wrapLines(text, w - 120, 23, 500);
    const h = 70 + lines.length * 34 + 20;
    card(x, y, w, h, { r: 14, stroke: o.you ? color : null, lw: 3 });
    avatar(x + 46, y + 44, 26, color);
    txt(who, x + 86, y + 34, { size: 24, weight: 700, family: 'sign' });
    txt(role, x + 86 + measure(who, 24, 700, 'sign') + 14, y + 35, { size: 18, weight: 500, color: C.muted });
    lines.forEach((l, i) => txt(l, x + 86, y + 78 + i * 34, { size: 23, weight: 500 }));
    return h;
  }
  def('discussion', { kicker: 'WRITING · TASK 3', title: 'Write for an Academic Discussion' }, (k, col) => {
    rise(k.A(1), () => post(200, 290, 880, 'Dr. Okafor', 'Professor', 'This week we studied city planning. Should cities spend more on public transport or on roads? Why?', col));
    rise(k.A(2, .6, 0), () => post(260, 500, 820, 'Lena', 'Student', 'Public transport. Buses move many more people per lane, so traffic gets better for everyone.', '#7c8598'));
    rise(k.A(2, .6, .5), () => post(260, 680, 820, 'Jamal', 'Student', 'Roads still matter. Deliveries and emergency services need them, especially outside the center.', '#b07a5a'));
    rise(k.A(3), () => {
      card(1140, 290, 580, 560, { stroke: col, lw: 3 });
      avatar(1186, 334, 26, col); txt('You', 1226, 324, { size: 24, weight: 700, family: 'sign' }); txt('Your post', 1276, 325, { size: 18, weight: 500, color: C.muted });
      for (let i = 0; i < 9; i++) rr(1180, 390 + i * 46, 500 - (i === 8 ? 220 : (i % 3) * 40), 14, 7, '#ece6da');
      if (Math.floor(k.t * 2) % 2) line(1182, 390, 1182, 420, C.ink, 2);
    });
  });
  def('discussion-tip', { kicker: 'WRITING · STRATEGY', title: 'A post that adds something new' }, (k, col) => {
    const parts = [
      ['I think cities should put public transport first.', 'VIEW · 观点', C.R, 0],
      ['A bus lane carries far more commuters than a car lane, so it reduces congestion.', 'REASON · 理由', C.L, 1],
      ['When my city added rapid buses, my commute fell from 50 to 30 minutes.', 'EXAMPLE · 例子', C.gold, 1],
      ['Unlike Lena, I would also stress cost: one rail line serves a whole district, while new roads soon fill up with cars again.', 'NEW · 新观点', C.pink, 2],
    ];
    card(200, 290, 1100, 580, { stroke: col, lw: 3 });
    let y = 340;
    parts.forEach(([s, tag, c, ci], i) => {
      const a = k.A(ci, .6, i === 2 ? .7 : 0);
      const lines = wrapLines(s, 1000, 27, 500);
      alpha(a, () => { lines.forEach((l, j) => { mark(236, y + j * 42 - 19, measure(l, 27, 500) + 8, 38, c, a, .2); txt(l, 240, y + j * 42, { size: 27, weight: 500 }); }); });
      rise(a, () => chip(tag, 1340, y, c, { size: 18 }));
      y += lines.length * 42 + 26;
    });
    rise(k.A(3), () => { card(1340, 640, 380, 110, {}); cross(1385, 695, 30, C.red, 1, 6); txt('not a copy', 1420, 680, { size: 28, weight: 600, family: 'sign' }); txt('不重复同学的话', 1420, 714, { size: 20, weight: 500, color: C.muted }); });
    const wc = Math.round(112 * ease(k.S(4) / 1.6));
    rise(k.A(4), () => { card(1340, 770, 380, 100, { fill: C.navy }); txt(wc + ' words', 1380, 808, { size: 38, weight: 600, family: 'sign', color: '#fff' }); txt('aim: 100+  ·  目标 100 词以上', 1380, 846, { size: 20, weight: 500, color: '#c9cfdd' }); if (wc >= 100) check(1680, 820, 40, '#6be29b', 1, 7); });
  });

  def('no-templates', { kicker: 'WRITING · A RULE', title: 'Your own words, every time' }, (k, col) => {
    rise(k.A(1), () => {
      card(300, 320, 560, 520, { fill: '#f1ece1' });
      txt('MEMORIZED ANSWER', 580, 380, { size: 26, weight: 700, family: 'sign', color: '#8b8170', align: 'center', spacing: 2 });
      for (let i = 0; i < 8; i++) rr(350, 430 + i * 44, 460 - (i % 3) * 60, 14, 7, '#d9d0bd');
      const a = ease((k.S(2) - .2) / .5);
      if (a > 0) at(580, 600, 1.5 - .5 * a, -.18, () => { alpha(a, () => { rr(-210, -54, 420, 108, 14, hexA(C.red, .1), C.red, 6); txt('POLICY VIOLATION', 0, 2, { size: 36, weight: 700, family: 'sign', color: C.red, align: 'center', spacing: 2 }); }); });
    });
    rise(k.A(0), () => {
      card(1060, 320, 560, 520, { edge: col, edgeH: 10 });
      txt('YOUR OWN WORDS', 1340, 390, { size: 26, weight: 700, family: 'sign', color: col, align: 'center', spacing: 2 });
      const p = ease(k.S(0) / 3);
      for (let i = 0; i < 7; i++) { const w = (440 - (i % 3) * 50) * clamp(p * 7 - i); if (w > 0) rr(1110, 440 + i * 46, w, 14, 7, hexA(col, .45)); }
      icon('pen', 1520, 760, 90, col, 7);
    });
  });
})();
