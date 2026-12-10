# SI / Data Availability consistency checklist (status 2026-12-09)

Legend: ✅ done · 🟡 interim (true and code-derived, to be superseded) · ⏳ waiting for a re-run on Kaggle · 👤 needs an author action · ❌ cannot be recovered

Table numbers marked "?" are not confirmed. Tables 6–7, 9, 11, 13–16 are confirmed from the manuscript's SI text (received 2026-12-07); `AUDIT_fa.md` and the full manuscript were not available.
Numbers without "?" come from the user's task or from `docs/history/S2_README_transcription_2026.txt`.

## Paper tables / figures → files

| Paper item | Dataset | File(s) in repo | Produced by | Status |
|---|---|---|---|---|
| Tables 4–5 main comparison (?) | Google Maps | `supporting_information/S1_Data/google-maps/google-maps_results_corrected.csv`, `…_runs_per_seed.csv` | executed GM notebook, cell 13.d (`to_csv`) | ✅ checked against printed output |
| Tables 6–7, Yelp main comparison | Yelp | `supporting_information/S1_Data/yelp/yelp_results_corrected.csv`, `…_runs_per_seed.csv` | `hmrs-yelp-2027`, 13.d | ✅ checked against printed output; now stored in S1 only |
| Table 16 (Yelp grid) + Figure 8 | both | `S1_Data/<ds>/<ds>_pareto_grid.csv`, `…_pareto_runs_per_seed.csv`, `figures/<ds>_Figure_8_Pareto.{png,pdf}` | 13.e | ✅ (Yelp: the γ=1.0/η=0.4 point is in the CSV but missing from the printed log, because it was restored from a checkpoint) |
| Table 10 sensitivity | both | `S1_Data/<ds>/<ds>_table10_sensitivity.csv` | 13.f | ✅ (multipliers differ: GM 0.1/0.5/2/10×, Yelp 0.5/2×; SI text must say so) |
| Table 9 Yelp ablation (original) | Yelp | `S3_Data/S3_yelp_ablation_seed42_printed.csv`, `S3_yelp_ablation_ttest_printed.csv` | `hmrs-yelp-2028` 13.g printed output → `scripts/extract_printed_tables.py` | ✅ kept for the record; superseded by the 5-seed re-run |
| Table 9, 5 seeds + Wilcoxon/Holm | Yelp | `S3_Data/S3_yelp_ablation_{runs,summary,tests}.csv`, `S3_Data/per_user/` (25 files) | `notebooks/rerun/yelp_ablation_part{1,2,3}_rerun.ipynb` + `compare_rerun.py` | ✅ re-run 2026-12-08/09; manuscript values to update |
| Table 11 cost (Table 15 after renumbering) | Yelp | `S3_Data/S3_yelp_cost.csv` (re-run), `S3_yelp_cost_printed.csv` (original) | re-run part 1, 13.h | ✅ manuscript values to update |
| Table 13 GM ablation | Google Maps | `S2_Data/S2_ablation_summary_google_maps.csv`, `S2_ablation_runs_google_maps.csv` | `googlemaps_replication_rerun.ipynb` (re-run 2026-12-07) | ✅ written by code; manuscript values to update |
| Table 14 Wilcoxon + Holm | Google Maps | `S2_Data/S2_ablation_tests_google_maps.csv`, `S2_Data/per_user/` | `stats_wilcoxon_holm.py` on the re-run's per-user arrays | ✅ no comparison significant (pooled or per seed); manuscript p-values to update |
| Table 15 run-to-run | Google Maps | `S2_Data/S2_run_to_run_google_maps.csv` | `compare_rerun.py` (S1 first run vs re-run) | ✅ manuscript values to update |
| S2 (γ, η) grid rerun | Google Maps | `S2_Data/S2_gamma_eta_grid_google_maps.csv` | re-run 2026-12-07 | ✅ |

## Task items

