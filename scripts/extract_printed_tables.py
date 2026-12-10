#!/usr/bin/env python3
"""Extract tables that a notebook PRINTED but never saved to disk.

Cells 13.g and 13.h of notebooks/executed/hmrs-yelp-2028.ipynb wrote
table8_ablation*.csv and table7_cost.csv into /kaggle/working of an interactive
Kaggle session that was never saved as a version, so those CSVs are lost. Their
printed output survives inside the .ipynb. This script parses that printed
output (no manual transcription), so the values carry exactly the precision
that was printed (4 decimals for metrics, 1-2 for timings).

Outputs (S3 Data, interim until the 5-seed re-run replaces them):
    S3_yelp_ablation_seed42_printed.csv   paper Table 9  (cell 13.g, seed 42 only)
    S3_yelp_ablation_ttest_printed.csv    the paired t-test printed by 13.g
    S3_yelp_cost_printed.csv              paper Table 11 (cell 13.h)
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks" / "executed" / "hmrs-yelp-2028.ipynb"
OUT = ROOT / "supporting_information" / "S3_Data"


def cell_output(cells, marker):
    hits = [c for c in cells if marker in "".join(c["source"])]
    assert len(hits) == 1, marker
    return "".join("".join(o.get("text", [])) for o in hits[0]["outputs"])


def main():
    cells = json.load(open(NB))["cells"]
    OUT.mkdir(parents=True, exist_ok=True)
    src_tag = f"{NB.relative_to(ROOT)}"

    # ---- Table 9 (notebook 'Table 8') ----
    txt = cell_output(cells, "# 13.g) Table 8")
    block = txt.split("=== Table 8")[1].split("---")[0]
    rows = []
    rx = re.compile(r"^(Full HMRS|- sentiment|- visual|- trust|HMRS-Concat)\s+"
                    r"([\d.]+) \+/- ([\d.]+)\s+([\d.]+) \+/- ([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$")
    for line in block.splitlines():
        m = rx.match(line.strip())
        if m:
            v = m.groups()
            rows.append({"variant": v[0], "seed": 42, "n_seeds": 1,
                         "HitRate@10": v[1], "NDCG@10": v[3], "Coverage": v[5], "Diversity": v[6],
                         "source": f"{src_tag} cell 13.g printed output"})
    assert len(rows) == 5, rows
    pd.DataFrame(rows).to_csv(OUT / "S3_yelp_ablation_seed42_printed.csv", index=False)

    m = re.search(r"NDCG@10: ([\d.]+) vs ([\d.]+)\s+\(delta ([+\-][\d.]+)\)\s*\n\s*"
                  r"paired t-test on per-user NDCG@10: t=([\-\d.]+), p=([\d.]+)", txt)
    assert m, "t-test line not found"
    pd.DataFrame([{"comparison": "Full HMRS vs HMRS-Concat", "seed": 42,
                   "ndcg_full": m.group(1), "ndcg_concat": m.group(2), "delta": m.group(3),
                   "test": "paired t-test on per-user NDCG@10 (scipy.stats.ttest_rel)",
                   "t": m.group(4), "p": m.group(5),
                   "source": f"{src_tag} cell 13.g printed output"}]
                 ).to_csv(OUT / "S3_yelp_ablation_ttest_printed.csv", index=False)

    # ---- Table 11 (notebook 'Table 7') ----
    txt = cell_output(cells, "# 13.h) Table 7")
    block = txt.split("=== Table 7")[1].split("Evaluated users")[0]
    rows = []
    rx = re.compile(r"^(CF|VBPR|SA-RS|TrustMF|HMRS \(Proposed\))\s+([\d.]+)\s+(CPU|[\d.]+)\s+([\d.]+)\s*$")
    for line in block.splitlines():
        m = rx.match(line.strip())
        if m:
            rows.append({"method": m.group(1), "train_s_per_epoch": m.group(2),
                         "peak_gpu_gb": m.group(3), "inference_ms_per_user": m.group(4),
                         "source": f"{src_tag} cell 13.h printed output"})
    assert len(rows) == 5, rows
    n_users = re.search(r"Evaluated users: (\d+)", txt).group(1)
    df = pd.DataFrame(rows)
    df["evaluated_users"] = n_users
    df["note"] = "train time is ONE epoch; baseline latency over first 200 users"
    df.to_csv(OUT / "S3_yelp_cost_printed.csv", index=False)
    print("wrote", *sorted(p.name for p in OUT.glob("*_printed.csv")))


if __name__ == "__main__":
    main()
