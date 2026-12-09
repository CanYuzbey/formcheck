// Patient view (phone first). Redesign: four tabs (Today, Results, Messages, Exercises), one main action per screen,
// a back button on every screen below a tab. The old "Plan" tab is merged into Exercises (route 'programme' still works).
// Behaviour and stored data are unchanged except where REDESIGN-REPORT.md says otherwise.
import { $, $$, B, L, T, Tmulti, esc, fmtDate, fmtDateYear, fmtStamp, inDays, todayKey, addDays, mondayOf, rangeKeys, MON_FIRST, dowShort, dowLong, weekday, parseKey } from './util.js';
import { state, update, ex, isValidated, patient, assignment, session, sessionsOf, assignmentsOf, exInfo, isCurrent, isFuture, occurrences, repSummary, addMessage, stoppedByFlag } from './store.js';
import { go, toast, exName, daysText, sessionSummary, repTable, sourceNote, videoBox, patientReport, dangerBox, icon, noValLine } from './ui.js';
import { thread, FIELDS } from './physio.js';
import { recordPage } from './record.js';

const M = pid => '#/me/' + pid;
// items shown as "new" during this visit even after they were marked seen (avoids them vanishing on the re-render)
const fresh = new Set();
let freshPage = null;

// ---------- shell: back bar, title, tab bar ----------
function tabbar(pid, active) {
  const S = state();
  const unreadMsg = S.messages.filter(m => m.patientId === pid && m.from !== 'patient' && !m.readByPatient).length;
  const newFb = sessionsOf(pid).reduce((n, s) => n + s.feedback.filter(f => !f.seenByPatient).length + (s.danger && !s.danger.seenByPatient ? 1 : 0), 0);
  const item = (k, ic, tr, en, n) => `<a href="${M(pid)}/${k}" class="tab ${active === k ? 'is-active' : ''}" ${active === k ? 'aria-current="page"' : ''}>
      <span class="tab__icon">${icon(ic)}${n ? `<span class="tab__badge">${n}</span>` : ''}</span><span class="tab__label">${B(tr, en)}</span></a>`;
  return `<nav class="tabbar" aria-label="${L('Hasta menüsü', 'Patient menu')}">
    ${item('today', 'today', 'Bugün', 'Today', 0)}${item('feedback', 'results', 'Sonuçlar', 'Results', newFb)}
    ${item('messages', 'chat', 'Mesajlar', 'Messages', unreadMsg)}${item('exercises', 'list', 'Egzersizler', 'Exercises', 0)}</nav>`;
}
const wrap = (pid, active, inner) => ({ html: `<div class="phone">${inner.html}</div>${tabbar(pid, active)}`, bind: inner.bind });
// a screen below a tab: big back link (one step up) and the screen title
export const backbar = (href, tr, en) => `<a class="backlink" href="${href}">${icon('back')}<span>${B(tr, en)}</span></a>`;

export function render(parts) {
  const [pid, page = 'today', arg] = parts;
  if (freshPage !== page + arg) { fresh.clear(); freshPage = page + arg; }
  if (page === 'record' && assignment(arg)) return wrap(pid, 'today', recordPage(pid, arg));
  if (page === 'sent' && session(arg)) return wrap(pid, 'today', sentPage(pid, arg));
  if (page === 'session' && session(arg)) return wrap(pid, 'feedback', sessionPage(pid, arg));
  if (page === 'ex' && ex(arg)) return wrap(pid, 'exercises', exercisePage(pid, arg));
  const pages = { today, feedback, messages, exercises, programme: exercises };
  const key = pages[page] ? (page === 'programme' ? 'exercises' : page) : 'today';
  return wrap(pid, key, pages[key](pid));
}

export const patientDose = a => `${B(`${a.sets} set × ${a.reps} tekrar`, `${a.sets} sets × ${a.reps} reps`)}${a.side ? ` · ${a.side === 'l' ? B('sol taraf', 'left side') : B('sağ taraf', 'right side')}` : ''}`;
const stopLine = () => B('Fizyoterapistin konuşana kadar bu egzersizi yapmamanı istedi.', 'Your physiotherapist asked you not to do this exercise until you have talked.');

