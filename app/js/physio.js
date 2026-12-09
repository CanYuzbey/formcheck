// Physiotherapist view: patient list, patient page (tabs), session review, assign / change / replace, exercise pages.
import { $, $$, B, L, T, Tplain, Tmulti, esc, fmtDate, fmtDateYear, fmtStamp, inDays, todayKey, addDays, daysBetween, nowStamp, uid, MON_FIRST, dowShort, parseKey } from './util.js';
import { state, update, cfg, ex, exIds, isValidated, patient, assignment, session, sessionsOf, assignmentsOf, messagesOf, exInfo,
  isCurrent, isFuture, occurrences, adherence, weeklyAdherence, repSummary, patientSummary, addAssignment, replaceAssignment, stopAssignment, addMessage } from './store.js';
import { icon, go, toast, exName, valBadge, daysText, doseText, assignmentLine, sessionSummary, repTable, sourceNote, videoBox, painText, diffText, patientReport, dangerBox, barChart, lineChart } from './ui.js';

const age = p => new Date().getFullYear() - p.birthYear;
const P = pid => '#/pt/patient/' + pid;

function nav(active) {
  const S = state();
  const unread = S.messages.filter(m => m.from === 'patient' && !m.readByPhysio).length;
  return `<nav class="rail" aria-label="${L('Fizyoterapist menüsü', 'Physiotherapist menu')}">
    <a href="#/pt" class="rail__link ${active === 'list' ? 'is-active' : ''}">${icon('list')}<span>${B('Hastalarım', 'My patients')}</span>${unread ? `<span class="tab__badge" title="${L('okunmamış mesaj', 'unread messages')}">${unread}</span>` : ''}</a>
    <a href="#/pt/library" class="rail__link ${active === 'library' ? 'is-active' : ''}">${icon('results')}<span>${B('Egzersiz sayfaları', 'Exercise pages')}</span></a>
    <span class="rail__me"><span class="avatar">${esc(S.physio.name.replace(/^Fzt\.\s*/, '').split(' ').map(w => w[0]).join(''))}</span><span>${esc(S.physio.name)}<br><span class="muted">${T(S.physio.clinic)}</span></span></span>
  </nav>`;
}

export function render(parts) {
  if (parts[0] === 'library') return library(parts[1]);
  if (parts[0] === 'patient' && patient(parts[1])) {
    if (parts[2] === 'session' && session(parts[3])) return review(parts[1], parts[3]);
    if (parts[2] === 'assign') return assign(parts[1], parts[3] || 'new', parts[4]);
    return patientPage(parts[1], parts[2] || 'overview');
  }
  return list();
}

// =====================================================================================================================
// Patient list: enough at a glance to decide whom to open first
// =====================================================================================================================
let listSort = 'attention';
function list() {
  const S = state();
  let rows = S.patients.map(p => patientSummary(p.id));
  // redesign: an open danger flag always comes first, then high pain, then unread messages; the score breaks ties
  const tier = r => r.openFlags ? 3 : r.highPain ? 2 : r.unread ? 1 : 0;
  if (listSort === 'attention') rows.sort((a, b) => tier(b) - tier(a) || b.attention - a.attention);
  else if (listSort === 'appt') rows.sort((a, b) => a.p.nextAppt.localeCompare(b.p.nextAppt));
  else rows.sort((a, b) => a.p.name.localeCompare(b.p.name, 'tr'));
  const why = (n, cls, tr, en) => n ? `<span class="why ${cls}">${cls === 'why--flag' ? icon('flag') : ''}${n} ${B(tr, en)}</span>` : '';
  const row = r => {
    const p = r.p;
    const adh = r.adh.pct == null ? '—' : `${r.adh.pct}% <span class="muted">(${r.adh.done}/${r.adh.due})</span>`;
    const lastS = r.lastSession ? `${fmtStamp(r.lastSession.at)} · ${exName(r.lastSession.ex)}` : B('henüz yok', 'none yet');
    const reasons = [
      why(r.openFlags, 'why--flag', 'açık tehlike işareti', 'open danger flag' + (r.openFlags > 1 ? 's' : '')),
      why(r.highPain, 'why--strong', 'seansta ağrı ≥ 6 (7 gün)', 'session' + (r.highPain > 1 ? 's' : '') + ' with pain ≥ 6 (7 days)'),
      why(r.unread, 'why--strong', 'okunmamış mesaj', 'unread message' + (r.unread > 1 ? 's' : '')),
      why(r.unreviewed, '', 'incelenmemiş seans', 'unreviewed session' + (r.unreviewed > 1 ? 's' : '')),
      why(r.ruleFlagsUnreviewed, '', 'kural uyarısı (incelenmemiş)', 'rule-flagged rep' + (r.ruleFlagsUnreviewed > 1 ? 's' : '') + ' unreviewed'),
      why(r.missed7, '', 'kaçırılan seans (7 gün)', 'missed (7 days)')].join('');
    return `<li><a class="prow ${r.openFlags ? 'has-flag' : ''}" href="${P(p.id)}">
      <span class="prow__who"><b class="prow__name">${esc(p.name)}</b><span class="muted">${age(p)} · ${T(p.sex)} · ${T(p.condition)}</span></span>
      <span class="prow__why">${reasons || `<span class="why why--clear">${icon('check')}${B('bekleyen bir şey yok', 'nothing waiting')}</span>`}</span>
      <dl class="prow__facts">
        <div><dt>${B('Uyum, 14 gün', 'Adherence, 14 days')}</dt><dd>${adh}</dd></div>
        <div><dt>${B('Son ağrı', 'Last pain')}</dt><dd>${r.lastPain ? painText(r.lastPain.pain) : '—'}</dd></div>
        <div><dt>${B('Sonraki randevu', 'Next appointment')}</dt><dd>${fmtDate(p.nextAppt, true)} ${p.nextAppt.slice(11, 16)} <span class="muted">(${inDays(p.nextAppt.slice(0, 10))})</span></dd></div>
        <div><dt>${B('Son seans', 'Last session')}</dt><dd>${lastS}</dd></div>
      </dl>${icon('next')}</a></li>`;
  };
  let body;
  if (listSort === 'attention') {
    const first = rows.filter(r => r.openFlags || r.highPain || r.unread);
    const waiting = rows.filter(r => !first.includes(r) && (r.unreviewed || r.missed7 || r.ruleFlagsUnreviewed));
    const clear = rows.filter(r => !first.includes(r) && !waiting.includes(r));
    const group = (items, tr, en, sub) => items.length ? `<section class="pgroup"><h2 class="pgroup__h">${B(tr, en)} <span class="count">${items.length}</span></h2>${sub ? `<p class="muted small">${sub}</p>` : ''}<ul class="prows">${items.map(row).join('')}</ul></section>` : '';
    body = group(first, 'Önce bunlar', 'Look at these first', B('Açık tehlike işareti, yüksek ağrı ya da okunmamış mesaj.', 'Open danger flag, high pain or an unread message.'))
      + group(waiting, 'İnceleme bekleyen', 'Waiting for review', B('İncelenmemiş seans ya da kaçırılan seans.', 'Unreviewed or missed sessions.'))
      + group(clear, 'Bekleyen bir şey yok', 'Nothing waiting', '');
  } else body = `<ul class="prows">${rows.map(row).join('')}</ul>`;
  return { html: `${nav('list')}
    <div class="pagehead"><h1>${B('Hastalarım', 'My patients')}</h1>
      <label class="inline sortsel">${B('Sırala', 'Sort')} <select id="listSort">
        <option value="attention">${L('Önce ilgilenilmesi gereken', 'Needs attention first')}</option>
        <option value="appt">${L('Sonraki randevu', 'Next appointment')}</option>
        <option value="name">${L('Ad', 'Name')}</option></select></label></div>
    ${body}
    <p class="muted small">${B('"Önce ilgilenilmesi gereken" sırası: önce açık tehlike işareti, sonra yüksek ağrı, sonra okunmamış mesaj; eşitlikte incelenmemiş ve kaçırılan seanslardan bir puan (ağırlıklar tahmin).', '"Needs attention first": open danger flags first, then high pain, then unread messages; ties are broken by a score from unreviewed and missed sessions (the weights are a guess).')}</p>`,
    bind(root) { const s = $('#listSort', root); s.value = listSort; s.onchange = () => { listSort = s.value; go('#/pt'); }; } };
}

