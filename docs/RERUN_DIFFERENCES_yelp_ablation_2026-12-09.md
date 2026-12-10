# Re-run vs manuscript values

Tolerance: |difference| > 5e-05 (manuscript prints 4 decimals) is flagged.
Nothing in supporting_information/ or in the manuscript was changed.

## S2 ablation runs (GM)
_not re-run (file absent in si_out)_

## S2 ablation summary (GM, Table 13)
_not re-run (file absent in si_out)_

## S2 Wilcoxon + Holm (GM, Table 14)
_not re-run (file absent in si_out)_

## S2 run-to-run (GM, Table 15)
_not re-run (file absent in si_out)_

## S2 gamma-eta grid (GM)
_not re-run (file absent in si_out)_

## S3 Yelp ablation, seed 42 (Table 9)
19 of 20 values differ.

| variant     |   seed | column     |   manuscript |   rerun |   difference |
|:------------|-------:|:-----------|-------------:|--------:|-------------:|
| - sentiment |     42 | HitRate@10 |       0.3304 |  0.3277 |      -0.0027 |
| - sentiment |     42 | NDCG@10    |       0.1288 |  0.1275 |      -0.0013 |
| - sentiment |     42 | Coverage   |       0.0489 |  0.0448 |      -0.0041 |
| - sentiment |     42 | Diversity  |       0.2073 |  0.2224 |       0.0151 |
| - trust     |     42 | HitRate@10 |       0.3280 |  0.3286 |       0.0006 |
| - trust     |     42 | Coverage   |       0.0464 |  0.0449 |      -0.0015 |
| - trust     |     42 | Diversity  |       0.1935 |  0.2004 |       0.0069 |
| - visual    |     42 | HitRate@10 |       0.3310 |  0.3283 |      -0.0027 |
| - visual    |     42 | NDCG@10    |       0.1282 |  0.1274 |      -0.0008 |
| - visual    |     42 | Coverage   |       0.0451 |  0.0449 |      -0.0002 |
| - visual    |     42 | Diversity  |       0.2155 |  0.2184 |       0.0029 |
| Full HMRS   |     42 | HitRate@10 |       0.3308 |  0.3298 |      -0.0010 |
| Full HMRS   |     42 | NDCG@10    |       0.1285 |  0.1278 |      -0.0007 |
| Full HMRS   |     42 | Coverage   |       0.0526 |  0.0450 |      -0.0076 |
| Full HMRS   |     42 | Diversity  |       0.2046 |  0.1973 |      -0.0073 |
| HMRS-Concat |     42 | HitRate@10 |       0.3278 |  0.3273 |      -0.0005 |
| HMRS-Concat |     42 | NDCG@10    |       0.1272 |  0.1275 |       0.0003 |
| HMRS-Concat |     42 | Coverage   |       0.0447 |  0.0438 |      -0.0009 |
| HMRS-Concat |     42 | Diversity  |       0.1969 |  0.2066 |       0.0097 |

## S3 Yelp cost (Table 11)
1 of 1 values differ.

| method   | column   | manuscript                   | rerun                                                                                                                                                                                                                                                                                                                                                                                                                                                  |   difference |
|:---------|:---------|:-----------------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------:|
| -        | all      | see S3_yelp_cost_printed.csv | method  Train / epoch (s)  Peak GPU (GB)  Inference / user (ms) |              CF           2.984897            NaN               1.176794 |            VBPR          27.662440            NaN              29.959339 |           SA-RS           0.005723            NaN              13.459858 |         TrustMF           8.031121            NaN               1.294441 | HMRS (Proposed)          77.689755       9.345222               3.562588 |          nan |

## S1 Yelp main comparison
_not re-run (file absent in si_out)_

## S1 Yelp per-seed
_not re-run (file absent in si_out)_