| # | Item | Status |
|---|---|---|
| 1a | No raw Yelp / Google Maps data in repo; `.gitignore` guards `data/` | ✅ (none was ever committed; checked full history) |
| 1b | `scripts/download_data.py` (Kaggle API) + instructions; yelp.com/dataset cited as primary source | ✅ `docs/DATA.md`, README §1 |
| 1c | Google Maps licence recorded | ✅ "Database: Open Database, Contents: © Original Authors" (Kaggle, checked 2026-12-07); wrong dataset slug in the old repo flagged |
| 1d | Per-user outputs carry no raw user ids (Yelp ToU s.4/s.5; GM ids are reviewer names) | ✅ `user_idx` + order hash |
| 2a | Recover `S1_*` files from Kaggle | ❌ GM notebook: 0 saved versions, session off; HMRS_Yelp_2028: 1 version, empty Output tab |
| 2b | Recover Google Maps replication notebook | ❌ not found under farzadmajidi. 👤 Is there a local copy, or another Kaggle account? |
| 2c | Recover `table8_ablation*`, `table7_cost` | ❌ as CSV; 🟡 tables parsed from the printed output instead |
| 3a | Notebooks save per-user NDCG@10 (+Hit@10) | ✅ `notebooks/rerun/*` (built by `scripts/build_rerun_notebooks.py`, every patch marked `[R-patch]`) |
| 3b | Seeds fixed, deterministic kernels, versions logged | ✅ cell R0 (writes `environment/`) |
| 3c | Re-run on Kaggle | ✅ Google Maps (Kaggle `hmrs-gm-replication-rerun`, v1, T4); ✅ Yelp ablation/cost (Kaggle `hmrs-yelp-ablation-part1..3`, T4, 2026-12-08/09) |
| 3d | Wilcoxon/Holm recomputed from arrays; differences reported, paper not overwritten | ✅ Google Maps: `docs/RERUN_DIFFERENCES_google_maps_2026-12-07.md`; ✅ Yelp: `docs/RERUN_DIFFERENCES_yelp_ablation_2026-12-09.md`; manuscript changes made only as tracked changes |
| 4a | `supporting_information/S1_Data`, `S2_Data`, `S3_Data` | ✅ |
| 4b | No duplication: Yelp per-seed only in S1 (root `S3_yelp_*` copies were byte-identical and are removed; `results/` merged into S1) | ✅ decision: S1 = main runs of both datasets, S2 = GM replication, S3 = Yelp ablation + cost |
| 4c | Hand-copied S2 CSVs replaced by files written by code | ✅ |
| 4d | `requirements.txt` pinned | ✅ scripts pinned; notebook environments pinned in `environment/googlemaps_replication_pip_freeze.txt` and `environment/yelp_ablation_part{1,2,3}_pip_freeze.txt` |
| 4e | README with reproduction per table, `MANIFEST.csv`, `scripts/check_manifest.py` | ✅ |
| 4f | All notebooks executable, including replication | ✅ executed + re-run copies; the GM replication is rebuilt (ablation cell ported from Yelp 13.g, noted) |
| 5 | GitHub release, Zenodo DOI, DOI in manuscript | 👤 re-runs done; needs push access: merge `si-consistency` into `main`, tag `v1.1.0`, publish the release (Zenodo mints the DOI), replace the DOI placeholder in the manuscript |
| 6 | S1–S3 descriptions + Data Availability | ✅ applied as tracked changes in the revised manuscript (2026-12-09); DOI placeholder until step 5 |

## Issues found that the manuscript should address

