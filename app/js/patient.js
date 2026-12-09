// Patient view (phone first): today, programme, my sessions + feedback, messages, exercise pages, record.
import { $, $$, B, L, T, Tmulti, esc, fmtDate, fmtDateYear, fmtStamp, inDays, todayKey, addDays, mondayOf, rangeKeys, MON_FIRST, dowShort, weekday } from './util.js';
import { state, update, ex, isValidated, patient, assignment, session, sessionsOf, assignmentsOf, exInfo, isCurrent, isFuture, occurrences, repSummary, addMessage, stoppedByFlag } from './store.js';
import { go, toast, exName, valBadge, daysText, doseText, assignmentLine, sessionSummary, repTable, sourceNote, videoBox, painText, diffText, patientReport, dangerBox } from './ui.js';
import { thread, FIELDS } from './physio.js';
import { recordPage } from './record.js';

const M = pid => '#/me/' + pid;
// items shown as "new" during this visit even after they were marked seen (avoids them vanishing on the re-render)
const fresh = new Set();
let freshPage = null;

function tabbar(pid, active) {
  const S = state();
  const unreadMsg = S.messages.filter(m => m.patientId === pid && m.from !== 'patient' && !m.readByPatient).length;
  const newFb = sessionsOf(pid).reduce((n, s) => n + s.feedback.filter(f => !f.seenByPatient).length + (s.danger && !s.danger.seenByPatient ? 1 : 0), 0);
  const item = (k, tr, en, n) => `<a href="${M(pid)}/${k}" class="${active === k ? 'is-active' : ''}">${B(tr, en)}${n ? ` <span class="pill pill--accent">${n}</span>` : ''}</a>`;
  return `<nav class="tabbar" aria-label="${L('Hasta menüsü', 'Patient menu')}">
    ${item('today', 'Bugün', 'Today', 0)}${item('programme', 'Program', 'Plan', 0)}${item('feedback', 'Geri bildirim', 'Feedback', newFb)}
    ${item('messages', 'Mesaj', 'Chat', unreadMsg)}${item('exercises', 'Egzersiz', 'Exercises', 0)}</nav>`;
}
const wrap = (pid, active, inner) => ({ html: `<div class="phone">${inner.html}</div>${tabbar(pid, active)}`, bind: inner.bind });

export function render(parts) {
  const [pid, page = 'today', arg] = parts;
  if (freshPage !== page + arg) { fresh.clear(); freshPage = page + arg; }
  if (page === 'record' && assignment(arg)) return wrap(pid, 'today', recordPage(pid, arg));
  if (page === 'session' && session(arg)) return wrap(pid, 'feedback', sessionPage(pid, arg));
  if (page === 'ex' && ex(arg)) return wrap(pid, 'exercises', exercisePage(pid, arg));
  const pages = { today, programme, feedback, messages, exercises };
  return wrap(pid, pages[page] ? page : 'today', (pages[page] || today)(pid));
}

// ---------- notices: programme changes, danger flags, new feedback ----------
function changeNotices(pid) {
  const out = [];
  for (const a of assignmentsOf(pid).filter(a => !a.seenByPatient)) {
    const old = a.replaces ? assignment(a.replaces) : null;
    let head;
    if (a.stoppedAt) head = B(`${'Durduruldu'}: `, 'Stopped: ') + exName(a.ex);
    else if (old && a.changeKind === 'replace') head = `${exName(old.ex)} → ${exName(a.ex)}`;
    else if (old) head = B('Değişti: ', 'Changed: ') + exName(a.ex);
    else head = B('Yeni egzersiz: ', 'New exercise: ') + exName(a.ex);
    const what = a.stoppedAt ? '' : `<div>${daysText(a.days)} · ${doseText(a)} · ${B('başlangıç', 'from')} ${fmtDate(a.start)}${a.end ? ` ${B('bitiş', 'to')} ${fmtDate(a.end)}` : ''}</div>`;
    const was = old ? `<div class="muted">${B('Önceki', 'Before')}: ${exName(old.ex)}, ${daysText(old.days)} · ${doseText(old)}</div>` : '';
    const note = a.stoppedAt ? a.endNote : a.note;
    out.push(`<li class="notice notice--change"><b>${head}</b>${what}${was}${note ? `<p class="note">${B('Fizyoterapistinden not', 'Note from your physiotherapist')}: ${Tmulti(note)}</p>` : ''}
      <button type="button" class="v-btn v-btn--secondary" data-seen-a="${a.id}">${B('Gördüm', 'Got it')}</button></li>`);
  }
  return out;
}