// =====================================================================================================================
// Patient page
// =====================================================================================================================
const TABS = [['overview', 'Genel', 'Overview'], ['programme', 'Program', 'Programme'], ['progress', 'İlerleme', 'Progress'],
  ['sessions', 'Seanslar ve videolar', 'Sessions & videos'], ['messages', 'Mesajlar', 'Messages'], ['notes', 'Klinik notlar', 'Clinical notes']];

function patientPage(pid, tab) {
  const p = patient(pid), sm = patientSummary(pid);
  const counts = { sessions: sm.unreviewed, messages: sm.unread };
  const tabs = TABS.map(([k, tr, en]) => `<a href="${P(pid)}/${k}" class="${tab === k ? 'is-active' : ''}">${B(tr, en)}${counts[k] ? ` <span class="pill pill--accent">${counts[k]}</span>` : ''}</a>`).join('');
  const body = { overview, programme, progress, sessions: sessionsTab, messages: messagesTab, notes }[tab] || overview;
  const inner = body(pid);
  return { html: `${nav('list')}
    <a class="backlink" href="#/pt">${icon('back')}${B('Hastalarım', 'My patients')}</a>
    <header class="phead">
      <div><h1>${esc(p.name)}</h1><p class="muted">${age(p)} · ${T(p.sex)} · ${T(p.condition)}</p></div>
      <div class="phead__actions">
        <a class="btn btn--primary" href="${P(pid)}/assign">${B('Egzersiz ata', 'Assign exercise')}</a>
        <a class="btn btn--secondary" href="${P(pid)}/messages">${B('Mesaj yaz', 'Message')}</a>
      </div>
    </header>
    <nav class="tabs" aria-label="${L('Hasta sayfası', 'Patient page')}">${tabs}</nav>
    <div class="tabbody">${inner.html}</div>`, bind: inner.bind };
}

function overview(pid) {
  const p = patient(pid), sm = patientSummary(pid), sess = sessionsOf(pid);
  const flagged = sess.filter(s => s.danger);
  const attention = [];
  for (const s of sess.filter(s => s.danger && !s.danger.resolved)) attention.push(`<li class="att att--danger"><a href="${P(pid)}/session/${s.id}">${B('Açık tehlike işareti', 'Open danger flag')}: ${exName(s.ex)}, ${fmtStamp(s.at)}</a></li>`);
  if (sm.unread) attention.push(`<li class="att att--accent"><a href="${P(pid)}/messages">${B(`${sm.unread} okunmamış mesaj`, `${sm.unread} unread message${sm.unread > 1 ? 's' : ''}`)}</a></li>`);
  for (const s of sess.filter(s => s.pain >= 6 && s.at.slice(0, 10) >= addDays(todayKey(), -7))) attention.push(`<li class="att att--warn"><a href="${P(pid)}/session/${s.id}">${B('Seans sonrası ağrı', 'Pain after session')} ${s.pain}/10: ${exName(s.ex)}, ${fmtStamp(s.at)}</a></li>`);
  if (sm.unreviewed) attention.push(`<li class="att"><a href="${P(pid)}/sessions">${B(`${sm.unreviewed} incelenmemiş seans`, `${sm.unreviewed} unreviewed session${sm.unreviewed > 1 ? 's' : ''}`)}${sm.ruleFlagsUnreviewed ? B(` (${sm.ruleFlagsUnreviewed} kural uyarısı)`, ` (${sm.ruleFlagsUnreviewed} rule-flagged reps)`) : ''}</a></li>`);
  if (sm.missed7) attention.push(`<li class="att"><a href="${P(pid)}/sessions">${B(`Son 7 günde ${sm.missed7} kaçırılan seans`, `${sm.missed7} missed session${sm.missed7 > 1 ? 's' : ''} in the last 7 days`)}</a></li>`);
  const cur = assignmentsOf(pid).filter(a => isCurrent(a) || isFuture(a));
  const daysUsing = daysBetween(p.startedApp, todayKey());
  return { html: `
    <div class="grid2">
      <section class="panel"><h2>${B('Dikkat', 'Needs attention')}</h2>
        ${attention.length ? `<ul class="attlist">${attention.join('')}</ul>` : `<p class="muted">${B('Bekleyen bir şey yok.', 'Nothing waiting.')}</p>`}
      </section>
      <section class="panel"><h2>${B('Özet', 'At a glance')}</h2>
        <dl class="kv">
          <div><dt>${B('Uyum, 14 gün', 'Adherence, 14 days')}</dt><dd>${sm.adh.pct == null ? '—' : `${sm.adh.done}/${sm.adh.due} (${sm.adh.pct}%)`}</dd></div>
          <div><dt>${B('Uyum, başlangıçtan beri', 'Adherence since start')}</dt><dd>${(a => a.pct == null ? '—' : `${a.done}/${a.due} (${a.pct}%)`)(adherence(pid, daysUsing + 1))}</dd></div>
          <div><dt>${B('Son ağrı', 'Last pain')}</dt><dd>${sm.lastPain ? `${painText(sm.lastPain.pain)} <span class="muted">${fmtStamp(sm.lastPain.at)}</span>` : '—'}</dd></div>
          <div><dt>${B('Sonraki randevu', 'Next appointment')}</dt><dd>${fmtDate(p.nextAppt, true)} ${p.nextAppt.slice(11, 16)} (${inDays(p.nextAppt.slice(0, 10))})</dd></div>
        </dl>
      </section>
    </div>
    <div class="grid2">
      <section class="panel"><h2>${B('Kişisel bilgiler ve sevk', 'Personal data and referral')}</h2>
        <dl class="kv">
          <div><dt>${B('Yaş, cinsiyet', 'Age, sex')}</dt><dd>${age(p)} (${p.birthYear}), ${T(p.sex)}</dd></div>
          <div><dt>${B('Meslek', 'Occupation')}</dt><dd>${T(p.occupation)}</dd></div>
          <div><dt>${B('Tanı / durum', 'Condition')}</dt><dd>${T(p.condition)}</dd></div>
          <div><dt>${B('Sevk nedeni', 'Referral reason')}</dt><dd>${T(p.referral)}</dd></div>
          <div><dt>${B('Sevk eden', 'Referred by')}</dt><dd>${esc(p.referredBy)} <span class="muted">(${B('hayali', 'fictional')})</span></dd></div>
          <div><dt>${B('Hedefler', 'Goals')}</dt><dd>${T(p.goals)}</dd></div>
          <div><dt>${B('Kısıtlamalar', 'Precautions')}</dt><dd>${T(p.precautions)}</dd></div>
          <div><dt>${B('Uygulamayı kullanıyor', 'Using the app since')}</dt><dd>${fmtDateYear(p.startedApp)} <span class="muted">(${daysUsing} ${B('gün', 'days')})</span></dd></div>
          <div><dt>${B('Randevular', 'Appointments')}</dt><dd>${B(`${p.apptCount} randevu yapıldı`, `${p.apptCount} held so far`)}; ${B('sonraki', 'next')} ${fmtDate(p.nextAppt, true)} ${p.nextAppt.slice(11, 16)}</dd></div>
          <div><dt>${B('Onam', 'Consent')}</dt><dd>${B('Video paylaşımı: evet', 'Video sharing: yes')}, ${fmtDateYear(p.consent.date)}<br><span class="placeholder">${B('KVKK aydınlatma metni ve açık rıza: yer tutucu, henüz yazılmadı', 'KVKK (data-protection) notice and explicit consent: placeholder, not written yet')}</span></dd></div>
        </dl>
      </section>
      <section class="panel"><h2>${B('Güncel program', 'Current programme')}</h2>
        ${cur.length ? `<ul class="plist">${cur.map(a => `<li><b>${exName(a.ex)}</b> ${valBadge(a.ex)}<br><span class="muted">${assignmentLine(a)}</span>${isFuture(a) ? ` <span class="pill">${B('başlamadı', 'starts later')}</span>` : ''}</li>`).join('')}</ul>` : `<p class="muted">${B('Atanmış egzersiz yok.', 'No exercise assigned.')}</p>`}
        <p><a href="${P(pid)}/programme">${B('Programı düzenle →', 'Edit programme →')}</a></p>
      </section>
    </div>
    <section class="panel"><h2>${B('İşaretlenen videolar', 'Flagged videos')}</h2>
      ${flagged.length ? `<ul class="slist">${flagged.map(s => sessionRow(pid, s)).join('')}</ul>` : `<p class="muted">${B('Tehlikeli hareket olarak işaretlenmiş video yok.', 'No video flagged as dangerous movement.')}</p>`}
    </section>` };
}

