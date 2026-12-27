/* Opening and chapters I-IV: the seeress, fire and ice, the tree, the price of wisdom, Loki.
   Also the helpers every scene file uses. */
'use strict';
const K = (t, u, v, z, r = 0, lin = false) => [t, { u, v, z, r, lin }];

// the deepest zoom a picture takes before it is drawn bigger than 1.45x its pixels
function zmax(id) { const A = IMG[id]; return 1.45 * (A.w / A.h < W / H ? A.w / W : A.h / H); }
// a camera key whose zoom is clamped to that limit
const Kc = id => (t, u, v, z, r = 0) => K(t, u, v, Math.min(z, zmax(id)), r);
// a shot on one picture: keys given as [t, u, v, z] with zooms clamped
function shot(id, t0, keys, o = {}) { const k = Kc(id); return { art: id, t0, keys: keys.map(q => k(...q)), ...o }; }

// a chapter scene: its card, then shots, then overlays (tags, grades, words)
function chapterScene(build, o = {}) {
  let shots = null;
  return {
    draw(ctx, S, T) {
      if (!shots) shots = build(S);
      BG.wall(ctx);
      ctx.save();
      if (o.pre) o.pre(ctx, S, T);           // e.g. a shake applied to the pictures only
      runShots(ctx, S, shots);
      ctx.restore();
      if (o.over) o.over(ctx, S, T);
      const t0 = S.s(0);
      chapterCard(ctx, S, 1 - sstep(t0 - 1.4, t0 - 0.3, S.t));
    },
  };
}
// name tags: [on, en, zh, x, y, from, to, align?] with times in scene seconds
function tags(ctx, S, list) {
  for (const [on, en, zh, x, y, a0, a1, al] of list) {
    const a = sstep(a0, a0 + 0.7, S.t) * (1 - sstep(a1 - 0.6, a1, S.t));
    if (a > 0.003) nameTag(ctx, on, en, zh, x, y, a, al || 'left');
  }
}
const win = (S, a, b, d = 0.7) => sstep(a, a + d, S.t) * (1 - sstep(b - d, b, S.t));

// ================================================================== opening: the seeress
SCENES.opening = {
  draw(ctx, S, T) {
    if (!this.shots) {
      const w = (i, x, k) => S.w(i, x, k);
      this.shots = [
        shot('wildhunt', 0, [[0, 0.5, 0.48, 1.0], [S.e(0) + 1, 0.5, 0.42, 1.2], [w(1, 'odin') - 0.4, 0.5, 0.38, 1.4]], { fadeFirst: true, xf: 2.5 }),
        shot('odin_hall', w(1, 'odin') - 0.4, [[w(1, 'odin') - 0.4, 0.5, 0.45, 0.42], [w(1, 'woman'), 0.52, 0.3, 0.55], [S.s(3), 0.52, 0.22, 0.66]], { xf: 1.2 }),
        shot('losungen', S.s(3) - 0.5, [[S.s(3) - 0.5, 0.75, 0.45, 1.15], [w(3, 'she'), 0.62, 0.42, 1.15], [S.e(4) + 1, 0.5, 0.5, 1.0]], { xf: 1.4 }),
        { t0: S.w(5, 'this') - 0.4, xf: 1.2, credit: false, draw: (c, t, a) => { c.save(); c.globalAlpha = a; c.fillStyle = C.ink; c.fillRect(0, 0, W, H); c.restore(); } },
      ];
    }
    BG.wall(ctx);
    runShots(ctx, S, this.shots);
    grade(ctx, 'fire', win(S, S.w(1, 'woman') - 0.2, S.w(5, 'this') + 0.6, 1.2) * 0.6, S.t);
    tags(ctx, S, [['Óðinn', 'Odin', '奥丁', 90, 300, S.w(1, 'odin'), S.w(1, 'woman')],
      ['Vǫlva', 'the seeress', '女先知', 1830, 300, S.s(3), S.s(4), 'right']]);
    refrain(ctx, win(S, S.w(4, 'would') - 0.2, S.s(5), 0.6));
    // the title
    const ta = win(S, S.w(5, 'begins'), S.dur + 2, 1.4);
    if (ta > 0.003) {
      const k = eout((S.t - S.w(5, 'begins')) / 2.4);
      text(ctx, 'Twilight of the Gods', W / 2, 430, { size: 118, weight: 400, color: C.ivory, ls: 3 + 3 * (1 - k), alpha: ta, shadow: 'rgba(255,190,90,0.25)', shadowBlur: 30 });
      text(ctx, '诸神的黄昏', W / 2, 560, { size: 66, font: F.zhKai, color: C.goldL, ls: 18, alpha: ta * k });
      knotRule(ctx, W / 2, 630, 520, k, ta);
      text(ctx, 'THE NORSE MYTHS, RETOLD  ·  北欧神话', W / 2, 690, { size: 20, font: F.sans, weight: 500, color: 'rgba(242,234,219,0.6)', ls: 5, alpha: ta * k });
    }
  },
};