function today(pid) {
  const p = patient(pid), S = state(), k = todayKey();
  const occ = occurrences(pid, k, k);
  const mon = mondayOf(k), week = occurrences(pid, mon, addDays(mon, 6));
  const sess = sessionsOf(pid);
  const dangers = sess.filter(s => s.danger && !s.danger.resolved);
  const newFb = sess.filter(s => s.feedback.some(f => !f.seenByPatient));
  const changes = changeNotices(pid);
  const stopNow = new Set(occ.map(o => o.a.id).filter(stoppedByFlag));
  const todayCards = occ.map(o => {
    const e = o.a.ex, stopped = stopNow.has(o.a.id);
    return `<li class="tcard ${o.status === 'done' ? 'is-done' : ''}">
      <div class="tcard__head"><b>${exName(e)}</b>${o.status === 'done' ? `<span class="chip chip--ok">✓ ${B('yapıldı', 'done')}</span>` : `<span class="chip chip--accent">${B('yapılacak', 'to do')}</span>`}</div>
      <div>${doseText(o.a)}</div>
      ${o.a.note ? `<p class="note">${Tmulti(o.a.note)}</p>` : ''}
      ${stopped ? `<p class="txt-flag"><b>${B('Fizyoterapistin konuşana kadar bu egzersizi yapmamanı istedi.', 'Your physiotherapist asked you not to do this exercise until you have talked.')}</b></p>` : ''}
      <div class="row">${o.status === 'done' ? `<a class="v-btn v-btn--secondary" href="${M(pid)}/session/${o.s.id}">${B('Sonucu gör', 'See result')}</a>`
        : stopped ? '' : `<a class="v-btn v-btn--brand" href="${M(pid)}/record/${o.a.id}">${B('Kaydet ve gönder', 'Record and send')}</a>`}
        <a class="v-btn v-btn--ghost" href="${M(pid)}/ex/${e}">${B('Nasıl yapılır', 'How to')}</a></div>
    </li>`;
  }).join('');
  const strip = MON_FIRST.map((w, i) => {
    const d = addDays(mon, i), items = week.filter(o => o.date === d);
    const dots = items.map(o => `<i class="dot-${o.status}" title="${esc(o.status)}"></i>`).join('');
    return `<div class="wday ${d === k ? 'is-today' : ''}"><span>${dowShort(w)}</span><span class="wday__n">${+d.slice(8)}</span><span class="wday__dots">${dots || '<i class="dot-none"></i>'}</span></div>`;
  }).join('');
  const wDone = week.filter(o => o.status === 'done').length, wMissed = week.filter(o => o.status === 'missed').length, wAll = week.length;
  return { html: `
    <h1 class="hello">${B('Merhaba', 'Hello')}, ${esc(p.name.split(' ')[0])}</h1>
    <p class="muted">${fmtDate(k, true)} · ${B('Sonraki randevu', 'Next appointment')}: ${fmtDate(p.nextAppt, true)} ${p.nextAppt.slice(11, 16)} (${inDays(p.nextAppt.slice(0, 10))})</p>
    ${dangers.map(s => dangerBox(s, true) + `<p><a href="${M(pid)}/session/${s.id}">${B('Seansı gör →', 'See the session →')}</a></p>`).join('')}
    ${changes.length ? `<section><h2>${B('Programında değişiklik', 'Changes to your programme')}</h2><ul class="nlist">${changes.join('')}</ul></section>` : ''}
    ${newFb.length ? `<section class="notice notice--fb"><b>${B('Yeni geri bildirim', 'New feedback')}</b>
      <ul>${newFb.map(s => `<li><a href="${M(pid)}/session/${s.id}">${exName(s.ex)}, ${fmtStamp(s.at)}</a></li>`).join('')}</ul></section>` : ''}
    <section><h2>${B('Bugün', 'Today')}</h2>
      ${occ.length ? `<ul class="tlist">${todayCards}</ul>` : `<p class="muted">${B('Bugün için egzersiz yok. Dinlen!', 'No exercise today. Rest!')}</p>`}</section>
    <section><h2>${B('Bu hafta', 'This week')}</h2><div class="week">${strip}</div>
      <p class="muted">${B(`${wAll} seanstan ${wDone} yapıldı, ${wMissed} kaçırıldı.`, `${wDone} of ${wAll} sessions done, ${wMissed} missed.`)}
      <span class="legend"><i class="dot-done"></i>${B('yapıldı', 'done')} <i class="dot-missed"></i>${B('kaçırıldı', 'missed')} <i class="dot-today"></i>${B('bugün', 'today')} <i class="dot-upcoming"></i>${B('planlı', 'planned')}</span></p>
      <p><a href="${M(pid)}/programme">${B('Tüm program →', 'Full programme →')}</a></p></section>`,
    bind(root) { for (const b of $$('[data-seen-a]', root)) b.onclick = () => update(S => { S.assignments.find(a => a.id === b.dataset.seenA).seenByPatient = true; }); } };
}

