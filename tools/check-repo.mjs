// Checks the repository against the rules in AGENTS.md that a script can verify.
// Usage (from anywhere):  node tools/check-repo.mjs [--covers]      or  npm run check
//   --covers  also fail when a finished film's out/cover.jpg or out/cover-vertical.jpg is missing locally
//             (covers are kept out of Git, so a fresh clone has none; without the flag that is a warning).
// Exit code 0 means no errors. Warnings never fail the check.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const requireCovers = process.argv.includes('--covers');
const errors = [], warnings = [];
const err = m => errors.push(m), warn = m => warnings.push(m);
const read = f => fs.readFileSync(path.join(root, f), 'utf8');
const exists = f => fs.existsSync(path.join(root, f));

// ---------- the film table ----------
const STATUSES = ['Not started', 'In progress', 'Finished'];
// What a film was made from: "Code only", or "Code + " some of these in this order. The README explains them.
const INPUTS = ['pictures', 'footage', 'recordings', 'sampled instruments', 'generated images'];
const ORIGINS = ['Requested', 'Recommended'];   // Uio asked for the film, or an AI model had the idea
const NEW_RULES_FROM = 93;    // films from this number on also state their input and origin in their own README
const NAME_RULE_FROM = 109;   // films from this number on spell the spoken name Uio as letters; older ones keep the voice they have
const TWO_COVERS = no => (no < 45 && no !== 22 && no !== 23) || no === 78;   // these films still have the first two covers only; all others have four
const MONTH = /^20\d\d-(0[1-9]|1[0-2])$/;
const COVERS = [['out/cover.jpg', 1920, 1080], ['out/cover-vertical.jpg', 1080, 1920], ['out/cover-4x3.jpg', 1440, 1080], ['out/cover-3x4.jpg', 1080, 1440]];
const inputsOf = text => text === 'Code only' ? [] : text?.startsWith('Code + ') ? text.slice(7).split(' + ') : null;
const validInput = text => {
  const used = inputsOf(text);
  return !!used && used.join() === INPUTS.filter(i => used.includes(i)).join();
};
// The rows of the first table under a heading, each as { column name in lower case: cell }.
function table(file, heading) {
  const lines = read(file).split('\n');
  const start = lines.findIndex(l => l.trim() === heading);
  if (start < 0) { err(`${file}: no "${heading}" section`); return []; }
  const rows = [];
  let header = null;
  for (const line of lines.slice(start + 1)) {
    if (/^#{1,3} /.test(line) && rows.length) break;
    if (!line.startsWith('|')) { if (header && rows.length) break; continue; }
    const cells = line.split('|').slice(1, -1).map(c => c.trim());
    if (!header) { header = cells.map(c => c.toLowerCase()); continue; }
    if (/^-+$/.test(cells[0].replace(/:/g, ''))) continue;
    rows.push(Object.fromEntries(header.map((name, i) => [name, cells[i]])));
  }
  return rows;
}
const films = table('README.md', '## The films').map(r => ({
  no: Number(r['no.']), category: r.category, input: r.input, origin: r.origin, status: r.status,
  folder: (r.folder || '').match(/`([^`]+)`/)?.[1], title: (r.film || '').match(/\*\*(.+?)\*\*/)?.[1],
  tool: r['coding tool'], model: r['model and version'],
}));
if (!films.length) err('README.md: the film table is empty');
films.forEach((r, i) => {
  if (r.no !== i + 1) err(`README.md: row ${i + 1} is numbered ${r.no}; numbers must run 1, 2, 3 ... without gaps`);
  if (!r.folder) err(`README.md: row ${r.no} has no \`folder\` in its Folder column`);
  else if (!MONTH.test(r.folder.split('/')[0]) || r.folder.split('/').length !== 2) err(`README.md: row ${r.no} has folder ${r.folder}; write it with its month, such as 2026-12/<topic>-video`);
  if (!r.category) err(`README.md: row ${r.no} has no category`);
  if (!validInput(r.input)) err(`README.md: row ${r.no} has input "${r.input ?? ''}" (use "Code only", or "Code + " with any of ${INPUTS.join(', ')}, in this order and joined by " + ")`);
  if (!ORIGINS.includes(r.origin)) err(`README.md: row ${r.no} has origin "${r.origin ?? ''}" (use ${ORIGINS.join(' or ')})`);
  if (!STATUSES.includes(r.status)) err(`README.md: row ${r.no} has status "${r.status}" (use ${STATUSES.join(', ')})`);
});