// ================================================================== I · fire and ice
SCENES.void = chapterScene(S => {
  const w = (i, x, k) => S.w(i, x, k);
  return [
    shot('eismeer', 0, [[0, 0.5, 0.55, 1.0], [S.e(0), 0.55, 0.5, 1.15], [w(1, 'south'), 0.6, 0.45, 1.25]], { xf: 0.01 }),
    shot('muspel', w(1, 'south') - 0.2, [[w(1, 'south') - 0.2, 0.3, 0.3, 0.6], [w(1, 'surt'), 0.55, 0.3, 0.66], [S.s(2), 0.6, 0.28, 0.68]], { xf: 1.0 }),
    shot('ymir', S.s(2) - 0.4, [[S.s(2) - 0.4, 0.75, 0.35, 1.2], [w(2, 'ymir'), 0.6, 0.72, 1.4], [w(3, 'cow'), 0.58, 0.45, 1.35], [w(3, 'licked'), 0.55, 0.5, 1.25], [S.e(3) + 0.5, 0.5, 0.5, 1.05]], { xf: 1.2 }),
    shot('ymir', S.s(4) - 0.4, [[S.s(4) - 0.4, 0.35, 0.6, 1.25], [w(4, 'killed'), 0.2, 0.65, 1.6], [S.e(4), 0.18, 0.68, 1.7]], { xf: 1.2 }),
    shot('stetind', S.s(5) - 0.4, [[S.s(5) - 0.4, 0.4, 0.88, 1.4], [S.e(5), 0.5, 0.82, 1.2], [S.s(6), 0.5, 0.8, 1.0], [w(6, 'bones'), 0.45, 0.35, 1.0], [w(6, 'teeth'), 0.35, 0.92, 1.25], [w(6, 'skull'), 0.5, 0.12, 1.0], [S.e(6), 0.5, 0.1, 1.05]], { xf: 1.2 }),
    shot('gudvangen', S.s(7) - 0.4, [[S.s(7) - 0.4, 0.5, 0.5, 1.0], [S.e(7), 0.55, 0.58, 1.15]], { xf: 1.2 }),
    shot('hammerfest', S.s(8) - 0.4, [[S.s(8) - 0.4, 0.35, 0.6, 1.1], [w(8, 'first'), 0.45, 0.55, 1.2], [S.e(8) + 0.4, 0.5, 0.55, 1.25]], { xf: 1.2 }),
    shot('ymir', S.s(9) - 0.4, [[S.s(9) - 0.4, 0.5, 0.5, 1.1], [S.dur, 0.5, 0.5, 1.0]], { xf: 1.2 }),
  ];
}, {
  over(ctx, S) {
    const w = (i, x, k) => S.w(i, x, k);
    grade(ctx, 'cold', win(S, 0, w(1, 'south'), 1.0) * 0.6, S.t);
    if (S.t > w(1, 'south') - 0.5 && S.t < S.s(2) + 0.5) ember(ctx, S.t, win(S, w(1, 'south'), S.s(2) + 0.4, 0.8));
    grade(ctx, 'blaze', win(S, w(4, 'killed') - 0.3, S.s(6), 0.8) * 0.45, S.t);   // the killing, and the flood of blood
    grade(ctx, 'fire', win(S, S.s(9) - 0.4, S.dur + 1, 1.0) * 0.5, S.t);
    tags(ctx, S, [['Ginnungagap', 'the yawning void', '金伦加鸿沟', 90, 860 - 200, w(0, 'ginnunga'), S.s(1)],
      ['Niflheimr', 'Niflheim', '尼福尔海姆', 90, 300, w(1, 'niflheim'), w(1, 'south')],
      ['Múspellsheimr', 'Muspelheim', '穆斯贝尔海姆', 1830, 300, w(1, 'south') + 0.6, w(1, 'surt') - 0.2, 'right'],
      ['Surtr', 'Surt', '苏尔特尔', 1830, 300, w(1, 'surt'), S.s(2), 'right'],
      ['Ymir', 'Ymir', '尤弥尔', 90, 300, w(2, 'ymir'), w(3, 'cow')],
      ['Auðumbla', 'Audhumla', '欧德姆布拉', 1830, 300, w(3, 'audhumla'), S.e(3), 'right'],
      ['Miðgarðr', 'Midgard', '米德加德', 1830, 300, w(7, 'midgard'), S.e(7) + 0.5, 'right'],
      ['Askr & Embla', 'the first humans', '阿斯克与恩布拉', 90, 300, w(8, 'ask'), S.e(8) + 0.5]]);
  },
});

