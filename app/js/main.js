// Router and shell. Hash routes:
//   #/pt                               physiotherapist: patient list
//   #/pt/patient/:pid[/:tab]           patient page (tabs: overview, programme, progress, sessions, messages, notes)
//   #/pt/patient/:pid/session/:sid     review one session
//   #/pt/patient/:pid/assign[/:mode/:aid]   assign new / change / replace
//   #/pt/library[/:ex]                 exercise pages the patient reads (edit)
//   #/me/:pid[/:page[/:arg]]           patient (pages: today, programme, feedback, messages, exercises, ex, record, session)
import { $, $$, LANG, esc } from './util.js';
import { initStore, subscribe, state, resetDemo, patient } from './store.js';
import { go, toast, setRerender } from './ui.js';
import * as physio from './physio.js';
import * as patientView from './patient.js';
import { clearFlows } from './record.js';

const view = $('#view');
let lastHash = null;

export function parse(hash = location.hash) {
  const parts = hash.replace(/^#\/?/, '').split('/').filter(Boolean).map(decodeURIComponent);
  const role = parts[0] === 'me' ? 'me' : 'pt';
  return { role, parts };
}

function lastPid() { const p = sessionStorage.getItem('formcheck.care.as'); return p && patient(p) ? p : state().patients[0].id; }

function render(source = 'local') {
  const route = parse();
  // role switch + patient selector in the header
  for (const b of $$('#roleSwitch button')) b.setAttribute('aria-pressed', String(b.dataset.role === route.role));
  document.body.dataset.role = route.role;
  const sel = $('#asPatient');
  sel.innerHTML = state().patients.map(p => `<option value="${p.id}">${esc(p.name)}</option>`).join('');
  $('#asWrap').hidden = route.role !== 'me';
  if (route.role === 'me') {
    if (!route.parts[1] || !patient(route.parts[1])) { location.replace('#/me/' + lastPid() + '/today'); return; }
    sessionStorage.setItem('formcheck.care.as', route.parts[1]);
    sel.value = route.parts[1];
  } else if (route.parts[1] === 'patient' && patient(route.parts[2])) {
    sessionStorage.setItem('formcheck.care.as', route.parts[2]);
  }
  // keep what the user is typing when another tab changes the data
  const keep = {};
  if (source === 'remote') for (const el of $$('input[id], textarea[id], select[id]', view)) keep[el.id] = el.type === 'checkbox' ? el.checked : el.value;
  const sameRoute = lastHash === location.hash; const y = window.scrollY;
  const out = route.role === 'me' ? patientView.render(route.parts.slice(1)) : physio.render(route.parts.slice(1));
  view.innerHTML = out.html;
  out.bind?.(view);
  for (const t of $$('.tabs', view)) { const a = $('.is-active', t); if (a) t.scrollLeft = a.offsetLeft - t.offsetLeft - 16; }
  for (const [id, v] of Object.entries(keep)) { const el = document.getElementById(id); if (el && view.contains(el)) { if (el.type === 'checkbox') el.checked = v; else if (el.type !== 'file') el.value = v; } }
  if (sameRoute) window.scrollTo(0, y); else { window.scrollTo(0, 0); }
  lastHash = location.hash;
  document.title = (route.role === 'me' ? 'FormCheck Care · ' + (LANG() === 'en' ? 'Patient' : 'Hasta') : 'FormCheck Care · ' + (LANG() === 'en' ? 'Physiotherapist' : 'Fizyoterapist')) + ' (simulation)';
}

// one click switches role; stays on the same patient
$('#roleSwitch').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  const route = parse(); if (b.dataset.role === route.role) return;
  if (b.dataset.role === 'me') {
    const pid = route.parts[1] === 'patient' && patient(route.parts[2]) ? route.parts[2] : lastPid();
    go('#/me/' + pid + '/today');
  } else {
    const pid = route.parts[1];
    go(pid && patient(pid) ? '#/pt/patient/' + pid : '#/pt');
  }
});
$('#asPatient').addEventListener('change', e => { const r = parse(); go('#/me/' + e.target.value + '/' + (r.parts[2] && !['record', 'session', 'ex'].includes(r.parts[2]) ? r.parts[2] : 'today')); });
// demo menu: the "Simulation · mock data" tag opens the full notice, the patient picker and reset
const menu = $('#demoMenu'), tag = $('#simTag');
function setMenu(open) { menu.hidden = !open; tag.setAttribute('aria-expanded', String(open)); }
tag.addEventListener('click', e => { e.stopPropagation(); setMenu(menu.hidden); });
document.addEventListener('click', e => { if (!menu.hidden && !menu.contains(e.target) && e.target !== tag) setMenu(false); });
window.addEventListener('hashchange', () => setMenu(false));
$('#btnReset').addEventListener('click', () => {
  if (!confirm(LANG() === 'en' ? 'Reset all demo data? Everything you added in this browser is replaced by the original mock data.' : 'Tüm demo verisi sıfırlansın mı? Bu tarayıcıda eklediğiniz her şey ilk sahte veriyle değiştirilir.')) return;
  setMenu(false); clearFlows(); resetDemo(); toast(LANG() === 'en' ? 'Demo data reset.' : 'Demo verisi sıfırlandı.');
});

// language switch (same behaviour as the demo: saved, mirrored in ?lang, no reload)
function setLang(l, save) {
  const d = document.documentElement; d.dataset.lang = l; d.lang = l;
  for (const b of $$('.lang button')) b.setAttribute('aria-pressed', String(b.dataset.lang === l));
  if (save) {
    try { localStorage.setItem('formcheck.lang', l); } catch (e) {}
    try { const u = new URL(location.href); u.searchParams.set('lang', l); history.replaceState(null, '', u); } catch (e) {}
    render();
  }
}
for (const b of $$('.lang button')) b.onclick = () => setLang(b.dataset.lang, true);
setLang(LANG(), false);


initStore().then(() => {
  setRerender(render);
  subscribe(render);
  window.addEventListener('hashchange', () => render());
  if (!location.hash || location.hash === '#/' ) location.replace('#/pt');
  render();
}).catch(err => {
  view.innerHTML = `<div class="panel"><p><b>Could not load ../demo/config.json.</b> Serve the repository root with a static server (for example <code>python -m http.server</code>) and open <code>/app/</code>.</p><pre>${esc(err.message)}</pre></div>`;
  console.error(err);
});
