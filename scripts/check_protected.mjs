// Prove the five protected demo functions are byte-identical to a baseline (default: main).
//   node scripts/check_protected.mjs                         baseline = `git show main:demo/index.html`
//   node scripts/check_protected.mjs <baseline.html> [<current.html>]
// Protected (tests/test_js_parity.py checks them against Python): frameSignals, countSignal, ruleScore, newState, step.
// Also compares the helpers they call (angleAt, angleToVertical, sub, norm, mid, nanmean, fmin, fmax, SMOOTH_MS line).
// Exit 0 = identical, 1 = any difference. Run before every commit on a redesign branch.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [baseArg, curArg] = process.argv.slice(2);
const base = baseArg ? fs.readFileSync(baseArg, 'utf8') : execFileSync('git', ['show', 'main:demo/index.html'], { cwd: root, encoding: 'utf8' });
const cur = fs.readFileSync(curArg || path.join(root, 'demo', 'index.html'), 'utf8');

function extractFunction(src, name) {
  const m = new RegExp(`function\\s+${name}\\s*\\(`).exec(src);
  if (!m) return null;
  let i = src.indexOf('{', src.indexOf(')', m.index)); let depth = 0;
  for (let j = i; j < src.length; j++) {
    if (src[j] === '{') depth++;
    else if (src[j] === '}' && --depth === 0) return src.slice(m.index, j + 1);
  }
  return null;
}
function extractConst(src, name) {
  const m = new RegExp(`^\\s*const\\s+${name}\\s*=.*$`, 'm').exec(src);
  return m ? m[0].trim() : null;
}
const sha = (s) => s === null ? 'MISSING' : crypto.createHash('sha256').update(s).digest('hex').slice(0, 16);

const PROTECTED = ['frameSignals', 'countSignal', 'ruleScore', 'newState', 'step'];
const HELPER_FUNCS = ['angleAt', 'angleToVertical'];
const HELPER_CONSTS = ['sub', 'norm', 'mid', 'nanmean', 'fmin', 'fmax', 'SMOOTH_MS'];
let bad = 0;
const row = (kind, name, a, b) => {
  const ok = a !== null && a === b;
  if (!ok) bad++;
  console.log(`${ok ? 'same' : 'DIFF'}  ${kind.padEnd(9)} ${name.padEnd(16)} main ${sha(a)}  now ${sha(b)}  ${b === null ? '' : b.length + ' bytes'}`);
};
for (const n of PROTECTED) row('protected', n, extractFunction(base, n), extractFunction(cur, n));
for (const n of HELPER_FUNCS) row('helper', n, extractFunction(base, n), extractFunction(cur, n));
for (const n of HELPER_CONSTS) row('helper', n, extractConst(base, n), extractConst(cur, n));
console.log(bad ? `FAIL: ${bad} difference(s)` : 'OK: all five protected functions and their helpers are byte-identical to the baseline');
process.exit(bad ? 1 : 0);