function sessionRow(pid, s) {
  return `<li class="srow ${s.reviewed ? '' : 'is-new'}"><a href="${P(pid)}/session/${s.id}">
    <span class="srow__date">${fmtStamp(s.at)}</span>
    <span class="srow__ex"><b>${exName(s.ex)}</b>${s.side ? ` <span class="muted">(${s.side === 'l' ? B('sol', 'left') : B('sağ', 'right')})</span>` : ''}</span>
    <span class="srow__res">${sessionSummary(s)}</span>
    <span class="srow__meta">${B('Ağrı', 'Pain')} ${painText(s.pain)} · ${diffText(s.difficulty)}</span>
    <span class="srow__state">${s.danger ? `<span class="chip chip--danger">${s.danger.resolved ? B('işaret kapandı', 'flag resolved') : B('tehlikeli hareket', 'dangerous movement')}</span>` : ''}
      ${s.reviewed ? `<span class="chip chip--ok">${B('incelendi', 'reviewed')}</span>` : `<span class="chip chip--accent">${B('incelenmedi', 'not reviewed')}</span>`}
      ${s.feedback.length ? `<span class="chip chip--plain">${s.feedback.length} ${B('geri bildirim', 'feedback')}</span>` : ''}</span>
  </a></li>`;
}

// ---------- programme ----------
function programme(pid) {
  const all = assignmentsOf(pid).sort((a, b) => b.start.localeCompare(a.start));
  const cur = all.filter(a => isCurrent(a) || isFuture(a));
  const past = all.filter(a => !isCurrent(a) && !isFuture(a));
  const card = (a, active) => {
    const rep = a.replaces ? assignment(a.replaces) : null;
    const by = a.replacedBy ? assignment(a.replacedBy) : null;
    const seen = a.seenByPatient ? `<span class="chip chip--ok">${B('hasta gördü', 'seen by patient')}</span>` : `<span class="chip chip--accent">${B('hasta henüz görmedi', 'not yet seen by patient')}</span>`;
    return `<li class="acard" id="as-${a.id}">
      <div class="acard__head"><b>${exName(a.ex)}</b> ${valBadge(a.ex)} ${active ? seen : ''}</div>
      <div>${daysText(a.days)} · ${doseText(a)}</div>
      <div class="muted">${fmtDateYear(a.start)} – ${a.end ? fmtDateYear(a.end) : B('süresiz', 'open-ended')}${isFuture(a) ? ` · ${B('henüz başlamadı', 'not started yet')}` : ''}</div>
      ${a.note ? `<p class="note">${B('Hastaya not', 'Note to patient')}: ${Tmulti(a.note)}</p>` : ''}
      ${rep ? `<p class="muted">${a.changeKind === 'replace' ? B('Yerine geçtiği', 'Replaces') : B('Değiştirilen', 'Changed from')}: ${exName(rep.ex)} (${doseText(rep)}, ${daysText(rep.days)})</p>` : ''}
      ${by ? `<p class="muted">${by.changeKind === 'replace' ? B('Yerine geçen', 'Replaced by') : B('Değiştirildi', 'Changed to')}: ${exName(by.ex)} ${fmtDate(by.start)}</p>` : ''}
      ${a.endNote ? `<p class="note">${B('Durdurma notu', 'Stop note')}: ${Tmulti(a.endNote)}</p>` : ''}
      ${active ? `<div class="row">
        <a class="btn btn--secondary" href="${P(pid)}/assign/change/${a.id}">${B('Değiştir', 'Change')}</a>
        <a class="btn btn--secondary" href="${P(pid)}/assign/replace/${a.id}">${B('Başka egzersizle değiştir', 'Replace')}</a>
        <details class="stop"><summary class="btn btn--ghost">${B('Durdur', 'Stop')}</summary>
          <div class="stop__form"><label>${B('Hastaya not (neden)', 'Note to patient (why)')}<textarea id="stopnote-${a.id}" rows="2"></textarea></label>
          <button type="button" class="btn btn--secondary" data-stop="${a.id}">${B('Bugünden itibaren durdur', 'Stop from today')}</button></div></details>
      </div>` : ''}
    </li>`;
  };
  return { html: `
    <section class="panel"><div class="panelhead"><h2>${B('Güncel ve planlanan', 'Current and planned')}</h2><a class="btn btn--primary" href="${P(pid)}/assign">${B('Yeni egzersiz ata', 'Assign new exercise')}</a></div>
      ${cur.length ? `<ul class="alist">${cur.map(a => card(a, true)).join('')}</ul>` : `<p class="muted">${B('Atanmış egzersiz yok.', 'No exercise assigned.')}</p>`}
      <p class="muted hint">${B('"Değiştir" aynı egzersizin gün, set, tekrar veya tarihlerini değiştirir; "Başka egzersizle değiştir" yerine farklı bir egzersiz koyar. İkisinde de eski atama yeni başlangıçtan bir gün önce kapanır ve geçmiş seanslar korunur. Hasta notu görür.', '"Change" edits days, sets, reps or dates of the same exercise; "Replace" swaps in a different exercise. In both, the old assignment closes the day before the new one starts and past sessions are kept. The patient sees your note.')}</p>
    </section>
    <section class="panel"><h2>${B('Geçmiş atamalar', 'Past assignments')}</h2>
      ${past.length ? `<ul class="alist">${past.map(a => card(a, false)).join('')}</ul>` : `<p class="muted">${B('Yok.', 'None.')}</p>`}
    </section>`,
    bind(root) {
      for (const b of $$('[data-stop]', root)) b.onclick = () => {
        const note = $('#stopnote-' + b.dataset.stop, root).value.trim();
        if (!note) { toast(L('Hastaya bir not yazın.', 'Write a note for the patient.')); return; }
        stopAssignment(b.dataset.stop, addDays(todayKey(), -1), note);
        toast(L('Egzersiz durduruldu; hasta notu görecek.', 'Exercise stopped; the patient will see the note.'));
      };
    } };
}

