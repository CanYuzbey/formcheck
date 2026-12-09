// Patient "record and send" flow. SIMULATED: no camera is opened and nothing is uploaded. The sample clip from the demo
// plays as the "recording". Squat sessions get the real checker output on that clip (sample-result.js); leg abduction
// gets made-up scores (labelled mock); the four unvalidated exercises get a rep count only.
// The real checker (demo/index.html) can be opened in a new tab; its results are not carried back into this app.
import { $, $$, B, L, T, Tmulti, esc, nowStamp, rng } from './util.js';
import { cfg, ex, assignment, exInfo, addSession, stoppedByFlag } from './store.js';
import { go, toast, exName, doseText, repTable, sessionSummary } from './ui.js';
import { SAMPLE_CLIP, SAMPLE_SQUAT_REPS } from './sample-result.js';

const flows = {};   // aid -> { step, result }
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

export function recordPage(pid, aid) {
  const a = assignment(aid), e = ex(a.ex), info = exInfo(a.ex);
  const f = flows[aid] || (flows[aid] = { step: 'ready', result: null });
  const back = `<a class="back" href="#/me/${pid}/today">← ${B('Bugün', 'Today')}</a>`;
  const simNote = `<div class="notice notice--sim"><b>${B('Simülasyon', 'Simulation')}</b>: ${B('Kamera açılmaz, video yüklenmez. Örnek klip (veri setinden bir squat) senin kaydının yerine oynar.', 'No camera opens and no video is uploaded. The sample clip (a squat from the dataset) plays in place of your recording.')}
    ${String(a.ex) === '6' ? B('Sonuçlar, FormCheck kontrolcüsünün bu klip üzerindeki gerçek çıktısıdır.', 'The results are the real FormCheck checker output on this clip.')
      : e.validated ? B('Bu egzersizin skorları uydurma (sahte) sayılardır.', 'Scores for this exercise are made-up (mock) numbers.')
      : B('Bu egzersiz için yalnızca tekrar sayısı gösterilir.', 'For this exercise only a rep count is shown.')}</div>`;

  if (stoppedByFlag(aid)) return { html: `${back}<h1>${exName(a.ex)}</h1><div class="notice notice--danger"><b>${B('Fizyoterapistin konuşana kadar bu egzersizi yapmamanı istedi.', 'Your physiotherapist asked you not to do this exercise until you have talked.')}</b></div>
    <p><a href="#/me/${pid}/messages">${B('Fizyoterapistine yaz →', 'Message your physiotherapist →')}</a></p>` };
  if (f.step === 'sent') return { html: `${back}<p>${B('Gönderildi.', 'Sent.')}</p>` };
  if (f.step === 'ready') return { html: `${back}<h1>${exName(a.ex)}</h1><p>${doseText(a)}</p>${simNote}
    <section><h2>${B('1. Kamerayı yerleştir', '1. Place the camera')}</h2><p>${Tmulti(info.camera)}</p></section>
    ${a.note ? `<section><h2>${B('Fizyoterapistinden not', 'Note from your physiotherapist')}</h2><p class="note">${Tmulti(a.note)}</p></section>` : ''}
    <section><h2>${B('2. Kaydet', '2. Record')}</h2>
      <p>${e.validated ? B('FormCheck tekrarlarını sayar ve bir kuralı kontrol eder.', 'FormCheck counts your reps and checks one rule.') : B('FormCheck yalnızca tekrarlarını sayar; formunu fizyoterapistin videodan değerlendirir.', 'FormCheck only counts your reps; your physiotherapist judges your form from the video.')}</p>
      <div class="row"><button type="button" class="v-btn v-btn--brand" id="recStart">${B('Kaydı başlat (simülasyon)', 'Start recording (simulated)')}</button>
      <a class="v-btn v-btn--ghost" href="../demo/" target="_blank" rel="noopener">${B('Gerçek kontrolcüyü dene ↗', 'Try the real checker ↗')}</a></div>
      <p class="muted hint">${B('"Gerçek kontrolcü" demo sayfasını yeni sekmede açar (kamera ya da örnek klip). Oradaki sonuçlar bu uygulamaya aktarılmaz.', '"Real checker" opens the demo page in a new tab (camera or sample clip). Its results are not carried into this app.')}</p></section>`,
    bind(root) { $('#recStart', root).onclick = () => { f.step = 'rec'; f.result = simulateResult(a); go(location.hash); }; } };

  if (f.step === 'rec') {
    // live counter while the clip plays: squat uses the clip's annotated rep end frames (30 fps) with the real verdicts
    const ends = cfg().sample.reps.map(r => (r[1] + 1) / 30);
    return { html: `${back}<h1>${exName(a.ex)}</h1>
      <div class="recstage"><video id="recVideo" src="${SAMPLE_CLIP}" playsinline muted autoplay></video>
        <div class="recbadge">● ${B('KAYIT (simülasyon)', 'REC (simulated)')}</div>
        <div class="reccount"><span id="recN">0</span> <small>${B('tekrar', 'reps')}</small></div>
        <div class="recfb" id="recFb" aria-live="polite"></div></div>
      ${String(a.ex) === '6' ? '' : `<p class="muted">${B('Yer tutucu klip: veri setinden bir squat. Sayaç simüle edilir.', 'Placeholder clip: a squat from the dataset. The counter is simulated.')}</p>`}
      <div class="row"><button type="button" class="v-btn v-btn--brand" id="recStop">${B('Bitir', 'Finish')}</button>
        <button type="button" class="v-btn v-btn--ghost" id="recCancel">${B('Vazgeç', 'Cancel')}</button></div>
      <p class="muted hint">${B('Klibin sonunu beklemeden "Bitir"e basabilirsin.', 'You can press "Finish" without waiting for the clip to end.')}</p>`,
      bind(root) {
        const v = $('#recVideo', root), r = f.result;
        // the page may be replaced while the clip still plays (Finish, Cancel, navigation, a re-render): stop it then
        const gone = () => { if (v.isConnected) return false; v.pause(); v.removeAttribute('src'); v.load(); return true; };
        const done = () => { if (gone()) return; f.step = 'send'; go(location.hash); };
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
        $('#recCancel', root).onclick = () => { v.pause(); f.step = 'ready'; go(location.hash); };
      } };
  }

  // step 'send': results + how it felt + send
  const r = f.result;
  const sess = { ...r, ex: a.ex };
  const pains = Array.from({ length: 11 }, (_, i) => `<label class="painopt"><input type="radio" name="pain" value="${i}"><span>${i}</span></label>`).join('');
  const diffs = [[1, 'çok kolay', 'very easy'], [2, 'kolay', 'easy'], [3, 'uygun', 'about right'], [4, 'zor', 'hard'], [5, 'çok zor', 'too hard']]
    .map(([v, tr, en]) => `<label class="diffopt"><input type="radio" name="diff" value="${v}"><span>${B(tr, en)}</span></label>`).join('');
  return { html: `${back}<h1>${exName(a.ex)}: ${B('sonuç', 'result')}</h1>
    <section class="panel"><p>${sessionSummary(sess)}</p>${repTable(sess)}
      <p class="srcnote">${r.source === 'sample-checker' ? B('Simülasyon: örnek klip üzerindeki gerçek kontrolcü çıktısı.', 'Simulation: real checker output on the sample clip.') : B('Simülasyon: sahte sayılar.', 'Simulation: mock numbers.')}</p></section>
    <form id="sendForm" class="form">
      <fieldset><legend>${B('Ağrın şimdi kaç? (0 = yok, 10 = dayanılmaz)', 'Pain now? (0 = none, 10 = worst)')}</legend><div class="painscale">${pains}</div></fieldset>
      <fieldset><legend>${B('Ne kadar zordu?', 'How hard was it?')}</legend><div class="diffscale">${diffs}</div></fieldset>
      <div class="field"><label for="sendComment">${B('Fizyoterapistine not (isteğe bağlı)', 'Note to your physiotherapist (optional)')}</label><textarea id="sendComment" rows="3"></textarea></div>
      <label class="inline"><input type="checkbox" id="sendVideo" checked> ${B('Videomu fizyoterapistime gönder', 'Send my video to my physiotherapist')}</label>
      ${e.validated ? '' : `<p class="muted">${B('Bu egzersizde formunu yalnızca fizyoterapistin videodan değerlendirebilir.', 'For this exercise only your physiotherapist can judge your form, from the video.')}</p>`}
      <p class="placeholder">${B('KVKK aydınlatma metni ve açık rıza: yer tutucu. Gerçek uygulamada video ancak açık rızayla, güvenli şekilde saklanır.', 'KVKK (data-protection) notice and consent: placeholder. In a real app the video would be stored securely and only with explicit consent.')}</p>
      <p id="sendErr" class="error" role="alert"></p>
      <div class="row"><button type="submit" class="v-btn v-btn--brand">${B('Fizyoterapistime gönder', 'Send to my physiotherapist')}</button>
        <button type="button" class="v-btn v-btn--ghost" id="sendRedo">${B('Yeniden kaydet', 'Record again')}</button></div>
    </form>`,
    bind(root) {
      $('#sendRedo', root).onclick = () => { f.step = 'ready'; go(location.hash); };
      $('#sendForm', root).onsubmit = ev => {
        ev.preventDefault();
        const pain = $('input[name=pain]:checked', root), diff = $('input[name=diff]:checked', root);
        if (!pain || !diff) { $('#sendErr', root).textContent = L('Ağrı ve zorluğu işaretle.', 'Please rate pain and difficulty.'); return; }
        f.step = 'sent';
        const s = addSession({ patientId: pid, assignmentId: a.id, ex: a.ex, side: a.side, at: nowStamp(), sets: a.sets, ...r,
          video: $('#sendVideo', root).checked ? 'sample' : null, pain: +pain.value, difficulty: +diff.value, comment: $('#sendComment', root).value.trim() || null });
        delete flows[aid];
        toast(L('Gönderildi. Fizyoterapistin görecek.', 'Sent. Your physiotherapist will see it.'));
        go('#/me/' + pid + '/session/' + s.id);
      };
    } };
}