// ================================================================== II · the tree
SCENES.tree = chapterScene(S => {
  const w = (i, x, k) => S.w(i, x, k);
  return [
    shot('birch', 0, [[0, 0.5, 0.88, 1.0], [w(0, 'branches'), 0.5, 0.22, 1.0], [S.e(0), 0.5, 0.15, 1.05]], { xf: 0.01 }),
    shot('birch', S.s(1) - 0.3, [[S.s(1) - 0.3, 0.5, 0.5, 0.46], [S.e(1), 0.5, 0.5, 0.48]], { xf: 1.0, ax: 0.28 }),
    shot('norns', S.s(2) - 0.4, [[S.s(2) - 0.4, 0.5, 0.45, 0.4], [w(2, 'norns'), 0.4, 0.5, 0.62], [S.e(2), 0.32, 0.52, 0.78]], { xf: 1.2 }),
    shot('descend', S.s(3) - 0.4, [[S.s(3) - 0.4, 0.45, 0.35, 0.55], [S.e(3), 0.6, 0.55, 0.74]], { xf: 1.2 }),
    shot('norns', S.s(4) - 0.4, [[S.s(4) - 0.4, 0.5, 0.3, 0.7], [S.e(4) + 0.5, 0.5, 0.24, 0.88]], { xf: 1.0 }),
    shot('birch', S.s(5) - 0.4, [[S.s(5) - 0.4, 0.5, 0.5, 0.46], [w(5, 'eagle'), 0.55, 0.12, 1.2], [w(5, 'dragon') - 0.3, 0.55, 0.12, 1.2], [w(5, 'gnaws') + 0.6, 0.6, 0.9, 1.3]], { xf: 1.0 }),
    shot('birch', S.s(6) - 0.4, [[S.s(6) - 0.4, 0.55, 0.72, 1.35], [S.e(6), 0.48, 0.5, 1.4]], { xf: 1.0 }),
    shot('birch', S.s(7) - 0.4, [[S.s(7) - 0.4, 0.5, 0.5, 0.6], [S.dur, 0.5, 0.5, 0.66]], { xf: 1.2 }),
  ];
}, {
  pre(ctx, S) {   // the wounded tree trembles
    const k = win(S, S.s(7) + 0.5, S.dur + 1, 1.0) * 0.5;
    if (k > 0.003) { ctx.translate(6 * k * vnoise(S.t * 9), 4 * k * vnoise(S.t * 11 + 3)); ctx.rotate(0.004 * k * vnoise(S.t * 7 + 5)); }
  },
  over(ctx, S) {
    const w = (i, x, k) => S.w(i, x, k);
    grade(ctx, 'cold', win(S, S.s(5) - 0.4, S.dur + 1, 1.0) * 0.35, S.t);
    // the nine worlds, each appearing as it is named; the rest with "nine worlds"
    const named = { 0: [1, 'asgard'], 3: [1, 'midgard'], 4: [1, 'jotunheim'], 8: [1, 'hel'] };
    const rev = i => { const c = named[i]; const t0 = c ? w(c[0], c[1]) : w(1, 'nine') + 0.3 + 0.15 * i; return sstep(t0, t0 + 0.6, S.t); };
    worldMap(ctx, 1360, 470, 262, win(S, S.s(1) - 0.2, S.s(2), 0.6), 0, S.t, rev);
    tags(ctx, S, [['Yggdrasill', 'the World Tree', '世界树', 90, 300, w(0, 'yggdrasil'), S.s(1)],
      ['Nornir', 'the Norns', '诺伦三女神', 90, 300, w(2, 'norns'), S.e(2)],
      ['Bifröst', 'the rainbow bridge', '比弗罗斯特', 1830, 760, w(3, 'bif'), S.e(3), 'right'],
      ['Níðhöggr', 'the dragon', '尼德霍格', 1830, 760, w(5, 'neeth'), S.e(5) + 0.4, 'right'],
      ['Ratatoskr', 'the squirrel', '拉塔托斯克', 1830, 300, w(6, 'ratatoskr'), w(6, 'deer'), 'right']]);
  },
});

