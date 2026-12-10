#!/usr/bin/env python3
"""Build the re-run notebooks in notebooks/rerun/ from the executed notebooks.

The executed notebooks in notebooks/executed/ are kept byte-for-byte as the
record of the runs behind the manuscript numbers. This script derives the
re-run copies from them with a small, auditable set of changes:

  R0  an inserted cell that logs the environment (pip freeze, GPU, versions),
      requests deterministic CUDA kernels and defines save_per_user();
  P*  exact-string patches that save per-user NDCG@10 / HitRate@10 arrays
      (rows identified by evaluation position, no raw user ids), so Wilcoxon +
      Holm can be recomputed offline (scripts/stats_wilcoxon_holm.py);
  RA  (Google Maps only) the five-variant modality / fusion ablation, ported
      from cell 13.g of hmrs-yelp-2028 because the original Google Maps
      replication notebook was not archived;
  RZ  a final cell that copies every output the notebook wrote into
      si_out/ under the exact file names used in supporting_information/.

Model code, data handling, hyper-parameters and the evaluation protocol are
not changed. Every patch must match exactly once or the build fails.

The Yelp ablation is also built as a chain of three shorter notebooks
(Kaggle limits one session to 9 hours; the five-seed ablation needs about 8):
  part 1  seed 42 + cost table                       (~2.5 GPU-h)
  part 2  seeds 43, 44 resumed from part 1's output  (~3.5 GPU-h)
  part 3  seeds 45, 46 resumed from part 2's output  (~3.5 GPU-h)
Each later part attaches the previous part's output (Add Input -> Notebook
output); cell RP copies its runs into the ablation checkpoint, so finished
(variant, seed) runs are restored, not retrained. Part 3's si_out is complete.

Usage:  python scripts/build_rerun_notebooks.py
"""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "notebooks" / "executed"
DST = ROOT / "notebooks" / "rerun"


def code_cell(src: str) -> dict:
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": src.strip("\n").splitlines(keepends=True)}


def md_cell(src: str) -> dict:
    return {"cell_type": "markdown", "metadata": {},
            "source": src.strip("\n").splitlines(keepends=True)}