// ---------- Today ----------
function changeCards(pid) {
  const out = [];
  for (const a of assignmentsOf(pid).filter(a => !a.seenByPatient)) {
    const old = a.replaces ? assignment(a.replaces) : null;
    let head;
    if (a.stoppedAt) head = B('Durduruldu: ', 'Stopped: ') + exName(a.ex);
    else if (old && a.changeKind === 'replace') head = `${exName(old.ex)} → ${exName(a.ex)}`;
    else if (old) head = B('Değişti: ', 'Changed: ') + exName(a.ex);
    else head = B('Yeni egzersiz: ', 'New exercise: ') + exName(a.ex);
    const what = a.stoppedAt ? '' : `<p>${daysText(a.days)} · ${patientDose(a)}</p><p class="muted">${B('Başlangıç', 'Starts')} ${fmtDate(a.start, true)}${a.end ? ` · ${B('bitiş', 'ends')} ${fmtDate(a.end)}` : ''}</p>`;
    const was = old ? `<p class="muted">${B('Önceden', 'Before')}: ${exName(old.ex)}, ${daysText(old.days)} · ${patientDose(old)}</p>` : '';
    const note = a.stoppedAt ? a.endNote : a.note;
    out.push(`<section class="card card--change">
      <p class="eyebrow">${icon('info')} ${B('Programın değişti', 'Your programme changed')}</p>
      <h2>${head}</h2>${what}${was}
      ${note ? `<blockquote class="quote">${Tmulti(note)}</blockquote>` : ''}
      <button type="button" class="btn btn--secondary btn--block" data-seen-a="${a.id}">${B('Tamam, gördüm', 'OK, got it')}</button></section>`);
  }
  return out;
}

function today(pid) {
  const p = patient(pid), k = todayKey();
  const occ = occurrences(pid, k, k);
  const mon = mondayOf(k), week = occurrences(pid, mon, addDays(mon, 6));
  const sess = sessionsOf(pid);
  const dangers = sess.filter(s => s.danger && !s.danger.resolved);
  const newFb = sess.filter(s => s.feedback.some(f => !f.seenByPatient));
  const stopNow = new Set(occ.map(o => o.a.id).filter(stoppedByFlag));
  let heroUsed = false;
  const cards = occ.map(o => {
    const e = o.a.ex, stopped = stopNow.has(o.a.id);
    if (o.status === 'done') return `<section class="card card--done">
        <p class="eyebrow eyebrow--done">${icon('check')} ${B('Bugün yapıldı', 'Done today')}</p>
        <h2>${exName(e)}</h2><p class="muted">${patientDose(o.a)}</p>
        <a class="btn btn--secondary btn--block" href="${M(pid)}/session/${o.s.id}">${B('Sonucu gör', 'See the result')}</a></section>`;
    if (stopped) return `<section class="card card--stop">
        <p class="eyebrow eyebrow--flag">${icon('flag')} ${B('Şimdilik yapma', 'Do not do this for now')}</p>
        <h2>${exName(e)}</h2><p>${stopLine()}</p>
        <a class="btn btn--secondary btn--block" href="${M(pid)}/messages">${B('Fizyoterapistine yaz', 'Message your physiotherapist')}</a></section>`;
    const hero = !heroUsed; heroUsed = true;
    return `<section class="card ${hero ? 'card--hero' : ''}">
        <p class="eyebrow">${B('Bugünkü egzersiz', 'Today\'s exercise')}</p>
        <h2 class="${hero ? 'display' : ''}">${exName(e)}</h2>
        <p class="dose">${patientDose(o.a)}</p>
        ${o.a.note ? `<blockquote class="quote">${Tmulti(o.a.note)}</blockquote>` : ''}
        <a class="btn ${hero ? 'btn--go' : 'btn--primary'} btn--block btn--xl" href="${M(pid)}/record/${o.a.id}">${icon('play')}<span>${B('Başla', 'Start')}</span></a>
        <a class="textlink" href="${M(pid)}/ex/${e}">${B('Nasıl yapılır?', 'How do I do it?')}</a></section>`;
  }).join('');
  const strip = MON_FIRST.map((w, i) => {
    const d = addDays(mon, i), items = week.filter(o => o.date === d);
    const st = items.length ? (items.every(o => o.status === 'done') ? 'done' : items.some(o => o.status === 'missed') ? 'missed' : items.some(o => o.status === 'today') ? 'today' : items.some(o => o.status === 'done') ? 'done' : 'upcoming') : 'none';
    const mark = { done: icon('check'), missed: icon('cross'), today: '', upcoming: '', none: '' }[st];
    return `<li class="wday wday--${st} ${d === k ? 'is-today' : ''}"><span class="wday__d">${dowShort(w)}</span><span class="wday__mark">${mark || +d.slice(8)}</span></li>`;
  }).join('');
  const wDone = week.filter(o => o.status === 'done').length, wMissed = week.filter(o => o.status === 'missed').length, wAll = week.length;
  return { html: `
    <header class="hello"><h1>${B('Merhaba', 'Hello')}, ${esc(p.name.split(' ')[0])}</h1>
      <p class="muted">${(d => B(`${d.getDate()} ${['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık'][d.getMonth()]}, ${['Pazar','Pazartesi','Salı','Çarşamba','Perşembe','Cuma','Cumartesi'][d.getDay()]}`, `${['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'][d.getDay()]}, ${d.getDate()} ${['January','February','March','April','May','June','July','August','September','October','November','December'][d.getMonth()]}`))(parseKey(k))}</p></header>
    ${dangers.map(s => dangerBox(s, true, `<a class="btn btn--secondary btn--block" href="${M(pid)}/session/${s.id}">${B('Ne oldu? Oku', 'What happened? Read it')}</a>`)).join('')}
    ${changeCards(pid).join('')}
    ${newFb.length ? `<section class="card card--news"><p class="eyebrow">${icon('chat')} ${B('Fizyoterapistinden yeni not', 'New note from your physiotherapist')}</p>
      <ul class="linklist">${newFb.map(s => `<li><a href="${M(pid)}/session/${s.id}"><span><b>${exName(s.ex)}</b><span class="muted">${fmtStamp(s.at)}</span></span>${icon('next')}</a></li>`).join('')}</ul></section>` : ''}
    ${cards || `<section class="card card--rest"><h2>${B('Bugün egzersiz yok', 'No exercise today')}</h2><p class="muted">${B('Dinlen. Yarın görüşürüz.', 'Rest. See you tomorrow.')}</p></section>`}
    <section class="card card--plain">
      <h2 class="h3">${B('Bu hafta', 'This week')}</h2>
      <ol class="week">${strip}</ol>
      <p class="muted">${B(`${wAll} günden ${wDone} tanesi yapıldı${wMissed ? `, ${wMissed} kaçırıldı` : ''}.`, `${wDone} of ${wAll} done${wMissed ? `, ${wMissed} missed` : ''}.`)}</p>
    </section>
    <p class="appt">${icon('calendar')}<span>${B('Sonraki randevu', 'Next appointment')}: <b>${fmtDate(p.nextAppt, true)} ${p.nextAppt.slice(11, 16)}</b> <span class="muted">(${inDays(p.nextAppt.slice(0, 10))})</span></span></p>`,
    bind(root) { for (const b of $$('[data-seen-a]', root)) b.onclick = () => update(S => { S.assignments.find(a => a.id === b.dataset.seenA).seenByPatient = true; }); } };
}

