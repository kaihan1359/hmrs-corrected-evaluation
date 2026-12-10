#!/usr/bin/env python3
"""Paired Wilcoxon signed-rank tests with Holm correction, from per-user arrays.

Input: the per-user files written by the re-run notebooks,
    <dir>/<dataset>_<tag>_seed<k>.csv.gz
    columns: user_idx, ndcg_at_10, hit_at_10, user_order_sha256
Pairs are matched on (seed, user_idx); the script refuses to pair two files
whose user_order_sha256 differ (i.e. different evaluation user order).

Two analyses are reported for every comparison of `--reference` against each
`--against` tag:

  pooled    users of all seeds stacked, pairs matched on (seed, user_idx).
            This is the procedure of the manuscript (735 pairs on Google Maps).
            It treats the same user under different seeds as independent and
            is therefore anti-conservative.
  per_seed  one test per seed (users matched on user_idx), Holm-corrected
            within each seed; reported so the reader can see whether the
            pooled result holds seed by seed.

Holm is applied across the comparisons of one analysis (one family).

Example (Google Maps ablation, S2 Table 14):
    python scripts/stats_wilcoxon_holm.py --dir si_out/per_user --dataset google-maps \
        --reference "ablation_Full_HMRS" \
        --against "ablation_-_visual" "ablation_-_sentiment" "ablation_-_trust" "ablation_HMRS-Concat" \
        --out supporting_information/S2_Data/S2_ablation_tests_google_maps.csv
"""
import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


def holm(pvals):
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p[idx]))
        adj[idx] = running
    return adj


def load(d: Path, dataset: str, tag: str, metric: str) -> pd.DataFrame:
    rx = re.compile(rf"^{re.escape(dataset)}_{re.escape(tag)}_seed(\w+)\.csv(\.gz)?$")
    parts = []
    for f in sorted(d.iterdir()):
        m = rx.match(f.name)
        if m:
            df = pd.read_csv(f)[["user_idx", metric, "user_order_sha256"]]
            df["seed"] = m.group(1)
            parts.append(df)
    if not parts:
        raise SystemExit(f"no per-user files for tag {tag!r} in {d}")
    return pd.concat(parts, ignore_index=True)


def wilcoxon_row(a: pd.DataFrame, b: pd.DataFrame, keys, metric):
    j = a.merge(b, on=keys, suffixes=("_ref", "_alt"), validate="one_to_one")
    if len(j) != len(a) or len(j) != len(b):
        raise SystemExit(f"unmatched users: ref={len(a)} alt={len(b)} paired={len(j)}")
    if (j["user_order_sha256_ref"] != j["user_order_sha256_alt"]).any():
        raise SystemExit("user order differs between files: pairing would be invalid")
    x, y = j[f"{metric}_ref"].to_numpy(), j[f"{metric}_alt"].to_numpy()
    delta = x - y
    if np.allclose(delta, 0):
        p = 1.0
    else:
        p = float(stats.wilcoxon(x, y, zero_method="wilcox", alternative="two-sided").pvalue)
    return {"n_pairs": len(j), "n_nonzero_pairs": int((delta != 0).sum()),
            "mean_ref": float(x.mean()), "mean_alt": float(y.mean()),
            "mean_delta": float(delta.mean()), "median_delta": float(np.median(delta)),
            "wilcoxon_p": p}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--reference", required=True)
    ap.add_argument("--against", required=True, nargs="+")
    ap.add_argument("--metric", default="ndcg_at_10")
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()

    ref = load(a.dir, a.dataset, a.reference, a.metric)
    rows = []
    # pooled family
    fam = []
    for t in a.against:
        r = wilcoxon_row(ref, load(a.dir, a.dataset, t, a.metric), ["seed", "user_idx"], a.metric)
        fam.append({"analysis": "pooled", "seed": "all",
                    "comparison": f"{a.reference} vs {t}", **r})
    for r, p in zip(fam, holm([r["wilcoxon_p"] for r in fam])):
        r["holm_adjusted_p"] = p
    rows += fam
    # per-seed families
    for sd in sorted(ref["seed"].unique()):
        fam = []
        for t in a.against:
            alt = load(a.dir, a.dataset, t, a.metric)
            r = wilcoxon_row(ref[ref.seed == sd], alt[alt.seed == sd], ["seed", "user_idx"], a.metric)
            fam.append({"analysis": "per_seed", "seed": sd,
                        "comparison": f"{a.reference} vs {t}", **r})
        for r, p in zip(fam, holm([r["wilcoxon_p"] for r in fam])):
            r["holm_adjusted_p"] = p
        rows += fam

    out = pd.DataFrame(rows)
    out[f"significant_holm_{a.alpha}"] = out["holm_adjusted_p"] < a.alpha
    out["metric"] = a.metric
    a.out.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(a.out, index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
