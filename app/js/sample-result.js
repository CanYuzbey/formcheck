// Real FormCheck checker output on the demo's sample clip (demo/assets/squat_PM105_c18.mp4, REHAB24-6 person 6, squat,
// camera 18). Captured on 2026-12-09 by opening demo/index.html?autoplay in a browser and reading the finished rep table
// (frameSignals / step / ruleScore of the demo, unchanged). Scores are rounded to 2 decimals as the demo shows them.
// The simulated "record" step reuses these numbers for squat sessions, because the video sent is this same clip.
// "label" is the dataset's correct/incorrect annotation for that rep (shown to the physiotherapist only as context).
export const SAMPLE_CLIP = '../demo/assets/squat_PM105_c18.mp4';
export const SAMPLE_SQUAT_REPS = [
  { n: 1, score: 0.42, v: 'ok', label: 'correct' },
  { n: 2, score: 0.40, v: 'ok', label: 'correct' },
  { n: 3, score: 0.39, v: 'ok', label: 'correct' },
  { n: 4, score: 0.39, v: 'ok', label: 'correct' },
  { n: 5, score: 0.40, v: 'ok', label: 'correct' },
  { n: 6, score: 0.53, v: 'ok', label: 'incorrect' },
  { n: 7, score: 0.50, v: 'ok', label: 'incorrect' },
  { n: 8, score: 0.64, v: 'flag', label: 'incorrect' },
  { n: 9, score: 0.64, v: 'flag', label: 'incorrect' },
  { n: 10, score: 0.67, v: 'flag', label: 'incorrect' },
];