// ---------- Results (sessions + feedback) ----------
function feedback(pid) {
  const sess = sessionsOf(pid);
  const toMark = [];
  for (const s of sess) { for (const f of s.feedback) if (!f.seenByPatient) { fresh.add(f.id); toMark.push(f.id); } if (s.danger && !s.danger.seenByPatient) { fresh.add('d' + s.id); toMark.push('d' + s.id); } }
  if (toMark.length) setTimeout(() => update(S => S.sessions.forEach(s => { if (s.patientId !== pid) return; s.feedback.forEach(f => { f.seenByPatient = true; }); if (s.danger) s.danger.seenByPatient = true; })), 0);
  const rows = sess.map(s => {
    const isNew = s.feedback.some(f => fresh.has(f.id)) || fresh.has('d' + s.id);
    const last = s.feedback[s.feedback.length - 1];
    const status = s.danger && !s.danger.resolved ? `<span class="status status--flag">${icon('flag')}${B('Riskli hareket', 'Unsafe movement')}</span>`
      : isNew ? `<span class="status status--new">${B('Yeni not', 'New note')}</span>`
      : s.reviewed ? `<span class="status">${icon('check')}${B('Bakıldı', 'Looked at')}</span>`
      : `<span class="status status--wait">${B('Henüz bakılmadı', 'Not looked at yet')}</span>`;
    return `<li><a class="rowcard ${isNew ? 'is-new' : ''}" href="${M(pid)}/session/${s.id}">
      <span class="rowcard__main"><b class="rowcard__title">${exName(s.ex)}</b><span class="muted">${fmtStamp(s.at)}</span>${status}
      ${last ? `<span class="rowcard__quote">“${Tmulti(last.text)}”</span>` : ''}</span>${icon('next')}</a></li>`;
  }).join('');
  return { html: `<h1 class="title">${B('Sonuçlarım', 'My results')}</h1>
    <ul class="rowlist">${rows || `<li class="muted">${B('Henüz kayıt yok.', 'Nothing recorded yet.')}</li>`}</ul>` };
}