function programme(pid) {
  const all = assignmentsOf(pid).sort((a, b) => b.start.localeCompare(a.start));
  const cur = all.filter(a => isCurrent(a) || isFuture(a)), past = all.filter(a => !isCurrent(a) && !isFuture(a));
  const k = todayKey(), mon = mondayOf(k);
  // two weeks: this one and next
  const occ = occurrences(pid, mon, addDays(mon, 13));
  const days = rangeKeys(mon, addDays(mon, 13)).map(d => {
    const items = occ.filter(o => o.date === d);
    if (!items.length) return '';
    return `<li class="dayrow ${d === k ? 'is-today' : ''}"><span class="dayrow__d">${fmtDate(d, true)}</span><span>${items.map(o => `<span class="st st--${o.status}">${exName(o.a.ex)} · ${{ done: B('yapıldı', 'done'), missed: B('kaçırıldı', 'missed'), today: B('bugün', 'today'), upcoming: B('planlı', 'planned') }[o.status]}</span>`).join('')}</span></li>`;
  }).join('');
  return { html: `<h1>${B('Programım', 'My programme')}</h1>
    <ul class="alist">${cur.map(a => `<li class="acard"><div class="acard__head"><b>${exName(a.ex)}</b></div>
      <div>${daysText(a.days)} · ${doseText(a)}</div><div class="muted">${fmtDateYear(a.start)} – ${a.end ? fmtDateYear(a.end) : B('süresiz', 'open-ended')}</div>
      ${a.note ? `<p class="note">${B('Fizyoterapistinden not', 'Note from your physiotherapist')}: ${Tmulti(a.note)}</p>` : ''}
      <a href="${M(pid)}/ex/${a.ex}">${B('Egzersiz sayfası →', 'Exercise page →')}</a></li>`).join('') || `<li class="muted">${B('Atanmış egzersiz yok.', 'Nothing assigned.')}</li>`}</ul>
    <h2>${B('Bu hafta ve gelecek hafta', 'This week and next week')}</h2><ul class="days-list">${days}</ul>
    ${past.length ? `<h2>${B('Önceki egzersizler', 'Earlier exercises')}</h2><ul class="alist">${past.map(a => `<li class="acard is-past"><b>${exName(a.ex)}</b> <span class="muted">${fmtDate(a.start)} – ${fmtDate(a.end)}</span>
      ${a.replacedBy && assignment(a.replacedBy) ? `<div class="muted">${B('Yerine', 'Followed by')}: ${exName(assignment(a.replacedBy).ex)}${assignment(a.replacedBy).note ? ` · ${Tmulti(assignment(a.replacedBy).note)}` : ''}</div>` : ''}
      ${a.endNote ? `<div class="muted">${Tmulti(a.endNote)}</div>` : ''}</li>`).join('')}</ul>` : ''}` };
}

