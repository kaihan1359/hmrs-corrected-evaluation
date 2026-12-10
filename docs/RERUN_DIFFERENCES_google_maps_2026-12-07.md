# Re-run vs manuscript values

Tolerance: |difference| > 5e-05 (manuscript prints 4 decimals) is flagged.
Nothing in supporting_information/ or in the manuscript was changed.

## S2 ablation runs (GM)
38 of 100 values differ.

| variant                            |   seed | column     |   manuscript |   rerun |   difference |
|:-----------------------------------|-------:|:-----------|-------------:|--------:|-------------:|
| Full HMRS                          |     42 | Coverage   |       0.1100 |  0.1200 |       0.0100 |
| Full HMRS                          |     42 | Diversity  |       0.5130 |  0.5131 |       0.0001 |
| Full HMRS                          |     43 | HitRate@10 |       0.0748 |  0.0884 |       0.0136 |
| Full HMRS                          |     43 | NDCG@10    |       0.0334 |  0.0376 |       0.0042 |
| Full HMRS                          |     43 | Coverage   |       0.1300 |  0.1200 |      -0.0100 |
| Full HMRS                          |     43 | Diversity  |       0.4891 |  0.4903 |       0.0012 |
| Full HMRS                          |     44 | NDCG@10    |       0.0348 |  0.0357 |       0.0009 |
| Full HMRS                          |     45 | Diversity  |       0.5085 |  0.5086 |       0.0001 |
| Full HMRS                          |     46 | Diversity  |       0.4981 |  0.4980 |      -0.0001 |
| Gate replaced by uniform averaging |     42 | HitRate@10 |       0.0680 |  0.0884 |       0.0204 |
| Gate replaced by uniform averaging |     42 | NDCG@10    |       0.0315 |  0.0435 |       0.0120 |
| Gate replaced by uniform averaging |     42 | Coverage   |       0.2200 |  0.1400 |      -0.0800 |
| Gate replaced by uniform averaging |     42 | Diversity  |       0.4822 |  0.5026 |       0.0204 |
| Gate replaced by uniform averaging |     43 | NDCG@10    |       0.0334 |  0.0336 |       0.0002 |
| Gate replaced by uniform averaging |     43 | Coverage   |       0.1200 |  0.1300 |       0.0100 |
| Gate replaced by uniform averaging |     43 | Diversity  |       0.4800 |  0.4817 |       0.0017 |
| Gate replaced by uniform averaging |     45 | Diversity  |       0.5090 |  0.5093 |       0.0003 |
| Gate replaced by uniform averaging |     46 | NDCG@10    |       0.0463 |  0.0462 |      -0.0001 |
| Gate replaced by uniform averaging |     46 | Diversity  |       0.4980 |  0.4979 |      -0.0001 |
| Without sentiment                  |     42 | NDCG@10    |       0.0307 |  0.0310 |       0.0003 |
| Without sentiment                  |     43 | NDCG@10    |       0.0338 |  0.0363 |       0.0025 |
| Without sentiment                  |     43 | Coverage   |       0.1400 |  0.2300 |       0.0900 |
| Without sentiment                  |     43 | Diversity  |       0.4869 |  0.5083 |       0.0214 |
| Without sentiment                  |     44 | Diversity  |       0.5079 |  0.5080 |       0.0001 |
| Without sentiment                  |     46 | Diversity  |       0.5002 |  0.5001 |      -0.0001 |
| Without trust                      |     42 | HitRate@10 |       0.0816 |  0.0544 |      -0.0272 |
| Without trust                      |     42 | NDCG@10    |       0.0361 |  0.0190 |      -0.0171 |
| Without trust                      |     42 | Coverage   |       0.1400 |  0.1200 |      -0.0200 |
| Without trust                      |     42 | Diversity  |       0.4886 |  0.5114 |       0.0228 |
| Without trust                      |     43 | HitRate@10 |       0.0680 |  0.0884 |       0.0204 |
| Without trust                      |     43 | NDCG@10    |       0.0320 |  0.0446 |       0.0126 |
| Without trust                      |     43 | Coverage   |       0.1200 |  0.1300 |       0.0100 |
| Without trust                      |     43 | Diversity  |       0.4894 |  0.5043 |       0.0149 |
| Without trust                      |     44 | NDCG@10    |       0.0366 |  0.0365 |      -0.0001 |
| Without trust                      |     45 | Diversity  |       0.5104 |  0.5105 |       0.0001 |
| Without trust                      |     46 | Diversity  |       0.4960 |  0.4958 |      -0.0002 |
| Without visual                     |     42 | Diversity  |       0.5121 |  0.5119 |      -0.0002 |
| Without visual                     |     46 | Diversity  |       0.4967 |  0.4968 |       0.0001 |

