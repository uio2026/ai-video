/* Chapters V-VIII: the binding of Fenrir, the theft of the hammer, the death of Baldr, Loki bound. */
'use strict';

// words that arrive one by one on their spoken cues: [[en, zh, t], ...] in a column
function wordList(ctx, S, items, x, y, dy, a) {
  if (a <= 0.003) return;
  items.forEach(([en, zh, t], i) => {
    const k = sstep(t, t + 0.6, S.t) * a; if (k <= 0.003) return;
    const yy = y + i * dy, dx = 16 * (1 - eout((S.t - t) / 0.8));
    text(ctx, en, x + dx, yy, { size: 40, italic: true, weight: 400, color: C.ivory, align: 'left', alpha: k, shadow: 'rgba(0,0,0,0.95)', shadowBlur: 14 });
    text(ctx, zh, x + dx, yy + 38, { size: 24, font: F.zhKai, color: C.goldL, align: 'left', alpha: k * 0.95, ls: 3, shadow: 'rgba(0,0,0,0.95)', shadowBlur: 10 });
  });
}
const darken = (ctx, a) => { if (a > 0.003) { ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = 'rgba(8,6,4,0.72)'; ctx.fillRect(0, 0, W, H); ctx.restore(); } };

// ================================================================== V · the binding of Fenrir
SCENES.fenrir = chapterScene(S => {
  const w = (i, x, k) => S.w(i, x, k);
  return [
    shot('fenrir_wright', 0, [[0, 0.5, 0.25, 0.6], [w(0, 'tyr'), 0.6, 0.3, 0.85], [S.e(1), 0.55, 0.4, 0.9]], { xf: 0.01 }),
    shot('fenrir_hardy', S.s(2) - 0.4, [[S.s(2) - 0.4, 0.5, 0.5, 0.5], [w(2, 'stretched'), 0.35, 0.42, 1.0], [w(3, 'shook'), 0.3, 0.38, 1.2], [S.e(3), 0.3, 0.4, 1.25]], { xf: 1.2 }),
    shot('fenrir_wright', S.s(4) - 0.4, [[S.s(4) - 0.4, 0.5, 0.3, 0.45], [S.e(4), 0.5, 0.5, 0.55]], { xf: 1.2 }),
    shot('fenrir_hardy', S.s(5) - 0.4, [[S.s(5) - 0.4, 0.5, 0.5, 0.8], [S.e(5), 0.55, 0.45, 0.9]], { xf: 1.2 }),
    shot('fenrir_wright', S.s(6) - 0.4, [[S.s(6) - 0.4, 0.55, 0.2, 1.0], [w(7, 'tyr'), 0.62, 0.32, 1.0], [S.e(7) + 0.5, 0.6, 0.35, 1.0]], { xf: 1.2 }),
    shot('fenrir_wright', S.s(8) - 0.4, [[S.s(8) - 0.4, 0.5, 0.55, 0.5], [w(8, 'lost'), 0.5, 0.6, 0.65], [S.s(9), 0.5, 0.62, 0.7]], { xf: 1.2 }),
    shot('fenrir_hardy', S.s(9) - 0.4, [[S.s(9) - 0.4, 0.35, 0.42, 1.1], [w(9, 'howling'), 0.3, 0.38, 1.3], [S.dur, 0.3, 0.38, 1.32]], { xf: 1.2 }),
  ];
}, {
  over(ctx, S) {
    const w = (i, x, k) => S.w(i, x, k);
    // Gleipnir and the six things it was made of
    darken(ctx, win(S, S.s(5) - 0.3, S.s(6), 0.6));
    wordList(ctx, S, [['the sound of a cat’s footsteps', '猫的脚步声', w(5, 'sound')], ['the beard of a woman', '女人的胡须', w(5, 'beard')],
      ['the roots of a mountain', '山的根', w(5, 'roots')], ['the sinews of a bear', '熊的筋', w(5, 'sinews')],
      ['the breath of a fish', '鱼的呼吸', w(5, 'breath')], ['the spit of a bird', '鸟的唾液', w(5, 'spit')]], 230, 190, 108, win(S, S.s(5), S.s(6), 0.6));
    grade(ctx, 'fire', win(S, S.s(9) - 0.4, S.dur + 1) * 0.6, S.t);
    tags(ctx, S, [['Týr', 'the bravest god', '提尔', 90, 300, w(0, 'tyr'), S.e(1)],
      ['Gleipnir', 'the ribbon', '格莱普尼尔', 90, 300, w(4, 'glayp'), S.e(4) + 0.4]]);
  },
});