// ---------- progress ----------
function progress(pid) {
  const sess = sessionsOf(pid).slice().reverse();
  const wk = weeklyAdherence(pid, 6);
  const adhChart = barChart(wk.map(w => ({ x: (d => `${d.getDate()}.${d.getMonth() + 1}`)(parseKey(w.mon)), v: w.due ? 100 * w.done / w.due : null, sub: w.due ? `${w.done}/${w.due}` : '', title: `${w.done}/${w.due}` })), { max: 100, label: L('Haftalık uyum', 'Weekly adherence') });
  const t0 = sess.length ? sess[0].at : null, t1 = sess.length ? sess[sess.length - 1].at : null;
  const span = t0 ? Math.max(1, daysBetween(t0.slice(0, 10), t1.slice(0, 10))) : 1;
  const xOf = s => daysBetween(t0.slice(0, 10), s.at.slice(0, 10)) / span;
  const dl = k => (d => `${d.getDate()}.${d.getMonth() + 1}`)(parseKey(k.slice(0, 10)));
  const painPts = sess.filter(s => s.pain != null).map(s => ({ x: xOf(s), y: s.pain, cls: s.pain >= 6 ? 'dot--warn' : '', title: `${s.at.slice(0, 10)} ${Tplain({ tr: ex(s.ex).name_tr, en: ex(s.ex).name_en })}: ${s.pain}/10`, xl: dl(s.at) }));
  const painChart = painPts.length ? lineChart(painPts, { min: 0, max: 10, label: L('Seans sonrası ağrı', 'Pain after session') }) : `<p class="muted">—</p>`;
  const exs = [...new Set(sess.map(s => s.ex))];
  const perEx = exs.map(k => {
    const ss = sess.filter(s => s.ex === k);
    if (!isValidated(k)) {
      const avg = Math.round(ss.reduce((n, s) => n + s.repsCounted, 0) / ss.length);
      return `<section class="panel"><h3>${exName(k)} ${valBadge(k)}</h3><p>${B(`${ss.length} seans, ortalama ${avg} tekrar sayıldı.`, `${ss.length} sessions, ${avg} reps counted on average.`)}</p>
        <p class="muted">${B('Kural doğrulanmadığı için skor grafiği yok; formu videolardan değerlendirin.', 'No score chart because the rule is not validated; judge the form from the videos.')}</p></section>`;
    }
    const pts = ss.map(s => { const r = repSummary(s); return { x: xOf(s), y: r.checked ? 100 * r.flagged / r.checked : 0, cls: r.flagged ? 'dot--flag' : '', title: `${s.at.slice(0, 10)}: ${r.flagged}/${r.checked}`, xl: dl(s.at) }; });
    const last = repSummary(ss[ss.length - 1]);
    return `<section class="panel"><h3>${exName(k)} ${valBadge(k)}</h3>
      <p class="muted">${B('Her nokta bir seans: kural uyarısı alan tekrarların payı (%). Tek kural kontrol edilir; bu bir doğruluk ya da kalite puanı değildir.', 'Each dot is one session: share of reps flagged by the rule (%). Only one rule is checked; this is not an accuracy or quality score.')}</p>
      ${lineChart(pts, { min: 0, max: 100, label: L('Kural uyarısı alan tekrarlar', 'Rule-flagged reps'), yfmt: v => v + '%' })}
      <p>${B('Son seans', 'Last session')}: ${B(`${last.checked} tekrarın ${last.flagged} tanesi`, `${last.flagged} of ${last.checked} reps`)}</p></section>`;
  }).join('');
  return { html: `<div class="grid2">
      <section class="panel"><h2>${B('Haftalık uyum (yapılan / planlanan)', 'Weekly adherence (done / scheduled)')}</h2>${adhChart}
        <p class="muted">${B('Bu haftanın çubuğu yalnızca bugüne kadarki günleri sayar.', 'This week\'s bar counts only the days up to today.')}</p></section>
      <section class="panel"><h2>${B('Seans sonrası ağrı (0–10)', 'Pain after session (0–10)')}</h2>${painChart}</section>
    </div>
    <h2 class="sectiontitle">${B('Egzersize göre', 'By exercise')}</h2>
    <div class="grid2">${perEx || `<p class="muted">${B('Henüz seans yok.', 'No sessions yet.')}</p>`}</div>` };
}

