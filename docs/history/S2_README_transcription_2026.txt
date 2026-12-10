S2 Data — Replication run on the Google Maps Restaurant Reviews dataset
=======================================================================

Source
------
Every value in these files was transcribed from the printed output of the
executed notebook

    hmrs-google-maps-restaurant-reviews-t2028.ipynb

cells 13.d (corrected comparison), 13.e (gamma-eta grid), 13.g (ablation
patch) and S1 (five-seed ablation with Wilcoxon and Holm correction).

Nothing here was estimated, interpolated or reconstructed. Values are
reported at the precision at which the notebook printed them: four
decimal places for the metric columns, six for the p-values. Where the
notebook did not print a quantity, it is absent rather than filled in.

Files
-----
S2_ablation_runs_google_maps.csv
    Per-seed results of the five-seed modality and fusion ablation
    (5 variants x seeds 42-46). The notebook also records Recall,
    Precision, Novelty, ExposureGini, DPD and EOD per run in
    S1_ablation_runs.csv; those columns were not printed in the executed
    output and are therefore not reproduced here.

S2_ablation_summary_google_maps.csv
    Seed means and t-based 95 % confidence half-widths. This is Table 13.

S2_ablation_tests_google_maps.csv
    Paired Wilcoxon signed-rank tests on the seed-pooled per-user NDCG@10
    array (735 pairs = 147 evaluable test users x 5 seeds), with Holm
    correction across the four comparisons. This is Table 14.

S2_run_to_run_google_maps.csv
    The proposed model in the first run (manuscript Tables 4 and 5)
    against the replication run, under identical code, identical seeds
    42-46 and the identical protocol. This is Table 15.

S2_gamma_eta_grid_google_maps.csv
    The (gamma, eta) grid rerun at seed 42 in the replication session.
    Compare gamma = 0, eta = 0 against gamma = 0.1, eta = 0.1 for the
    fairness-term effect discussed in the text.

Caveats recorded in the manuscript
----------------------------------
1.  The fusion variant in the ablation is a fixed uniform combination,
    beta = (1/3, 1/3, 1/3), of the three branch outputs. It is NOT the
    learned concatenation used for the Yelp ablation of Table 9. The two
    are not measurements of the same object.

2.  Pooling users across seeds treats the same user under different seeds
    as an independent observation. This is anti-conservative. The tests
    are negative regardless.

3.  The pipeline seeds Python, NumPy and PyTorch but does not request
    deterministic CUDA kernels, so these numbers are one draw. See
    S2_run_to_run_google_maps.csv for the size of the run-to-run spread.

4.  The per-user NDCG@10 arrays underlying the tests are written by the
    notebook to S1_per_user_ndcg.npz and are archived with the code at
    https://github.com/kaihan1359/Multi-source-Recommender-System-
