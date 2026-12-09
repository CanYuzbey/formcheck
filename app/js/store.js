// One store for both views. Everything lives in localStorage under one versioned key, so the patient view and the
// physiotherapist view (also in two tabs at once) read and write the same data. The schedule is never stored: it is
// derived from assignments + sessions by occurrences() below.
import { todayKey, addDays, rangeKeys, weekday, mondayOf, uid, nowStamp } from './util.js';
import { buildSeed } from './seed.js';

const KEY = 'formcheck.care.v1';
let S = null;          // the state
let CFG = null;        // ../demo/config.json (exercise names, validated flags, thresholds, camera text)
const subs = new Set();

export const cfg = () => CFG;
export const state = () => S;
export function subscribe(fn) { subs.add(fn); return () => subs.delete(fn); }
const emit = (source = 'local') => subs.forEach(fn => fn(source));

export async function initStore() {
  CFG = await (await fetch('../demo/config.json')).json();
  try { S = JSON.parse(localStorage.getItem(KEY)); } catch (e) { S = null; }
  if (!S || S.version !== 1) resetDemo(false);
  // another tab changed the data: reload it and re-render
  window.addEventListener('storage', e => {
    if (e.key !== KEY) return;
    try { S = JSON.parse(e.newValue); } catch (err) { return; }
    if (!S) resetDemo(false);
    emit('remote');
  });
}
function save() { localStorage.setItem(KEY, JSON.stringify(S)); }
export function resetDemo(notify = true) {
  S = buildSeed(CFG, todayKey());
  save();
  if (notify) emit();
}
// every write goes through here
export function update(fn) { fn(S); save(); emit(); }

// ---------- lookups ----------
export const ex = id => CFG.exercises[String(id)];
export const exIds = () => Object.keys(CFG.exercises);
export const isValidated = id => !!ex(id)?.validated;
export const patient = id => S.patients.find(p => p.id === id);
export const assignment = id => S.assignments.find(a => a.id === id);
export const session = id => S.sessions.find(s => s.id === id);
export const sessionsOf = pid => S.sessions.filter(s => s.patientId === pid).sort((a, b) => b.at.localeCompare(a.at));
export const assignmentsOf = pid => S.assignments.filter(a => a.patientId === pid);
export const messagesOf = pid => S.messages.filter(m => m.patientId === pid).sort((a, b) => a.at.localeCompare(b.at));
export const exInfo = id => S.exerciseInfo[String(id)];

// an assignment is current while today is inside [start, end]; ended/replaced ones keep their end date
export const isCurrent = (a, k = todayKey()) => a.start <= k && (!a.end || a.end >= k);
export const isFuture = (a, k = todayKey()) => a.start > k;
export const currentAssignments = pid => assignmentsOf(pid).filter(a => isCurrent(a) || isFuture(a));

// ---------- the schedule ----------
// Expands a patient's assignments over [from, to] and matches sessions to them.
// status: done | missed (past, no session) | today (today, not done yet) | upcoming
export function occurrences(pid, from, to) {
  const today = todayKey();
  const sess = S.sessions.filter(s => s.patientId === pid);
  const out = [];
  for (const a of assignmentsOf(pid)) {
    const lo = a.start > from ? a.start : from;
    const hi = a.end && a.end < to ? a.end : to;
    if (lo > hi) continue;
    for (const k of rangeKeys(lo, hi)) {
      if (!a.days.includes(weekday(k))) continue;
      const s = sess.find(x => x.assignmentId === a.id && x.at.slice(0, 10) === k) || null;
      const status = s ? 'done' : k < today ? 'missed' : k === today ? 'today' : 'upcoming';
      out.push({ date: k, a, s, status });
    }
  }
  return out.sort((x, y) => x.date.localeCompare(y.date) || String(x.a.ex).localeCompare(String(y.a.ex)));
}
// sessions done on a day that was not scheduled for that assignment (extra practice)
export function extraSessions(pid, from, to) {
  return S.sessions.filter(s => {
    if (s.patientId !== pid) return false;
    const k = s.at.slice(0, 10); if (k < from || k > to) return false;
    const a = assignment(s.assignmentId);
    return !a || !a.days.includes(weekday(k)) || k < a.start || (a.end && k > a.end);
  });
}
// adherence over the last n days: scheduled sessions done / scheduled sessions due (today counts only if done)
export function adherence(pid, days = 14) {
  const to = todayKey(), from = addDays(to, -(days - 1));
  const occ = occurrences(pid, from, to).filter(o => o.status !== 'upcoming' && o.status !== 'today');
  const done = occ.filter(o => o.status === 'done').length;
  return { done, due: occ.length, pct: occ.length ? Math.round(100 * done / occ.length) : null };
}
export function weeklyAdherence(pid, weeks = 6) {
  const today = todayKey(); const out = [];
  let mon = addDays(mondayOf(today), -7 * (weeks - 1));
  for (let i = 0; i < weeks; i++, mon = addDays(mon, 7)) {
    const sun = addDays(mon, 6);
    const occ = occurrences(pid, mon, sun > today ? today : sun).filter(o => o.status === 'done' || o.status === 'missed');
    out.push({ mon, done: occ.filter(o => o.status === 'done').length, due: occ.length });
  }
  return out;
}