// ---------- sessions & videos ----------
let sessFilter = 'all', sessShowMissed = true, sessLayout = 'list';
function sessionsTab(pid) {
  const sess = sessionsOf(pid);
  const flagged = sess.filter(s => s.danger);
  let shown = sess;
  if (sessFilter === 'unreviewed') shown = sess.filter(s => !s.reviewed);
  if (sessFilter === 'rule') shown = sess.filter(s => repSummary(s)?.flagged);
  if (sessFilter === 'danger') shown = flagged;
  const p = patient(pid);
  const missed = sessShowMissed && sessFilter === 'all' ? occurrences(pid, p.startedApp, addDays(todayKey(), -1)).filter(o => o.status === 'missed') : [];
  const items = [...shown.map(s => ({ k: s.at, s })), ...missed.map(o => ({ k: o.date + 'T00:00', o }))].sort((a, b) => b.k.localeCompare(a.k));
  const listHtml = items.map(it => it.s ? sessionRow(pid, it.s)
    : `<li class="srow is-missed"><span class="srow__date">${fmtDate(it.o.date, true)}</span><span class="srow__ex"><b>${exName(it.o.a.ex)}</b></span><span class="srow__res muted">${B('kaçırıldı: kayıt yok', 'missed: no session recorded')}</span></li>`).join('');
  const gridHtml = shown.map(s => `<a class="vcard" href="${P(pid)}/session/${s.id}"><video src="../demo/assets/squat_PM105_c18.mp4#t=1" preload="metadata" muted playsinline></video>
      <span><b>${exName(s.ex)}</b> · ${fmtStamp(s.at)}</span><span class="muted">${s.reviewed ? B('incelendi', 'reviewed') : B('incelenmedi', 'not reviewed')}${s.danger ? ' · ' + B('işaretli', 'flagged') : ''}</span></a>`).join('');
  return { html: `
    <section class="panel"><h2>${B('İşaretlenen videolar', 'Flagged videos')}</h2>
      ${flagged.length ? `<ul class="slist">${flagged.map(s => sessionRow(pid, s)).join('')}</ul>` : `<p class="muted">${B('Yok.', 'None.')}</p>`}</section>
    <section class="panel">
      <div class="panelhead"><h2>${B('Seans kaydı ve tüm videolar', 'Session log and all videos')}</h2>
        <div class="row">
          <select id="sessFilter"><option value="all">${L('Tümü', 'All')}</option><option value="unreviewed">${L('İncelenmemiş', 'Unreviewed')}</option><option value="rule">${L('Kural uyarısı olan', 'With rule flags')}</option><option value="danger">${L('Tehlikeli hareket', 'Dangerous movement')}</option></select>
          <label class="inline"><input type="checkbox" id="sessMissed"> ${B('kaçırılanları göster', 'show missed')}</label>
          <div class="seg"><button type="button" data-layout="list" aria-pressed="${sessLayout === 'list'}">${B('Liste', 'List')}</button><button type="button" data-layout="grid" aria-pressed="${sessLayout === 'grid'}">${B('Videolar', 'Videos')}</button></div>
        </div></div>
      <p class="muted hint">${B('Tüm videolar aynı örnek klibi gösterir (simülasyon).', 'Every video shows the same sample clip (simulation).')}</p>
      ${sessLayout === 'grid' ? `<div class="vgrid">${gridHtml}</div>` : `<ul class="slist">${listHtml || `<li class="muted">${B('Seans yok.', 'No sessions.')}</li>`}</ul>`}
    </section>`,
    bind(root) {
      const f = $('#sessFilter', root); f.value = sessFilter; f.onchange = () => { sessFilter = f.value; go(P(pid) + '/sessions'); };
      const m = $('#sessMissed', root); m.checked = sessShowMissed; m.onchange = () => { sessShowMissed = m.checked; go(P(pid) + '/sessions'); };
      for (const b of $$('[data-layout]', root)) b.onclick = () => { sessLayout = b.dataset.layout; go(P(pid) + '/sessions'); };
    } };
}

// ---------- messages ----------
export function thread(pid, me) {
  const S = state();
  const msgs = messagesOf(pid);
  const who = m => m.from === 'patient' ? esc(patient(pid).name) : m.from === 'colleague' ? esc(S.colleague.name) : esc(S.physio.name);
  return `<ol class="thread">${msgs.map(m => `<li class="msg ${m.from === me ? 'msg--me' : ''}">
    <div class="msg__who">${who(m)} · ${fmtStamp(m.at)}</div><div class="msg__text">${Tmulti(m.text)}</div>
    ${m.sessionId && session(m.sessionId) ? `<div class="msg__ref">${B('Seans', 'Session')}: ${exName(session(m.sessionId).ex)}, ${fmtStamp(session(m.sessionId).at)}</div>` : ''}
    ${m.from === me && m.from !== 'patient' ? `<div class="msg__read muted">${m.readByPatient ? B('okundu', 'read') : B('henüz okunmadı', 'not read yet')}</div>` : ''}
  </li>`).join('') || `<li class="muted">${B('Henüz mesaj yok.', 'No messages yet.')}</li>`}</ol>`;
}
function messagesTab(pid) {
  // opening the thread marks the patient's messages as read (only write if something changes, to avoid a render loop)
  if (state().messages.some(m => m.patientId === pid && m.from === 'patient' && !m.readByPhysio))
    setTimeout(() => update(S => S.messages.forEach(m => { if (m.patientId === pid && m.from === 'patient') m.readByPhysio = true; })), 0);
  return { html: `<section class="panel"><h2>${B('Mesajlar', 'Messages')}</h2>
      ${thread(pid, 'physio')}
      <form class="composer" id="ptMsgForm"><label class="sr-only" for="ptMsg">${L('Mesaj', 'Message')}</label>
        <textarea id="ptMsg" rows="3" placeholder="${L('Hastaya mesaj yazın…', 'Write to the patient…')}"></textarea>
        <button class="btn btn--primary" type="submit">${B('Gönder', 'Send')}</button></form>
      <div class="placeholder-box"><b>${B('Yer tutucu', 'Placeholder')}</b>: ${B('"İzindeyim, mesajlarıma bir meslektaşım bakacak" ayarı burada olacak. Henüz çalışmıyor.', '"I\'m away, a colleague will answer my messages" setting goes here. Not built yet.')}
        <label class="inline"><input type="checkbox" disabled> ${B('İzindeyim → yanıtlayan:', 'Away → covered by:')} ${esc(state().colleague.name)}</label></div>
    </section>`,
    bind(root) {
      $('#ptMsgForm', root).onsubmit = e => { e.preventDefault(); const v = $('#ptMsg', root).value.trim(); if (!v) return; addMessage(pid, 'physio', v); toast(L('Mesaj gönderildi.', 'Message sent.')); };
    } };
}