function feedback(pid) {
  const sess = sessionsOf(pid);
  const toMark = [];
  for (const s of sess) { for (const f of s.feedback) if (!f.seenByPatient) { fresh.add(f.id); toMark.push(f.id); } if (s.danger && !s.danger.seenByPatient) { fresh.add('d' + s.id); toMark.push('d' + s.id); } }
  if (toMark.length) setTimeout(() => update(S => S.sessions.forEach(s => { if (s.patientId !== pid) return; s.feedback.forEach(f => { f.seenByPatient = true; }); if (s.danger) s.danger.seenByPatient = true; })), 0);
  const rows = sess.map(s => {
    const isNew = s.feedback.some(f => fresh.has(f.id)) || fresh.has('d' + s.id);
    const last = s.feedback[s.feedback.length - 1];
    return `<li class="fbrow ${isNew ? 'is-new' : ''}"><a href="${M(pid)}/session/${s.id}">
      <div class="fbrow__head"><b>${exName(s.ex)}</b> <span class="muted">${fmtStamp(s.at)}</span> ${isNew ? `<span class="pill pill--accent">${B('yeni', 'new')}</span>` : ''}</div>
      <div>${sessionSummary(s)}</div>
      ${s.danger ? `<div class="txt-flag">${B('Fizyoterapistin bu hareketi riskli buldu', 'Your physiotherapist found this movement unsafe')}</div>` : ''}
      ${last ? `<div class="fbrow__fb">“${Tmulti(last.text)}”</div>` : `<div class="muted">${s.reviewed ? B('İncelendi, yorum yok.', 'Reviewed, no comment.') : B('Fizyoterapistin henüz bakmadı.', 'Not reviewed by your physiotherapist yet.')}</div>`}
    </a></li>`;
  }).join('');
  return { html: `<h1>${B('Seanslarım ve geri bildirim', 'My sessions and feedback')}</h1><ul class="fblist2">${rows || `<li class="muted">${B('Henüz seans yok.', 'No sessions yet.')}</li>`}</ul>` };
}

