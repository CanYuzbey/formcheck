// Small shared helpers: language, escaping, dates. No framework.
// Dates are local calendar days as 'YYYY-MM-DD' strings (never toISOString(), which shifts the day at UTC+3).
// Weeks start on Monday. Weekday numbers follow JS getDay(): 0 = Sunday ... 6 = Saturday.

export const $ = (sel, root = document) => root.querySelector(sel);
export const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

// ---------- language (same pattern as demo/index.html: .tr/.en span pairs, CSS hides the other one) ----------
export const LANG = () => document.documentElement.dataset.lang === 'en' ? 'en' : 'tr';
export const L = (tr, en) => LANG() === 'en' ? en : tr;
export const B = (tr, en) => `<span class="tr" lang="tr">${tr}</span><span class="en" lang="en">${en}</span>`;

export function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
// Seeded text is {tr, en}; text a person typed in the app is a plain string (shown as typed, in one language).
export function T(x) {
  if (x == null) return '';
  if (typeof x === 'object') return B(esc(x.tr), esc(x.en));
  return esc(x);
}
export const Tplain = x => x == null ? '' : typeof x === 'object' ? (LANG() === 'en' ? x.en : x.tr) : String(x);
// multi-line typed text: escape, then keep line breaks
export const Tmulti = x => T(x).replace(/\n/g, '<br>');

// ---------- dates ----------
export function dkey(d) {
  const y = d.getFullYear(), m = String(d.getMonth() + 1).padStart(2, '0'), day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}
export function parseKey(k) { const [y, m, d] = k.split('-').map(Number); return new Date(y, m - 1, d); }
export const todayKey = () => dkey(new Date());
export function addDays(k, n) { const d = parseKey(k); d.setDate(d.getDate() + n); return dkey(d); }
export function daysBetween(a, b) { return Math.round((parseKey(b) - parseKey(a)) / 86400000); }
export function weekday(k) { return parseKey(k).getDay(); }
export function mondayOf(k) { const wd = weekday(k); return addDays(k, wd === 0 ? -6 : 1 - wd); }
export function rangeKeys(from, to) { const out = []; for (let k = from; k <= to; k = addDays(k, 1)) out.push(k); return out; }

const DOW = { tr: ['Paz', 'Pzt', 'Sal', 'Çar', 'Per', 'Cum', 'Cmt'], en: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'] };
const DOW_LONG = { tr: ['Pazar', 'Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi'], en: ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'] };
const MON = { tr: ['Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz', 'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas', 'Ara'], en: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'] };
export const MON_FIRST = [1, 2, 3, 4, 5, 6, 0];   // display order of weekdays
export const dowShort = wd => B(DOW.tr[wd], DOW.en[wd]);
export const dowLong = wd => B(DOW_LONG.tr[wd], DOW_LONG.en[wd]);
export function fmtDate(k, withDow = false) {
  if (!k) return '—';
  const d = parseKey(k.slice(0, 10));
  const tr = `${d.getDate()} ${MON.tr[d.getMonth()]}`, en = `${d.getDate()} ${MON.en[d.getMonth()]}`;
  return withDow ? B(`${DOW.tr[d.getDay()]} ${tr}`, `${DOW.en[d.getDay()]} ${en}`) : B(tr, en);
}
export function fmtDateYear(k) {
  if (!k) return '—';
  const d = parseKey(k.slice(0, 10));
  return B(`${d.getDate()} ${MON.tr[d.getMonth()]} ${d.getFullYear()}`, `${d.getDate()} ${MON.en[d.getMonth()]} ${d.getFullYear()}`);
}
// timestamps are stored as local 'YYYY-MM-DDTHH:MM'
export function nowStamp() { const d = new Date(); return `${dkey(d)}T${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`; }
export function fmtStamp(s) {
  if (!s) return '—';
  const k = s.slice(0, 10), t = s.slice(11, 16);
  const rel = relDay(k);
  return `${rel || fmtDate(k)}${t ? ' ' + t : ''}`;
}
export function relDay(k) {
  const n = daysBetween(k, todayKey());
  if (n === 0) return B('bugün', 'today');
  if (n === 1) return B('dün', 'yesterday');
  if (n === -1) return B('yarın', 'tomorrow');
  return '';
}
export function inDays(k) {
  const n = daysBetween(todayKey(), k);
  if (n === 0) return B('bugün', 'today');
  if (n === 1) return B('yarın', 'tomorrow');
  if (n > 1) return B(`${n} gün sonra`, `in ${n} days`);
  return B(`${-n} gün önce`, `${-n} days ago`);
}

export function uid(prefix) { return prefix + Math.random().toString(36).slice(2, 9); }

// deterministic PRNG for the mock data (mulberry32)
export function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