function sessionPage(pid, sid) {
  const s = session(sid);
  const unseen = s.feedback.filter(f => !f.seenByPatient);
  for (const f of unseen) fresh.add(f.id);
  if (unseen.length || (s.danger && !s.danger.seenByPatient)) setTimeout(() => update(S => { const x = S.sessions.find(q => q.id === sid); x.feedback.forEach(f => { f.seenByPatient = true; }); if (x.danger) x.danger.seenByPatient = true; }), 0);
  const rs = repSummary(s), e = ex(s.ex);
  const big = !s.validated ? `<p class="bignum">${s.repsCounted} <small>${B('tekrar', 'reps')}</small></p>`
    : `<p class="bignum">${s.repsCounted} <small>${B('tekrar', 'reps')}</small></p><p class="bigline">${rs.flagged ? B(`${rs.flagged} tekrarda uyarı`, `${rs.flagged} with a warning`) : B('Uyarı yok', 'No warning')}</p>`;
  const auto = !s.validated ? `${noValLine()}<p>${s.video ? B('Fizyoterapistin videona bakacak.', 'Your physiotherapist will watch your video.')
      : B('Video gönderilmedi; fizyoterapistin formunu değerlendiremez.', 'No video was sent, so your physiotherapist cannot judge your form.')}</p>`
    : rs.flagged ? `<p>${B(`Uyarı: ${esc(e.feedback_tr)}`, `Warning: ${esc(e.feedback_en)}`)}</p><p class="muted">${B('Yalnızca bir kural kontrol edilir.', 'Only one rule is checked.')}</p>`
    : `<p>${B('Kontrol edilen kuralda sorun görülmedi.', 'No problem found on the one rule checked.')}</p><p class="muted">${B('Yalnızca bir kural kontrol edilir.', 'Only one rule is checked.')}</p>`;
  return { html: `${backbar(M(pid) + '/feedback', 'Sonuçlarım', 'My results')}
    <h1 class="title">${exName(s.ex)}</h1><p class="muted sub">${fmtStamp(s.at)}</p>
    ${dangerBox(s, true)}
    <section class="card card--plain"><h2 class="h3">${B('Fizyoterapistinden', 'From your physiotherapist')}</h2>
      ${s.feedback.length ? `<ol class="fblist">${s.feedback.map(f => `<li class="${fresh.has(f.id) ? 'is-new' : ''}"><p class="fblist__text">${Tmulti(f.text)}</p><p class="muted">${esc(state().physio.name)} · ${fmtStamp(f.at)}</p></li>`).join('')}</ol>`
        : `<p class="muted">${s.reviewed ? B('Baktı, yorum yazmadı.', 'Looked at it, no comment.') : B('Henüz bakmadı. Aynı gün bakmaya çalışır (simülasyon).', 'Not looked at yet. Aims to look the same day (simulation).')}</p>`}
      <a class="btn btn--primary btn--block" href="${M(pid)}/messages">${icon('chat')}<span>${B('Fizyoterapistine yaz', 'Message your physiotherapist')}</span></a></section>
    <section class="card card--plain"><h2 class="h3">${B('FormCheck sonucu', 'FormCheck result')}</h2>${big}${auto}
      <details class="more"><summary>${B('Tekrar tekrar göster', 'Show rep by rep')}</summary>${repTable(s)}</details>${sourceNote(s)}</section>
    <section class="card card--plain"><h2 class="h3">${B('Videon', 'Your video')}</h2>${s.video ? videoBox(s) : `<p class="muted">${B('Video gönderilmedi; yalnızca sonuçlar gönderildi.', 'Video not shared; only the results were sent.')}</p>`}</section>
    <section class="card card--plain"><h2 class="h3">${B('Senin bildirdiğin', 'What you reported')}</h2>${patientReport(s)}</section>` };
}