function sessionPage(pid, sid) {
  const s = session(sid);
  const unseen = s.feedback.filter(f => !f.seenByPatient);
  for (const f of unseen) fresh.add(f.id);
  if (unseen.length || (s.danger && !s.danger.seenByPatient)) setTimeout(() => update(S => { const x = S.sessions.find(q => q.id === sid); x.feedback.forEach(f => { f.seenByPatient = true; }); if (x.danger) x.danger.seenByPatient = true; }), 0);
  const rs = repSummary(s), e = ex(s.ex);
  const auto = !s.validated ? `<p>${s.video ? B('Bu egzersiz için otomatik geri bildirim yok (kural doğrulanmadı). Fizyoterapistin videona bakacak.', 'No automatic feedback for this exercise (rule not validated). Your physiotherapist will watch your video.')
      : B('Bu egzersiz için otomatik geri bildirim yok (kural doğrulanmadı) ve video gönderilmedi; fizyoterapistin formunu değerlendiremez.', 'No automatic feedback for this exercise (rule not validated) and no video was sent, so your physiotherapist cannot judge your form.')}</p>`
    : rs.flagged ? `<p class="txt-flag">${B(`${rs.checked} tekrarın ${rs.flagged} tanesinde: ${esc(e.feedback_tr)}`, `${rs.flagged} of ${rs.checked} reps: ${esc(e.feedback_en)}`)}</p><p class="muted">${B('Yalnızca bir kural kontrol edilir.', 'Only one rule is checked.')}</p>`
    : `<p class="txt-ok">${B('Kontrol edilen kuralda sorun görülmedi (yalnızca bir kural kontrol edilir).', 'No problem found on the one rule checked.')}</p>`;
  return { html: `<a class="back" href="${M(pid)}/feedback">← ${B('Seanslarım', 'My sessions')}</a>
    <h1>${exName(s.ex)}</h1><p class="muted">${fmtStamp(s.at)}</p>
    ${dangerBox(s, true)}
    <section><h2>${B('Fizyoterapistinden', 'From your physiotherapist')}</h2>
      ${s.feedback.length ? `<ol class="fblist">${s.feedback.map(f => `<li class="${fresh.has(f.id) ? 'is-new' : ''}"><div class="msg__who">${esc(state().physio.name)} · ${fmtStamp(f.at)}</div>${Tmulti(f.text)}</li>`).join('')}</ol>`
        : `<p class="muted">${s.reviewed ? B('İncelendi, yorum yok.', 'Reviewed, no comment.') : B('Henüz bakılmadı. Fizyoterapistin aynı gün içinde bakmaya çalışır (simülasyon).', 'Not reviewed yet. Your physiotherapist aims to look the same day (simulation).')}</p>`}
      <p><a href="${M(pid)}/messages">${B('Fizyoterapistine yaz →', 'Message your physiotherapist →')}</a></p></section>
    <section><h2>${B('FormCheck sonucu', 'FormCheck result')}</h2><p>${sessionSummary(s)}</p>${auto}
      <details><summary>${B('Tekrar tekrar', 'Rep by rep')}</summary>${repTable(s)}</details>${sourceNote(s)}</section>
    <section><h2>${B('Videon', 'Your video')}</h2>${s.video ? videoBox(s) : `<p class="muted">${B('Video gönderilmedi; yalnızca sonuçlar gönderildi.', 'Video not shared; only the results were sent.')}</p>`}</section>
    <section><h2>${B('Senin bildirdiğin', 'What you reported')}</h2>${patientReport(s)}</section>` };
}

function messages(pid) {
  const S = state();
  if (S.messages.some(m => m.patientId === pid && m.from !== 'patient' && !m.readByPatient))
    setTimeout(() => update(S2 => S2.messages.forEach(m => { if (m.patientId === pid && m.from !== 'patient') m.readByPatient = true; })), 0);
  return { html: `<h1>${B('Mesajlar', 'Messages')}</h1><p class="muted">${esc(S.physio.name)} · ${T(S.physio.clinic)}</p>
    <div class="placeholder-box"><b>${B('Yer tutucu (henüz çalışmıyor)', 'Placeholder (not built yet)')}</b><br>
      ${B(`Fizyoterapistin izindeyken burada "${esc(S.physio.name)} izinde; mesajını meslektaşı ${esc(S.colleague.name)} yanıtlayacak" yazacak.`, `When your physiotherapist is away, this will say "${esc(S.physio.name)} is away; their colleague ${esc(S.colleague.name)} will answer".`)}</div>
    ${thread(pid, 'patient')}
    <form class="composer" id="meMsgForm"><label class="sr-only" for="meMsg">${L('Mesaj', 'Message')}</label>
      <textarea id="meMsg" rows="3" placeholder="${L('Fizyoterapistine yaz…', 'Write to your physiotherapist…')}"></textarea>
      <button class="v-btn v-btn--brand" type="submit">${B('Gönder', 'Send')}</button></form>
    <p class="muted hint">${B('Acil bir durumda uygulamayı değil 112\'yi ara.', 'In an emergency call 112, not the app.')}</p>`,
    bind(root) { $('#meMsgForm', root).onsubmit = e => { e.preventDefault(); const v = $('#meMsg', root).value.trim(); if (!v) return; addMessage(pid, 'patient', v); toast(L('Mesaj gönderildi.', 'Message sent.')); }; } };
}

