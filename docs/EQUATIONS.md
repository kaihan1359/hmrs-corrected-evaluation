# Equations and algorithms → executable code

Every equation and algorithm of the revised manuscript (PLOS ONE PONE-D-26-24862, revision 2) is listed
with the code that implements it. Cell labels refer to the executed notebooks in `notebooks/executed/`
(the same cells exist in every notebook; Yelp: `hmrs-yelp-2027.ipynb`, Google Maps:
`hmrs-google-maps-restaurant-reviews-t2028.ipynb`, ablation and cost: `hmrs-yelp-2028.ipynb`).
"Source" gives the original publication cited next to the equation in the manuscript.

| Eq | Quantity | Code | Source |
|---|---|---|---|
| 1 | Lexicon sentiment score `s(text)` | cell *2) Utils*, `sentiment_score()`; lexicon `_POS` (18 words), `_NEG` (19 words), `EMOJI_POS` (7), `EMOJI_NEG` (6); `x` = number of runs of `!` (`re.compile(r"!+")`) | constructed for this study |
| 2–3 | Sentiment encoder (embedding → Conv1d → BiLSTM → mean → linear) | cell *13)*, `class SentCNNLSTM` (`nn.Embedding(20000,100)`, `nn.Conv1d(100,128,3)`, `nn.LSTM(128,128,bidirectional=True)`, `nn.Linear(256,D)`) | Kim 2014; Hochreiter & Schmidhuber 1997; Schuster & Paliwal 1997 |
| 4 | Visual descriptor (3 × 32-bin HSV histograms + HOG, 1,860 dims) | cell *7) Visual features*, `hog(..., orientations=9, pixels_per_cell=(16,16), cells_per_block=(2,2))`, `np.histogram(..., bins=32)`; up to two photos per item (`plist[:2]`) | Swain & Ballard 1991; Dalal & Triggs 2005 |
| 5–7 | Graph attention with log-trust bias, softmax over in-edges, mean over 4 heads, ELU | cell *13)*, `class GATLayer.forward` (`e = LeakyReLU(0.2)(...) + s.b * lt`), `class TrustGAT` (2 layers, `nn.ELU`); edge weights `edge_logT` from cell *13.a* | Veličković et al. 2018 |
| 8–9 | Adaptive gate: additive attention score per branch, softmax, convex combination | cell *13)*, `HMRSModel.gate` (`S = q(tanh(Wa(g) + Wb(ctx)))`, `beta = softmax(S)`); masking by `S + log(mask)` | Bahdanau et al. 2015 |
| — | Fusion-ablation variant (β = 1/3, 1/3, 1/3) | cell *13.g*, `_static_gate` (labelled `HMRS-Concat` in the code; it averages, it does not concatenate) | — |
| 10 | Scorer `MLP([z ‖ e_i]) + b_i` | cell *13)*, `HMRSModel.forward` (`nn.Sequential(Linear(2D,D), ReLU, Dropout(0.1), Linear(D,1))` + `ibias`) | — |
| 11 | Post-hoc popularity debiasing on percentile ranks | cell *13.c*, `_pct_rank()`, `apply_eta_v2()` | constructed for this study |
| 12 | BPR loss with hard negatives (8 uniform candidates, keep highest-scoring) | cell *13.c*, `train_hmrs_v2`: `cand = torch.randint(0, Ni, (B, HARD_C))`, `loss = -F.logsigmoid(rp - rn).mean()` | Rendle et al. 2009 |
| 13 | Auxiliary sentiment regression | `train_hmrs_v2`: `F.mse_loss(m["shead"](su), _sent_target[u])` | — |
| 14 | Visual triplet loss | `train_hmrs_v2`: `F.relu(d_pos - d_neg + M_TRI).mean()`, anchor `m["vis"](UVIS[u])` | Schroff et al. 2015 |
| 15 | Group-parity penalty on centred sigmoid scores | `train_hmrs_v2`: `p = sigmoid(rp - rp.mean())`, `sum((p[gp==g].mean() - p.mean())**2)` | in the spirit of Dwork et al. 2012 |
| 16 | Total objective | `train_hmrs_v2` (`LAMBDA_S`, `LAMBDA_V`, `GAMMA` in `HMRS_CFG`) | — |
| 17–20 | Precision, Recall, HitRate, NDCG @K | cell *13.b*, `eval_topk_v2()`, `_ndcg_at_k()` | Järvelin & Kekäläinen 2002 (NDCG) |
| 21 | Coverage over the catalogue | `eval_topk_v2`: `len(recommended) / len(ALL_ITEMS_V2)` | Ge et al. 2010 |
| 22 | Intra-list diversity, 0.5·(1 − cos), bounded in [0, 1] | `_pair_diversity()` | Ziegler et al. 2005 |
| 23 | Novelty, −log2(max(pop, 1)/|U|) | `eval_topk_v2` (`nov.append(...)`) | Zhou et al. 2010 |
| 24 | DPD over training-popularity quartiles | `fairness_metrics()` (`dpd = max(...)`) | adapted from Dwork et al. 2012 |
| 25 | EOD over groups with relevant items | `fairness_metrics()` (`eod = max(...)`) | adapted from Hardt et al. 2016 |
| 26 | Exposure Gini over the catalogue | `_gini()` | Fleder & Hosanagar 2009; Singh & Joachims 2018 |

## Algorithms

| Algorithm (revised numbering) | Was | Code |
|---|---|---|
| 1 Forward pass with the adaptive gate | 2 | `HMRSModel.forward` / `HMRSModel.gate`, cell 13) |
| 2 Training procedure | 3 | `train_hmrs_v2`, cell 13.c — early stopping: stop after `PATIENCE` = 6 epochs without an improvement > 1e-5, restore best state |
| 3 Leakage-free construction of the training-time artefacts | 1 | cell 13.a (trust graph, `edge_logT`, `tok_mat`, `item_pop`, `grp`, `u_sent_mean_train`) |
| 4 Leakage-free evaluation protocol | 4 | `build_eval_sets`, `eval_topk_v2`, `fairness_metrics`, cell 13.b |
| 5 Modality and fusion ablation | 5 | cell 13.g of `hmrs-yelp-2028.ipynb`; five-seed version in `notebooks/rerun/yelp_ablation_part*_rerun.ipynb` and `googlemaps_replication_rerun.ipynb`; tests in `scripts/stats_wilcoxon_holm.py` |

## Code comments with old equation numbers

Comments inside the executed notebooks refer to the equation numbers of the first submission
(for example `Eq. 23` for diversity and `Eq. 28/29` for DPD/EOD, `relation (22)` for the gate).
The notebooks are kept exactly as executed, so these comments were not edited; use this table.