// ================================================================== VI · the theft of the hammer
SCENES.hammer = chapterScene(S => {
  const w = (i, x, k) => S.w(i, x, k);
  return [
    shot('thor_strikes', 0, [[0, 0.5, 0.75, 0.6], [w(0, 'gone'), 0.6, 0.62, 0.9], [S.e(1), 0.47, 0.33, 1.3]], { xf: 0.01 }),
    shot('freyja', S.s(2) - 0.4, [[S.s(2) - 0.4, 0.3, 0.35, 0.9], [w(2, 'jotunheim'), 0.5, 0.45, 0.97]], { xf: 1.2 }),
    shot('sognefjord', w(2, 'jotunheim') + 0.2, [[w(2, 'jotunheim') + 0.2, 0.5, 0.5, 1.0], [S.e(3), 0.62, 0.55, 1.25]], { xf: 1.2 }),
    shot('brisingamen', S.s(4) - 0.4, [[S.s(4) - 0.4, 0.5, 0.45, 0.6], [S.e(4), 0.48, 0.42, 0.95]], { xf: 1.2 }),
    shot('brisingamen', S.s(5) - 0.4, [[S.s(5) - 0.4, 0.68, 0.42, 0.9], [S.e(5), 0.7, 0.35, 0.97]], { xf: 1.0 }),
    shot('thor_winge', S.s(6) - 0.4, [[S.s(6) - 0.4, 0.45, 0.22, 1.1], [S.e(6), 0.45, 0.25, 1.2]], { xf: 1.2 }),
    shot('freyja', S.s(7) - 0.4, [[S.s(7) - 0.4, 0.3, 0.3, 0.97], [S.e(7), 0.3, 0.4, 0.85]], { xf: 1.2 }),
    shot('walhall', S.s(8) - 0.4, [[S.s(8) - 0.4, 0.3, 0.5, 1.0], [w(8, 'ox'), 0.35, 0.6, 1.09], [S.s(10), 0.6, 0.5, 1.05], [w(10, 'veil'), 0.55, 0.45, 1.09], [S.e(10), 0.5, 0.5, 1.0]], { xf: 1.2 }),
    shot('thor_winge', S.s(11) - 0.4, [[S.s(11) - 0.4, 0.5, 0.5, 0.7], [w(12, 'gripped'), 0.45, 0.12, 1.15], [S.e(12), 0.45, 0.12, 1.22], [S.dur, 0.45, 0.3, 1.0]], { xf: 1.2 }),
  ];
}, {
  over(ctx, S) {
    const w = (i, x, k) => S.w(i, x, k);
    darken(ctx, win(S, S.s(13) - 0.2, S.dur + 1, 1.2) * 0.8);
    grade(ctx, 'blaze', win(S, w(12, 'gripped') - 0.2, S.s(13), 0.4) * 0.5, S.t);
    tags(ctx, S, [['Jǫtunheimr', 'land of the giants', '巨人之国约顿海姆', 1830, 300, w(2, 'jotunheim') + 0.4, w(2, 'thrym'), 'right'],
      ['Þrymr', 'Thrym, lord of the giants', '巨人之王索列姆', 1830, 300, w(2, 'thrym'), S.e(3), 'right'],
      ['Freyja', 'the most beautiful goddess', '芙蕾雅', 90, 300, w(4, 'freyja'), S.e(4)],
      ['Heimdallr', 'Heimdall', '海姆达尔', 90, 300, w(5, 'heimdall'), S.e(5)]]);
  },
});