1. The fusion-variant caveat in the old S2 note is wrong. The Yelp "HMRS-Concat" variant is also static 1/3 weights, not a learned concatenation.
2. The Yelp Table 9 result is seed 42 only (CI ±0.0000). The claim "adaptive gate contributes beyond concatenation" rests on a paired t-test with p = 0.0142 and ΔNDCG = +0.0013.
3. The old S2 note says `S1_per_user_ndcg.npz` is archived in `kaihan1359/Multi-source-Recommender-System-`. It is not there.
4. Google Maps: Sentiment-Aware RS returns exactly the VBPR metrics in 13.d. **Diagnosed** (`docs/DIAGNOSIS_sentiment_vbpr_google_maps.md`): VBPR returns NaN for every candidate and SA-RS a constant per user (all Ridge coefficients 0), so both rank by the same tie-broken candidate order. Both rows are degenerate on Google Maps; Yelp VBPR shows the same signature (Coverage 1.000, vs-chance 1.00) and must be checked.
5. Google Maps run-to-run spread is large. The sensitivity operating point (a separate seed-42 retrain) has NDCG@10 = 0.0641, against 0.0430 for seed 42 in the main run.
6. The executed `hmrs-yelp-2028` was not standalone: 13.g uses `time` before it is imported. Cell R0 fixes this in the re-run copy.
7. The sensitivity cells print "Replace the 0.017 / 0.014 currently in the text". Check that Section IV.E uses GM 0.026/0.018 and Yelp 0.009/0.029.
8. Licence added: MIT for code (`LICENSE`), CC BY 4.0 for result files and figures (`LICENSE-DATA.md`), consistent with the Zenodo record.
9. `notebooks/executed/hmrs-google-maps-restaurant-reviews-t2028.ipynb`: the output of cell 0 (Kaggle's `os.walk` boilerplate, 1,134 lines of input-file paths whose names contain reviewer names) was replaced by a one-line note. No other output of any executed notebook was changed.
10. Existing tags: v1.0.0, 1.0.1, v1.0.3. The manuscript cites DOI 10.5281/zenodo.22307836 (an earlier record, 10.5281/zenodo.22306260, is the v1.0.1 snapshot). Both predate the S1–S3 structure. The next release should be v1.1.0, and its Zenodo version DOI goes into the manuscript.
11. The manuscript's current S3 text ("Yelp exposure-control grid and per-seed results": Table 16 grid, per-seed Yelp runs, Tables 6–7, Yelp sensitivity) describes exactly the Yelp files that S1 ("both datasets") already covers. That is the duplication. Tables 9 and 11 are in no S file. Resolution in this repo: Yelp main results only in S1; S3 = Yelp ablation (Table 9) + cost (Table 11). Revised S1–S3 wording is in `docs/manuscript_SI_and_DAS_DRAFT.md`.
12. Current S2 text says the per-user NDCG@10 arrays "are archived with the code". Now true: `supporting_information/S2_Data/per_user/` (37 files, user position only, no raw ids).
13. Current Data Availability cites only the Kaggle mirror for Yelp. PLOS asks for the primary source, so cite https://www.yelp.com/dataset and state why the data cannot be redistributed.
14. Google Maps re-run (2026-12-07): the qualitative result is unchanged (no modality and not the gate is significant, pooled or per seed), but most Table 13–15 values differ in the 3rd–4th decimal, e.g. replication NDCG@10 0.0415 (manuscript 0.0405), HitRate@10 0.0966 (0.0939), smallest Holm-adjusted p 0.671 (0.397). Kaggle's "pin to original environment" did not restore the original image: the re-run used Python 3.13 / torch 2.11 / T4, the original Python 3.10 / P100. The manuscript tables should be updated from `supporting_information/S2_Data/`.
15. The re-run reproduces issue 4: Sentiment-Aware RS again has exactly the VBPR metrics (cause in item 4).
16. Yelp ablation re-run (2026-12-08/09, 5 seeds, Wilcoxon + Holm on 70,645 pooled pairs): the adaptive gate is
    **not** separated from the fixed uniform combination (pooled p = 0.0654, Holm 0.1962; mean NDCG@10 0.1278 vs
    0.1280, i.e. the uniform combination is marginally higher; no per-seed test significant). The manuscript claim
    "gate beats concatenation, p = 0.0142" (seed 42, paired t-test) is not reproduced; even at seed 42 the re-run
    gives 0.1278 vs 0.1275 (Wilcoxon p = 0.956). Removing the trust or sentiment branch changes nothing (pooled
    p = 0.603 and 0.488).
17. The "- visual" variant at seed 45 is anomalous (HitRate@10 0.4705, NDCG@10 0.1782, Coverage 0.289 against
    ≈ 0.33 / 0.128 / 0.045 in the other 24 runs). It is reported as obtained. It alone makes the pooled
    Full-vs-"- visual" test significant (p = 6.5e-163); the other four seeds are not significant and point both
    ways. Re-running that single configuration would show whether it is reproducible.
18. Cost re-run (T4): HMRS 77.7 s/epoch, 9.35 GB, 3.56 ms/user; the original printed values (54.2 s, 11.03 GB,
    1.71 ms) came from a different, unrecorded GPU. Both files are kept.