// ---------- private clinical notes ----------
function notes(pid) {
  const p = patient(pid);
  return { html: `<section class="panel"><h2>${B('Klinik notlar (yalnızca siz görürsünüz)', 'Clinical notes (only you see these)')}</h2>
      <textarea id="ptNotes" rows="8">${esc(Tplain(p.privateNotes))}</textarea>
      <div class="row"><button class="btn btn--primary" type="button" id="saveNotes">${B('Kaydet', 'Save')}</button>
      ${p.notesUpdatedAt ? `<span class="muted">${B('Son kayıt', 'Last saved')} ${fmtStamp(p.notesUpdatedAt)}</span>` : ''}</div>
      <p class="muted hint">${B('Hasta bu notları görmez. Sahte verideki ilk not iki dillidir; kaydettiğinizde yazdığınız dilde tek metin olur.', 'The patient never sees these notes. The seeded note is bilingual; once you save, it becomes one text in the language you typed.')}</p></section>`,
    bind(root) { $('#saveNotes', root).onclick = () => { const v = $('#ptNotes', root).value; update(S => { const x = S.patients.find(q => q.id === pid); x.privateNotes = v; x.notesUpdatedAt = nowStamp(); }); toast(L('Not kaydedildi.', 'Notes saved.')); }; } };
}

// =====================================================================================================================
// Session review
// =====================================================================================================================
function review(pid, sid) {
  const s = session(sid), a = assignment(s.assignmentId);
  const unrev = sessionsOf(pid).filter(x => !x.reviewed && x.id !== sid);
  const fbList = s.feedback.length ? `<ol class="fblist">${s.feedback.map(f => `<li><div class="msg__who">${esc(state().physio.name)} · ${fmtStamp(f.at)}</div>${Tmulti(f.text)}
      <div class="muted">${f.seenByPatient ? B('hasta gördü', 'seen by patient') : B('hasta henüz görmedi', 'not yet seen by patient')}</div></li>`).join('')}</ol>` : `<p class="muted">${B('Henüz geri bildirim yok.', 'No feedback yet.')}</p>`;
  const dangerForm = s.danger && !s.danger.resolved
    ? `<button type="button" class="btn btn--secondary" id="resolveFlag">${B('İşareti kapat', 'Resolve flag')}</button>`
    : `<details class="flagform"><summary class="btn btn--flag">${B('Tehlikeli hareket olarak işaretle', 'Flag as dangerous movement')}</summary>
        <label>${B('Ne riskli? (hasta görür)', 'What is unsafe? (the patient sees this)')}<textarea id="flagReason" rows="3"></textarea></label>
        <label class="inline"><input type="checkbox" id="flagStop"> ${B('Hastaya, konuşana kadar bu egzersizi yapmamasını söyle', 'Tell the patient not to do this exercise until you have talked')}</label>
        <button type="button" class="btn btn--flag" id="flagBtn">${B('İşaretle', 'Flag')}</button></details>`;
  return { html: `${nav('list')}
    <a class="backlink" href="${P(pid)}/sessions">${icon('back')}${esc(patient(pid).name)}: ${B('seanslar', 'sessions')}</a>
    <header class="phead"><div><h1>${exName(s.ex)}${s.side ? ` <span class="muted">(${s.side === 'l' ? B('sol', 'left') : B('sağ', 'right')})</span>` : ''}</h1>
      <p class="muted">${esc(patient(pid).name)} · ${fmtStamp(s.at)} · ${a ? `${B('atama', 'assigned')}: ${doseText(a)}` : ''}</p></div>
      <div class="phead__actions">${s.reviewed ? `<span class="chip chip--ok">${B('incelendi', 'reviewed')} ${fmtStamp(s.reviewedAt)}</span>` : `<span class="chip chip--accent">${B('incelenmedi', 'not reviewed')}</span>`}
        ${unrev.length ? `<a class="btn btn--ghost" href="${P(pid)}/session/${unrev[0].id}">${B('Sonraki incelenmemiş →', 'Next unreviewed →')}</a>` : ''}</div></header>
    ${dangerBox(s)}
    <div class="review">
      <div class="review__video">${videoBox(s)}</div>
      <div class="review__data">
        <section class="panel"><h2>${B('FormCheck sonucu', 'FormCheck result')} ${valBadge(s.ex)}</h2>
          <p>${sessionSummary(s)}</p>${repTable(s, { showLabel: s.source === 'sample-checker' })}${sourceNote(s)}</section>
        <section class="panel"><h2>${B('Hastanın bildirdiği', 'Patient reported')}</h2>${patientReport(s)}</section>
      </div>
    </div>
    <section class="panel"><h2>${B('Geri bildirim', 'Feedback')}</h2>${fbList}
      <form id="fbForm" class="composer"><label class="sr-only" for="fbText">${L('Geri bildirim', 'Feedback')}</label>
        <textarea id="fbText" rows="3" placeholder="${L('Hastaya geri bildirim yazın…', 'Write feedback to the patient…')}"></textarea>
        <label class="inline"><input type="checkbox" id="fbMark" checked> ${B('İncelendi olarak işaretle', 'Mark as reviewed')}</label>
        <button class="btn btn--primary" type="submit">${B('Geri bildirimi gönder', 'Send feedback')}</button></form>
      <div class="row">
        <button type="button" class="btn btn--secondary" id="toggleReviewed">${s.reviewed ? B('İncelenmedi yap', 'Mark as not reviewed') : B('Geri bildirimsiz incelendi işaretle', 'Mark reviewed without feedback')}</button>
        ${a && (isCurrent(a) || isFuture(a)) ? `<a class="btn btn--secondary" href="${P(pid)}/assign/change/${a.id}">${B('Bu egzersizi değiştir', 'Change this exercise')}</a>
          <a class="btn btn--secondary" href="${P(pid)}/assign/replace/${a.id}">${B('Başka egzersizle değiştir', 'Replace this exercise')}</a>` : ''}
      </div>
    </section>
    <section class="panel"><h2>${B('Tehlikeli hareket', 'Dangerous movement')}</h2>
      <p class="muted">${B('Bu, kuralın tekrar başına verdiği otomatik uyarıdan ayrıdır: videoyu izleyip sizin verdiğiniz karardır.', 'This is separate from the rule\'s automatic per-rep flag: it is your judgement after watching the video.')}</p>
      ${dangerForm}</section>`,
    bind(root) {
      // these writes re-render the page; keep the feedback the physiotherapist typed but has not sent yet
      const keepDraft = fn => () => { const d = $('#fbText', root)?.value; fn(); const t = document.getElementById('fbText'); if (t && d) t.value = d; };
      $('#fbForm', root).onsubmit = e => {
        e.preventDefault(); const v = $('#fbText', root).value.trim(); if (!v) { toast(L('Bir geri bildirim yazın.', 'Write some feedback.')); return; }
        const mark = $('#fbMark', root).checked;
        update(S => { const x = S.sessions.find(q => q.id === sid); x.feedback.push({ id: uid('f'), at: nowStamp(), text: v, seenByPatient: false }); if (mark && !x.reviewed) { x.reviewed = true; x.reviewedAt = nowStamp(); } });
        toast(L('Geri bildirim gönderildi.', 'Feedback sent.'));
      };
      $('#toggleReviewed', root).onclick = keepDraft(() => { update(S => { const x = S.sessions.find(q => q.id === sid); x.reviewed = !x.reviewed; x.reviewedAt = x.reviewed ? nowStamp() : null; }); });
      const fb = $('#flagBtn', root);
      if (fb) fb.onclick = keepDraft(() => {
        const r = $('#flagReason', root).value.trim(); if (!r) { toast(L('Neyin riskli olduğunu yazın.', 'Describe what is unsafe.')); return; }
        const stop = $('#flagStop', root).checked;
        update(S => { const x = S.sessions.find(q => q.id === sid); x.danger = { reason: r, at: nowStamp(), stopExercise: stop, resolved: false, seenByPatient: false }; if (!x.reviewed) { x.reviewed = true; x.reviewedAt = nowStamp(); } });
        toast(L('Tehlikeli hareket olarak işaretlendi; hasta görecek.', 'Flagged as dangerous movement; the patient will see it.'));
      });
      const rf = $('#resolveFlag', root);
      if (rf) rf.onclick = keepDraft(() => update(S => { const x = S.sessions.find(q => q.id === sid); x.danger.resolved = true; x.danger.resolvedAt = nowStamp(); }));
    } };
}

