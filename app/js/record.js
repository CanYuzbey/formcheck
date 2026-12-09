// Patient "record and send" flow. SIMULATED: no camera is opened and nothing is uploaded. The sample clip from the demo
// plays as the "recording". Squat sessions get the real checker output on that clip (sample-result.js); leg abduction
// gets made-up scores (labelled mock); the four unvalidated exercises get a rep count only.
// The real checker (demo/index.html) can be opened in a new tab; its results are not carried back into this app.
// Redesign: the old three steps (ready, recording, result + form) are five one-question steps:
//   1 ready (place the phone) -> 2 recording -> 3 result -> 4 how did it feel (pain, difficulty) -> 5 send (note, video).
// The back button always goes one step back. What is stored on Send is unchanged.
import { $, $$, B, L, T, Tmulti, esc, nowStamp, rng } from './util.js';
import { cfg, ex, assignment, exInfo, addSession, stoppedByFlag } from './store.js';
import { go, exName, repTable, icon, noValLine } from './ui.js';
import { SAMPLE_CLIP, SAMPLE_SQUAT_REPS } from './sample-result.js';
import { backbar, patientDose } from './patient.js';

const flows = {};   // aid -> { step, result, pain, diff, comment, video }
export function clearFlows() { for (const k of Object.keys(flows)) delete flows[k]; }

function simulateResult(a) {
  const e = ex(a.ex), target = a.sets * a.reps;
  if (String(a.ex) === '6') {
    const reps = SAMPLE_SQUAT_REPS.map(r => ({ ...r }));
    return { reps, repsCounted: reps.length, repsTarget: target, validated: true, source: 'sample-checker' };
  }
  const R = rng(Date.now() & 0xffff);
  const reps = [];
  for (let i = 1; i <= target; i++) {
    if (!e.validated) { reps.push({ n: i, score: null, v: 'none' }); continue; }
    const sc = Math.max(0, e.threshold * (0.6 + R() * 0.6));
    reps.push({ n: i, score: Math.round(sc * 100) / 100, v: sc > e.threshold ? 'flag' : 'ok' });
  }
  return { reps, repsCounted: target, repsTarget: target, validated: !!e.validated, source: 'sample-mock' };
}

const STEPS = ['ready', 'rec', 'result', 'feel', 'send'];
const stepper = step => { const i = STEPS.indexOf(step); return `<p class="stepper" aria-label="${L('Adım', 'Step')} ${i + 1} / 5"><span>${B('Adım', 'Step')} ${i + 1} / 5</span>${STEPS.map((s, j) => `<i class="${j <= i ? 'on' : ''}"></i>`).join('')}</p>`; };

