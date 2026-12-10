#!/usr/bin/env python3
"""Check every number in the result tables of the revised manuscript against the files in this repository.

Usage:
    python scripts/verify_manuscript.py --docx Revised_Manuscript.docx [--repo .]

Each printed value is compared with the source value rounded to the number of decimals that the
manuscript prints. Sources:
  Tables 4-7, 10, 14   supporting_information/S1_Data (written by the executed notebooks)
  Table 2, Table 8 t-tests   printed output of notebooks/executed/* (the original executions)
  Tables 8 (Wilcoxon rows), 9   supporting_information/S3_Data (Yelp five-seed re-execution)
  Tables 11, 12, 13    supporting_information/S2_Data (Google Maps replication run)
  Table 15             supporting_information/S3_Data/S3_yelp_cost_printed.csv
The Wilcoxon W statistics and the replication paired t-test are recomputed here from the per-user arrays.
Exit status 1 if any value differs.
"""
import argparse, json, re, sys, zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from lxml import etree
from scipy import stats

ap = argparse.ArgumentParser()
ap.add_argument("--docx", required=True)
ap.add_argument("--repo", default=".")
a = ap.parse_args()
R = Path(a.repo); SI = R / "supporting_information"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
q = lambda t: f"{{{W}}}{t}"

# ---------------------------------------------------------------- read the manuscript tables
doc = etree.fromstring(zipfile.ZipFile(a.docx).read("word/document.xml"))
body = doc.find(q("body"))
def text(el):
    return "".join(t.text or "" for t in el.iter(q("t"))).strip()
tables, last_caption = {}, None
for el in body:
    if el.tag == q("p"):
        m = re.match(r"(Table|Algorithm) (\d+)\.", text(el))
        if m:
            last_caption = (m.group(1), int(m.group(2)))
    elif el.tag == q("tbl") and last_caption and last_caption[0] == "Table":
        tables[last_caption[1]] = [[text(tc) for tc in tr.findall(q("tc"))] for tr in el.findall(q("tr"))]
        last_caption = None
assert sorted(tables) == list(range(1, 17)), sorted(tables)

# ---------------------------------------------------------------- comparison machinery
checked, bad = 0, []
NUM = re.compile(r"[−-]?\d+(?:,\d{3})*(?:\.\d+)?")
def num(s):
    return float(s.replace("−", "-").replace(",", ""))