def r0_cell(dataset: str, nb_name: str) -> str:
    return f'''
# =====================================================================
# R0) Re-run setup (added for the PLOS ONE Supporting Information)
#     * logs the exact environment, so requirements.txt can be pinned
#     * requests deterministic CUDA kernels (warn_only: ops without a
#       deterministic implementation are logged, not silently allowed)
#     * defines save_per_user(), used by the patched evaluation loops
# =====================================================================
import os, sys, json, time, math, random, platform, subprocess, importlib
from pathlib import Path
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import numpy as np, pandas as pd, torch

DATASET_TAG = "{dataset}"
NB_NAME     = "{nb_name}"
SI_OUT = Path(os.environ.get("SI_OUT",
              "/kaggle/working/si_out" if os.path.isdir("/kaggle/working") else "si_out"))
(SI_OUT / "environment").mkdir(parents=True, exist_ok=True)
(SI_OUT / "per_user").mkdir(parents=True, exist_ok=True)

torch.backends.cudnn.deterministic = True
torch.backends.cudnn.benchmark = False
torch.use_deterministic_algorithms(True, warn_only=True)

def _ver(mod):
    try:
        return importlib.import_module(mod).__version__
    except Exception as e:
        return f"unavailable ({{type(e).__name__}})"

_env = {{
    "notebook": NB_NAME, "dataset": DATASET_TAG,
    "utc_start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "python": sys.version, "platform": platform.platform(),
    "kaggle_docker_image": os.environ.get("KAGGLE_DOCKER_IMAGE", "n/a"),
    "kaggle_kernel_run_type": os.environ.get("KAGGLE_KERNEL_RUN_TYPE", "n/a"),
    "torch": torch.__version__, "cuda": torch.version.cuda,
    "cudnn": torch.backends.cudnn.version(),
    "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
    **{{m: _ver(m) for m in ["numpy", "pandas", "scipy", "sklearn", "skimage",
                             "PIL", "matplotlib", "torch_geometric"]}},
    "CUBLAS_WORKSPACE_CONFIG": os.environ["CUBLAS_WORKSPACE_CONFIG"],
    "deterministic_algorithms": "requested (warn_only=True)",
}}
(SI_OUT / "environment" / f"{{NB_NAME}}_env.json").write_text(json.dumps(_env, indent=2))
(SI_OUT / "environment" / f"{{NB_NAME}}_pip_freeze.txt").write_text(
    subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout)
print(json.dumps(_env, indent=2))


def save_per_user(tag, seed, scores_by_user, pu):
    """Write per-user metrics in the exact order eval_topk_v2 produced them.

    eval_topk_v2 skips users whose candidate list is empty; the same rule is
    applied here so user ids and metric arrays stay aligned (asserted).
    Raw user ids are NOT written (Yelp Dataset User Agreement s.4(A),(D);
    Google Maps ids are reviewer names). Rows are identified by user_idx, the
    position in the evaluation order, which is the same for every method and
    seed because all of them are scored on test_cands_v2. A SHA-256 of the
    ordered id list is stored per file so alignment can be verified without
    revealing the ids.
    """
    import hashlib
    users = [u for u, s in scores_by_user.items() if s]
    assert len(users) == len(pu["ndcg"]), (tag, seed, len(users), len(pu["ndcg"]))
    order_hash = hashlib.sha256("\\n".join(map(str, users)).encode()).hexdigest()
    df = pd.DataFrame({{"user_idx": np.arange(len(users)),
                        "ndcg_at_10": np.asarray(pu["ndcg"], float),
                        "hit_at_10": np.asarray(pu["hit"], float),
                        "user_order_sha256": order_hash}})
    safe = str(tag).replace(" ", "_").replace("/", "-").replace("(", "").replace(")", "")
    df.to_csv(SI_OUT / "per_user" / f"{{DATASET_TAG}}_{{safe}}_seed{{seed}}.csv.gz",
              index=False, compression="gzip")
'''


# Patch fragments shared by the main-comparison cell (13.d)
P_BASELINE = (
    '    per_user_v2[_name] = _mt.pop("_per_user")\n',
    '    per_user_v2[_name] = _mt.pop("_per_user")\n'
    '    save_per_user(f"main_{_name}", "na", _sc, per_user_v2[_name])   # [R-patch]\n',
)
P_SARS = (
    'per_user_v2["Sentiment-Aware RS"] = _mt.pop("_per_user")\n',
    'per_user_v2["Sentiment-Aware RS"] = _mt.pop("_per_user")\n'
    'save_per_user("main_Sentiment-Aware RS", "na", _sc, per_user_v2["Sentiment-Aware RS"])   # [R-patch]\n',
)
P_HMRS = (
    '    _pu = _mt.pop("_per_user")\n    _hm_pu.append(_pu)\n',
    '    _pu = _mt.pop("_per_user")\n    _hm_pu.append(_pu)\n'
    '    save_per_user("main_HMRS", _sd, _sc, _pu)   # [R-patch]\n',
)

# Kaggle boilerplate: do not print every input file (GM file names contain reviewer names)
P_NO_LISTING = ("        print(os.path.join(dirname, filename))\n",
                "        pass  # [R-patch] listing suppressed: file names contain reviewer names\n")

# Patches for the ablation cell (13.g)
P_ABL_SEEDS = ('ABL_SEEDS = [42]                 # -> SEEDS_V2 for the final table\n',
               'ABL_SEEDS = [42, 43, 44, 45, 46]  # [R-patch] five seeds, as in the main table\n')