## S2 ablation summary (GM, Table 13)
30 of 40 values differ.

| variant                            | column          |   manuscript |   rerun |   difference |
|:-----------------------------------|:----------------|-------------:|--------:|-------------:|
| Full HMRS                          | HitRate@10_mean |       0.0939 |  0.0966 |       0.0027 |
| Full HMRS                          | HitRate@10_ci95 |       0.0276 |  0.0249 |      -0.0027 |
| Full HMRS                          | NDCG@10_mean    |       0.0405 |  0.0415 |       0.0010 |
| Full HMRS                          | NDCG@10_ci95    |       0.0126 |  0.0116 |      -0.0010 |
| Full HMRS                          | Coverage_ci95   |       0.0136 |  0.0104 |      -0.0032 |
| Full HMRS                          | Diversity_mean  |       0.5025 |  0.5027 |       0.0002 |
| Full HMRS                          | Diversity_ci95  |       0.0116 |  0.0111 |      -0.0005 |
| Gate replaced by uniform averaging | HitRate@10_mean |       0.0912 |  0.0952 |       0.0040 |
| Gate replaced by uniform averaging | HitRate@10_ci95 |       0.0308 |  0.0267 |      -0.0041 |
| Gate replaced by uniform averaging | NDCG@10_mean    |       0.0403 |  0.0427 |       0.0024 |
| Gate replaced by uniform averaging | NDCG@10_ci95    |       0.0128 |  0.0112 |      -0.0016 |
| Gate replaced by uniform averaging | Coverage_mean   |       0.1380 |  0.1240 |      -0.0140 |
| Gate replaced by uniform averaging | Coverage_ci95   |       0.0578 |  0.0167 |      -0.0411 |
| Gate replaced by uniform averaging | Diversity_mean  |       0.4946 |  0.4991 |       0.0045 |
| Gate replaced by uniform averaging | Diversity_ci95  |       0.0161 |  0.0131 |      -0.0030 |
| Without sentiment                  | NDCG@10_mean    |       0.0426 |  0.0431 |       0.0005 |
| Without sentiment                  | NDCG@10_ci95    |       0.0155 |  0.0149 |      -0.0006 |
| Without sentiment                  | Coverage_mean   |       0.1260 |  0.1440 |       0.0180 |
| Without sentiment                  | Coverage_ci95   |       0.0142 |  0.0606 |       0.0464 |
| Without sentiment                  | Diversity_mean  |       0.5036 |  0.5079 |       0.0043 |
| Without sentiment                  | Diversity_ci95  |       0.0131 |  0.0061 |      -0.0070 |
| Without trust                      | HitRate@10_mean |       0.0980 |  0.0966 |      -0.0014 |
| Without trust                      | HitRate@10_ci95 |       0.0296 |  0.0345 |       0.0049 |
| Without trust                      | NDCG@10_mean    |       0.0412 |  0.0403 |      -0.0009 |
| Without trust                      | NDCG@10_ci95    |       0.0118 |  0.0170 |       0.0052 |
| Without trust                      | Coverage_mean   |       0.1180 |  0.1160 |      -0.0020 |
| Without trust                      | Coverage_ci95   |       0.0184 |  0.0142 |      -0.0042 |
| Without trust                      | Diversity_mean  |       0.4983 |  0.5059 |       0.0076 |
| Without trust                      | Diversity_ci95  |       0.0126 |  0.0078 |      -0.0048 |
| Without visual                     | Diversity_ci95  |       0.0157 |  0.0156 |      -0.0001 |

## S2 Wilcoxon + Holm (GM, Table 14)
6 of 12 values differ.

| key       | column          |   manuscript |   rerun |   difference |
|:----------|:----------------|-------------:|--------:|-------------:|
| sentiment | wilcoxon_p      |       0.2106 |  0.6730 |       0.4625 |
| sentiment | holm_adjusted_p |       0.6317 |  1.0000 |       0.3683 |
| trust     | wilcoxon_p      |       0.8384 |  0.5108 |      -0.3276 |
| uniform   | wilcoxon_p      |       0.8751 |  0.5607 |      -0.3143 |
| visual    | wilcoxon_p      |       0.0993 |  0.1679 |       0.0686 |
| visual    | holm_adjusted_p |       0.3971 |  0.6715 |       0.2744 |

## S2 run-to-run (GM, Table 15)
9 of 20 values differ.

