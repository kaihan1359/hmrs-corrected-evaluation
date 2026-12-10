# Code-versus-manuscript audit, 10 December 2026 (revision 2)

The executed notebooks were read line by line against the manuscript. Each item states what the
code does, what the submitted manuscript said, and what the revised manuscript says now. No
notebook, result file or number was changed by this audit; the manuscript was changed instead.

## Corrected in the manuscript

| # | Topic | Code (evidence) | Submitted manuscript | Revised manuscript |
|---|---|---|---|---|
| 1 | Fusion-ablation variant | `_static_gate` in cell 13.g: β = (1/3, 1/3, 1/3) | "static concatenation", Yelp variant "a learned projection over the concatenated outputs" | fixed uniform combination on both datasets |
| 2 | Yelp ablation | seed 42 only in `hmrs-yelp-2028`; five-seed re-execution in S3 | gate beats concatenation, p = 0.0142, "the only statistically supported comparison" | five-seed Wilcoxon + Holm: adjusted p = 0.196, not confirmed at the corrected level; reported as a preliminary single-seed finding |
| 3 | Google Maps replication (Tables 11–13, ex 13–15) | code-written S2 files (re-run of 2026-12-07) | hand-transcribed values of an unarchived notebook | S2 values; conclusions unchanged (no variant significant) |
| 4 | Lexicon size | `_POS` 18 words, `_NEG` 19 words, 7 + 6 emoji | 20 + 21 = 41 tokens | 18 + 19 = 37 tokens |
| 5 | `x` in Eq (1) | `re.compile(r"!+")` counts runs of `!` | exclamation count | number of runs of exclamation marks |
| 6 | Early stopping (Algorithm 2, ex 3) | `if bad >= PATIENCE: break`; improvement must exceed 1e-5 | `if patience > 6` | `if patience >= 6`, `score > best + 1e-5` |
| 7 | VBPR baseline | SGD on squared rating error (`err = row.r - pred`) | Bayesian personalised ranking | VBPR-style visual MF fitted to ratings |
| 8 | Google Maps VBPR / SA-RS rows | identical in every metric in both runs; see `DIAGNOSIS_sentiment_vbpr_google_maps.md` | interpreted as results | marked degenerate, not compared |
| 9 | Baselines built before the leakage rebuild | cell 12 runs before 13.a: TrustMF uses `adj` (graph over all interactions); CB and SA-RS use `i_map`/`u_map` aggregates over all reviews | "every training-time statistic derives from the training split" | statement restricted to the proposed model; one sentence notes that the baselines were trained before the rebuild, which can only favour them (they are not the reference of any test) |
| 10 | Vocabulary of the sentiment encoder | `stoi` built in cell 13) from all review text | not mentioned | recorded here (word identities only; no ratings or test interactions) |
| 11 | Cold-start indicators | used for `stratify=` and as two columns of `make_features_fast`, whose matrix is never consumed by a reported model | "used only to stratify the split" next to a 1,877-dim vector that contains them | indicators: stratification only; the tabular matrix is stated to be unused |
| 12 | Yelp interactions | 235,823 review rows aggregate to 220,450 (user, item) pairs (= 158,724 + 17,636 + 44,090) | "235,823 interactions", density 1.18 × 10⁻³ | 220,450 pairs (from 235,823 reviews), density 1.10 × 10⁻³ |
| 13 | Google Maps density | 1,100 / (1,074 × 100) | "not recorded" | 1.02 × 10⁻² |
| 14 | Table 5, CF novelty | 7.094457… | 7.095 (double rounding of a printed 7.0945) | 7.094 |
| 15 | Baseline reproduction in the replication | all metrics identical except diversity (max 0.00018) | "reproduced to four decimal places" | identical except diversity, ≤ 0.0002 |
| 16 | Cost figure | Table 15 = original execution | — | Fig 13 redrawn from the original values (`scripts/make_figures_revision2.py`) |
| 17 | Package versions | original runs did not log versions | "recorded in the requirements file" | original versions not logged; re-run environments archived in `environment/` |
| 18 | Equation formatting and citations | — | plain-text equations, ten in-text citation numbers pointing to the wrong reference, references not in citation order | 26 Word equations, numbered right-aligned; each equation cited to its source; references renumbered in order of first citation |

## Known issues left in the executed code (not changed, documented)

* Printed labels: the Yelp notebook prints `Corrected comparison (Google Maps, ...)`; trainer message says η is applied
  "on z-scored scores", but `apply_eta_v2` uses percentile ranks (the manuscript describes the code).
* Leftover instructions in printed output ("These numbers replace Tables 4-6 ...", "Replace the 0.017 / 0.014").
* Legacy cells 13) and 14) of each notebook print the pre-correction (leaky) metrics; the notebooks say so and
  the manuscript does not use them.
* `hmrs-yelp-2028.ipynb` cell 13.g uses `time` before importing it; fixed in the re-run copies (cell R0).
* The `const_score_users` column counts distinct rounded values, so all-NaN scores (VBPR on Google Maps) are not flagged.

## Verification

`python scripts/verify_manuscript.py --docx Revised_Manuscript.docx` compares 518 printed table values of the
revised manuscript with the files in this repository: 0 differences (10 December 2026).
