#!/usr/bin/env python3
"""
Show the best (final keep) train.py configuration vs baseline.

Reads results.tsv, finds the baseline and last keep commit, then
diffs train.py between them to show what parameters changed.

Usage:
    ./show_best_config.py
    ./show_best_config.py --results ../results.tsv --repo ~/MDLOPS/repos/autoresearch
"""

import argparse
import subprocess
import sys
from pathlib import Path


def load_keeps(results_path):
    keeps = []
    with open(results_path) as f:
        header = f.readline()
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 5 and parts[3] == "keep":
                keeps.append({
                    "commit": parts[0],
                    "val_bpb": float(parts[1]),
                    "memory_gb": float(parts[2]),
                    "description": parts[4],
                })
    return keeps


def git_show(repo, commit, path):
    result = subprocess.run(
        ["git", "-C", repo, "show", f"{commit}:{path}"],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"Error: could not read {path} at commit {commit}", file=sys.stderr)
        sys.exit(1)
    return result.stdout


def git_diff(repo, commit_a, commit_b, path):
    result = subprocess.run(
        ["git", "-C", repo, "diff", commit_a, commit_b, "--", path],
        capture_output=True, text=True
    )
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description="Show best train.py config vs baseline")
    parser.add_argument("--results", default="../results.tsv")
    parser.add_argument("--repo", default=str(Path.home() / "MDLOPS/repos/autoresearch"))
    args = parser.parse_args()

    results_path = Path(args.results)
    if not results_path.exists():
        # Try relative to this script
        results_path = Path(__file__).parent.parent / "results.tsv"
    if not results_path.exists():
        print(f"Error: results.tsv not found at {args.results}", file=sys.stderr)
        sys.exit(1)

    keeps = load_keeps(results_path)
    if not keeps:
        print("No keep experiments found in results.tsv")
        sys.exit(0)

    baseline = keeps[0]
    best = keeps[-1]

    print("=" * 60)
    print("  Best Configuration Summary")
    print("=" * 60)
    print(f"  Baseline : commit {baseline['commit']} | val_bpb {baseline['val_bpb']:.6f}")
    print(f"  Best     : commit {best['commit']}    | val_bpb {best['val_bpb']:.6f}")
    improvement = (baseline['val_bpb'] - best['val_bpb']) / baseline['val_bpb'] * 100
    print(f"  Improvement: {improvement:.2f}%")
    print(f"  Description: {best['description']}")
    print()
    print(f"  Keep history ({len(keeps)} total):")
    for k in keeps:
        print(f"    {k['commit']}  val_bpb={k['val_bpb']:.6f}  {k['description']}")
    print()

    if baseline['commit'] == best['commit']:
        print("Baseline is the best — no improvements found yet.")
        sys.exit(0)

    print("=" * 60)
    print("  train.py diff: baseline -> best")
    print("=" * 60)
    diff = git_diff(args.repo, baseline['commit'], best['commit'], "train.py")
    if diff:
        print(diff)
    else:
        print("No differences in train.py between baseline and best commit.")


if __name__ == "__main__":
    main()
