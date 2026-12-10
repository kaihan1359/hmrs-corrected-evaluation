#!/usr/bin/env python3
"""Draw the figures whose content changed in revision 2 of the manuscript, from the result files only.

  Fig 8   Yelp modality and fusion ablation, five-seed re-execution   <- S3_Data/S3_yelp_ablation_summary.csv
  Fig 11  Google Maps modality and fusion ablation (replication run)  <- S2_Data/S2_ablation_summary_google_maps.csv
  Fig 13  Measured computational cost on Yelp (original execution,    <- S3_Data/S3_yelp_cost_printed.csv
          the values of Table 15)

Usage:
    python scripts/make_figures_revision2.py --repo . --out figures/revision2 [--tiff]

--tiff additionally writes PLOS-ready TIFF files (300 dpi, LZW) named Fig8.tif, Fig11.tif, Fig13.tif.
Figures 1-7, 9, 10 and 12 are unchanged in content; only their numbering changed (see README).
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--out", default="figures/revision2")
ap.add_argument("--tiff", action="store_true")
a = ap.parse_args()
SI = Path(a.repo) / "supporting_information"
OUT = Path(a.out); OUT.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, GREY = "#0072B2", "#D55E00", "#808080"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "path"})
ORDER = ["Full HMRS", "- sentiment", "- visual", "- trust", "HMRS-Concat"]
LABELS = ["Full HMRS", "− sentiment", "− visual", "− trust", "uniform averaging"]
COLORS = [BLUE, GREY, GREY, GREY, ORANGE]


def save(fig, stem, plos_name):
    for ext in ("png", "svg"):
        fig.savefig(OUT / f"{stem}.{ext}", dpi=200)
    if a.tiff:
        fig.savefig(OUT / f"{plos_name}.tif", dpi=300, pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)


def ablation(summary_csv, note, stem, plos_name):
    s = pd.read_csv(summary_csv, index_col=0).loc[ORDER]
    fig, axes = plt.subplots(1, 2, figsize=(6.72, 3.05))
    for ax, m, title in zip(axes, ["NDCG@K", "HitRate@K"], ["(a) NDCG@10", "(b) HitRate@10"]):
        ax.bar(range(5), s[m + "_mean"], yerr=s[m + "_ci95"], color=COLORS, width=0.6, capsize=4,
               error_kw=dict(lw=1, ecolor="#222222"), zorder=2)
        ax.axhline(s.loc["Full HMRS", m + "_mean"], ls="--", lw=1.2, color=ORANGE, zorder=3)
        ax.set_xticks(range(5)); ax.set_xticklabels(LABELS, rotation=18, ha="right", fontsize=8.5)
        ax.set_ylabel(title[4:]); ax.set_title(title, loc="left", fontsize=11)
        ax.grid(axis="y", color="#dddddd", lw=0.7, zorder=0); ax.set_ylim(bottom=0)
    fig.text(0.99, 0.005, note, ha="right", va="bottom", fontsize=7.5, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, stem, plos_name)


ablation(SI / "S3_Data/S3_yelp_ablation_summary.csv",
         "Yelp, seeds 42–46, mean ± 95 % CI. The wide “− visual” interval comes from one run (seed 45).",
         "fig08_yelp_ablation", "Fig8")
ablation(SI / "S2_Data/S2_ablation_summary_google_maps.csv",
         "Google Maps replication run, seeds 42–46, mean ± 95 % CI. No variant differs from the full model after Holm correction.",
         "fig11_gm_ablation", "Fig11")

c = pd.read_csv(SI / "S3_Data/S3_yelp_cost_printed.csv").set_index("method")
c = c.loc[["SA-RS", "CF", "TrustMF", "VBPR", "HMRS (Proposed)"]]
names = ["SA-RS", "CF", "TrustMF", "VBPR", "HMRS"]
fig, axes = plt.subplots(1, 2, figsize=(6.72, 2.86))
for ax, col, title, yl in zip(axes, ["train_s_per_epoch", "inference_ms_per_user"],
                              ["(a) Training time per epoch", "(b) Inference latency per user"],
                              ["Seconds", "Milliseconds"]):
    v = c[col].astype(float).values
    ax.bar(range(5), v, color=[BLUE] * 4 + [ORANGE], width=0.6, zorder=2)
    for i, x in enumerate(v):
        ax.text(i, x + max(v) * 0.015, "< 0.1" if x < 0.05 else f"{x:.1f}" if col.startswith("train") else f"{x:.2f}",
                ha="center", va="bottom", fontsize=8.5)
    ax.set_xticks(range(5)); ax.set_xticklabels(names)
    ax.set_ylabel(yl); ax.set_title(title, loc="left", fontsize=11)
    ax.set_ylim(0, max(v) * 1.15); ax.grid(axis="y", color="#dddddd", lw=0.7, zorder=0)
gb = c.loc["HMRS (Proposed)", "peak_gpu_gb"]
fig.text(0.99, 0.005, f"Yelp, 14,129 users, original execution. The proposed model runs on the GPU ({gb} GB peak); "
         "every baseline runs on CPU. One epoch.", ha="right", va="bottom", fontsize=7.5, color="#666666")
fig.tight_layout(rect=(0, 0.04, 1, 1))
save(fig, "fig13_cost", "Fig13")
print("figures written to", OUT)