function exercises(pid) {
  const cur = assignmentsOf(pid).filter(a => isCurrent(a) || isFuture(a));
  const mine = [...new Set(cur.map(a => a.ex))];
  const all = Object.keys(state().exerciseInfo);
  const item = k => `<li><a class="excard" href="${M(pid)}/ex/${k}"><b>${exName(k)}</b><span class="muted">${T(exInfo(k).works)}</span></a></li>`;
  return { html: `<h1>${B('Egzersizlerim', 'My exercises')}</h1><ul class="exlist">${mine.map(item).join('') || `<li class="muted">${B('Atanmış egzersiz yok.', 'Nothing assigned.')}</li>`}</ul>
    <details><summary>${B('Diğer egzersiz sayfaları', 'Other exercise pages')}</summary><ul class="exlist">${all.filter(k => !mine.includes(k)).map(item).join('')}</ul></details>` };
}

function exercisePage(pid, k) {
  const i = exInfo(k), mine = assignmentsOf(pid).filter(x => x.ex === k && (isCurrent(x) || isFuture(x))).sort((x, y) => x.start.localeCompare(y.start));
  const auto = isValidated(k)
    ? B('FormCheck bu egzersizde tekrarlarını sayar ve bir kuralı kontrol eder: ', 'FormCheck counts your reps and checks one rule for this exercise: ') + `<b>${B(esc(ex(k).feedback_tr), esc(ex(k).feedback_en))}</b> ${B('Diğer hataları görmez.', 'It does not see other mistakes.')}`
    : B('FormCheck bu egzersizde yalnızca tekrarlarını sayar; formu değerlendiremez (kural doğrulanmadı). Fizyoterapistin videona bakar.', 'For this exercise FormCheck only counts your reps; it cannot judge your form (rule not validated). Your physiotherapist watches your video.');
  const sec = ([f, tr, en]) => i[f] && (i[f].tr || i[f].en) ? `<section><h2>${B(tr, en)}</h2><p>${Tmulti(i[f])}</p></section>` : '';
  return { html: `<a class="back" href="${M(pid)}/exercises">← ${B('Egzersizlerim', 'My exercises')}</a>
    <h1>${exName(k)}</h1>
    ${mine.map(a => `<div class="notice"><b>${B('Senin programın', 'Your programme')}</b>: ${daysText(a.days)} · ${doseText(a)}${isFuture(a) ? ` · ${B('başlangıç', 'from')} ${fmtDate(a.start)}` : ''}${a.note ? `<p class="note">${B('Fizyoterapistinden not', 'Note from your physiotherapist')}: ${Tmulti(a.note)}</p>` : ''}
      ${isFuture(a) ? '' : stoppedByFlag(a.id) ? `<p class="txt-flag">${B('Fizyoterapistin konuşana kadar bu egzersizi yapmamanı istedi.', 'Your physiotherapist asked you not to do this exercise until you have talked.')}</p>`
        : `<a class="v-btn v-btn--brand" href="${M(pid)}/record/${a.id}">${B('Kaydet ve gönder', 'Record and send')}</a>`}</div>`).join('')}
    ${FIELDS.map(sec).join('')}
    <section><h2>${B('FormCheck ne yapar?', 'What FormCheck does')}</h2><p>${auto}</p></section>
    <p class="muted hint">${B('Bu sayfayı fizyoterapistin yazdı', 'Written by your physiotherapist')} (${esc(i.updatedBy)}, ${fmtStamp(i.updatedAt)}). ${B('Sahte veride ilk metin örnek olarak yazıldı.', 'In the mock data the first text is an example.')}</p>` };
}