P_ABL_SAVE = (
    '        if _sd == ABL_SEEDS[0]:\n            _peruser[_name] = _pu["ndcg"]\n',
    '        if _sd == ABL_SEEDS[0]:\n            _peruser[_name] = _pu["ndcg"]\n'
    '        save_per_user(f"ablation_{_name}", _sd, _sc, _pu)   # [R-patch]\n',
)
# record every metric per run (the original kept six columns only)
P_ABL_ROW = (
    '        _rows.append({"variant": _name, "seed": _sd,\n'
    '                      "HitRate@K": _mt["HitRate@K"], "NDCG@K": _mt["NDCG@K"],\n'
    '                      "Recall@K": _mt["Recall@K"], "Coverage": _mt["Coverage"],\n'
    '                      "Diversity": _mt["Diversity"], "ExposureGini": _fm["ExposureGini"]})\n',
    '        _rows.append({"variant": _name, "seed": _sd, **_mt, **_fm})   # [R-patch] all metrics\n',
)


def patch(cell, old_new):
    old, new = old_new
    src = "".join(cell["source"])
    n = src.count(old)
    if n != 1:
        raise SystemExit(f"patch matched {n} times (expected 1):\n{old}")
    cell["source"] = src.replace(old, new).splitlines(keepends=True)


def find(cells, marker):
    hits = [i for i, c in enumerate(cells) if marker in "".join(c["source"])]
    if len(hits) != 1:
        raise SystemExit(f"marker {marker!r} found in {len(hits)} cells")
    return hits[0]


def clean(nb):
    nb = copy.deepcopy(nb)
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            c["outputs"], c["execution_count"] = [], None
    return nb


def rz_cell(mapping: dict) -> str:
    return f'''
# =====================================================================
# RZ) Copy every output of this run into si_out/ under the file names
#     used in supporting_information/. Download /kaggle/working/si_out
#     (Output tab of the saved version) and run
#     scripts/compare_rerun.py to see differences from the manuscript.
# =====================================================================
import shutil
_MAP = {json.dumps(mapping, indent=4)}
for _src, _dst in _MAP.items():
    _d = SI_OUT / _dst
    _d.parent.mkdir(parents=True, exist_ok=True)
    if os.path.exists(_src):
        shutil.copy2(_src, _d); print("ok     ", _src, "->", _d)
    else:
        print("MISSING", _src)
(SI_OUT / "environment" / f"{{NB_NAME}}_done.txt").write_text(
    time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
'''


def rp_cell(prev: int) -> str:
    return f'''
# =====================================================================
# RP) Resume from part {prev}: attach its output with Add Input -> Notebook
#     output. Its ablation runs become the checkpoint (restored, not
#     retrained); its per-user files, environment logs and cost table are
#     carried over so this part's si_out/ is complete.
# =====================================================================
import glob, shutil
_prev = sorted(glob.glob("/kaggle/input/**/si_out", recursive=True))
assert len(_prev) == 1, f"attach exactly one previous-part output, found {{_prev}}"
_prev = Path(_prev[0])
shutil.copy2(_prev / "S3_Data" / "S3_yelp_ablation_runs.csv", "table8_ablation.csv")
for _sub in ("per_user", "environment", "S3_Data"):
    for _f in (_prev / _sub).glob("*"):
        if _f.is_file() and _f.name not in ("S3_yelp_ablation_runs.csv", "S3_yelp_ablation_summary.csv"):
            (SI_OUT / _sub).mkdir(parents=True, exist_ok=True)
            shutil.copy2(_f, SI_OUT / _sub / _f.name)
print("restored from", _prev, ":", len(pd.read_csv("table8_ablation.csv")), "runs")
'''


def port_ablation_cell(yelp2028) -> str:
    """Cell 13.g of hmrs-yelp-2028, with the same patches, for Google Maps."""
    cells = yelp2028["cells"]
    c = copy.deepcopy(cells[find(cells, "# 13.g) Table 8")])
    for p in (P_ABL_SEEDS, P_ABL_SAVE, P_ABL_ROW):
        patch(c, p)
    src = "".join(c["source"])
    head = ("# [R-added] Google Maps modality / fusion ablation (S2 Data).\n"
            "# Ported unchanged (apart from the [R-patch] lines) from cell 13.g of\n"
            "# hmrs-yelp-2028: the original Google Maps replication notebook was not\n"
            "# archived. Fusion variant: static equal weights (1/3,1/3,1/3).\n")
    return head + src