// an open danger flag with "stop this exercise" on any session of this assignment
export const stoppedByFlag = aid => S.sessions.some(s => s.assignmentId === aid && s.danger && !s.danger.resolved && s.danger.stopExercise);

// ---------- rep verdict summary (only validated exercises have one) ----------
export function repSummary(s) {
  if (!s.validated) return null;
  const scored = s.reps.filter(r => r.v === 'ok' || r.v === 'flag');
  return { flagged: s.reps.filter(r => r.v === 'flag').length, checked: scored.length, unsure: s.reps.filter(r => r.v === 'unsure').length };
}

// ---------- summary for the physiotherapist's patient list ----------
export function patientSummary(pid) {
  const p = patient(pid), sess = sessionsOf(pid), today = todayKey();
  const unreviewed = sess.filter(s => !s.reviewed);
  const openFlags = sess.filter(s => s.danger && !s.danger.resolved);
  const ruleFlagsUnreviewed = unreviewed.reduce((n, s) => n + (repSummary(s)?.flagged || 0), 0);
  const missed7 = occurrences(pid, addDays(today, -7), addDays(today, -1)).filter(o => o.status === 'missed').length;
  const adh = adherence(pid, 14);
  const lastPain = sess.find(s => s.pain != null);
  const highPain = sess.filter(s => s.at.slice(0, 10) >= addDays(today, -7) && s.pain >= 6);
  const unread = S.messages.filter(m => m.patientId === pid && m.from === 'patient' && !m.readByPhysio).length;
  const lastSession = sess[0] || null;
  // ordering for "who to open first": open danger flags, then unread messages and high pain, then unreviewed work, then missed sessions
  const attention = openFlags.length * 100 + unread * 30 + highPain.length * 25 + unreviewed.length * 10 + ruleFlagsUnreviewed * 2 + missed7 * 5;
  return { p, unreviewed: unreviewed.length, openFlags: openFlags.length, ruleFlagsUnreviewed, missed7, adh, lastPain, highPain: highPain.length, unread, lastSession, attention };
}

// ---------- writes ----------
export function addAssignment(a) {
  const rec = { id: uid('a'), createdAt: nowStamp(), updatedAt: nowStamp(), seenByPatient: false, replaces: null, replacedBy: null, endNote: null, ...a };
  update(s => s.assignments.push(rec));
  return rec;
}
// change or replace: close the old assignment the day before the new one starts and link the two
export function replaceAssignment(oldId, a, kind) {
  let rec;
  update(s => {
    const old = s.assignments.find(x => x.id === oldId);
    rec = { id: uid('a'), createdAt: nowStamp(), updatedAt: nowStamp(), seenByPatient: false, replaces: oldId, replacedBy: null, changeKind: kind, endNote: null, ...a };
    const newEnd = addDays(rec.start, -1);
    old.end = old.end && old.end < newEnd ? old.end : newEnd;
    old.replacedBy = rec.id; old.updatedAt = nowStamp();
    s.assignments.push(rec);
  });
  return rec;
}
export function stopAssignment(id, endKey, note) {
  update(s => { const a = s.assignments.find(x => x.id === id); a.end = endKey; a.endNote = note; a.stoppedAt = nowStamp(); a.seenByPatient = false; a.updatedAt = nowStamp(); });
}
export function addSession(rec) {
  const s = { id: uid('s'), reviewed: false, reviewedAt: null, feedback: [], danger: null, seenByPatient: true, ...rec };
  update(st => st.sessions.push(s));
  return s;
}
export function addMessage(pid, from, text, extra = {}) {
  update(s => s.messages.push({ id: uid('m'), patientId: pid, from, text, at: nowStamp(), readByPhysio: from !== 'patient', readByPatient: from === 'patient', ...extra }));
}
