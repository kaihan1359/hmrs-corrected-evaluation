#!/usr/bin/env python3
"""Check that every file listed in MANIFEST.csv exists (except PENDING / OPTIONAL items)."""
import csv, glob, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
bad = 0
for r in csv.DictReader(open(ROOT / "MANIFEST.csv")):
    pending = r["status"].startswith(("PENDING", "OPTIONAL"))
    for f in [x.strip() for x in r["file"].split(";") if x.strip()]:
        if "(" in f or f.startswith("si_out") or f.endswith("/"):
            continue
        pat = f.replace("{png,pdf}", "*")
        ok = bool(glob.glob(str(ROOT / pat)))
        if not ok and not pending:
            bad += 1
        print(f"{'ok     ' if ok else ('pending' if pending else 'MISSING')}  {r['item']:<13} {f}")
sys.exit(1 if bad else 0)