// ================================================================== III · the price of wisdom
SCENES.wisdom = chapterScene(S => {
  const w = (i, x, k) => S.w(i, x, k);
  return [
    shot('window', 0, [[0, 0.5, 0.5, 0.7], [w(0, 'know'), 0.48, 0.42, 0.79]], { xf: 0.01 }),
    shot('mimir', S.s(1) - 0.4, [[S.s(1) - 0.4, 0.5, 0.4, 0.45], [w(1, 'meemir'), 0.5, 0.3, 0.55], [w(2, 'eye'), 0.45, 0.62, 0.59]], { xf: 1.2 }),
    shot('odin_face', w(2, 'odin') - 0.3, [[w(2, 'odin') - 0.3, 0.5, 0.42, 1.0], [S.e(2), 0.47, 0.37, 1.3]], { xf: 1.0 }),
    { t0: S.s(3) - 0.3, xf: 1.0, credit: false, draw: (c, t, a) => { c.save(); c.globalAlpha = a; BG.wall(c); c.restore(); } },
    shot('wintertree', S.s(4) - 0.4, [[S.s(4) - 0.4, 0.45, 0.25, 1.0], [w(4, 'nine'), 0.45, 0.4, 1.0], [S.e(5), 0.45, 0.62, 1.12]], { xf: 1.2 }),
    shot('grove', S.s(6) - 0.4, [[S.s(6) - 0.4, 0.5, 0.45, 1.0], [w(6, 'ravens'), 0.6, 0.78, 1.25], [S.e(6), 0.62, 0.78, 1.3]], { xf: 1.2 }),
    shot('walhall', S.s(7) - 0.4, [[S.s(7) - 0.4, 0.45, 0.5, 1.0], [w(7, 'wolves'), 0.85, 0.78, 1.09], [S.e(7), 0.6, 0.6, 1.05]], { xf: 1.2 }),
    shot('odin_fenrir', S.s(8) - 0.4, [[S.s(8) - 0.4, 0.5, 0.5, 1.0], [S.dur, 0.5, 0.45, 1.12]], { xf: 1.6 }),
  ];
}, {
  over(ctx, S) {
    const w = (i, x, k) => S.w(i, x, k);
    // the runes: carved in light while he reaches for them, and again when he seizes them
    runeRow(ctx, ['f', 'u', 'th', 'a', 'r', 'k', 'g', 'w'], W / 2, 470, 120, prog2(S, w(3, 'runes'), 2.2), win(S, w(3, 'runes'), S.s(4) + 0.4));
    runeRow(ctx, ['h', 'n', 'i', 't', 'a', 'r'], 1450, 520, 90, prog2(S, w(5, 'seized'), 1.4), win(S, w(5, 'seized'), S.s(6), 0.4));
    grade(ctx, 'fire', win(S, S.s(4) - 0.4, S.s(6)) * 0.55, S.t);
    grade(ctx, 'blaze', win(S, S.s(8) - 0.4, w(8, 'would')) * 0.35, S.t);
    refrain(ctx, win(S, w(8, 'would') - 0.2, S.dur + 1, 0.6));
    tags(ctx, S, [['Óðinn', 'Odin, All-father', '众神之父奥丁', 1830, 300, w(0, 'odin'), S.s(1), 'right'],
      ['Mímir', 'the wisest', '密米尔', 90, 300, w(1, 'meemir'), S.e(1)],
      ['Huginn & Muninn', 'Thought and Memory', '胡金与穆宁', 90, 300, w(6, 'hoo'), S.e(6)]]);
  },
});
function prog2(S, t0, d) { return clamp((S.t - t0) / d); }

