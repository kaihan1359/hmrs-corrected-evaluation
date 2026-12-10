# HMRS — a corrected evaluation of a multi-source recommender (sentiment, implicit trust, visual features)

Code, executed notebooks, result files and Supporting Information for the PLOS ONE manuscript
*"Designing a Multi-source Recommender System Based on Sentiment Analysis, Social Trust, and Visual Features"*
(PONE-D-26-24862, revision 2; short title *Multi-source recommendation: a corrected evaluation*).

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25053891.svg)](https://doi.org/10.5281/zenodo.25053891) — archived release v2.0.0: https://doi.org/10.5281/zenodo.25053891

* **Every number in the manuscript's result tables comes from a file in this repository.**
  `scripts/verify_manuscript.py` checks all 518 of them against the files (0 differences on 2026-12-10).
* **No raw data are included** (licence terms, see [`docs/DATA.md`](docs/DATA.md)); `scripts/download_data.py` fetches both datasets.
* **Equations and algorithms → code:** [`docs/EQUATIONS.md`](docs/EQUATIONS.md).
* **What the code does versus what the first submission said:** [`docs/CODE_AUDIT_2026-12-10.md`](docs/CODE_AUDIT_2026-12-10.md).

## Layout

```
notebooks/executed/       the notebooks exactly as executed for the manuscript, with their printed outputs
notebooks/rerun/          re-execution notebooks (five-seed Yelp ablation, Google Maps replication); executed/ holds the last part as run
notebooks/diagnostics/    diagnostic notebook for the degenerate Google Maps baselines
supporting_information/   S1_Data, S2_Data, S3_Data (see supporting_information/README.md)
figures/pareto/           (γ, η) trade-off figures written by the executed notebooks (manuscript Fig 12 = Yelp)
figures/revision2/        Figs 8, 11 and 13 of the revised manuscript, drawn from S2/S3 (PNG, SVG, PLOS TIFF)
scripts/                  statistics, verification, figures, data download, re-run tooling
environment/              pip freeze and versions of every re-execution
docs/                     data sources and licences, equation map, audit, re-run differences, history
```

## Manuscript item → file (revised numbering)

| Manuscript item | Produced by | File(s) |
|---|---|---|
| Table 1, Table 2 (data, protocol) | executed notebooks, cells 4)–9), 13.b (printed) | `notebooks/executed/*.ipynb` |
| Tables 4–5 (Google Maps main), Table 10, Figs 5, 7a, 9, 10 | `hmrs-google-maps-restaurant-reviews-t2028.ipynb`, 13.d–13.f | `S1_Data/google-maps/*` |
| Tables 6–7 (Yelp main), Table 14, Figs 6, 7b, 10, 12 | `hmrs-yelp-2027.ipynb`, 13.d–13.f | `S1_Data/yelp/*`, `figures/pareto/yelp_Figure_8_Pareto.*` |
| Table 8, rows 1–3 (paired t-tests) | printed output of the three executed notebooks | `notebooks/executed/*.ipynb`; `S3_Data/S3_yelp_ablation_ttest_printed.csv` |
| Table 8, rows 4–7; Table 9; Fig 8 (Yelp five-seed ablation) | `notebooks/rerun/yelp_ablation_part{1,2,3}_rerun.ipynb` + `scripts/stats_wilcoxon_holm.py` | `S3_Data/S3_yelp_ablation_{runs,summary,tests}.csv`, `S3_Data/per_user/` |
| Tables 11–13, Fig 11 (Google Maps replication, Wilcoxon + Holm, run-to-run) | `notebooks/rerun/googlemaps_replication_rerun.ipynb` + `scripts/stats_wilcoxon_holm.py`, `scripts/compare_rerun.py` | `S2_Data/*`, `S2_Data/per_user/` |
| Table 15, Fig 13 (cost, original execution) | `hmrs-yelp-2028.ipynb`, 13.h (printed) | `S3_Data/S3_yelp_cost_printed.csv`; re-execution on a T4: `S3_Data/S3_yelp_cost.csv` |
| Algorithms 1–5, Eqs (1)–(26) | see `docs/EQUATIONS.md` | — |

Numbering changed in revision 2: Tables 13→11, 14→12, 15→13, 16→14, 11→15, 12→16; Figs 12→11, 13→12, 11→13;
Algorithms 2→1, 3→2, 1→3. File names written by the original notebooks (for example `*_table10_sensitivity.csv`,
`*_Figure_8_Pareto.*`) keep their original names.

## Reproduce

1. **Data.** On Kaggle attach `adamamer2001/yelp-complete-open-dataset-2024` and `denizbilginn/google-maps-restaurant-reviews`
   (*Add Input*). Locally: `pip install -r requirements.txt`, then `python scripts/download_data.py --dest data/` and set
   `CFG.DATA_ROOT` in the notebook.
2. **Main experiments (S1).** Run `notebooks/executed/hmrs-google-maps-restaurant-reviews-t2028.ipynb` (< 1 GPU-h) and
   `notebooks/executed/hmrs-yelp-2027.ipynb` (≈ 6.5 GPU-h) with *Save Version → Save & Run All*.
3. **Re-executions (S2, S3).** `notebooks/rerun/googlemaps_replication_rerun.ipynb` (< 1 GPU-h); the Yelp ablation as the chain
   `yelp_ablation_part1_rerun` → `part2` → `part3` (Kaggle sessions are limited to 9 h). Download `si_out/` from the version's
   output and run `python scripts/compare_rerun.py --si-out path/to/si_out`.
4. **Statistics.** `python scripts/stats_wilcoxon_holm.py --help` (Wilcoxon signed-rank + Holm from the per-user arrays).
5. **Figures.** `python scripts/make_figures_revision2.py --repo . --out figures/revision2 --tiff`.
6. **Check the manuscript.** `python scripts/verify_manuscript.py --docx Revised_Manuscript.docx`.

All notebooks need a GPU. The original executions seeded Python, NumPy and PyTorch but did not request deterministic
CUDA kernels and did not log package versions, so a re-run differs in the third or fourth decimal on Yelp and more on
Google Maps (147 evaluable users); the manuscript reports this (Table 13, Limitations 15). The re-execution notebooks
request deterministic kernels and write their environment to `environment/`.

## Licence and citation

Code and notebooks: MIT (`LICENSE`). Result files and figures: CC BY 4.0 (`LICENSE-DATA.md`). The datasets are not
covered; see `docs/DATA.md`. Citation metadata: `CITATION.cff`. The earlier repositories
`kaihan1359/hmrs` and `kaihan1359/Multi-source-Recommender-System-` are left unchanged; this repository supersedes
them for revision 2.
