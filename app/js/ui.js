// Shared view pieces used by both the patient and the physiotherapist view. They return HTML strings; styling lives in
// css/app.css and only uses class names, so the look can be replaced without touching behaviour.
import { $, B, T, esc, fmtDate, fmtStamp, MON_FIRST, dowShort } from './util.js';
import { ex, isValidated, repSummary } from './store.js';
import { SAMPLE_CLIP } from './sample-result.js';

let rerender = () => {};
export const setRerender = fn => { rerender = fn; };
export function go(h) { if (location.hash === h) rerender(); else location.hash = h; }
let toastTimer;
export function toast(msg) {
  const t = $('#toast'); t.textContent = msg; t.hidden = false;
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.hidden = true; }, 2600);
}

export const exName = id => { const e = ex(id); return e ? B(esc(e.name_tr), esc(e.name_en)) : '?'; };
export const sideText = side => side === 'l' ? B('sol', 'left') : side === 'r' ? B('sağ', 'right') : '';
export function valBadge(id) {
  return isValidated(id)
    ? `<span class="badge badge--val">${B('otomatik geri bildirim var', 'automatic feedback')}</span>`
    : `<span class="badge badge--noval">${B('doğrulanmadı, otomatik geri bildirim yok', 'not validated, no automatic feedback')}</span>`;
}
export function daysText(days) {
  const d = [...days].sort((a, b) => MON_FIRST.indexOf(a) - MON_FIRST.indexOf(b));
  if (d.length === 7) return B('her gün', 'every day');
  return d.map(dowShort).join(', ');
}
export function doseText(a) {
  const side = a.side ? ` · ${sideText(a.side)}` : '';
  return `${a.sets} × ${a.reps}${side}`;
}
export function assignmentLine(a) {
  return `${daysText(a.days)} · ${doseText(a)} · ${fmtDate(a.start)} – ${a.end ? fmtDate(a.end) : B('süresiz', 'open-ended')}`;
}

