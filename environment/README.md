# environment/

Filled by the re-run: cell **R0** of every notebook in `notebooks/rerun/` writes

* `<notebook>_env.json` — Python, CUDA/cuDNN, GPU, Kaggle Docker image, key package versions, determinism settings
* `<notebook>_pip_freeze.txt` — full `pip freeze` of the Kaggle session
* `<notebook>_done.txt` — UTC time the run finished (written by cell RZ)

`scripts/compare_rerun.py --install` copies them here. Present: `googlemaps_replication_*` (2026-12-07) and
`yelp_ablation_part1..3_*` (2026-12-08/09), all Python 3.13.16, PyTorch 2.11.0+cu130, Tesla T4. The original
runs behind the first-run manuscript numbers did not log package versions (Python 3.10.13 for
Google Maps, 3.11.13 for Yelp, from the notebook metadata).