def same(printed, value, where):
    """printed: string as in the manuscript; value: float from the source."""
    global checked
    checked += 1
    p = printed.strip().replace("+", "")
    sci = re.match(r"([\d.]+) × 10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", p)
    if sci:
        exp = int(sci.group(2).translate(str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")))
        mant = float(sci.group(1)); d = len(sci.group(1).split(".")[1]) if "." in sci.group(1) else 0
        ok = abs(round(value / 10 ** exp, d) - mant) < 1e-9
    else:
        d = len(p.split(".")[1]) if "." in p else 0
        ok = abs(round(value, d) - num(p)) < 10 ** (-d) / 2 + 1e-12
    if not ok:
        bad.append(f"{where}: manuscript {printed!r}, source {value!r}")
def pm(cellv, mean, ci, where):
    m, c = [x.strip() for x in cellv.split("±")]
    same(m, mean, where + " mean"); same(c, ci, where + " ci95")
def row(tab, label):
    r = [x for x in tables[tab] if x[0].replace("*", "").strip().lower() == label.lower()]
    assert len(r) == 1, (tab, label, [x[0] for x in tables[tab]])
    return r[0]

# ---------------------------------------------------------------- printed notebook output
def printed(nb):
    out = []
    for c in json.load(open(R / "notebooks/executed" / nb))["cells"]:
        for o in c.get("outputs", []):
            out.append("".join(o.get("text", "")))
    return "\n".join(out)
GMOUT = printed("hmrs-google-maps-restaurant-reviews-t2028.ipynb")
Y27 = printed("hmrs-yelp-2027.ipynb"); Y28 = printed("hmrs-yelp-2028.ipynb")

# Table 2 — protocol
for col, txt in ((1, GMOUT), (2, Y27)):
    g = lambda pat: re.search(pat, txt).group(1)
    T2 = {r[0]: r[col] for r in tables[2][1:]}
    same(T2["Catalogue size"], num(g(r"catalogue size\s*:\s*(\d+)")), f"T2 c{col} catalogue")
    same(T2["Evaluable test users"], num(g(r"evaluable test users\s*:\s*(\d+)")), f"T2 c{col} test users")
    same(T2["Evaluable validation users"], num(g(r"\(val: (\d+)\)")), f"T2 c{col} val users")
    same(T2["Relevant items per user (mean)"], num(g(r"relevant items per user \(mean\)\s*:\s*([\d.]+)")), f"T2 c{col} rel")
    same(T2["Precision@10 ceiling"], num(g(r"Precision@10 ceiling\s*:\s*([\d.]+)")), f"T2 c{col} ceiling")
    same(T2["Precision@10 at chance"], num(g(r"Precision@10 at chance\s*:\s*([\d.]+)")), f"T2 c{col} chance")
    mn, md, mx = [x.strip() for x in T2["Candidates per user (min / median / max)"].split("/")]
    pmn, pmd, pmx = re.search(r"min/med/max\): (\d+) / (\d+) / (\d+)", txt).groups()
    for x, y, n in ((mn, pmn, "min"), (md, pmd, "med"), (mx, pmx, "max")):
        same(x, num(y), f"T2 c{col} cands {n}")

# Tables 4-7 — main comparison (S1)
COLS_RANK = ["HitRate@K", "NDCG@K", "Recall@K", "Precision@K", "vs_chance"]
COLS_BEY = ["Coverage", "Diversity", "Novelty", "ExposureGini", "DPD", "EOD"]
for tab_rank, tab_bey, ds in ((4, 5, "google-maps"), (6, 7, "yelp")):
    res = pd.read_csv(SI / f"S1_Data/{ds}/{ds}_results_corrected.csv", index_col=0)
    for meth in res.index:
        lab = "HMRS (proposed)" if meth.startswith("HMRS") else meth
        for tab, cols in ((tab_rank, COLS_RANK), (tab_bey, COLS_BEY)):
            r = row(tab, lab)
            for c, v in zip(cols, r[1:]):
                same(v, res.loc[meth, c], f"T{tab} {meth} {c}")

# Table 8
t8 = {r[0]: r for r in tables[8][1:]}
def tp(txt, pat):
    m = re.search(pat, txt); return float(m.group(1)), float(m.group(2))
for lab, txt in (("Google Maps: HMRS against CF", GMOUT), ("Yelp: HMRS against MostPopular", Y27),
                 ("Yelp, seed 42, original execution: adaptive gate against fixed uniform combination", Y28)):
    t, p = tp(txt, r"paired t-test on per-user NDCG@(?:K|10): t=([−\-\d.]+), p=([\d.]+)")
    same(t8[lab][1].replace("t = ", ""), t, f"T8 {lab} t"); same(t8[lab][2], p, f"T8 {lab} p")
s3t = pd.read_csv(SI / "S3_Data/S3_yelp_ablation_tests.csv"); s3t = s3t[s3t.analysis == "pooled"]
PU3 = SI / "S3_Data/per_user"
full = np.concatenate([pd.read_csv(PU3 / f"yelp_ablation_Full_HMRS_seed{s}.csv.gz").ndcg_at_10 for s in range(42, 47)])
for alt, lab in (("HMRS-Concat", "fixed uniform combination"), ("-_visual", "without visual"),
                 ("-_sentiment", "without sentiment"), ("-_trust", "without trust")):
    r = s3t[s3t.comparison == f"ablation_Full_HMRS vs ablation_{alt}"].iloc[0]
    cell = t8[f"Yelp, five seeds pooled: full model against {lab}"]
    other = np.concatenate([pd.read_csv(PU3 / f"yelp_ablation_{alt}_seed{s}.csv.gz").ndcg_at_10 for s in range(42, 47)])
    w = stats.wilcoxon(full, other)
    assert abs(w.pvalue - r.wilcoxon_p) <= 1e-9 * max(1.0, r.wilcoxon_p) or w.pvalue < 1e-100
    same(cell[1].replace("W = ", ""), w.statistic, f"T8 {lab} W")
    pr, ph = re.match(r"(.+) \((.+)\)", cell[2]).groups()
    same(pr, r.wilcoxon_p, f"T8 {lab} p"); same(ph, r.holm_adjusted_p, f"T8 {lab} Holm p")

# Tables 9 and 11 — ablation summaries
LAB = {"Full HMRS": "Full HMRS", "- sentiment": "Without sentiment", "- visual": "Without visual",
       "- trust": "Without trust", "HMRS-Concat": "Gate replaced by uniform averaging"}
for tab, f in ((9, "S3_Data/S3_yelp_ablation_summary.csv"), (11, "S2_Data/S2_ablation_summary_google_maps.csv")):
    s = pd.read_csv(SI / f, index_col=0)
    for v, lab in LAB.items():
        r = row(tab, lab)
        for c, cellv in zip(["HitRate@K", "NDCG@K", "Coverage", "Diversity"], r[1:]):
            pm(cellv, s.loc[v, c + "_mean"], s.loc[v, c + "_ci95"], f"T{tab} {v} {c}")

# Table 10 — fairness terms on Google Maps (S1 grid, seed 42)
g = pd.read_csv(SI / "S1_Data/google-maps/google-maps_pareto_grid.csv")
g0 = g[(g.gamma == 0) & (g.eta == 0)].iloc[0]; g1 = g[(g.gamma == 0.1) & (g.eta == 0.1)].iloc[0]
cols10 = ["exposure_gini", "dpd", "eod", "ndcg_at_k", "diversity"]
for r, src in zip(tables[10][1:3], (g0, g1)):
    for c, cellv in zip(cols10, r[1:]):
        same(cellv, src[c], f"T10 {r[0]} {c}")
rel = tables[10][3]
for c, cellv in zip(cols10[:3], rel[1:4]):
    same(cellv.replace("%", "").strip(), 100 * (g1[c] - g0[c]) / g0[c], f"T10 relative {c}")
for c, cellv in zip(cols10[3:], rel[4:6]):
    same(cellv, g1[c] - g0[c], f"T10 delta {c}")

# Table 12 — Google Maps Wilcoxon (S2)
s2t = pd.read_csv(SI / "S2_Data/S2_ablation_tests_google_maps.csv"); s2t = s2t[s2t.analysis == "pooled"]
names = {"-_visual": "without visual", "-_sentiment": "without sentiment", "-_trust": "without trust", "HMRS-Concat": "uniform averaging"}
for _, r in s2t.iterrows():
    alt = r.comparison.replace("ablation_Full_HMRS vs ablation_", "")
    cell = row(12, f"Full HMRS against {names[alt]}")
    same(cell[1], r.n_pairs, "T12 n"); same(cell[2], r.median_delta, "T12 median")
    same(cell[3], r.wilcoxon_p, f"T12 {alt} p"); same(cell[4], r.holm_adjusted_p, f"T12 {alt} Holm")
    checked_flag = ("yes" if r["significant_holm_0.05"] else "no") == cell[5]
    if not checked_flag: bad.append(f"T12 {alt} significance flag")
ps = list(s2t.sort_values("wilcoxon_p").comparison.str.replace("ablation_Full_HMRS vs ablation_", "", regex=False))
if [r[0] for r in tables[12][1:]] != [f"Full HMRS against {names[x]}" for x in ps]:
    bad.append("T12 row order is not by unadjusted p")

# Table 13 — run to run (S2) + replication paired t-test recomputed from per-user arrays
rr = pd.read_csv(SI / "S2_Data/S2_run_to_run_google_maps.csv", index_col=0)
for q_ in rr.index:
    r = row(13, q_)
    same(r[1], rr.loc[q_, "first_run"], f"T13 {q_} first"); same(r[2], rr.loc[q_, "replication_run"], f"T13 {q_} repl")
    same(r[3].replace("−", "-"), rr.loc[q_, "difference"], f"T13 {q_} diff")
PU2 = SI / "S2_Data/per_user"
h = pd.read_csv(PU2 / "google-maps_main_HMRS_seed42.csv.gz"); c = pd.read_csv(PU2 / "google-maps_main_CF_seedna.csv.gz")
assert (h.user_order_sha256 == c.user_order_sha256).all()
tt = stats.ttest_rel(h.ndcg_at_10, c.ndcg_at_10)
t1, p1 = tp(GMOUT, r"paired t-test on per-user NDCG@(?:K|10): t=([−\-\d.]+), p=([\d.]+)")
same(row(13, "Paired t against CF")[1], t1, "T13 t first"); same(row(13, "p")[1], p1, "T13 p first")
same(row(13, "Paired t against CF")[2], tt.statistic, "T13 t repl"); same(row(13, "p")[2], tt.pvalue, "T13 p repl")

# Table 14 — Yelp grid (S1)
y = pd.read_csv(SI / "S1_Data/yelp/yelp_pareto_grid.csv")
cols14 = ["gamma", "eta", "hitrate_at_k", "ndcg_at_k", "coverage", "diversity", "novelty", "exposure_gini", "dpd", "eod"]
assert len(tables[14]) - 1 == len(y)
for r, (_, src) in zip(tables[14][1:], y.iterrows()):
    for c, cellv in zip(cols14, r):
        same(cellv, src[c], f"T14 γ={src.gamma} η={src.eta} {c}")

# Table 15 — cost, original execution (printed output)
cp = pd.read_csv(SI / "S3_Data/S3_yelp_cost_printed.csv").set_index("method")
for meth in cp.index:
    r = row(15, {"HMRS (Proposed)": "HMRS (proposed)", "SA-RS": "Sentiment-Aware RS"}.get(meth, meth))
    same(r[1], cp.loc[meth, "train_s_per_epoch"], f"T15 {meth} train")
    if str(cp.loc[meth, "peak_gpu_gb"]) != "CPU":
        same(r[2], float(cp.loc[meth, "peak_gpu_gb"]), f"T15 {meth} gpu")
    elif r[2] != "CPU":
        bad.append(f"T15 {meth} gpu should be CPU")
    same(r[3], cp.loc[meth, "inference_ms_per_user"], f"T15 {meth} inference")

print(f"{checked} values checked, {len(bad)} differ")
for b in bad:
    print("  DIFF", b)
sys.exit(1 if bad else 0)