// after "Send": a plain confirmation, one button back to Today
function sentPage(pid, sid) {
  const s = session(sid);
  return { html: `<section class="done">
      <div class="done__mark">${icon('check')}</div>
      <h1 class="title">${B('Gönderildi', 'Sent')}</h1>
      <p class="lead">${B('Fizyoterapistin görecek.', 'Your physiotherapist will see it.')}</p>
      <p class="muted">${exName(s.ex)} · ${s.repsCounted} ${B('tekrar', 'reps')}${s.video ? '' : ` · ${B('video gönderilmedi', 'no video')}`}</p>
      <a class="btn btn--primary btn--block btn--xl" href="${M(pid)}/today">${B('Bugüne dön', 'Back to today')}</a>
      <a class="textlink" href="${M(pid)}/session/${sid}">${B('Sonucu gör', 'See the result')}</a></section>` };
}

// ---------- Messages ----------
function messages(pid) {
  const S = state();
  if (S.messages.some(m => m.patientId === pid && m.from !== 'patient' && !m.readByPatient))
    setTimeout(() => update(S2 => S2.messages.forEach(m => { if (m.patientId === pid && m.from !== 'patient') m.readByPatient = true; })), 0);
  return { html: `<h1 class="title">${B('Mesajlar', 'Messages')}</h1><p class="muted sub">${esc(S.physio.name)} · ${T(S.physio.clinic)}</p>
    ${thread(pid, 'patient')}
    <form class="composer composer--big" id="meMsgForm"><label class="h3" for="meMsg">${B('Fizyoterapistine yaz', 'Write to your physiotherapist')}</label>
      <textarea id="meMsg" rows="3"></textarea>
      <button class="btn btn--primary btn--block btn--xl" type="submit">${icon('send')}<span>${B('Gönder', 'Send')}</span></button></form>
    <p class="callout">${B('Acil bir durumda uygulamayı değil <b>112</b>\'yi ara.', 'In an emergency call <b>112</b>, not the app.')}</p>
    <p class="placeholder">${B(`Yer tutucu (henüz çalışmıyor): fizyoterapistin izindeyken burada "${esc(S.physio.name)} izinde; mesajını meslektaşı ${esc(S.colleague.name)} yanıtlayacak" yazacak.`, `Placeholder (not built yet): when your physiotherapist is away, this will say "${esc(S.physio.name)} is away; their colleague ${esc(S.colleague.name)} will answer".`)}</p>`,
    bind(root) { $('#meMsgForm', root).onsubmit = e => { e.preventDefault(); const v = $('#meMsg', root).value.trim(); if (!v) { $('#meMsg', root).focus(); return; } addMessage(pid, 'patient', v); toast(L('Mesaj gönderildi.', 'Message sent.')); }; } };
}

// ---------- Exercises (my exercises + calendar; replaces the old Plan tab) ----------
function exercises(pid) {
  const all = assignmentsOf(pid).sort((a, b) => b.start.localeCompare(a.start));
  const cur = all.filter(a => isCurrent(a) || isFuture(a)), past = all.filter(a => !isCurrent(a) && !isFuture(a));
  const mine = [...new Set(cur.map(a => a.ex))];
  const k = todayKey(), mon = mondayOf(k);
  const occ = occurrences(pid, mon, addDays(mon, 13));
  const stName = { done: B('yapıldı', 'done'), missed: B('kaçırıldı', 'missed'), today: B('bugün', 'today'), upcoming: B('planlı', 'planned') };
  const days = rangeKeys(mon, addDays(mon, 13)).map(d => {
    const items = occ.filter(o => o.date === d);
    if (!items.length) return '';
    return `<li class="dayrow ${d === k ? 'is-today' : ''}"><span class="dayrow__d">${fmtDate(d, true)}</span><span class="dayrow__items">${items.map(o => `<span class="st st--${o.status}">${exName(o.a.ex)} · ${stName[o.status]}</span>`).join('')}</span></li>`;
  }).join('');
  const others = Object.keys(state().exerciseInfo).filter(x => !mine.includes(x));
  return { html: `<h1 class="title">${B('Egzersizlerim', 'My exercises')}</h1>
    ${cur.map(a => `<section class="card card--plain excard">
      <h2>${exName(a.ex)}</h2>
      ${isValidated(a.ex) ? '' : noValLine()}
      <p class="dose">${daysText(a.days)} · ${patientDose(a)}</p>
      <p class="muted">${isFuture(a) ? `${B('Başlangıç', 'Starts')} ${fmtDate(a.start, true)}` : `${fmtDateYear(a.start)} – ${a.end ? fmtDateYear(a.end) : B('süresiz', 'open-ended')}`}</p>
      ${a.note ? `<blockquote class="quote">${Tmulti(a.note)}</blockquote>` : ''}
      <a class="btn btn--secondary btn--block" href="${M(pid)}/ex/${a.ex}">${B('Nasıl yapılır?', 'How do I do it?')}</a></section>`).join('') || `<p class="muted">${B('Atanmış egzersiz yok.', 'Nothing assigned.')}</p>`}
    <section class="card card--plain"><h2 class="h3">${B('Takvim: bu hafta ve gelecek hafta', 'Calendar: this week and next')}</h2><ul class="dayrows">${days || `<li class="muted">—</li>`}</ul></section>
    ${past.length ? `<details class="more more--card"><summary>${B('Önceki egzersizler', 'Earlier exercises')}</summary><ul class="pastlist">${past.map(a => `<li><b>${exName(a.ex)}</b> <span class="muted">${fmtDate(a.start)} – ${fmtDate(a.end)}</span>
      ${a.replacedBy && assignment(a.replacedBy) ? `<div class="muted">${B('Yerine', 'Followed by')}: ${exName(assignment(a.replacedBy).ex)}${assignment(a.replacedBy).note ? ` · ${Tmulti(assignment(a.replacedBy).note)}` : ''}</div>` : ''}
      ${a.endNote ? `<div class="muted">${Tmulti(a.endNote)}</div>` : ''}</li>`).join('')}</ul></details>` : ''}
    ${others.length ? `<details class="more more--card"><summary>${B('Diğer egzersiz sayfaları', 'Other exercise pages')}</summary><ul class="linklist">${others.map(x => `<li><a href="${M(pid)}/ex/${x}"><span><b>${exName(x)}</b>${isValidated(x) ? '' : `<span class="muted">${B('doğrulanmadı, otomatik geri bildirim yok', 'not validated, no automatic feedback')}</span>`}</span>${icon('next')}</a></li>`).join('')}</ul></details>` : ''}` };
}

