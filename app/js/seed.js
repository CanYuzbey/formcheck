// Mock data. Every person, condition, message and number here is invented for the simulation. Dates are offsets from
// the day the data is (re)built, so "today", "missed" and "next appointment" stay current. Exercise ids are the keys of
// demo/config.json: 1 arm abduction, 2 arm VW, 3 push-up, 4 leg abduction, 5 lunge, 6 squat.
// Rep scores of mock sessions are random numbers drawn around each rule's threshold (they are NOT checker output).
import { addDays, weekday, rng, rangeKeys } from './util.js';

const t = (tr, en) => ({ tr, en });

export const EXERCISE_PAGES = {
  '6': {
    how: t('Ayakların omuz genişliğinde, ayak uçların hafif dışa dönük dur. Kalçanı sandalyeye oturur gibi geriye it, dizlerini bük. Ağırlığın topuklarında kalsın, sırtın düz. Rahat inebildiğin yere kadar in (başta sandalye yüksekliği yeter), sonra topuklarından iterek kalk.',
           'Stand with feet shoulder-width apart, toes slightly out. Push your hips back as if sitting on a chair and bend your knees. Keep your weight on your heels and your back straight. Go down only as far as is comfortable (chair height is enough at first), then push up through your heels.'),
    works: t('Uyluk ön kasları (kuadriseps), kalça kasları (gluteus), uyluk arka kasları.', 'Front thigh (quadriceps), hip muscles (gluteals), hamstrings.'),
    benefits: t('Diz çevresi kasları güçlenir; sandalyeden kalkmak ve merdiven çıkmak kolaylaşır.', 'Strengthens the muscles around the knee; getting up from a chair and climbing stairs become easier.'),
    caution: t('Dizinde keskin ağrı olursa dur. Ağrı 10 üzerinden 5\'i geçerse o gün bırak ve bana yaz.', 'Stop if you feel a sharp pain in the knee. If pain goes above 5 out of 10, stop for the day and message me.'),
  },
  '4': {
    how: t('Bir sandalyenin arkasına tutunarak dik dur. Çalışan bacağını dizini bükmeden yana kaldır, ayak ucun öne baksın. Gövdeni yana yatırma. Yavaşça indir.',
           'Stand tall holding the back of a chair. Lift the working leg out to the side without bending the knee, toes pointing forward. Do not lean your trunk sideways. Lower it slowly.'),
    works: t('Kalça yan kasları (gluteus medius ve minimus).', 'Side hip muscles (gluteus medius and minimus).'),
    benefits: t('Yürürken ve tek ayak üstünde dururken kalçayı dengede tutar; düşme riskini azaltmaya yardım eder.', 'Keeps the pelvis level when walking and standing on one leg; helps balance.'),
    caution: t('Kalçanın önünde ya da kasıkta ağrı olursa hareketi küçült. Dengeni kaybedeceksen iki elinle tutun.', 'If you feel pain at the front of the hip or in the groin, make the movement smaller. Hold on with both hands if you feel unsteady.'),
  },
  '5': {
    how: t('Bir adım öne at. İki dizini de bükerek aşağı in; ön dizin ayak bileğinin üzerinde kalsın, içe kaçmasın. Arka dizin yere yaklaşsın. Ön topuğundan iterek geri dön.',
           'Take a step forward. Lower yourself by bending both knees; keep the front knee over the ankle and do not let it fall inward. The back knee moves towards the floor. Push back up through the front heel.'),
    works: t('Uyluk ön kasları, kalça kasları, denge.', 'Front thigh, hip muscles, balance.'),
    benefits: t('Tek bacak gücü ve denge; merdiven ve spora dönüş için hazırlık.', 'Single-leg strength and balance; preparation for stairs and return to sport.'),
    caution: t('Ön dizin içe kaçıyorsa adımı kısalt ve daha az in.', 'If your front knee falls inward, shorten the step and go less deep.'),
  },
  '1': {
    how: t('Dik dur, kollar yanında. Çalışan kolunu, avuç içi öne bakarak yandan omuz hizasına kadar kaldır. Gövdeni yana yatırma, omzunu kulağına doğru kaldırma. Yavaşça indir.',
           'Stand tall, arms by your sides. Raise the working arm out to the side up to shoulder height, palm facing forward. Do not lean your trunk sideways or shrug your shoulder. Lower slowly.'),
    works: t('Omuz kasları (deltoid), rotator manşet.', 'Shoulder muscles (deltoid), rotator cuff.'),
    benefits: t('Omuz hareket açıklığı ve kontrolü; günlük işlerde kolu kaldırmak kolaylaşır.', 'Shoulder range of motion and control; makes everyday reaching easier.'),
    caution: t('Ağrısız aralıkta kal. Kolunu kaldırırken sıkışma ya da batma hissedersen daha aşağıda dur.', 'Stay in the pain-free range. If you feel pinching while lifting, stop lower.'),
  },
  '2': {
    how: t('Kollarını V şeklinde başının üstüne kaldır, sonra dirseklerini bükerek W şeklinde omuz hizasına indir; kürek kemiklerini birbirine yaklaştır. Tekrar V\'ye kaldır.',
           'Raise your arms overhead in a V, then bend the elbows and pull them down into a W at shoulder level, squeezing your shoulder blades together. Raise back into the V.'),
    works: t('Kürek kemiği kasları (alt ve orta trapez), omuz.', 'Shoulder-blade muscles (lower and middle trapezius), shoulders.'),
    benefits: t('Duruş ve kürek kemiği kontrolü; kolu baş üstüne kaldırmayı destekler.', 'Posture and shoulder-blade control; supports raising the arm overhead.'),
    caution: t('Boynunu germe; omuzların kulaklarından uzak kalsın.', 'Do not strain your neck; keep your shoulders away from your ears.'),
  },
  '3': {
    how: t('Başlangıçta duvara karşı ya da dizlerin yerde yap. Ellerin omuz genişliğinde. Omuz, kalça ve ayak bileğin (ya da dizin) düz bir çizgide kalsın; kalçan düşmesin ya da yukarı kalkmasın.',
           'Start against a wall or on your knees. Hands shoulder-width apart. Keep shoulder, hip and ankle (or knee) in a straight line; do not let the hips sag or pike.'),
    works: t('Göğüs, kol arkası (triseps), karın ve gövde kasları.', 'Chest, back of the arms (triceps), abdominal and trunk muscles.'),
    benefits: t('Üst vücut ve gövde gücü; gövde dengesini destekler.', 'Upper-body and trunk strength; supports trunk stability.'),
    caution: t('Bel ağrın artarsa duvar şınavına dön.', 'If your low back pain increases, go back to wall push-ups.'),
  },
};