def main():
    DST.mkdir(parents=True, exist_ok=True)
    gm = json.load(open(SRC / "hmrs-google-maps-restaurant-reviews-t2028.ipynb"))
    y27 = json.load(open(SRC / "hmrs-yelp-2027.ipynb"))
    y28 = json.load(open(SRC / "hmrs-yelp-2028.ipynb"))

    # ---------- Google Maps: full replication run -> S2 Data ----------
    nb = clean(gm); cells = nb["cells"]
    patch(cells[find(cells, "import kagglehub")], P_NO_LISTING)
    i = find(cells, "# 13.d) CORRECTED comparison")
    for p in (P_BASELINE, P_SARS, P_HMRS):
        patch(cells[i], p)
    j = find(cells, "# 14) Summary + Plots")
    cells.insert(j, code_cell(port_ablation_cell(y28)))
    cells.append(code_cell(rz_cell({
        "results_corrected.csv":      "S2_Data/S2_results_corrected_google_maps.csv",
        "hmrs_runs_per_seed.csv":     "S2_Data/S2_runs_per_seed_google_maps.csv",
        "pareto_grid.csv":            "S2_Data/S2_gamma_eta_grid_google_maps.csv",
        "pareto_runs_per_seed.csv":   "S2_Data/S2_gamma_eta_runs_per_seed_google_maps.csv",
        "table10_sensitivity.csv":    "S2_Data/S2_sensitivity_google_maps.csv",
        "table8_ablation.csv":        "S2_Data/S2_ablation_runs_google_maps.csv",
        "table8_ablation_summary.csv": "S2_Data/S2_ablation_summary_google_maps.csv",
        "Figure_8_Pareto.png":        "figures_rerun/google-maps_Figure_8_Pareto.png",
        "Figure_8_Pareto.pdf":        "figures_rerun/google-maps_Figure_8_Pareto.pdf",
    })))
    k = find(cells, "import kagglehub") if any("import kagglehub" in "".join(c["source"]) for c in cells) else 0
    imp = find(cells, "# HMRS (Google Maps) — Diversified Hybrid Recommender")
    cells.insert(max(k, imp) + 1, code_cell(r0_cell("google-maps", "googlemaps_replication")))
    cells.insert(0, md_cell(
        "# HMRS — Google Maps replication run (re-run copy)\n\n"
        "Derived from `notebooks/executed/hmrs-google-maps-restaurant-reviews-t2028.ipynb` by "
        "`scripts/build_rerun_notebooks.py`. Added cells are marked **R0 / RA / RZ**, patched lines "
        "`[R-patch]`. Run on Kaggle with **Save Version → Save & Run All** so that `/kaggle/working/si_out` "
        "is kept in the Output tab."))
    json.dump(nb, open(DST / "googlemaps_replication_rerun.ipynb", "w"), indent=1, ensure_ascii=False)

    # ---------- Yelp ablation + cost (5 seeds) -> S3 Data ----------
    nb = clean(y28); cells = nb["cells"]
    i = find(cells, "# 13.g) Table 8")
    for p in (P_ABL_SEEDS, P_ABL_SAVE, P_ABL_ROW):
        patch(cells[i], p)
    cells.append(code_cell(rz_cell({
        "table8_ablation.csv":         "S3_Data/S3_yelp_ablation_runs.csv",
        "table8_ablation_summary.csv": "S3_Data/S3_yelp_ablation_summary.csv",
        "table7_cost.csv":             "S3_Data/S3_yelp_cost.csv",
    })))
    cells.insert(find(cells, "# HMRS (Google Maps) — Diversified Hybrid Recommender") + 1,
                 code_cell(r0_cell("yelp", "yelp_ablation_cost")))
    cells.insert(0, md_cell(
        "# HMRS — Yelp ablation (Table 9) and computational cost (Table 11), re-run copy\n\n"
        "Derived from `notebooks/executed/hmrs-yelp-2028.ipynb`. Five seeds instead of one. "
        "Expect ~7 GPU-hours on a P100 (ablation ~80 min per seed). Use **Save Version → Save & Run All** "
        "and do NOT use the 'SKIP if session alive' shortcuts."))
    json.dump(nb, open(DST / "yelp_ablation_cost_rerun.ipynb", "w"), indent=1, ensure_ascii=False)

    # ---------- Yelp main / grid / sensitivity (optional) ----------
    nb = clean(y27); cells = nb["cells"]
    i = find(cells, "# 13.d) CORRECTED comparison")
    for p in (P_BASELINE, P_SARS, P_HMRS):
        patch(cells[i], p)
    cells.append(code_cell(rz_cell({
        "results_corrected.csv":    "rerun_S1_yelp/yelp_results_corrected.csv",
        "hmrs_runs_per_seed.csv":   "rerun_S1_yelp/yelp_runs_per_seed.csv",
        "pareto_grid.csv":          "rerun_S1_yelp/yelp_pareto_grid.csv",
        "pareto_runs_per_seed.csv": "rerun_S1_yelp/yelp_pareto_runs_per_seed.csv",
        "table10_sensitivity.csv":  "rerun_S1_yelp/yelp_table10_sensitivity.csv",
    })))
    cells.insert(find(cells, "# HMRS (Google Maps) — Diversified Hybrid Recommender") + 1,
                 code_cell(r0_cell("yelp", "yelp_main")))
    cells.insert(0, md_cell(
        "# HMRS — Yelp main comparison, (γ, η) grid and sensitivity (re-run copy, optional)\n\n"
        "Derived from `notebooks/executed/hmrs-yelp-2027.ipynb`. Only needed if the manuscript "
        "reports per-user significance tests on the Yelp main table. ~6.5 GPU-hours."))
    json.dump(nb, open(DST / "yelp_main_rerun.ipynb", "w"), indent=1, ensure_ascii=False)
    # ---------- Yelp ablation as a resumable chain of three parts ----------
    parts = [(1, [42], None), (2, [42, 43, 44], 1), (3, [42, 43, 44, 45, 46], 2)]
    for k, seeds, prev in parts:
        nb = clean(y28); cells = nb["cells"]
        i = find(cells, "# 13.g) Table 8")
        patch(cells[i], (P_ABL_SEEDS[0], f"ABL_SEEDS = {seeds}  # [R-patch] part {k} of 3\n"))
        for p in (P_ABL_SAVE, P_ABL_ROW):
            patch(cells[i], p)
        mapping = {"table8_ablation.csv": "S3_Data/S3_yelp_ablation_runs.csv",
                   "table8_ablation_summary.csv": "S3_Data/S3_yelp_ablation_summary.csv"}
        if prev is None:
            mapping["table7_cost.csv"] = "S3_Data/S3_yelp_cost.csv"
        else:
            del cells[find(cells, "# 13.h) Table 7")]          # cost is measured once, in part 1
            cells.insert(find(cells, "# 13.g) Table 8"), code_cell(rp_cell(prev)))
        cells.append(code_cell(rz_cell(mapping)))
        cells.insert(find(cells, "# HMRS (Google Maps) — Diversified Hybrid Recommender") + 1,
                     code_cell(r0_cell("yelp", f"yelp_ablation_part{k}")))
        cells.insert(0, md_cell(
            f"# HMRS — Yelp ablation (Table 9), part {k} of 3: seeds {seeds}\n\n"
            "Derived from `notebooks/executed/hmrs-yelp-2028.ipynb` by `scripts/build_rerun_notebooks.py`. "
            + ("Also measures the computational cost (Table 11). " if prev is None else
               f"**Attach the output of part {prev}** (Add Input → Notebook output) before running; "
               "finished runs are restored from it, not retrained. ")
            + "Run with **Save Version → Save & Run All**."))
        json.dump(nb, open(DST / f"yelp_ablation_part{k}_rerun.ipynb", "w"), indent=1, ensure_ascii=False)
    print("built:", *sorted(p.name for p in DST.glob("*.ipynb")))


if __name__ == "__main__":
    main()
