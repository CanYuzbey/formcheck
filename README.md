# FormCheck

Home physiotherapy form feedback from a phone camera: pose estimation → joint angles → guideline rules,
evaluated against motion capture and clinician scores.

Status: work in progress (AI for Medicine hackathon, Dec 2026). See [docs/PLAN.md](docs/PLAN.md).

## Quick start (dev)
```
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -e . pytest
pytest -q
```
Data download and evaluation commands: see docs/PLAN.md §5–6 (filled in as tickets land).
