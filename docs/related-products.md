# Existing angle-measuring and AI physiotherapy apps (checked 2026-12-06)

| Product | What it does | Evidence found | Difference from FormCheck |
|---|---|---|---|
| Goniometer apps (Clinometer, GetMyROM, i-Goni, Goniometer Pro) | Clinician holds the phone against a limb to read one static range-of-motion angle (inclinometer/gyroscope) | Keogh et al. 2019 PLoS One systematic review: adequate reliability/validity for over half of ROM tests; camera-based apps were excluded from that review | Static, clinician-operated, one angle. No exercise, no reps, no form feedback |
| Kaia Health Motion Coach (DE/US) | Phone front camera + pose estimation, real-time form feedback for back pain / osteoarthritis programmes | Biebl et al. 2021 JMIR (PMC8317029): 24 OA patients, 6 exercises; app vs physio agreement 0.828 vs physio vs physio 0.833 (non-inferior); κ 0.55–0.63 | Closed commercial product. Rules and thresholds not public. Small single-site validation. Not in Turkish |
| LainaHealth (US) | Browser pose estimation (fine-tuned MoveNet, TF.js) with remote physios | Google web.dev case study: cost and engagement claims (−74% cost/episode), says FDA Class II; no study design or accuracy numbers published there | Commercial, US-only, accuracy not public |
| Hinge Health, Exer Health, Sword Health (US) | Digital MSK programmes, camera or sensor tracking | Not checked in detail | Commercial, insurer-paid, not in Turkey |
| MobiThera, TİGA Health (TR) | Remote physio platform, phone camera "AI posture/pose detection" checks accuracy and reps | Product page only; no validation found | Closest Turkish product. B2B (demo request). No public method or evaluation |
| XRVERY (TR) | VR/XR headset physio games | Company statements only | Needs a headset; not camera-based form checking |

## What this means for us
- **The product idea is not new.** Camera-based physio coaching already exists, commercially and in Turkey.
- **Our contribution is not "first app"** but:
  1. Open, cited rules: every threshold traces to a guideline, and a physio can edit it per patient.
  2. A public, reproducible evaluation: angle error vs mocap in degrees; within-person AUROC for form errors under leave-one-subject-out; clinician-score correlation in patients. The commercial products publish little or none of this.
  3. Free, in-browser, Turkish, no install.
  4. An explicit "unsure, ask your physio" outcome.
- The write-up must say this plainly (Clinical Relevance & Honesty criterion).
