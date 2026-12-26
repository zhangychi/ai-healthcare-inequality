"""Inspect synthetic estimates or rerun the simulations."""
import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def rows(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def summarize():
    """Read the checked-in tables without altering any files."""
    print("Synthetic examples only | Mean estimated slope difference")
    for row in rows("results/rating_error.csv"):
        print(f"{row['scenario']:<20} {float(row['mean']):+.3f}")
    print("Missing records | Share retained and mean estimate")
    for row in rows("results/missing.csv"):
        print(f"{row['scenario']:<20} {float(row['retained']):6.1%}  {float(row['mean']):+.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true",
                        help="Read saved CSV files using the Python standard library.")
    if parser.parse_args().summary:
        summarize()
        return
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")
    for script in ['stages', 'sensitivity', 'plot', 'check', 'audit']:
        print("Running", script, flush=True)
        subprocess.run([sys.executable, str(ROOT / "src" / (script + ".py"))],
                       check=True, env=env)


if __name__ == "__main__":
    main()