| quantity     | column          |   manuscript |   rerun |   difference |
|:-------------|:----------------|-------------:|--------:|-------------:|
| Diversity    | replication_run |       0.5025 |  0.5027 |       0.0002 |
| EOD          | replication_run |       0.0582 |  0.0603 |       0.0021 |
| ExposureGini | replication_run |       0.8993 |  0.8994 |       0.0001 |
| HitRate@10   | replication_run |       0.0939 |  0.0966 |       0.0027 |
| NDCG@10      | replication_run |       0.0405 |  0.0415 |       0.0010 |
| Novelty      | first_run       |       7.0940 |  7.0944 |       0.0004 |
| Novelty      | replication_run |       7.0950 |  7.0953 |       0.0003 |
| Precision@10 | replication_run |       0.0094 |  0.0097 |       0.0003 |
| Recall@10    | replication_run |       0.0939 |  0.0966 |       0.0027 |

## S2 gamma-eta grid (GM)
34 of 150 values differ.

|   gamma |    eta | column       |   manuscript |   rerun |   difference |
|--------:|-------:|:-------------|-------------:|--------:|-------------:|
|  0.0000 | 0.0000 | Diversity    |       0.5152 |  0.5153 |       0.0001 |
|  0.0000 | 0.1000 | Diversity    |       0.5130 |  0.5131 |       0.0001 |
|  0.0000 | 0.2000 | Diversity    |       0.5080 |  0.5081 |       0.0001 |
|  0.0000 | 0.2000 | ExposureGini |       0.8985 |  0.8986 |       0.0001 |
|  0.0000 | 0.8000 | NDCG@10      |       0.0533 |  0.0532 |      -0.0001 |
|  0.0500 | 0.1000 | Diversity    |       0.5130 |  0.5131 |       0.0001 |
|  0.0500 | 0.2000 | ExposureGini |       0.8985 |  0.8986 |       0.0001 |
|  0.0500 | 0.4000 | Diversity    |       0.5049 |  0.5048 |      -0.0001 |
|  0.1000 | 0.0000 | Diversity    |       0.5152 |  0.5151 |      -0.0001 |
|  0.1000 | 0.0000 | ExposureGini |       0.8985 |  0.8987 |       0.0002 |
|  0.1000 | 0.1000 | Diversity    |       0.5130 |  0.5131 |       0.0001 |
|  0.1000 | 0.1000 | ExposureGini |       0.8994 |  0.8995 |       0.0001 |
|  0.1000 | 0.2000 | ExposureGini |       0.8985 |  0.8986 |       0.0001 |
|  0.1000 | 0.4000 | Diversity    |       0.5049 |  0.5048 |      -0.0001 |
|  0.1000 | 0.8000 | NDCG@10      |       0.0533 |  0.0532 |      -0.0001 |
|  0.2000 | 0.0000 | Diversity    |       0.5150 |  0.5151 |       0.0001 |
|  0.2000 | 0.0000 | ExposureGini |       0.8986 |  0.8987 |       0.0001 |
|  0.2000 | 0.1000 | Diversity    |       0.5130 |  0.5131 |       0.0001 |
|  0.2000 | 0.1000 | ExposureGini |       0.8994 |  0.8995 |       0.0001 |
|  0.2000 | 0.4000 | Diversity    |       0.5049 |  0.5048 |      -0.0001 |
|  0.5000 | 0.0000 | HitRate@10   |       0.0816 |  0.0748 |      -0.0068 |
|  0.5000 | 0.0000 | NDCG@10      |       0.0391 |  0.0371 |      -0.0020 |
|  0.5000 | 0.0000 | Diversity    |       0.5151 |  0.5152 |       0.0001 |
|  0.5000 | 0.0000 | ExposureGini |       0.8990 |  0.8991 |       0.0001 |
|  0.5000 | 0.1000 | HitRate@10   |       0.0816 |  0.0748 |      -0.0068 |
|  0.5000 | 0.1000 | NDCG@10      |       0.0324 |  0.0304 |      -0.0020 |
|  0.5000 | 0.2000 | Diversity    |       0.5088 |  0.5093 |       0.0005 |
|  0.5000 | 0.2000 | ExposureGini |       0.8990 |  0.8991 |       0.0001 |
|  0.5000 | 0.4000 | NDCG@10      |       0.0404 |  0.0402 |      -0.0002 |
|  0.5000 | 0.4000 | Diversity    |       0.5047 |  0.5046 |      -0.0001 |
|  0.5000 | 0.4000 | ExposureGini |       0.8992 |  0.8991 |      -0.0001 |
|  1.0000 | 0.0000 | Diversity    |       0.5144 |  0.5145 |       0.0001 |
|  1.0000 | 0.4000 | Diversity    |       0.5044 |  0.5045 |       0.0001 |
|  1.0000 | 0.8000 | Diversity    |       0.4966 |  0.4967 |       0.0001 |

## S3 Yelp ablation, seed 42 (Table 9)
_not re-run (file absent in si_out)_

## S3 Yelp cost (Table 11)
_not re-run (file absent in si_out)_

## S1 Yelp main comparison
_not re-run (file absent in si_out)_

## S1 Yelp per-seed
_not re-run (file absent in si_out)_