// =====================================================================================================================
// Assign / change / replace
// =====================================================================================================================
function assign(pid, mode, aid) {
  const old = aid ? assignment(aid) : null;
  if (mode !== 'new' && !old) mode = 'new';
  const today = todayKey();
  // a change starts today, unless the patient already did the old exercise today: then tomorrow, so today's session stays on the old one
  const doneToday = old && state().sessions.some(s => s.assignmentId === old.id && s.at.slice(0, 10) === today);
  const from = old && old.start > today ? old.start : doneToday ? addDays(today, 1) : today;
  const d = old && mode === 'change' ? { ex: old.ex, side: old.side, days: old.days, sets: old.sets, reps: old.reps, start: from, end: old.end }
    : old && mode === 'replace' ? { ex: exIds().find(k => k !== old.ex), side: 'r', days: old.days, sets: 2, reps: 10, start: from, end: old.end }
    : { ex: '6', side: 'r', days: [1, 3, 5], sets: 2, reps: 10, start: today, end: addDays(today, 42) };
  const title = mode === 'change' ? B('Egzersizi değiştir', 'Change exercise') : mode === 'replace' ? B('Başka egzersizle değiştir', 'Replace exercise') : B('Yeni egzersiz ata', 'Assign new exercise');
  const exOpts = exIds().map(k => `<label class="exopt"><input type="radio" name="ex" value="${k}" ${k === String(d.ex) ? 'checked' : ''} ${mode === 'change' && k !== old.ex ? 'disabled' : ''}>
      <span><b>${exName(k)}</b> ${valBadge(k)}</span></label>`).join('');
  const days = MON_FIRST.map(w => `<label class="day"><input type="checkbox" name="day" value="${w}" ${d.days.includes(w) ? 'checked' : ''}><span>${dowShort(w)}</span></label>`).join('');
  return { html: `${nav('list')}
    <a class="backlink" href="${P(pid)}/programme">${icon('back')}${esc(patient(pid).name)}: ${B('program', 'programme')}</a>
    <h1>${title}</h1><p class="muted">${esc(patient(pid).name)}</p>
    ${old ? `<div class="notice"><b>${B('Şu anki atama', 'Current assignment')}</b>: ${exName(old.ex)} · ${assignmentLine(old)}<br>
      <span class="muted">${B('Kaydedince bu atama yeni başlangıç tarihinden bir gün önce kapanır; geçmiş seanslar korunur.', 'On save this assignment closes the day before the new start date; past sessions are kept.')}</span></div>` : ''}
    <form id="assignForm" class="form panel" novalidate>
      <fieldset><legend>${B('Egzersiz', 'Exercise')}</legend><div class="exopts">${exOpts}</div>
        <p class="muted hint">${B('Doğrulanmamış egzersizler atanabilir ve kaydedilebilir; FormCheck yalnızca tekrar sayar, formu siz videodan değerlendirirsiniz.', 'Unvalidated exercises can be assigned and recorded; FormCheck only counts reps and you judge the form from the video.')}</p></fieldset>
      <div class="field" id="sideField"><label for="fSide">${B('Çalışan taraf', 'Working side')}</label>
        <select id="fSide"><option value="r">${L('Sağ', 'Right')}</option><option value="l">${L('Sol', 'Left')}</option></select></div>
      <fieldset><legend>${B('Günler (tekrarlayan)', 'Days (recurring)')}</legend><div class="days">${days}</div>
        <div class="row"><button type="button" class="btn btn--ghost" data-preset="1,3,5">${B('Pzt/Çar/Cum', 'Mon/Wed/Fri')}</button>
          <button type="button" class="btn btn--ghost" data-preset="2,4,6">${B('Sal/Per/Cmt', 'Tue/Thu/Sat')}</button>
          <button type="button" class="btn btn--ghost" data-preset="0,1,2,3,4,5,6">${B('Her gün', 'Every day')}</button></div></fieldset>
      <div class="fields">
        <div class="field"><label for="fSets">${B('Set', 'Sets')}</label><input id="fSets" type="number" min="1" max="10" value="${d.sets}"></div>
        <div class="field"><label for="fReps">${B('Tekrar (set başına)', 'Reps per set')}</label><input id="fReps" type="number" min="1" max="50" value="${d.reps}"></div>
        <div class="field"><label for="fStart">${B('Başlangıç', 'Start date')}</label><input id="fStart" type="date" value="${d.start}" min="${today}"></div>
        <div class="field"><label for="fEnd">${B('Bitiş', 'End date')}</label><input id="fEnd" type="date" value="${d.end || ''}"></div>
      </div>
      <div class="field"><label for="fNote">${mode === 'new' ? B('Hastaya not (isteğe bağlı)', 'Note to the patient (optional)') : B('Hastaya not: neden değişti? (zorunlu)', 'Note to the patient: why the change? (required)')}</label>
        <textarea id="fNote" rows="3"></textarea></div>
      <p id="fPreview" class="muted"></p>
      <p id="fError" class="error" role="alert"></p>
      <div class="row"><button class="btn btn--primary" type="submit">${mode === 'new' ? B('Ata', 'Assign') : B('Kaydet ve hastaya bildir', 'Save and notify patient')}</button>
        <a class="btn btn--ghost" href="${P(pid)}/programme">${B('Vazgeç', 'Cancel')}</a></div>
    </form>`,
    bind(root) {
      const f = $('#assignForm', root);
      $('#fSide', root).value = d.side || 'r';
      const read = () => ({ ex: f.ex.value, side: $('#fSide', root).value, days: $$('input[name=day]:checked', root).map(i => +i.value),
        sets: +$('#fSets', root).value, reps: +$('#fReps', root).value, start: $('#fStart', root).value, end: $('#fEnd', root).value || null, note: $('#fNote', root).value.trim() });
      const refresh = () => {
        const v = read(); const e = ex(v.ex);
        $('#sideField', root).hidden = !e.side_select;
        let n = 0; if (v.start && v.end && v.days.length) for (let k = v.start; k <= v.end; k = addDays(k, 1)) if (v.days.includes(parseKey(k).getDay())) n++;
        $('#fPreview', root).innerHTML = v.days.length && v.start ? `${B('Özet', 'Summary')}: ${exName(v.ex)}, ${daysText(v.days)}, ${v.sets} × ${v.reps}${v.end ? B(`, ${n} seans`, `, ${n} sessions`) : ''}.` : '';
      };
      f.addEventListener('input', refresh); f.addEventListener('change', refresh); refresh();
      for (const b of $$('[data-preset]', root)) b.onclick = () => { const ds = b.dataset.preset.split(',').map(Number); for (const i of $$('input[name=day]', root)) i.checked = ds.includes(+i.value); refresh(); };
      f.onsubmit = e => {
        e.preventDefault(); const v = read(); const err = [];
        if (!v.days.length) err.push(L('En az bir gün seçin.', 'Pick at least one day.'));
        if (!(v.sets >= 1) || !(v.reps >= 1)) err.push(L('Set ve tekrar en az 1 olmalı.', 'Sets and reps must be at least 1.'));
        if (!v.start) err.push(L('Başlangıç tarihi gerekli.', 'Start date is required.'));
        if (v.end && v.end < v.start) err.push(L('Bitiş, başlangıçtan önce olamaz.', 'End date cannot be before the start date.'));
        if (mode !== 'new' && !v.note) err.push(L('Hastaya neden değiştiğini yazın.', 'Tell the patient why it changed.'));
        if (mode === 'replace' && v.ex === old.ex) err.push(L('Farklı bir egzersiz seçin ya da "Değiştir"i kullanın.', 'Pick a different exercise, or use "Change".'));
        if (old && v.start < old.start) err.push(L('Yeni başlangıç, eski atamanın başlangıcından önce olamaz.', 'The new start cannot be before the old assignment started.'));
        $('#fError', root).textContent = err.join(' ');
        if (err.length) return;
        const rec = { patientId: pid, ex: v.ex, side: ex(v.ex).side_select ? v.side : null, days: v.days, sets: v.sets, reps: v.reps, start: v.start, end: v.end, note: v.note || null };
        if (mode === 'new') addAssignment(rec); else replaceAssignment(old.id, rec, mode);
        toast(L('Kaydedildi. Hasta programında görecek.', 'Saved. The patient will see it in their programme.'));
        go(P(pid) + '/programme');
      };
    } };
}