// ---------- the "By model" table: counted again from the film table ----------
const COUNTED = ['films', 'code only', ...INPUTS];
const models = new Map();
for (const r of films) {
  if (r.status !== 'Finished' || !validInput(r.input)) continue;
  if (!models.has(r.model)) models.set(r.model, { model: r.model, 'coding tool': r.tool, ...Object.fromEntries(COUNTED.map(c => [c, 0])) });
  const m = models.get(r.model), used = inputsOf(r.input);
  for (const c of ['films', ...(used.length ? used : ['code only'])]) m[c]++;
}
const asRow = m => `| ${['model', 'coding tool', ...COUNTED].map(c => m[c]).join(' | ')} |`;
const byModel = table('README.md', '## By model');
if (films.every(r => validInput(r.input))) for (const m of models.values()) {   // a wrong label is reported above and would spoil the counts
  const row = byModel.find(b => b.model === m.model);
  if (!row || asRow(row) !== asRow(m)) err(`README.md: the "By model" row for ${m.model} should be: ${asRow(m)}`);
}
for (const b of byModel) if (!models.has(b.model)) err(`README.md: "By model" lists ${b.model}, which has no finished film in the film table`);

// ---------- film folders ----------
const listed = new Set(films.map(r => r.folder));
const IGNORE = new Set(['node_modules', 'docs', 'tools', 'music', 'papers', 'test']);
const subfolders = dir => fs.readdirSync(path.join(root, dir), { withFileTypes: true })
  .filter(d => d.isDirectory() && !d.name.startsWith('.') && !IGNORE.has(d.name)).map(d => d.name);
const dirs = [];                                             // every film folder, as month/film
for (const d of subfolders('.')) {
  if (MONTH.test(d)) dirs.push(...subfolders(d).map(f => `${d}/${f}`));
  else err(`${d}/ belongs in the folder of its month, such as 2026-12/${d}/ (or add it to IGNORE in tools/check-repo.mjs)`);
}
for (const d of dirs) if (!listed.has(d)) err(`${d}/ is not in the film table`);

const readmeText = read('README.md');
const REQUIRED = ['README.md', 'CREDITS.md', 'build.ps1', 'build.sh', 'clean.ps1', 'clean.sh'];
for (const r of films) {
  if (!r.folder) continue;
  if (!exists(r.folder)) { err(`film ${r.no}: folder ${r.folder}/ does not exist`); continue; }
  if (r.status === 'Not started') continue;
  if (!/-video$/.test(r.folder) && r.no >= 16) warn(`${r.folder}/: new film folders are named <topic>-video`);
  for (const f of REQUIRED) if (!exists(`${r.folder}/${f}`)) err(`${r.folder}/${f} is missing`);
  if (exists(`${r.folder}/README.md`)) checkGoal(`${r.folder}/README.md`, r);
  // The root README has the table row and a short summary under a heading with the film's title.
  if (!r.title) err(`README.md: row ${r.no} has no **title** in its Film column`);
  else if (!readmeText.split('\n').some(l => l.startsWith('### ') && l.slice(4).split(' · ')[0].trim() === r.title))
    err(`README.md: no "### ${r.title}" summary for ${r.folder}`);
  checkPlaces(r.folder);
  if (r.status === 'Finished') checkCovers(r.folder, r.no);
}

// Covers belong in out/ and subtitle files in out/subtitles/.
function checkPlaces(folder) {
  const names = dir => exists(dir) ? fs.readdirSync(path.join(root, dir)) : [];
  for (const f of names(folder)) if (/^cover.*\.jpe?g$/i.test(f)) err(`${folder}/${f} belongs in ${folder}/out/`);
  for (const dir of [folder, `${folder}/out`]) for (const f of names(dir)) if (/\.(srt|vtt|ass)$/i.test(f)) err(`${dir}/${f} belongs in ${folder}/out/subtitles/`);
}