// ---------- session results ----------
const VERDICT = {
  ok: ['v-ok', B('sorun görülmedi', 'no problem found')],
  flag: ['v-flag', B('kural uyarısı', 'rule flag')],
  unsure: ['v-unsure', B('emin değil', 'not sure')],
  none: ['v-none', B('geri bildirim yok', 'no feedback')],
};
export function sessionSummary(s) {
  const counted = `${s.repsCounted} ${B('tekrar sayıldı', 'reps counted')} <span class="muted">(${B('hedef', 'target')} ${s.repsTarget})</span>`;
  const rs = repSummary(s);
  if (!rs) return `${counted} · <span class="muted">${B('otomatik geri bildirim yok', 'no automatic feedback')}</span>`;
  const cls = rs.flagged ? 'txt-flag' : 'txt-ok';
  return `${counted} · <span class="${cls}">${B(`${rs.checked} tekrarın ${rs.flagged} tanesinde kural uyarısı`, `${rs.flagged} of ${rs.checked} reps flagged by the rule`)}</span>`;
}
export function repTable(s, { showLabel = false } = {}) {
  const e = ex(s.ex);
  if (!s.validated) {
    return `<div class="notice notice--noval"><b>${B('Kural doğrulanmadı, otomatik geri bildirim yok.', 'Rule not validated, no automatic feedback.')}</b>
      <p>${B('Bu egzersiz için FormCheck yalnızca tekrar sayar. Formu fizyoterapist videodan değerlendirir.', 'For this exercise FormCheck only counts reps. The physiotherapist judges the form from the video.')}</p></div>`;
  }
  const rule = `<p class="muted">${B('Kontrol edilen tek kural', 'The one rule checked')}: <b>${B(esc(e.feedback_tr), esc(e.feedback_en))}</b> ${B('Eşik', 'Threshold')} <span class="mono">${e.threshold.toFixed(2)}</span>; ${B('skor eşiğin üstündeyse uyarı', 'score above the threshold gives a flag')}.</p>`;
  const rows = s.reps.map(r => {
    const [cls, lab] = VERDICT[r.v] || VERDICT.none;
    const label = showLabel && r.label ? `<td>${r.label === 'correct' ? B('doğru', 'correct') : B('yanlış', 'incorrect')}</td>` : (showLabel ? '<td></td>' : '');
    return `<tr><td class="mono">${r.n}</td><td class="mono">${r.score == null ? '—' : r.score.toFixed(2)}</td><td class="${cls}">${lab}</td>${label}</tr>`;
  }).join('');
  const labHead = showLabel ? `<th>${B('Veri etiketi', 'Dataset label')}</th>` : '';
  return `${rule}<div class="tablewrap"><table class="reps"><thead><tr><th>#</th><th>${B('Skor', 'Score')}</th><th>${B('Sonuç', 'Result')}</th>${labHead}</tr></thead><tbody>${rows}</tbody></table></div>`;
}
export function sourceNote(s) {
  if (s.source === 'sample-checker') return `<p class="srcnote">${B('Simülasyon: skorlar, FormCheck kontrolcüsünün örnek klip üzerindeki gerçek çıktısı (demo/index.html ile önceden hesaplandı). Hastanın kendi hareketi değil.', 'Simulation: scores are the real FormCheck checker output on the sample clip (precomputed with demo/index.html). Not the patient\'s own movement.')}</p>`;
  if (s.source === 'sample-mock') return `<p class="srcnote">${s.validated ? B('Simülasyon: tekrar sayısı ve skorlar uydurma (sahte) sayılar; kontrolcü çalıştırılmadı.', 'Simulation: rep count and scores are made-up (mock) numbers; the checker was not run.')
    : B('Simülasyon: tekrar sayısı uydurma (sahte); kontrolcü çalıştırılmadı.', 'Simulation: the rep count is a made-up (mock) number; the checker was not run.')}</p>`;
  return `<p class="srcnote">${B('Sahte veri: bu seansın tekrar sayısı ve skorları rastgele üretildi.', 'Mock data: this session\'s rep count and scores were generated at random.')}</p>`;
}
export function videoBox(s) {
  if (!s.video) return `<div class="notice">${B('Video paylaşılmadı: hasta yalnızca sonuçları gönderdi.', 'Video not shared: the patient sent the results only.')}</div>`;
  const isSquat = String(s.ex) === '6';
  const cap = isSquat
    ? B('Örnek klip (REHAB24-6, kişi 6, squat) hastanın videosunun yerine geçiyor.', 'Sample clip (REHAB24-6, person 6, squat) stands in for the patient\'s video.')
    : B('Yer tutucu video: veri setinden bir squat klibi. Gerçek uygulamada burada hastanın bu egzersizi yaptığı video olur.', 'Placeholder video: a squat clip from the dataset. In a real app this is the patient\'s video of this exercise.');
  return `<figure class="video"><video src="${SAMPLE_CLIP}" controls playsinline preload="metadata" muted></video><figcaption>${cap}</figcaption></figure>`;
}
const DIFF = [null, B('çok kolay', 'very easy'), B('kolay', 'easy'), B('uygun', 'about right'), B('zor', 'hard'), B('çok zor', 'too hard')];
export const diffText = d => d ? DIFF[d] : '—';
export const painText = p => p == null ? '—' : `<span class="pain ${p >= 6 ? 'pain--high' : ''}">${p}/10${p >= 6 ? ` <small>${B('yüksek', 'high')}</small>` : ''}</span>`;
export function patientReport(s) {
  return `<dl class="kv">
    <div><dt>${B('Ağrı (seans sonrası)', 'Pain (after session)')}</dt><dd>${painText(s.pain)}</dd></div>
    <div><dt>${B('Zorluk', 'Difficulty')}</dt><dd>${diffText(s.difficulty)}</dd></div>
    <div><dt>${B('Hastanın notu', 'Patient\'s note')}</dt><dd>${s.comment ? T(s.comment) : '—'}</dd></div>
  </dl>`;
}
// The physiotherapist's dangerous-movement flag. Orange is used for this flag and nowhere else in the app.
export function dangerBox(s, forPatient = false, extra = '') {
  if (!s.danger) return '';
  const d = s.danger;
  const head = forPatient
    ? (d.stopExercise && !d.resolved ? B('Dur: bu egzersizi şimdilik yapma', 'Stop: do not do this exercise for now') : B('Fizyoterapistin bu hareketi riskli buldu', 'Your physiotherapist found this movement unsafe'))
    : B('Tehlikeli hareket olarak işaretlendi', 'Flagged as dangerous movement');
  const stop = d.stopExercise ? `<p><b>${B('Konuşana kadar bu egzersizi yapma.', 'Do not do this exercise until you have talked.')}</b></p>` : '';
  const res = d.resolved ? `<p class="muted">${B('Kapatıldı', 'Resolved')} ${fmtStamp(d.resolvedAt)}</p>` : '';
  return `<section class="flagbox ${d.resolved ? 'is-resolved' : ''}"><p class="flagbox__head">${icon('flag')}<b>${head}</b></p>
    <p class="flagbox__ex">${exName(s.ex)} · ${fmtStamp(s.at)}</p><blockquote class="quote">${T(d.reason)}</blockquote>${forPatient ? '' : stop}
    <p class="muted">${B('İşaretlendi', 'Flagged')} ${fmtStamp(d.at)}</p>${res}${extra}</section>`;
}

