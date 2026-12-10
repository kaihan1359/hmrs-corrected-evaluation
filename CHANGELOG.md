# Changelog

## v2.0.0 — 2026-12-10 (manuscript revision 2)

New repository for revision 2 of PONE-D-26-24862. It starts from the content of `kaihan1359/hmrs`
(commit 404f716, left unchanged) and adds:

* `scripts/verify_manuscript.py` — checks the 518 values of the revised manuscript's result tables against the files here (0 differences).
* `scripts/make_figures_revision2.py` — Figs 8, 11 and 13 of the revised manuscript, PNG/SVG/TIFF. Fig 13 is drawn from the
  original execution (`S3_yelp_cost_printed.csv`) so that it matches Table 15; it replaces `scripts/make_revised_figures.py`,
  whose cost panel used the T4 re-execution.
* `docs/EQUATIONS.md` — Eqs (1)–(26) and Algorithms 1–5 mapped to the executed code.
* `docs/CODE_AUDIT_2026-12-10.md` — code-versus-manuscript audit and the corrections made in the manuscript.
* README, MANIFEST and Supporting Information README rewritten for the revised table, figure and algorithm numbering.
* Reorganised: Pareto figures under `figures/pareto/`; the 2026-12-09 checklist and the earlier SI/DAS draft under `docs/history/`.

No notebook, result file, per-user array or environment record was modified.

## Earlier history

See `kaihan1359/hmrs` (tags v1.0.0–v1.0.3 and the `si-consistency` merge of 2026-12-09) and
`kaihan1359/Multi-source-Recommender-System-` (first submission).