const PHYSIO = { id: 'f1', name: 'Fzt. Selin Kurmaca', clinic: t('Örnek Fizik Tedavi Merkezi (hayali)', 'Example Physiotherapy Clinic (fictional)') };
const COLLEAGUE = { id: 'f2', name: 'Fzt. Okan Deneme' };

export function buildSeed(CFG, T) {
  const R = rng(20261209);
  const gauss = () => { let u = 0, v = 0; while (!u) u = R(); while (!v) v = R(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
  const rint = (a, b) => a + Math.floor(R() * (b - a + 1));
  let n = 0; const id = p => p + (++n).toString(36);

  const exerciseInfo = {};
  for (const k of Object.keys(CFG.exercises)) {
    const e = CFG.exercises[k], pg = EXERCISE_PAGES[k];
    exerciseInfo[k] = { ...pg, camera: t(e.camera_tr, e.camera_en), updatedAt: addDays(T, -30) + 'T10:00', updatedBy: PHYSIO.name };
  }

  const patients = [
    { id: 'p1', name: 'Ayla Örnek', birthYear: 1968, sex: t('Kadın', 'Female'), occupation: t('Emekli öğretmen (hayali)', 'Retired teacher (fictional)'),
      condition: t('Sağ diz osteoartriti (gonartroz), evre 2', 'Right knee osteoarthritis, grade 2'),
      referral: t('Merdivende diz ağrısı; diz çevresi güçlendirme ve ev programı', 'Knee pain on stairs; strengthening around the knee and a home programme'),
      referredBy: 'Dr. Hayali Ortopedist', startedApp: addDays(T, -24), nextAppt: addDays(T, 3) + 'T14:30', apptCount: 3,
      goals: t('Merdiveni tırabzansız çıkmak; 30 dakika ağrısız yürümek', 'Climb stairs without the handrail; walk 30 minutes without pain'),
      precautions: t('Derin çömelme yok (90° altına inme).', 'No deep squats (not below 90°).'),
      consent: { video: true, date: addDays(T, -24), kvkk: 'placeholder' },
      privateNotes: t('Squat sırasında sağ diz içe kaçıyor olabilir, videoda kontrol et.', 'Right knee may cave in during squats, check on video.') },
    { id: 'p2', name: 'Mert Deneme', birthYear: 1992, sex: t('Erkek', 'Male'), occupation: t('Amatör futbolcu, ofis çalışanı (hayali)', 'Amateur footballer, office worker (fictional)'),
      condition: t('Sol ön çapraz bağ (ÖÇB) rekonstrüksiyonu, ameliyattan 5 ay sonra', 'Left ACL reconstruction, 5 months after surgery'),
      referral: t('Spora dönüş öncesi güçlendirme', 'Strengthening before return to sport'),
      referredBy: 'Dr. Kurgu Sporhekimi', startedApp: addDays(T, -38), nextAppt: addDays(T, 5) + 'T09:00', apptCount: 6,
      goals: t('Koşuya dönüş; tek bacak squat simetrisi', 'Return to running; symmetric single-leg squat'),
      precautions: t('Pivot ve sıçrama yok.', 'No pivoting or jumping yet.'),
      consent: { video: true, date: addDays(T, -38), kvkk: 'placeholder' },
      privateNotes: t('Motivasyonu yüksek; fazla yükleme eğilimi var.', 'Highly motivated; tends to overdo it.') },
    { id: 'p3', name: 'Ece Taslak', birthYear: 1980, sex: t('Kadın', 'Female'), occupation: t('Grafik tasarımcı (hayali)', 'Graphic designer (fictional)'),
      condition: t('Sağ omuz sıkışma sendromu (subakromiyal ağrı)', 'Right shoulder impingement (subacromial pain)'),
      referral: t('Omuz hareket açıklığı ve kürek kemiği kontrolü', 'Shoulder range of motion and shoulder-blade control'),
      referredBy: 'Dr. Mock Fiziyatrist', startedApp: addDays(T, -19), nextAppt: addDays(T, 1) + 'T17:00', apptCount: 2,
      goals: t('Kolu ağrısız baş üstüne kaldırmak', 'Raise the arm overhead without pain'),
      precautions: t('Ağrılı aralığa zorlama yok.', 'Do not push into the painful range.'),
      consent: { video: true, date: addDays(T, -19), kvkk: 'placeholder' },
      privateNotes: t('İş yoğunluğu yüzünden seans kaçırıyor; programı kısaltmayı düşün.', 'Misses sessions because of workload; consider a shorter programme.') },
    { id: 'p4', name: 'Kemal Kurmaca', birthYear: 1959, sex: t('Erkek', 'Male'), occupation: t('Emekli (hayali)', 'Retired (fictional)'),
      condition: t('Sol total kalça protezi, ameliyattan 7 hafta sonra', 'Left total hip replacement, 7 weeks after surgery'),
      referral: t('Kalça abduktor güçlendirme, yürüme dengesi', 'Hip abductor strengthening, walking balance'),
      referredBy: 'Dr. Hayali Ortopedist', startedApp: addDays(T, -10), nextAppt: addDays(T, 6) + 'T11:00', apptCount: 2,
      goals: t('Bastonsuz yürümek', 'Walk without a cane'),
      precautions: t('Kalça 90°\'den fazla bükülmesin; bacak orta hattı geçmesin.', 'Hip flexion not beyond 90°; do not cross the midline.'),
      consent: { video: true, date: addDays(T, -10), kvkk: 'placeholder' },
      privateNotes: t('Düzenli çalışıyor.', 'Exercises regularly.') },
    { id: 'p5', name: 'Zeynep Hayal', birthYear: 1997, sex: t('Kadın', 'Female'), occupation: t('Yazılımcı (hayali)', 'Software developer (fictional)'),
      condition: t('Mekanik bel ağrısı, postüral', 'Mechanical low back pain, postural'),
      referral: t('Gövde ve üst vücut güçlendirme', 'Trunk and upper-body strengthening'),
      referredBy: 'Dr. Mock Fiziyatrist', startedApp: addDays(T, -5), nextAppt: addDays(T, 9) + 'T18:30', apptCount: 1,
      goals: t('Masa başında ağrısız 2 saat', '2 hours at the desk without pain'),
      precautions: t('—', '—'),
      consent: { video: true, date: addDays(T, -5), kvkk: 'placeholder' },
      privateNotes: t('Yeni başladı.', 'Just started.') },
  ];

  const MWF = [1, 3, 5], TTS = [2, 4, 6], DAILY = [0, 1, 2, 3, 4, 5, 6], NOTSUN = [1, 2, 3, 4, 5, 6];
  const A = (pid, ex, days, sets, reps, startOff, extra = {}) => ({ id: id('a'), patientId: pid, ex: String(ex), side: CFG.exercises[ex].side_select ? (extra.side || 'r') : null,
    days, sets, reps, start: addDays(T, startOff), end: extra.end ?? addDays(T, startOff + 55), note: extra.note || null, createdAt: addDays(T, startOff) + 'T10:00',
    updatedAt: addDays(T, startOff) + 'T10:00', seenByPatient: true, replaces: null, replacedBy: null, changeKind: null, endNote: null, ...extra.more });
  const assignments = [
    A('p1', 6, MWF, 2, 10, -24, { note: t('Sandalye yüksekliğine kadar in, daha derine değil.', 'Go down to chair height, not deeper.') }),
    A('p1', 4, TTS, 3, 10, -24, { side: 'r' }),
    A('p2', 5, MWF, 3, 8, -38, { side: 'l', note: t('Önce sol bacak öndeyken. Ön diz içe kaçmasın.', 'Left leg in front. Do not let the front knee fall inward.') }),
    A('p2', 6, TTS, 3, 12, -38),
    A('p3', 1, NOTSUN, 2, 10, -19, { side: 'r' }),
    A('p3', 2, MWF, 2, 8, -19),
    A('p4', 4, DAILY, 2, 10, -10, { side: 'l', note: t('Sandalyeye iki elle tutun.', 'Hold the chair with both hands.') }),
    A('p5', 3, MWF, 2, 8, -5, { note: t('Duvar şınavı ile başla.', 'Start with wall push-ups.') }),
  ];

  // probability that a scheduled session was done, per patient
  const ADH = { p1: 0.85, p2: 0.95, p3: 0.5, p4: 0.95, p5: 0.9 };
  // mean rule score per patient/exercise; p1's squat drifts up over the last 10 days (more flagged reps)
  const mu = (pid, exk, daysAgo) => {
    const th = CFG.exercises[exk].threshold;
    if (exk === '6') { if (pid === 'p1') return daysAgo <= 10 ? th * 1.04 : th * 0.82; return th * 0.78; }
    if (exk === '4') { if (pid === 'p4') return daysAgo > 6 ? th * 1.0 : th * 0.7; return th * 0.6; }
    return 0;
  };
  const sd = exk => exk === '6' ? CFG.exercises[exk].threshold * 0.12 : CFG.exercises[exk].threshold * 0.25;

  const sessions = [];
  const makeReps = (a, at, pid, daysAgo) => {
    const e = CFG.exercises[a.ex], target = a.sets * a.reps;
    const counted = Math.max(1, target + (R() < 0.6 ? 0 : rint(-2, 2)));
    const reps = [];
    for (let i = 1; i <= counted; i++) {
      if (!e.validated) { reps.push({ n: i, score: null, v: 'none' }); continue; }
      if (R() < 0.04) { reps.push({ n: i, score: null, v: 'unsure' }); continue; }
      const sc = Math.max(0, mu(pid, a.ex, daysAgo) + gauss() * sd(a.ex));
      reps.push({ n: i, score: Math.round(sc * 1000) / 1000, v: sc > e.threshold ? 'flag' : 'ok' });
    }
    return { repsTarget: target, repsCounted: counted, reps, validated: !!e.validated };
  };
  const painBase = { p1: 3, p2: 2, p3: 4, p4: 2, p5: 3 };
  for (const a of assignments) {
    for (const k of rangeKeys(a.start, addDays(T, -1))) {
      if (!a.days.includes(weekday(k))) continue;
      const daysAgo = Math.round((new Date(T) - new Date(k)) / 86400000);
      if (R() > ADH[a.patientId]) continue;
      const hh = String(rint(8, 20)).padStart(2, '0'), mm = String(rint(0, 59)).padStart(2, '0');
      const at = `${k}T${hh}:${mm}`;
      let pain = Math.max(0, Math.min(10, Math.round(painBase[a.patientId] + gauss() * 1.2)));
      if (a.patientId === 'p1' && a.ex === '6' && daysAgo <= 10) pain = Math.min(10, pain + 2);
      const rs = makeReps(a, at, a.patientId, daysAgo);
      const reviewed = daysAgo > 3 || (a.patientId === 'p2' && daysAgo > 1) || a.patientId === 'p4';
      sessions.push({ id: id('s'), patientId: a.patientId, assignmentId: a.id, ex: a.ex, side: a.side, at, sets: a.sets, ...rs,
        source: 'mock', video: 'sample', pain, difficulty: Math.max(1, Math.min(5, Math.round(3 + gauss() * 0.7))), comment: null,
        reviewed, reviewedAt: reviewed ? addDays(k, 1) + 'T09:15' : null, feedback: [], danger: null, seenByPatient: true });
    }
  }
  const lastOf = (pid, exk) => sessions.filter(s => s.patientId === pid && s.ex === exk).sort((a, b) => b.at.localeCompare(a.at));

  // a few hand-written stories on top of the random history
  const fb = (s, text, offH = 'T09:15') => { s.feedback.push({ id: id('f'), at: s.at.slice(0, 10) + 'T21:40', text, seenByPatient: true }); };
  const p1sq = lastOf('p1', '6');
  if (p1sq[0]) { p1sq[0].pain = 6; p1sq[0].difficulty = 4; p1sq[0].comment = t('Son setlerde dizim ağrıdı.', 'My knee hurt in the last sets.'); p1sq[0].reviewed = false; p1sq[0].reviewedAt = null; }
  if (p1sq[1]) { p1sq[1].reviewed = false; p1sq[1].reviewedAt = null; }
  const p1old = p1sq.find(s => s.reviewed);
  if (p1old) fb(p1old, t('Güzel gidiyor. Kalçanı biraz daha geriye it.', 'Going well. Push your hips back a bit more.'));
  const p2lu = lastOf('p2', '5');
  if (p2lu[1]) {
    p2lu[1].reviewed = true; p2lu[1].reviewedAt = addDays(p2lu[1].at.slice(0, 10), 0) + 'T21:30';
    p2lu[1].danger = { reason: t('3. setin sonunda ön diz belirgin şekilde içe kaçıyor (dinamik valgus). Yeni bağ için riskli.', 'At the end of set 3 the front knee clearly falls inward (dynamic valgus). Risky for the new graft.'),
      at: p2lu[1].reviewedAt, stopExercise: false, resolved: false, seenByPatient: true };
    fb(p2lu[1], t('Yorulunca diz içe kaçıyor. Setleri 6 tekrara düşür ve aynaya karşı yap; dizini ikinci parmağının üstünde tut.', 'The knee falls inward when you tire. Drop to 6 reps per set and do them facing a mirror; keep the knee over your second toe.'));
  }
  if (p2lu[2]) fb(p2lu[2], t('Bu set temiz görünüyor.', 'This set looks clean.'));
  const p3s = sessionsOfPid(sessions, 'p3');
  p3s.slice(0, 2).forEach(s => { s.reviewed = false; s.reviewedAt = null; });
  if (p3s[0]) { p3s[0].pain = 5; p3s[0].comment = t('Kolu yukarı kaldırınca omzumda batma var.', 'Pinching in the shoulder when I raise the arm high.'); }
  const p4s = sessionsOfPid(sessions, 'p4');
  if (p4s[2]) fb(p4s[2], t('Gövden artık sabit, çok iyi.', 'Your trunk stays still now, very good.'));
  // p4 did today's session already this morning (reviewed later today in a real clinic; here left unreviewed)
  const p4a = assignments.find(a => a.patientId === 'p4');
  sessions.push({ id: id('s'), patientId: 'p4', assignmentId: p4a.id, ex: '4', side: 'l', at: T + 'T08:10', sets: 2, ...makeReps(p4a, T, 'p4', 0),
    source: 'mock', video: 'sample', pain: 2, difficulty: 2, comment: null, reviewed: false, reviewedAt: null, feedback: [], danger: null, seenByPatient: true });

  const M = (pid, from, text, dOff, time, read = true) => ({ id: id('m'), patientId: pid, from, text, at: addDays(T, dOff) + 'T' + time, readByPhysio: from === 'patient' ? read : true, readByPatient: from === 'patient' ? true : read });
  const messages = [
    M('p1', 'physio', t('Merhaba Ayla Hanım, programınız uygulamada. Her seanstan sonra ağrınızı işaretlemeyi unutmayın.', 'Hello Ayla, your programme is in the app. Please rate your pain after each session.'), -24, '10:05'),
    M('p1', 'patient', t('Teşekkürler, başladım.', 'Thank you, I have started.'), -23, '19:40'),
    M('p1', 'patient', t('Dünkü squatlardan sonra dizim ağrıdı, devam edeyim mi?', 'My knee hurt after yesterday\'s squats, should I continue?'), -1, '08:20', false),
    M('p2', 'patient', t('Lunge videosunu izlediniz mi? Son sette zorlandım.', 'Did you watch the lunge video? I struggled in the last set.'), -6, '21:05'),
    M('p2', 'physio', t('İzledim, notumu seansın altına yazdım. Tekrar sayısını düşürelim.', 'I did, my note is under the session. Let\'s reduce the reps.'), -6, '21:45'),
    M('p3', 'physio', t('Bu hafta 3 seans kaçmış görünüyor, programı size uyacak şekilde değiştirebiliriz.', 'You missed 3 sessions this week; we can adjust the programme to fit your week.'), -3, '12:00', false),
    M('p4', 'patient', t('Bugün baston olmadan mutfağa kadar yürüdüm!', 'Today I walked to the kitchen without the cane!'), -2, '17:30'),
    M('p4', 'physio', t('Harika haber Kemal Bey!', 'Great news, Kemal!'), -2, '18:00'),
  ];

  return { version: 1, seededOn: T, physio: PHYSIO, colleague: COLLEAGUE, patients, exerciseInfo, assignments, sessions, messages };
}
function sessionsOfPid(sessions, pid) { return sessions.filter(s => s.patientId === pid).sort((a, b) => b.at.localeCompare(a.at)); }
