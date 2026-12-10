#!/usr/bin/env python3
"""Post-process a re-run and report every difference from the manuscript values.

Steps
  1. Computes, from the re-run's own outputs (written by code, no transcription):
       si_out/S2_Data/S2_ablation_tests_google_maps.csv   (Wilcoxon + Holm, Table 14)
       si_out/S2_Data/S2_run_to_run_google_maps.csv        (Table 15)
       si_out/S3_Data/S3_yelp_ablation_tests.csv           (Wilcoxon + Holm, Yelp Table 9)
     whenever the inputs exist.
  2. Compares each re-run file with the file currently in supporting_information/
     (which holds the values printed in the manuscript) and writes
     si_out/RERUN_DIFFERENCES.md. Nothing in supporting_information/ or in the
     manuscript is changed by this step.
  3. Only with --install, copies the re-run files into supporting_information/
     (do this after the authors have decided how to handle the differences).

Usage
    python scripts/compare_rerun.py --si-out path/to/downloaded/si_out
    python scripts/compare_rerun.py --si-out path/to/si_out --install
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SI = ROOT / "supporting_information"
TOL = 0.5e-4          # manuscript prints 4 decimals

GM_VARIANTS = {"Full HMRS": "Full HMRS", "- sentiment": "Without sentiment",
               "- visual": "Without visual", "- trust": "Without trust",
               "HMRS-Concat": "Gate replaced by uniform averaging"}
RUN_COLS = {"HitRate@K": "HitRate@10", "NDCG@K": "NDCG@10", "Recall@K": "Recall@10",
            "Precision@K": "Precision@10"}


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def compute(si_out: Path):
    pu = si_out / "per_user"
    stats = [sys.executable, str(ROOT / "scripts" / "stats_wilcoxon_holm.py")]
    if list(pu.glob("google-maps_ablation_*")):
        run(stats + ["--dir", str(pu), "--dataset", "google-maps", "--reference", "ablation_Full_HMRS",
                     "--against", "ablation_-_visual", "ablation_-_sentiment", "ablation_-_trust",
                     "ablation_HMRS-Concat",
                     "--out", str(si_out / "S2_Data" / "S2_ablation_tests_google_maps.csv")])
    if list(pu.glob("yelp_ablation_*")):
        run(stats + ["--dir", str(pu), "--dataset", "yelp", "--reference", "ablation_Full_HMRS",
                     "--against", "ablation_-_visual", "ablation_-_sentiment", "ablation_-_trust",
                     "ablation_HMRS-Concat",
                     "--out", str(si_out / "S3_Data" / "S3_yelp_ablation_tests.csv")])
    new_runs = si_out / "S2_Data" / "S2_runs_per_seed_google_maps.csv"
    if new_runs.exists():
        a = pd.read_csv(SI / "S1_Data" / "google-maps" / "google-maps_runs_per_seed.csv")
        b = pd.read_csv(new_runs)
        q = ["HitRate@K", "NDCG@K", "Recall@K", "Precision@K", "Coverage", "Diversity",
             "Novelty", "ExposureGini", "DPD", "EOD"]
        rows = [{"quantity": RUN_COLS.get(c, c), "first_run": a[c].mean(),
                 "replication_run": b[c].mean(), "difference": b[c].mean() - a[c].mean(),
                 "first_run_seeds": " ".join(map(str, a.seed)),
                 "replication_run_seeds": " ".join(map(str, b.seed))} for c in q]
        pd.DataFrame(rows).to_csv(si_out / "S2_Data" / "S2_run_to_run_google_maps.csv", index=False)


def diff_frames(old: pd.DataFrame, new: pd.DataFrame, keys, cols):
    j = old.merge(new, on=keys, how="outer", suffixes=("_manuscript", "_rerun"), indicator=True)
    out = []
    for _, r in j.iterrows():
        for c in cols:
            o, n = r.get(f"{c}_manuscript"), r.get(f"{c}_rerun")
            if pd.isna(o) and pd.isna(n):
                continue
            d = (n - o) if (pd.notna(o) and pd.notna(n)) else np.nan
            out.append({**{k: r[k] for k in keys}, "column": c, "manuscript": o, "rerun": n,
                        "difference": d,
                        "differs": bool(pd.isna(d) or abs(d) > TOL)})
    return pd.DataFrame(out)


def specs(si_out: Path):
    """(label, committed file, rerun file, loader) for every comparable pair."""
    S2, S3 = SI / "S2_Data", SI / "S3_Data"
    n2, n3 = si_out / "S2_Data", si_out / "S3_Data"

    def abl_runs_gm():
        o = pd.read_csv(S2 / "S2_ablation_runs_google_maps.csv")
        n = pd.read_csv(n2 / "S2_ablation_runs_google_maps.csv").rename(columns=RUN_COLS)
        n["variant"] = n["variant"].map(GM_VARIANTS)
        return diff_frames(o, n, ["variant", "seed"], ["HitRate@10", "NDCG@10", "Coverage", "Diversity"])

    def abl_summary_gm():
        o = pd.read_csv(S2 / "S2_ablation_summary_google_maps.csv")
        n = pd.read_csv(n2 / "S2_ablation_summary_google_maps.csv")
        n = n.rename(columns={n.columns[0]: "variant"})
        n.columns = [c.replace("@K", "@10") for c in n.columns]
        n["variant"] = n["variant"].map(GM_VARIANTS)
        cols = [c for c in o.columns if c != "variant"]
        return diff_frames(o, n, ["variant"], cols)

    def tests_gm():
        o = pd.read_csv(S2 / "S2_ablation_tests_google_maps.csv")
        o["key"] = ["visual", "sentiment", "trust", "uniform"]
        n = pd.read_csv(n2 / "S2_ablation_tests_google_maps.csv")
        n = n[n.analysis == "pooled"].copy()
        n["key"] = n["comparison"].str.extract(r"(visual|sentiment|trust|Concat)")[0].replace({"Concat": "uniform"})
        return diff_frames(o[["key", "n_pairs", "wilcoxon_p", "holm_adjusted_p"]],
                           n[["key", "n_pairs", "wilcoxon_p", "holm_adjusted_p"]],
                           ["key"], ["n_pairs", "wilcoxon_p", "holm_adjusted_p"])

    def r2r_gm():
        o = pd.read_csv(S2 / "S2_run_to_run_google_maps.csv")
        n = pd.read_csv(n2 / "S2_run_to_run_google_maps.csv")
        o = o[~o.quantity.str.startswith(("paired_t", "p_vs"))]
        return diff_frames(o[["quantity", "first_run", "replication_run"]],
                           n[["quantity", "first_run", "replication_run"]],
                           ["quantity"], ["first_run", "replication_run"])

    def grid_gm():
        o = pd.read_csv(S2 / "S2_gamma_eta_grid_google_maps.csv")
        n = pd.read_csv(n2 / "S2_gamma_eta_grid_google_maps.csv").rename(columns={
            "hitrate_at_k": "HitRate@10", "ndcg_at_k": "NDCG@10", "diversity": "Diversity",
            "exposure_gini": "ExposureGini", "dpd": "DPD"})
        return diff_frames(o, n, ["gamma", "eta"], ["HitRate@10", "NDCG@10", "Diversity", "ExposureGini", "DPD"])

    def abl_yelp():
        o = pd.read_csv(S3 / "S3_yelp_ablation_seed42_printed.csv")
        n = pd.read_csv(n3 / "S3_yelp_ablation_runs.csv").rename(columns=RUN_COLS)
        n = n[n.seed == 42]
        return diff_frames(o, n, ["variant", "seed"], ["HitRate@10", "NDCG@10", "Coverage", "Diversity"])

    def cost_yelp():
        o = pd.read_csv(S3 / "S3_yelp_cost_printed.csv")
        n = pd.read_csv(n3 / "S3_yelp_cost.csv")
        n = n.rename(columns={n.columns[0]: "method"})
        return pd.DataFrame([{"method": "-", "column": "all", "manuscript": "see S3_yelp_cost_printed.csv",
                              "rerun": n.to_string(index=False).replace("\n", " | "),
                              "difference": np.nan, "differs": True}])

    def s1_yelp(name, keys, cols=None):
        def f():
            o = pd.read_csv(SI / "S1_Data" / "yelp" / name)
            n = pd.read_csv(si_out / "rerun_S1_yelp" / name)
            if keys == ["method"]:
                o = o.rename(columns={o.columns[0]: "method"}); n = n.rename(columns={n.columns[0]: "method"})
            c = cols or [x for x in o.columns if x not in keys and x != "note" and o[x].dtype != object]
            return diff_frames(o, n, keys, c)
        return f

    return [
        ("S2 ablation runs (GM)", n2 / "S2_ablation_runs_google_maps.csv", abl_runs_gm),
        ("S2 ablation summary (GM, Table 13)", n2 / "S2_ablation_summary_google_maps.csv", abl_summary_gm),
        ("S2 Wilcoxon + Holm (GM, Table 14)", n2 / "S2_ablation_tests_google_maps.csv", tests_gm),
        ("S2 run-to-run (GM, Table 15)", n2 / "S2_run_to_run_google_maps.csv", r2r_gm),
        ("S2 gamma-eta grid (GM)", n2 / "S2_gamma_eta_grid_google_maps.csv", grid_gm),
        ("S3 Yelp ablation, seed 42 (Table 9)", n3 / "S3_yelp_ablation_runs.csv", abl_yelp),
        ("S3 Yelp cost (Table 11)", n3 / "S3_yelp_cost.csv", cost_yelp),
        ("S1 Yelp main comparison", si_out / "rerun_S1_yelp" / "yelp_results_corrected.csv",
         s1_yelp("yelp_results_corrected.csv", ["method"])),
        ("S1 Yelp per-seed", si_out / "rerun_S1_yelp" / "yelp_runs_per_seed.csv",
         s1_yelp("yelp_runs_per_seed.csv", ["seed"])),
    ]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--si-out", required=True, type=Path)
    ap.add_argument("--install", action="store_true")
    a = ap.parse_args()
    compute(a.si_out)

    md = ["# Re-run vs manuscript values", "",
          f"Tolerance: |difference| > {TOL} (manuscript prints 4 decimals) is flagged.",
          "Nothing in supporting_information/ or in the manuscript was changed.", ""]
    for label, newfile, fn in specs(a.si_out):
        md.append(f"## {label}")
        if not newfile.exists():
            md += ["_not re-run (file absent in si_out)_", ""]
            continue
        d = fn()
        n_diff = int(d["differs"].sum()) if len(d) else 0
        md.append(f"{n_diff} of {len(d)} values differ.")
        md.append("")
        if n_diff:
            md.append(d[d.differs].drop(columns="differs").to_markdown(index=False, floatfmt=".4f"))
        md.append("")
    (a.si_out / "RERUN_DIFFERENCES.md").write_text("\n".join(md))
    print("\n".join(md))

    if a.install:
        plan = []
        for sub in ("S2_Data", "S3_Data", "environment"):
            for f in (a.si_out / sub).rglob("*") if (a.si_out / sub).exists() else []:
                if f.is_file():
                    dst = ROOT / "environment" if sub == "environment" else SI / sub
                    plan.append((f, dst / f.relative_to(a.si_out / sub)))
        for f in (a.si_out / "per_user").glob("*.csv.gz"):
            sub = "S2_Data" if f.name.startswith("google-maps_") else "S3_Data"
            plan.append((f, SI / sub / "per_user" / f.name))
        for f, t in plan:
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, t)
            print("installed", t.relative_to(ROOT))


if __name__ == "__main__":
    main()
