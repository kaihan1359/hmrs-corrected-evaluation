# Diagnosis: Sentiment-Aware RS and VBPR give identical metrics on Google Maps

Run: Kaggle notebook `hmrs-diagnose-sentiment-baseline` (CPU, 2026-12-07), built from
`notebooks/diagnostics/diagnose_sentiment_baseline_gm.ipynb`. It re-executes cells 1–13.b of
`notebooks/executed/hmrs-google-maps-restaurant-reviews-t2028.ipynb` unchanged and inspects the
two baselines on the corrected test candidates (147 users, 98–100 candidates each).

## What the run printed

| Quantity | VBPR | Sentiment-Aware RS |
|---|---|---|
| users whose scores are all equal | 0 (see note) | **147 of 147** |
| non-finite (NaN) scores | **14,689 (all of them)** | 0 |
| top-10 lists identical to the other method | 147 of 147 | 147 of 147 |
| NDCG@10 from `eval_topk_v2` | 0.033967… | 0.033967… |

Sentiment-Aware RS (Ridge): all 8 input features have zero variance on the test candidates and all
8 Ridge coefficients are exactly 0; the model predicts the intercept (3.948, the mean rating) for every
user–item pair.

## Explanation

* **VBPR** returns NaN for every candidate. `eval_topk_v2` maps non-finite scores to −inf, so all
  candidates tie and the "ranking" is the candidate order produced by the evaluation's seeded shuffle.
* **Sentiment-Aware RS** returns one constant per user, so again every candidate ties and the ranking
  is the same candidate order.
* Both methods therefore return the *same deterministic shuffle*, which is why every metric is
  identical. Neither number measures the method.
* The `const_score_users` column of the corrected comparison reports 0 for VBPR because the check
  counts distinct rounded values and NaN ≠ NaN; it should have flagged all 147 users.
* The Ridge coefficients are exactly 0 because its training features are constant as well, i.e. the
  lexicon-based review sentiment (`sentiment_score`, an English word list) is constant over the
  Google Maps reviews. **Hypothesis to verify, not tested here:** the reviews are not in English, so
  the English lexicon scores almost every review as 0. The HMRS model itself encodes review text with
  a learned CNN-LSTM and is not affected by this lexicon directly.

## Consequences for the manuscript

1. Google Maps rows for **VBPR** and **Sentiment-Aware RS** (Tables 4–5 and S1/S2
   `*_results_corrected*.csv`) are degenerate (all-NaN / constant scores) and should be removed or
   marked as failed baselines, not compared with HMRS.
2. The cause of the VBPR NaNs (e.g. a NaN in `mu_v`, in the item visual vectors or in the learned
   parameters) and whether the same failure affects Yelp have not been established. On Yelp, VBPR
   also has Coverage = 1.000 and a vs-chance ratio of 1.00, the signature of a tie-broken ranking,
   so it should be checked before Tables 6–7 are finalised.
3. No result file was changed by this diagnosis.
