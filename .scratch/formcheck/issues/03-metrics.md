# Evaluation metrics: within-person AUROC, pooled AUROC, subject bootstrap CI, temporal IoU

Blocked by: none

Unit tests incl. a case where pooled AUROC is inflated by per-person offset.

## Comments
- 2026-12-06 (audit): added Fisher exact + Holm + CMH by person (eval/e3_fisher.py) and paired person-bootstrap AUROC difference (eval/e3_paired.py), with synthetic tests in tests/test_stats_eval.py. Results: results/e3_fisher.md, results/e3_paired.md.