// Each film README says what the film is for, so that a rebuild keeps its purpose, voice and languages.
function checkGoal(file, film) {
  const lines = read(file).split(/\r?\n/);
  const start = lines.findIndex(l => /^## Goal\s*$/.test(l));
  if (start < 0) { err(`${file}: no "## Goal" section`); return; }
  const rest = lines.slice(start + 1);
  const end = rest.findIndex(l => /^#{1,2} /.test(l));
  const body = end < 0 ? rest : rest.slice(0, end);
  if (!body.some(l => /^[^\s\-#]/.test(l))) err(`${file}: the Goal section does not state a goal`);
  for (const name of ['Narration', 'Subtitles'])
    if (!body.some(l => l.startsWith(`- **${name}:** `) && l.trim().length > name.length + 8)) err(`${file}: the Goal section has no "- **${name}:**" line`);
  if (film.no < NEW_RULES_FROM) return;
  for (const [name, value] of [['Input', film.input], ['Origin', film.origin]]) {
    const start = `- **${name}:** `, said = body.find(l => l.startsWith(start))?.slice(start.length).trim();
    if (!said) err(`${file}: the Goal section has no "- **${name}:**" line`);
    else if (said !== value && !said.startsWith(`${value} (`)) err(`${file}: the ${name} line says "${said}", the film table says "${value}"`);
  }
}

// ---------- npm workspaces ----------
const pkg = JSON.parse(read('package.json'));
const ws = new Set(pkg.workspaces || []);
for (const w of ws) if (!exists(`${w}/package.json`)) err(`package.json: workspace ${w} has no package.json`);
for (const d of dirs) if (exists(`${d}/package.json`) && !ws.has(d)) err(`package.json: ${d} has a package.json but is not in "workspaces"`);

// ---------- covers: 16:9 and 9:16, and, except in the older films of TWO_COVERS, 4:3 and 3:4, baseline/progressive JPEG with 4:4:4 chroma ----------
function jpegInfo(file) {
  const b = fs.readFileSync(file);
  if (b[0] !== 0xff || b[1] !== 0xd8) return null;
  for (let i = 2; i + 9 < b.length;) {
    if (b[i] !== 0xff) { i++; continue; }
    const m = b[i + 1];
    if (m === 0xd8 || m === 0x01 || (m >= 0xd0 && m <= 0xd7) || m === 0xff) { i += m === 0xff ? 1 : 2; continue; }
    const len = b.readUInt16BE(i + 2);
    if ((m >= 0xc0 && m <= 0xcf) && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) {
      const h = b.readUInt16BE(i + 5), w = b.readUInt16BE(i + 7), n = b[i + 9];
      const factors = [];
      for (let c = 0; c < n; c++) factors.push(b[i + 11 + c * 3]);
      return { w, h, subsampled: new Set(factors).size > 1 };
    }
    i += 2 + len;
  }
  return null;
}
function checkCovers(folder, no) {
  for (const [i, [name, w, h]] of COVERS.entries()) {
    const f = path.join(root, folder, name);
    if (!fs.existsSync(f)) { if (i < 2 || !TWO_COVERS(no)) (requireCovers ? err : warn)(`${folder}/${name} is missing (covers are built locally)`); continue; }
    const info = jpegInfo(f);
    if (!info) { err(`${folder}/${name} is not a readable JPEG`); continue; }
    if (info.w !== w || info.h !== h) err(`${folder}/${name} is ${info.w}x${info.h}, expected ${w}x${h}`);
    if (info.subsampled) err(`${folder}/${name} uses chroma subsampling; save it as 4:4:4`);
  }
}

// ---------- tracked files: no binaries, no personal paths or e-mail addresses ----------
const tracked = execFileSync('git', ['ls-files', '-z'], { cwd: root, encoding: 'utf8' }).split('\0').filter(Boolean);
const MEDIA = /\.(mp4|mov|mkv|webm|m4a|mp3|wav|flac|ogg|png|jpe?g|gif|webp|tiff?|zip|7z)$/i;
const PERSONAL = [
  [/\b[A-Za-z]:[\\/]+Users[\\/]+(?!Public\b)[^\\/\s'"`]+/, 'a local user path'],
  [/(?<![\w.])\/(?:Users|home)\/(?!runner\b|user\b|you\b|<)[a-z][\w.-]+\//, 'a local user path'],
  [/[\w.+-]+@[\w-]+\.(?:com|net|org|cn|io|me|edu)\b/i, 'an e-mail address'],
];
const ALLOWED_MAIL = /noreply@|no-reply@|@example\.|@users\.noreply\./i;
// Uio is said as three English letters. This respelling makes the I an E, and it was once copied from film to film.
const WRONG_NAME = /\byoo[-\s]?ee[-\s]?oh\b/i;
const newFolders = films.filter(r => r.folder && r.no >= NAME_RULE_FROM).map(r => `${r.folder}/`);
for (const f of tracked) {
  if (MEDIA.test(f)) { err(`${f}: media files stay out of Git`); continue; }
  const full = path.join(root, f);
  if (!fs.existsSync(full) || fs.statSync(full).size > 2_000_000) continue;
  const text = fs.readFileSync(full, 'utf8');
  if (text.includes('\0')) continue;
  if (newFolders.some(d => f.startsWith(d)) && WRONG_NAME.test(text)) err(`${f}: says the name Uio with an E; spell it for the voice as AGENTS.md describes`);
  for (const [re, what] of PERSONAL) {
    const g = new RegExp(re.source, re.flags.includes('g') ? re.flags : re.flags + 'g');
    for (const m of text.matchAll(g)) {
      if (what === 'an e-mail address' && ALLOWED_MAIL.test(m[0])) continue;
      const line = text.slice(0, m.index).split('\n').length;
      err(`${f}:${line}: contains ${what}`);
      break;
    }
  }
  // Windows PowerShell 5.1 misreads non-ASCII text in a .ps1 saved without a BOM.
  if (f.endsWith('.ps1') && /[^\x00-\x7f]/.test(text) && !text.startsWith('﻿')) err(`${f}: non-ASCII text in a .ps1 without a BOM`);
}

// ---------- report ----------
for (const w of warnings) console.log(`warning: ${w}`);
for (const e of errors) console.log(`error:   ${e}`);
console.log(`${films.length} films checked: ${errors.length} error(s), ${warnings.length} warning(s)`);
process.exit(errors.length ? 1 : 0);
