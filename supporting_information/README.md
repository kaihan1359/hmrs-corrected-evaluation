# Supporting Information files

Table and figure numbers below are those of the **revised manuscript (revision 2)**.

Every file here is written by code: either directly by a notebook (`to_csv`) or by a script in
`scripts/` that reads a notebook's own output. Every result file appears in exactly one place.

## S1 Data — main experiments, both datasets

From `notebooks/executed/hmrs-google-maps-restaurant-reviews-t2028.ipynb` (Google Maps) and
`notebooks/executed/hmrs-yelp-2027.ipynb` (Yelp). Full precision, as written by `to_csv`.

| File (`S1_Data/<dataset>/`) | Contents | Cell |
|---|---|---|
| `<ds>_results_corrected.csv` | All methods (Random, MostPopular, CF, CB, TrustMF, VBPR, Sentiment-Aware RS, HMRS) under one protocol; HMRS = mean of seeds 42–46 | 13.d |
| `<ds>_runs_per_seed.csv` | HMRS, one row per seed (42–46), all metrics | 13.d |
| `<ds>_pareto_grid.csv` | (γ, η) grid, seed 42 (manuscript Table 10 and Fig 9 for Google Maps; Table 14 and Fig 12 for Yelp). Google Maps: γ ∈ {0, .05, .1, .2, .5, 1} × η ∈ {0, .1, .2, .4, .8}; Yelp: γ ∈ {0, .5, 1} × the same η | 13.e |
| `<ds>_pareto_runs_per_seed.csv` | The same grid, one row per (seed, γ, η) | 13.e |
| `<ds>_table10_sensitivity.csv` | Sensitivity of λs, λv, γ, η, b_trust and m_tri around the operating point, seed 42. Multipliers: Google Maps 0.1×, 0.5×, 2×, 10×; Yelp 0.5×, 2× | 13.f |

## S2 Data — Google Maps replication run

A second, independent run of the whole Google Maps protocol (same code and seeds) together with
the modality/fusion ablation and its significance tests.

All written by `notebooks/rerun/googlemaps_replication_rerun.ipynb` (Kaggle, 2026-12-07, GPU T4;
environment in `environment/googlemaps_replication_*`) or computed from its output by `scripts/`.

| File (`S2_Data/`) | Contents |
|---|---|
| `S2_results_corrected_google_maps.csv` | All methods, replication run (HMRS = mean of seeds 42–46) |
| `S2_runs_per_seed_google_maps.csv` | HMRS per seed, replication run |
| `S2_ablation_runs_google_maps.csv` | 5 variants × seeds 42–46, all metrics |
| `S2_ablation_summary_google_maps.csv` | Seed means and t-based 95 % CI (Table 11) |
| `S2_ablation_tests_google_maps.csv` | Wilcoxon signed-rank on per-user NDCG@10, Holm across 4 comparisons, pooled and per seed (Table 12) — `scripts/stats_wilcoxon_holm.py` |
| `S2_run_to_run_google_maps.csv` | First run (S1) vs replication (Table 13) — `scripts/compare_rerun.py` |
| `S2_gamma_eta_grid_google_maps.csv`, `S2_gamma_eta_runs_per_seed_google_maps.csv` | (γ, η) grid of the replication run, seed 42 |
| `S2_sensitivity_google_maps.csv` | Sensitivity sweep of the replication run, seed 42 |
| `per_user/google-maps_<method>_seed<k>.csv.gz` | Per-user NDCG@10 and Hit@10 for every method, variant and seed (`user_idx`, no raw ids) |

The original replication notebook was not archived and its per-user arrays were lost; the values
printed in the submitted manuscript (hand-transcribed) are kept in
`docs/history/S2_values_printed_in_manuscript/` and every difference is listed in
`docs/RERUN_DIFFERENCES_google_maps_2026-12-07.md`.

## S3 Data — Yelp ablation and computational cost

Written by the re-run chain `notebooks/rerun/yelp_ablation_part1_rerun.ipynb` → `part2` → `part3`
(Kaggle, 2026-12-08/09, GPU T4; environment in `environment/yelp_ablation_part*`), or computed from
its output by `scripts/`.

| File (`S3_Data/`) | Contents |
|---|---|
| `S3_yelp_ablation_runs.csv` | 5 variants × seeds 42–46, all metrics (Table 9) |
| `S3_yelp_ablation_summary.csv` | Seed means and t-based 95 % CI (Table 9) |
| `S3_yelp_ablation_tests.csv` | Wilcoxon signed-rank on per-user NDCG@10, Holm across 4 comparisons, pooled and per seed (Table 8, rows 4–7) — `scripts/stats_wilcoxon_holm.py` |
| `S3_yelp_cost.csv` | Train s/epoch, peak GPU, inference ms/user, measured in re-run part 1 on an NVIDIA T4 (quoted in the text of the Computational cost subsection; Table 15 reports the original execution, `S3_yelp_cost_printed.csv`) |
| `per_user/yelp_ablation_<variant>_seed<k>.csv.gz` | Per-user NDCG@10 and Hit@10, 14,129 users per file (`user_idx`, no raw ids) |
| `S3_yelp_ablation_seed42_printed.csv`, `S3_yelp_ablation_ttest_printed.csv`, `S3_yelp_cost_printed.csv` | The values of the original single-seed run as printed by `notebooks/executed/hmrs-yelp-2028.ipynb` (its CSVs were never saved), kept for the record |

Differences between the original values and the re-run are listed in
`docs/RERUN_DIFFERENCES_yelp_ablation_2026-12-09.md`. In particular, the "- visual" variant at
seed 45 reached NDCG@10 = 0.178 against ≈ 0.128 for every other run; it is reported as obtained, and
the pooled test for that comparison is significant only because of that one run (no per-seed test
other than seed 45 is significant).

## Known caveats (also stated in the manuscript)

1. In both ablations the fusion variant ("HMRS-Concat" / "Gate replaced by uniform averaging") is
   a **static equal-weight combination (1/3, 1/3, 1/3)** of the three branch outputs. It is the
   same object on both datasets. The earlier S2 note calling the Yelp variant a "learned
   concatenation" was wrong: see `_static_gate` in cell 13.g.
2. The pooled Wilcoxon test treats one user under different seeds as independent observations,
   which is anti-conservative. `stats_wilcoxon_holm.py` therefore also reports per-seed tests.
3. Seeds fix Python, NumPy and PyTorch. The original runs did not request deterministic CUDA
   kernels; the re-run notebooks do (`warn_only=True`). Table 13 measures the run-to-run spread.