// ================================================================== VII · the death of Baldr
SCENES.baldr = chapterScene(S => {
  const w = (i, x, k) => S.w(i, x, k);
  return [
    shot('baldr_horse', 0, [[0, 0.5, 0.5, 0.85], [w(0, 'light'), 0.45, 0.45, 0.95], [S.e(0), 0.42, 0.45, 0.97]], { xf: 0.01 }),
    shot('moonsea', S.s(1) - 0.4, [[S.s(1) - 0.4, 0.5, 0.5, 1.0], [S.e(1) + 0.3, 0.55, 0.5, 1.15]], { xf: 1.2 }),
    shot('wildhunt', S.s(2) - 0.4, [[S.s(2) - 0.4, 0.5, 0.42, 1.5], [w(2, 'there'), 0.55, 0.4, 1.9]], { xf: 1.2 }),
    shot('losungen', w(2, 'there') - 0.3, [[w(2, 'there') - 0.3, 0.65, 0.45, 1.0], [S.e(3), 0.62, 0.5, 1.12]], { xf: 1.2 }),
    shot('frigg', S.s(4) - 0.4, [[S.s(4) - 0.4, 0.5, 0.5, 1.0], [w(4, 'swear'), 0.5, 0.4, 1.15], [S.e(4), 0.5, 0.42, 1.2]], { xf: 1.2 }),
    shot('cramer', S.s(5) - 0.4, [[S.s(5) - 0.4, 0.5, 0.5, 1.0], [w(5, 'threw'), 0.5, 0.4, 1.2], [w(5, 'laughed'), 0.55, 0.45, 1.25]], { xf: 1.2 }),
    shot('mistletoe', S.s(6) - 0.4, [[S.s(6) - 0.4, 0.5, 0.45, 0.7], [w(6, 'mistletoe'), 0.7, 0.55, 0.97], [S.e(6), 0.75, 0.6, 0.97]], { xf: 1.2 }),
    shot('cramer', S.s(7) - 0.4, [[S.s(7) - 0.4, 0.3, 0.65, 1.25], [w(8, 'guide'), 0.35, 0.6, 1.4], [S.s(9), 0.4, 0.62, 1.42]], { xf: 1.2 }),
    shot('baldr_dead', w(9, 'threw') + 0.2, [[w(9, 'threw') + 0.2, 0.5, 0.5, 1.0], [w(9, 'dead'), 0.45, 0.78, 1.35], [S.e(10), 0.5, 0.55, 1.15]], { xf: 1.0 }),
    shot('pyre', S.s(11) - 0.4, [[S.s(11) - 0.4, 0.5, 0.5, 1.0], [w(11, 'nanna'), 0.3, 0.45, 1.5], [S.e(11), 0.28, 0.45, 1.6]], { xf: 1.4 }),
    shot('pyre', S.s(12) - 0.4, [[S.s(12) - 0.4, 0.3, 0.55, 1.7], [w(12, 'whispered'), 0.25, 0.6, 2.1], [S.e(12), 0.25, 0.6, 2.2]], { xf: 1.2 }),
    shot('hermod', S.s(13) - 0.4, [[S.s(13) - 0.4, 0.4, 0.75, 0.6], [w(14, 'hel'), 0.5, 0.2, 0.85], [S.e(14), 0.5, 0.25, 0.9]], { xf: 1.2 }),
    shot('baldr_dead', S.s(15) - 0.4, [[S.s(15) - 0.4, 0.75, 0.35, 1.3], [S.e(15), 0.3, 0.35, 1.3]], { xf: 1.2 }),
    shot('sprite', S.s(16) - 0.4, [[S.s(16) - 0.4, 0.5, 0.5, 1.0], [w(16, 'thokk'), 0.5, 0.3, 1.8], [S.dur, 0.5, 0.27, 2.3]], { xf: 1.4 }),
  ];
}, {
  over(ctx, S) {
    const w = (i, x, k) => S.w(i, x, k);
    grade(ctx, 'fire', win(S, S.s(11) - 0.4, S.s(13)) * 0.6, S.t);
    darken(ctx, win(S, S.s(16) - 0.3, S.dur + 1, 1.2) * 0.55);
    tags(ctx, S, [['Baldr', 'the brightest god', '巴德尔', 90, 300, w(0, 'balder'), S.e(1)],
      ['Sleipnir', 'Odin’s eight-legged horse', '斯雷普尼尔', 90, 760, w(2, 'sleipnir'), w(2, 'there')],
      ['Frigg', 'Baldr’s mother', '弗丽嘉', 1830, 300, w(4, 'frigg'), S.e(4), 'right'],
      ['Höðr', 'Hodr, Baldr’s blind brother', '霍德尔', 90, 300, w(7, 'hoder'), S.e(8)],
      ['Hermóðr', 'Hermod', '赫尔莫德', 90, 760, w(13, 'hermod'), S.s(14)],
      ['Hel', 'queen of the dead', '赫尔', 1830, 300, w(14, 'hel'), S.e(14), 'right'],
      ['Þökk', 'Thokk', '索克', 1830, 300, w(16, 'thokk'), S.dur, 'right']]);
  },
});

// ================================================================== VIII · Loki bound
SCENES.bound = chapterScene(S => {
  const w = (i, x, k) => S.w(i, x, k);
  return [
    shot('waterfall', 0, [[0, 0.45, 0.35, 1.2], [w(0, 'salmon'), 0.5, 0.5, 1.35], [S.e(1), 0.45, 0.6, 1.5]], { xf: 0.01 }),
    shot('sigyn_eck', S.s(2) - 0.4, [[S.s(2) - 0.4, 0.5, 0.5, 1.0], [S.e(2), 0.42, 0.55, 1.2]], { xf: 1.2 }),
    shot('sigyn_winge', S.s(3) - 0.4, [[S.s(3) - 0.4, 0.5, 0.15, 1.1], [w(3, 'wife'), 0.45, 0.3, 1.15], [w(4, 'venom'), 0.55, 0.7, 1.2], [S.e(4), 0.5, 0.55, 1.0]], { xf: 1.2 }),
    shot('sigyn_eck', S.s(5) - 0.4, [[S.s(5) - 0.4, 0.45, 0.55, 1.1], [S.dur, 0.45, 0.55, 1.0]], { xf: 1.4 }),
  ];
}, {
  pre(ctx, S) {   // the earth shakes while he writhes
    const t0 = S.w(4, 'writhes'), k = sstep(t0, t0 + 0.3, S.t) * (1 - sstep(S.w(4, 'people') - 0.2, S.w(4, 'people') + 0.6, S.t));
    if (k > 0.003) { ctx.translate(14 * k * vnoise(S.t * 17), 10 * k * vnoise(S.t * 19 + 4)); ctx.rotate(0.006 * k * vnoise(S.t * 13 + 8)); }
  },
  over(ctx, S) {
    const w = (i, x, k) => S.w(i, x, k);
    grade(ctx, 'fire', win(S, S.s(2) - 0.4, S.dur + 1) * 0.5, S.t);
    refrain(ctx, win(S, w(5, 'would') - 0.2, S.dur + 1, 0.6));
    tags(ctx, S, [['Sigyn', 'Loki’s wife', '西格恩', 90, 300, w(3, 'sig'), S.e(3)]]);
  },
});