// ================================================================== IV · Loki
SCENES.loki = chapterScene(S => {
  const w = (i, x, k) => S.w(i, x, k);
  return [
    shot('loke', 0, [[0, 0.5, 0.35, 0.5], [w(0, 'loki'), 0.45, 0.22, 0.68], [S.e(1), 0.45, 0.25, 0.78]], { xf: 0.01 }),
    shot('sif', S.s(2) - 0.4, [[S.s(2) - 0.4, 0.5, 0.4, 0.5], [S.e(2), 0.58, 0.42, 0.85]], { xf: 1.2 }),
    shot('thor_winge', S.s(3) - 0.4, [[S.s(3) - 0.4, 0.5, 0.25, 0.9], [w(3, 'caught'), 0.42, 0.15, 1.15], [w(3, 'promised'), 0.42, 0.18, 1.2]], { xf: 1.0 }),
    shot('sif', w(3, 'promised') - 0.3, [[w(3, 'promised') - 0.3, 0.55, 0.3, 0.9], [S.e(3) + 0.6, 0.6, 0.55, 1.0]], { xf: 1.0 }),
    shot('muspel', S.s(4) - 0.4, [[S.s(4) - 0.4, 0.3, 0.6, 0.62], [S.e(4), 0.35, 0.4, 0.68]], { xf: 1.2 }),
    shot('thor_strikes', S.s(5) - 0.4, [[S.s(5) - 0.4, 0.45, 0.6, 0.6], [w(5, 'hammer'), 0.35, 0.2, 0.95], [w(6, 'myol'), 0.3, 0.15, 1.15], [S.e(7), 0.4, 0.3, 1.0]], { xf: 1.2 }),
    shot('thor_winge', S.s(8) - 0.4, [[S.s(8) - 0.4, 0.45, 0.4, 1.0], [S.e(8), 0.45, 0.5, 1.1]], { xf: 1.2 }),
    shot('lokis_brood', S.s(9) - 0.4, [[S.s(9) - 0.4, 0.5, 0.5, 1.0], [w(10, 'wolf'), 0.78, 0.25, 1.3], [w(10, 'serpent'), 0.36, 0.42, 1.25], [w(10, 'girl'), 0.53, 0.38, 1.35], [S.e(10), 0.5, 0.45, 1.1]], { xf: 1.2 }),
    shot('norns', S.s(11) - 0.4, [[S.s(11) - 0.4, 0.5, 0.35, 0.6], [S.e(11), 0.5, 0.28, 0.78]], { xf: 1.2 }),
    shot('serpent_fuseli', S.s(12) - 0.4, [[S.s(12) - 0.4, 0.5, 0.3, 0.6], [w(12, 'serpent'), 0.5, 0.65, 0.8], [S.e(12), 0.5, 0.75, 0.82]], { xf: 1.2 }),
    shot('lokis_brood', S.s(13) - 0.4, [[S.s(13) - 0.4, 0.53, 0.38, 1.3], [w(13, 'wolf'), 0.8, 0.25, 1.35], [S.dur, 0.8, 0.25, 1.39]], { xf: 1.2 }),
  ];
}, {
  over(ctx, S) {
    const w = (i, x, k) => S.w(i, x, k);
    tags(ctx, S, [['Loki', 'Odin\'s blood-brother', '奥丁的结义兄弟', 90, 300, w(0, 'loki'), S.e(1)],
      ['Þórr', 'Thor, god of thunder', '雷神托尔', 1830, 300, w(3, 'thor'), w(3, 'so'), 'right'],
      ['Sif', 'Thor\'s wife', '托尔之妻', 90, 300, w(3, 'promised'), S.s(4)],
      ['Mjölnir', 'Thor\'s hammer', '妙尔尼尔', 90, 300, w(6, 'myol'), S.e(7)],
      ['Fenrir', 'the wolf', '芬里尔', 1830, 300, w(10, 'wolf'), w(10, 'serpent'), 'right'],
      ['Jörmungandr', 'the World Serpent', '耶梦加得', 90, 760, w(10, 'serpent'), w(10, 'girl')],
      ['Hel', 'half alive, half dead', '赫尔', 90, 300, w(10, 'girl'), S.e(10) + 0.4],
      ['Angrboða', 'a giantess', '女巨人安格尔波达', 90, 300, w(9, 'angrboda'), S.e(9)]]);
  },
});