// =====================================================================================================================
// Exercise pages (the text the patient reads)
// =====================================================================================================================
const FIELDS = [['how', 'Nasıl yapılır', 'How to do it'], ['camera', 'Kamerayı nereye koymalı', 'Where to put the camera'], ['works', 'Çalıştırdığı kaslar', 'What it works'],
  ['benefits', 'Faydaları', 'Benefits'], ['caution', 'Ne zaman durmalı', 'When to stop']];
export { FIELDS };
function library(exk) {
  if (exk && ex(exk)) return editPage(exk);
  const rows = exIds().map(k => { const i = exInfo(k); return `<li class="acard"><div class="acard__head"><b>${exName(k)}</b> ${valBadge(k)}</div>
    <div class="muted">${B('Son düzenleme', 'Last edited')}: ${fmtStamp(i.updatedAt)} · ${esc(i.updatedBy)}</div>
    <div class="row"><a class="btn btn--secondary" href="#/pt/library/${k}">${B('Düzenle', 'Edit')}</a></div></li>`; }).join('');
  return { html: `${nav('library')}<h1>${B('Egzersiz sayfaları', 'Exercise pages')}</h1>
    <p class="muted">${B('Hastanın her egzersiz için okuduğu sayfa. Burada yazdığınız metin tüm hastalarınıza gösterilir; hastaya özel talimatı atamadaki "Hastaya not" alanına yazın.', 'The page the patient reads for each exercise. What you write here is shown to all your patients; put patient-specific instructions in the assignment\'s "note to the patient".')}</p>
    <ul class="alist">${rows}</ul>` };
}
function editPage(k) {
  const i = exInfo(k), lang = L('tr', 'en');
  const fields = FIELDS.map(([f, tr, en]) => `<div class="field"><label for="ef-${f}">${B(tr, en)}</label><textarea id="ef-${f}" rows="${f === 'how' ? 5 : 3}">${esc(i[f]?.[lang] ?? '')}</textarea></div>`).join('');
  return { html: `${nav('library')}<a class="backlink" href="#/pt/library">${icon('back')}${B('Egzersiz sayfaları', 'Exercise pages')}</a>
    <h1>${exName(k)} ${valBadge(k)}</h1>
    <div class="notice">${B('<b>Türkçe</b> metni düzenliyorsunuz. İngilizceyi düzenlemek için üstten EN\'ye geçin.', 'You are editing the <b>English</b> text. Switch to TR at the top to edit the Turkish text.')} <b>${B('Dili değiştirmeden önce kaydedin; kaydedilmemiş değişiklikler kaybolur.', 'Save before switching language; unsaved changes are lost.')}</b></div>
    <form id="exForm" class="form panel">${fields}
      <div class="row"><button class="btn btn--primary" type="submit">${B('Kaydet', 'Save')}</button>
      <span class="muted">${B('Son düzenleme', 'Last edited')}: ${fmtStamp(i.updatedAt)} · ${esc(i.updatedBy)}</span></div></form>
    <p class="muted hint">${B('Kamera metni ilk olarak demo/config.json\'daki kamera yerleşiminden alındı. Kural ve eşik burada değiştirilemez.', 'The camera text was first taken from the camera placement in demo/config.json. The rule and threshold cannot be changed here.')}</p>`,
    bind(root) {
      $('#exForm', root).onsubmit = e => {
        e.preventDefault();
        update(S => { const x = S.exerciseInfo[k]; for (const [f] of FIELDS) { x[f] = { ...(x[f] || { tr: '', en: '' }), [lang]: $('#ef-' + f, root).value }; } x.updatedAt = nowStamp(); x.updatedBy = S.physio.name; });
        toast(L('Egzersiz sayfası kaydedildi.', 'Exercise page saved.'));
      };
    } };
}