// "not validated, no automatic feedback": an honesty requirement, always shown in full on the four exercises without a validated rule
export const noValLine = () => `<p class="noval">${icon('info')}<span>${B('Doğrulanmadı, otomatik geri bildirim yok', 'Not validated, no automatic feedback')}</span></p>`;

// line icons (24 px grid, stroke = currentColor)
const IC = {
  today: '<rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/><circle cx="12" cy="15" r="1.6" fill="currentColor" stroke="none"/>',
  calendar: '<rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
  results: '<rect x="3.5" y="3.5" width="17" height="17" rx="4"/><path d="M7.5 12.5l3 3 6-6.5"/>',
  chat: '<path d="M4 6.5a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v7a3 3 0 0 1-3 3h-6l-4.5 4v-4H7a3 3 0 0 1-3-3z"/>',
  list: '<circle cx="12" cy="4.8" r="2"/><path d="M12 7.5v6.5M12 14l-3.5 6.5M12 14l3.5 6.5M6.5 10.5h11"/>',
  back: '<path d="M15 5l-7 7 7 7"/>',
  next: '<path d="M9 5l7 7-7 7"/>',
  play: '<path d="M8 5.5v13l10.5-6.5z" fill="currentColor"/>',
  check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  cross: '<path d="M7 7l10 10M17 7L7 17"/>',
  flag: '<path d="M5.5 21V4M5.5 4.5h11l-2 4 2 4h-11"/>',
  info: '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5M12 7.6v.2"/>',
  send: '<path d="M4 12l16-8-6 16-2.5-6.5z"/>',
  camera: '<rect x="3" y="6.5" width="13" height="11" rx="2.5"/><path d="M16 10.5l5-3v9l-5-3"/>',
};
export const icon = n => `<svg class="ic ic--${n}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${IC[n] || ''}</svg>`;

// ---------- tiny SVG charts (no library) ----------
export function barChart(items, { max, label }) {
  // items: [{x: label html-free text, v: value 0..max, sub: text}]
  const W = 320, H = 120, pad = 22, bw = (W - pad) / items.length;
  const bars = items.map((it, i) => {
    const h = it.v == null ? 0 : (H - 30) * it.v / max;
    const x = pad + i * bw + 4, y = H - 18 - h;
    return `<g><rect class="bar ${it.v == null ? 'bar--empty' : ''}" x="${x}" y="${it.v == null ? H - 20 : y}" width="${bw - 8}" height="${it.v == null ? 2 : Math.max(h, 1)}"><title>${esc(it.title || '')}</title></rect>
      <text class="ax" x="${x + (bw - 8) / 2}" y="${H - 4}" text-anchor="middle">${esc(it.x)}</text>
      <text class="val" x="${x + (bw - 8) / 2}" y="${(it.v == null ? H - 20 : y) - 4}" text-anchor="middle">${esc(it.sub ?? '')}</text></g>`;
  }).join('');
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}">${bars}</svg>`;
}
export function lineChart(points, { min = 0, max, label, threshold = null, yfmt = v => v }) {
  // points: [{x: 0..1 position, y, title}]
  const W = 320, H = 130, l = 30, r = 8, top = 10, bot = 22;
  const X = p => l + p * (W - l - r), Y = v => top + (H - top - bot) * (1 - (v - min) / (max - min));
  const path = points.map((p, i) => `${i ? 'L' : 'M'}${X(p.x).toFixed(1)},${Y(p.y).toFixed(1)}`).join(' ');
  const dots = points.map(p => `<circle class="dot ${p.cls || ''}" cx="${X(p.x).toFixed(1)}" cy="${Y(p.y).toFixed(1)}" r="3.5"><title>${esc(p.title || '')}</title></circle>`).join('');
  const th = threshold == null ? '' : `<line class="thr" x1="${l}" x2="${W - r}" y1="${Y(threshold)}" y2="${Y(threshold)}"/>`;
  const axis = `<text class="ax" x="${l - 4}" y="${Y(max) + 4}" text-anchor="end">${esc(yfmt(max))}</text><text class="ax" x="${l - 4}" y="${Y(min)}" text-anchor="end">${esc(yfmt(min))}</text>
    <line class="axis" x1="${l}" x2="${W - r}" y1="${Y(min)}" y2="${Y(min)}"/>`;
  const xl = points.length ? `<text class="ax" x="${l}" y="${H - 4}">${esc(points[0].xl || '')}</text><text class="ax" x="${W - r}" y="${H - 4}" text-anchor="end">${esc(points[points.length - 1].xl || '')}</text>` : '';
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}">${axis}${th}<path class="line" d="${path}"/>${dots}${xl}</svg>`;
}
