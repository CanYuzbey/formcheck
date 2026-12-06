// JS side of the Python/JS parity check (tests/test_js_parity.py drives it).
// Loads frameSignals, countSignal, ruleScore, newState, step (and the small geometry helpers they call) from the
// LIVE demo/index.html by extracting their source text, so the check always tests the code the browser runs.
// Usage: node scripts/js_parity.mjs <input.json> <output.json>
//   input: { joints: [{name: [x, y] | null}, ...] (per frame, pixel coords), sequences: {name: [frame indices]},
//            exercises: [1..6], side: 'r' }
//   output: { signals: [{...}], runs: {seq: {ex: {count, reps: [{frames, scores: {ex: score}}]}}} }
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const html = fs.readFileSync(path.join(root, 'demo', 'index.html'), 'utf8');
const CFG = JSON.parse(fs.readFileSync(path.join(root, 'demo', 'config.json'), 'utf8'));

function extractFunction(src, name) {
  const m = new RegExp(`function\\s+${name}\\s*\\(`).exec(src);
  if (!m) throw new Error(`function ${name} not found in demo/index.html`);
  let i = src.indexOf('{', src.indexOf(')', m.index)); let depth = 0;
  for (let j = i; j < src.length; j++) {
    if (src[j] === '{') depth++;
    else if (src[j] === '}' && --depth === 0) return src.slice(m.index, j + 1);
  }
  throw new Error(`unbalanced braces in ${name}`);
}
function extractConst(src, name) {
  const m = new RegExp(`^\\s*const\\s+${name}\\s*=.*$`, 'm').exec(src);
  if (!m) throw new Error(`const ${name} not found in demo/index.html`);
  return m[0].trim();
}

const HELPERS = ['sub', 'norm', 'mid', 'nanmean', 'fmin', 'fmax', 'SMOOTH_MS'];  // SMOOTH_MS line also defines MIN_PERIOD_MS
const FUNCS = ['angleAt', 'angleToVertical', 'frameSignals', 'countSignal', 'ruleScore', 'newState', 'step'];
const code = [...HELPERS.map(n => extractConst(html, n)), ...FUNCS.map(n => extractFunction(html, n))].join('\n');

const [inPath, outPath] = process.argv.slice(2);
const inp = JSON.parse(fs.readFileSync(inPath, 'utf8'));
const SIDE = inp.side || 'r';

const ctx = { CFG, state: null, Math, Number, Object };
vm.createContext(ctx);
// harness globals the demo provides: curSide() and finishRep() (the UI part of finishRep is replaced by a record)
vm.runInContext(code + `
var curSide = () => ${JSON.stringify(SIDE)};
var __EXS = ${JSON.stringify(inp.exercises)};
function finishRep(ex){
  const scores = {}; for (const e of __EXS) scores[e] = ruleScore(e, state.frames, curSide());
  return { n: state.count, frames: state.frames.map(f => f.__i), scores };
}
var __api = { frameSignals, countSignal, ruleScore, newState, step,
  setState: s => { state = s; }, getState: () => state };`, ctx, { filename: 'demo-extract.js' });
const api = ctx.__api;

const toJ = j => { const o = {}; for (const [k, v] of Object.entries(j)) o[k] = v === null ? [NaN, NaN] : v.map(c => c === null ? NaN : c); return o; };
const S = inp.joints.map((j, i) => { const s = api.frameSignals(toJ(j)); Object.defineProperty(s, '__i', { value: i, enumerable: false }); return s; });

const runs = {};
for (const [seq, idx] of Object.entries(inp.sequences)) {
  runs[seq] = {};
  for (const ex of inp.exercises) {
    api.setState(api.newState()); const reps = [];
    // counter timestamp = position in the sequence x 1000 / 30 (media time of the frame at 30 fps), as in the demo
    idx.forEach((i, pos) => { const r = api.step(ex, S[i], NaN, pos * 1000 / 30); if (r) reps.push({ frames: r.frames, scores: r.scores }); });
    runs[seq][ex] = { count: api.getState().count, reps };
  }
}
const num = v => (Number.isFinite(v) ? v : null);
const signals = S.map(s => Object.fromEntries(Object.entries(s).map(([k, v]) => [k, num(v)])));
const fix = r => JSON.parse(JSON.stringify(r, (k, v) => (typeof v === 'number' && !Number.isFinite(v) ? null : v)));
fs.writeFileSync(outPath, JSON.stringify({ signals, runs: fix(runs), extracted: [...HELPERS, ...FUNCS] }));