export function recordPage(pid, aid) {
  const a = assignment(aid), e = ex(a.ex), info = exInfo(a.ex);
  const f = flows[aid] || (flows[aid] = { step: 'ready', result: null, pain: null, diff: null, comment: '', video: true });
  const today = `#/me/${pid}/today`;
  const to = step => () => { f.step = step; go(location.hash); scrollTo(0, 0); };
  // on the question steps the question is the biggest text; the exercise name becomes a small line above it
  const head = (backHtml, step) => `${backHtml}${stepper(step)}${step === 'feel' || step === 'send' ? `<p class="eyebrow">${exName(a.ex)}</p>` : `<h1 class="title">${exName(a.ex)}</h1>`}`;
  const stepBack = (tr, en) => `<button type="button" class="backlink" id="stepBack">${icon('back')}<span>${B(tr, en)}</span></button>`;

  if (stoppedByFlag(aid)) return { html: `${backbar(today, 'Bugün', 'Today')}<h1 class="title">${exName(a.ex)}</h1>
    <section class="flagbox"><p class="flagbox__head">${icon('flag')}<b>${B('Fizyoterapistin konuşana kadar bu egzersizi yapmamanı istedi.', 'Your physiotherapist asked you not to do this exercise until you have talked.')}</b></p>
    <a class="btn btn--secondary btn--block" href="#/me/${pid}/messages">${B('Fizyoterapistine yaz', 'Message your physiotherapist')}</a></section>` };

  // ---- 1. ready: place the phone ----
  if (f.step === 'ready') return { html: `${head(backbar(today, 'Bugün', 'Today'), 'ready')}
    <p class="dose">${patientDose(a)}</p>
    <section class="card card--plain"><h2 class="h3">${icon('camera')} ${B('Telefonu yerleştir', 'Place your phone')}</h2><p>${Tmulti(info.camera)}</p></section>
    ${a.note ? `<section class="card card--plain"><h2 class="h3">${B('Fizyoterapistinden not', 'Note from your physiotherapist')}</h2><blockquote class="quote">${Tmulti(a.note)}</blockquote></section>` : ''}
    ${e.validated ? '' : noValLine()}
    <div class="actionbar"><button type="button" class="btn btn--primary btn--block btn--xl" id="recStart">${icon('play')}<span>${B('Kaydı başlat', 'Start recording')}</span></button></div>
    <p class="simnote"><b>${B('Simülasyon', 'Simulation')}:</b> ${B('Kamera açılmaz, video yüklenmez. Örnek klip (veri setinden bir squat) senin kaydının yerine oynar.', 'No camera opens and no video is uploaded. The sample clip (a squat from the dataset) plays in place of your recording.')}
      ${String(a.ex) === '6' ? B('Sonuçlar, FormCheck kontrolcüsünün bu klip üzerindeki gerçek çıktısıdır.', 'The results are the real FormCheck checker output on this clip.')
        : e.validated ? B('Bu egzersizin skorları uydurma (sahte) sayılardır.', 'Scores for this exercise are made-up (mock) numbers.')
        : B('Bu egzersiz için yalnızca tekrar sayısı gösterilir.', 'For this exercise only a rep count is shown.')}
      <a href="../demo/" target="_blank" rel="noopener">${B('Gerçek kontrolcüyü dene ↗', 'Try the real checker ↗')}</a>
      ${B('(yeni sekmede; sonuçları bu uygulamaya aktarılmaz)', '(new tab; its results are not carried into this app)')}</p>`,
    bind(root) { $('#recStart', root).onclick = () => { f.step = 'rec'; f.result = simulateResult(a); go(location.hash); scrollTo(0, 0); }; } };

  // ---- 2. recording ----
  if (f.step === 'rec') {
    // live counter while the clip plays: squat uses the clip's annotated rep end frames (30 fps) with the real verdicts
    const ends = cfg().sample.reps.map(r => (r[1] + 1) / 30);
    return { html: `${head(stepBack('Geri', 'Back'), 'rec')}
      <div class="recstage"><video id="recVideo" src="${SAMPLE_CLIP}" playsinline muted autoplay></video>
        <div class="recbadge"><i></i>${B('KAYIT · simülasyon', 'REC · simulated')}</div>
</div>
      <div class="recpanel"><p class="reccount"><span id="recN">0</span><small>/ ${f.result.repsTarget} ${B('tekrar', 'reps')}</small></p>
        <p class="recfb" id="recFb" aria-live="polite"></p></div>
      ${String(a.ex) === '6' ? '' : `<p class="muted small">${B('Yer tutucu klip: veri setinden bir squat. Sayaç simüle edilir.', 'Placeholder clip: a squat from the dataset. The counter is simulated.')}</p>`}
      <button type="button" class="btn btn--primary btn--block btn--xl" id="recStop">${B('Bitir', 'Finish')}</button>
      <button type="button" class="btn btn--ghost btn--block" id="recCancel">${B('Vazgeç', 'Cancel')}</button>`,
      bind(root) {
        const v = $('#recVideo', root), r = f.result;
        // the page may be replaced while the clip still plays (Finish, Cancel, navigation, a re-render): stop it then
        const gone = () => { if (v.isConnected) return false; v.pause(); v.removeAttribute('src'); v.load(); return true; };
        const done = () => { if (gone()) return; f.step = 'result'; go(location.hash); scrollTo(0, 0); };
        v.addEventListener('timeupdate', () => {
          if (gone()) return;
          const t = v.currentTime;
          let n = String(a.ex) === '6' ? ends.filter(x => x <= t).length : Math.min(r.repsCounted, Math.floor(t / (v.duration || 31) * r.repsCounted));
          n = Math.min(n, r.reps.length);
          $('#recN', root).textContent = n;
          const last = r.reps[n - 1];
          const fb = $('#recFb', root);
          if (!last) { fb.className = 'recfb'; fb.innerHTML = ''; }
          else if (last.v === 'flag') { fb.className = 'recfb is-flag'; fb.innerHTML = B(esc(e.feedback_tr), esc(e.feedback_en)); }
          else if (last.v === 'ok') { fb.className = 'recfb is-ok'; fb.innerHTML = B('Bu kuralda sorun görülmedi.', 'No problem found on this rule.'); }
          else { fb.className = 'recfb'; fb.innerHTML = B('Geri bildirim yok (kural doğrulanmadı).', 'No feedback (rule not validated).'); }
        });
        v.addEventListener('ended', done);
        v.play().catch(() => {});
        $('#recStop', root).onclick = () => { v.pause(); done(); };
        const cancel = () => { v.pause(); f.step = 'ready'; go(location.hash); scrollTo(0, 0); };
        $('#recCancel', root).onclick = cancel; $('#stepBack', root).onclick = cancel;
      } };
  }

  const r = f.result;
  const sess = { ...r, ex: a.ex };

  // ---- 3. result ----
  if (f.step === 'result') {
    const flagged = r.validated ? r.reps.filter(x => x.v === 'flag').length : 0;
    return { html: `${head(stepBack('Yeniden kaydet', 'Record again'), 'result')}
      <section class="card card--plain result">
        <p class="bignum">${r.repsCounted} <small>/ ${r.repsTarget} ${B('tekrar', 'reps')}</small></p>
        ${r.validated ? `<p class="bigline">${flagged ? B(`${flagged} tekrarda uyarı`, `${flagged} with a warning`) : B('Uyarı yok', 'No warning')}</p>
          ${flagged ? `<p>${B(`Uyarı: ${esc(e.feedback_tr)}`, `Warning: ${esc(e.feedback_en)}`)}</p>` : ''}<p class="muted">${B('Yalnızca bir kural kontrol edilir.', 'Only one rule is checked.')}</p>`
          : `${noValLine()}<p>${B('FormCheck yalnızca tekrarları saydı. Formunu fizyoterapistin videodan değerlendirir.', 'FormCheck only counted your reps. Your physiotherapist judges your form from the video.')}</p>`}
        ${r.validated ? `<details class="more"><summary>${B('Tekrar tekrar göster', 'Show rep by rep')}</summary>${repTable(sess)}</details>` : ''}
        <p class="srcnote">${r.source === 'sample-checker' ? B('Simülasyon: örnek klip üzerindeki gerçek kontrolcü çıktısı.', 'Simulation: real checker output on the sample clip.') : B('Simülasyon: sahte sayılar.', 'Simulation: mock numbers.')}</p></section>
      <div class="actionbar"><button type="button" class="btn btn--primary btn--block btn--xl" id="toFeel">${B('Devam', 'Continue')}</button></div>`,
      bind(root) { $('#stepBack', root).onclick = to('ready'); $('#toFeel', root).onclick = to('feel'); } };
  }

  // ---- 4. how did it feel ----
  if (f.step === 'feel') {
    const pains = Array.from({ length: 11 }, (_, i) => `<label class="painopt"><input type="radio" name="pain" value="${i}" ${f.pain === i ? 'checked' : ''}><span>${i}</span></label>`).join('');
    const diffs = [[1, 'çok kolay', 'very easy'], [2, 'kolay', 'easy'], [3, 'uygun', 'about right'], [4, 'zor', 'hard'], [5, 'çok zor', 'too hard']]
      .map(([v, tr, en]) => `<label class="diffopt"><input type="radio" name="diff" value="${v}" ${f.diff === v ? 'checked' : ''}><span>${B(tr, en)}</span></label>`).join('');
    return { html: `${head(stepBack('Geri', 'Back'), 'feel')}
      <form id="feelForm" class="form">
        <fieldset><legend class="qtitle">${B('Ağrın şimdi kaç?', 'How much pain now?')}</legend><p class="muted">${B('0 = hiç yok, 10 = dayanılmaz', '0 = none, 10 = worst')}</p><div class="painscale">${pains}</div></fieldset>
        <fieldset><legend class="qtitle">${B('Ne kadar zordu?', 'How hard was it?')}</legend><div class="diffscale">${diffs}</div></fieldset>
        <div class="actionbar"><p id="feelErr" class="error" role="alert"></p><button type="submit" class="btn btn--primary btn--block btn--xl">${B('Devam', 'Continue')}</button></div></form>`,
      bind(root) {
        const keep = () => { const p = $('input[name=pain]:checked', root), d = $('input[name=diff]:checked', root); f.pain = p ? +p.value : null; f.diff = d ? +d.value : null; };
        $('#feelForm', root).addEventListener('change', () => { keep(); $('#feelErr', root).textContent = ''; });
        $('#stepBack', root).onclick = () => { keep(); f.step = 'result'; go(location.hash); scrollTo(0, 0); };
        $('#feelForm', root).onsubmit = ev => {
          ev.preventDefault(); keep();
          if (f.pain == null || f.diff == null) { $('#feelErr', root).textContent = f.pain == null ? L('Ağrını seç (0–10).', 'Pick your pain (0–10).') : L('Ne kadar zor olduğunu seç.', 'Pick how hard it was.'); return; }
          f.step = 'send'; go(location.hash); scrollTo(0, 0);
        };
      } };
  }

  // ---- 5. send ----
  return { html: `${head(stepBack('Geri', 'Back'), 'send')}
    <form id="sendForm" class="form">
      <h1 class="title">${B('Fizyoterapistine gönder', 'Send to your physiotherapist')}</h1>
      <label class="toggle"><input type="checkbox" id="sendVideo" ${f.video ? 'checked' : ''}><span class="toggle__box"></span><span>${B('Videomu fizyoterapistime gönder', 'Send my video to my physiotherapist')}</span></label>
      ${e.validated ? '' : `<p class="muted">${B('Bu egzersizde formunu yalnızca fizyoterapistin videodan değerlendirebilir.', 'For this exercise only your physiotherapist can judge your form, from the video.')}</p>`}
      <div class="field"><label class="h3" for="sendComment">${B('Not yazmak ister misin?', 'Want to add a note?')} <span class="muted">(${B('isteğe bağlı', 'optional')})</span></label><textarea id="sendComment" rows="3">${esc(f.comment)}</textarea></div>
      <p class="placeholder">${B('KVKK aydınlatma metni ve açık rıza: yer tutucu. Gerçek uygulamada video ancak açık rızayla, güvenli şekilde saklanır.', 'KVKK (data-protection) notice and consent: placeholder. In a real app the video would be stored securely and only with explicit consent.')}</p>
      <div class="actionbar"><button type="submit" class="btn btn--primary btn--block btn--xl">${icon('send')}<span>${B('Gönder', 'Send')}</span></button></div>
    </form>`,
    bind(root) {
      const keep = () => { f.comment = $('#sendComment', root).value; f.video = $('#sendVideo', root).checked; };
      $('#stepBack', root).onclick = () => { keep(); f.step = 'feel'; go(location.hash); scrollTo(0, 0); };
      $('#sendForm', root).onsubmit = ev => {
        ev.preventDefault(); keep();
        const s = addSession({ patientId: pid, assignmentId: a.id, ex: a.ex, side: a.side, at: nowStamp(), sets: a.sets, ...r,
          video: f.video ? 'sample' : null, pain: f.pain, difficulty: f.diff, comment: f.comment.trim() || null });
        delete flows[aid];
        go('#/me/' + pid + '/sent/' + s.id);
      };
    } };
}