function exercisePage(pid, k) {
  const i = exInfo(k), mine = assignmentsOf(pid).filter(x => x.ex === k && (isCurrent(x) || isFuture(x))).sort((x, y) => x.start.localeCompare(y.start));
  const auto = isValidated(k)
    ? `<p>${B('FormCheck tekrarlarını sayar ve tek bir kuralı kontrol eder:', 'FormCheck counts your reps and checks one rule:')}</p><p class="bigline">${B(esc(ex(k).feedback_tr), esc(ex(k).feedback_en))}</p><p class="muted">${B('Diğer hataları görmez.', 'It does not see other mistakes.')}</p>`
    : `${noValLine()}<p>${B('FormCheck bu egzersizde yalnızca tekrarlarını sayar. Formunu fizyoterapistin videodan değerlendirir.', 'For this exercise FormCheck only counts your reps. Your physiotherapist judges your form from the video.')}</p>`;
  const sec = ([f, tr, en]) => i[f] && (i[f].tr || i[f].en) ? `<section class="prose"><h2 class="h3">${B(tr, en)}</h2><p>${Tmulti(i[f])}</p></section>` : '';
  return { html: `${backbar(M(pid) + '/exercises', 'Egzersizlerim', 'My exercises')}
    <h1 class="title">${exName(k)}</h1>
    ${mine.map(a => `<section class="card ${isFuture(a) || stoppedByFlag(a.id) ? 'card--plain' : 'card--hero'}">
      <p class="eyebrow">${B('Senin programın', 'Your programme')}</p>
      <p class="dose">${daysText(a.days)} · ${patientDose(a)}${isFuture(a) ? ` · ${B('başlangıç', 'from')} ${fmtDate(a.start)}` : ''}</p>
      ${a.note ? `<blockquote class="quote">${Tmulti(a.note)}</blockquote>` : ''}
      ${isFuture(a) ? '' : stoppedByFlag(a.id) ? `<p class="flagline">${icon('flag')}<b>${stopLine()}</b></p>`
        : `<a class="btn btn--go btn--block btn--xl" href="${M(pid)}/record/${a.id}">${icon('play')}<span>${B('Başla', 'Start')}</span></a>`}</section>`).join('')}
    ${FIELDS.map(sec).join('')}
    <section class="card card--plain"><h2 class="h3">${B('FormCheck ne yapar?', 'What FormCheck does')}</h2>${auto}</section>
    <p class="muted small">${B('Bu sayfayı fizyoterapistin yazdı', 'Written by your physiotherapist')} (${esc(i.updatedBy)}, ${fmtStamp(i.updatedAt)}). ${B('Sahte veride ilk metin örnek olarak yazıldı.', 'In the mock data the first text is an example.')}</p>` };
}
