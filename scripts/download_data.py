#!/usr/bin/env python3
"""Download the two datasets used by HMRS. No raw data is stored in this repository.

Yelp
    Primary source: the Yelp Open Dataset, https://www.yelp.com/dataset
    (JSON files + photo archive, distributed under the Yelp Dataset User
    Agreement). Its terms do not allow redistribution, which is why the data
    are not in this repository. The experiments were run on the Kaggle copy
    "Yelp Complete Open Dataset 04.2024"
        https://www.kaggle.com/datasets/adamamer2001/yelp-complete-open-dataset-2024
    whose description links the same Yelp Dataset User Agreement. Either copy
    works if it has this layout (what the notebooks read):
        <root>/yelp_dataset/yelp_academic_dataset_{review,user,business}.json
        <root>/yelp_photos/photos.json
        <root>/yelp_photos/photos/*.jpg

Google Maps Restaurant Reviews
    https://www.kaggle.com/datasets/denizbilginn/google-maps-restaurant-reviews
    (1,100 reviews of 100 restaurants with one photo per review).
    Licence shown on Kaggle (checked 2026-12-07):
        "Database: Open Database, Contents: (c) Original Authors"
    i.e. ODbL for the database; review texts and photos remain the property of
    their authors, so they are not redistributed here either. Layout:
        <root>/reviews.csv
        <root>/dataset/<category>/*.png

Requirements: `pip install kaggle` (tested with kaggle 2.2.5) and Kaggle
credentials: `kaggle auth login`, or export KAGGLE_API_TOKEN=<token>, or save
the token to ~/.kaggle/access_token (https://www.kaggle.com/settings/api).
For Yelp you must also accept the dataset's terms on its Kaggle page once.

Usage
    python scripts/download_data.py --dest data/            # both datasets
    python scripts/download_data.py --dest data/ --only google-maps
Then set CFG.DATA_ROOT in the notebook to data/<dataset folder>/ (on Kaggle,
attach the dataset with "Add Input" instead; no download needed).
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

DATASETS = {
    "google-maps": {
        "kaggle": "denizbilginn/google-maps-restaurant-reviews",
        "folder": "google-maps-restaurant-reviews",
        "expect": ["reviews.csv", "dataset"],
    },
    "yelp": {
        "kaggle": "adamamer2001/yelp-complete-open-dataset-2024",
        "folder": "yelp-complete-open-dataset-2024",
        "expect": ["yelp_dataset/yelp_academic_dataset_review.json",
                   "yelp_dataset/yelp_academic_dataset_user.json",
                   "yelp_dataset/yelp_academic_dataset_business.json",
                   "yelp_photos/photos.json", "yelp_photos/photos"],
    },
}


def sha256(p: Path, chunk=1 << 20) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(chunk):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dest", type=Path, default=Path("data"))
    ap.add_argument("--only", choices=sorted(DATASETS))
    a = ap.parse_args()
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError:
        sys.exit("pip install kaggle   (then: kaggle auth login)")
    api = KaggleApi()
    api.authenticate()

    record = {}
    for name, ds in DATASETS.items():
        if a.only and name != a.only:
            continue
        out = a.dest / ds["folder"]
        out.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {ds['kaggle']} -> {out}")
        api.dataset_download_files(ds["kaggle"], path=str(out), unzip=True, quiet=False)
        missing = [e for e in ds["expect"] if not (out / e).exists()]
        if missing:
            sys.exit(f"[{name}] unexpected layout, missing: {missing}")
        small = sorted(p for p in out.rglob("*") if p.is_file() and p.suffix in {".csv", ".json"})
        record[name] = {"kaggle": ds["kaggle"], "root": str(out),
                        "sha256": {str(p.relative_to(out)): sha256(p) for p in small}}
        print(f"[{name}] OK")
    (a.dest / "download_record.json").write_text(json.dumps(record, indent=2))
    print("Checksums of the downloaded csv/json files written to", a.dest / "download_record.json")


if __name__ == "__main__":
    main()
