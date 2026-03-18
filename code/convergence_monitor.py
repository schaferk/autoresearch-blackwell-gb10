#!/usr/bin/env python3
"""
Convergence monitor for autoresearch experiment loop.

Watches results.tsv and sends SIGTERM to the agent process when the
stop criterion is met: best val_bpb has not improved by more than
epsilon over the last N experiments.

Usage:
    ./convergence_monitor.py [--results ../results.tsv] [--epsilon 0.001] [--window 20] [--pid PID]

    # Typical use: run in a second terminal after launching run_agent.sh
    ./convergence_monitor.py --pid $(pgrep -f "dangerously-skip-permissions")

Options:
    --results   Path to results.tsv (default: ../results.tsv)
    --epsilon   Minimum improvement to reset the window (default: 0.001)
    --window    Number of experiments without improvement before stopping (default: 20)
    --pid       PID of the agent process to kill on convergence (optional)
    --interval  Polling interval in seconds (default: 30)
    --dry-run   Report convergence but do not kill the process
"""

import argparse
import os
import signal
import sys
import time
from pathlib import Path


def load_results(path):
    results = []
    try:
        with open(path) as f:
            f.readline()  # skip header
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) >= 4:
                    try:
                        results.append({
                            "commit": parts[0],
                            "val_bpb": float(parts[1]),
                            "status": parts[3],
                            "description": parts[4] if len(parts) > 4 else "",
                        })
                    except ValueError:
                        continue
    except FileNotFoundError:
        pass
    return results


def check_convergence(results, epsilon, window):
    """
    Returns (converged, best_bpb, experiments_since_improvement).
    Converged when no improvement > epsilon in the last `window` experiments.
    """
    if len(results) < window:
        return False, None, len(results)

    best_bpb = float("inf")
    best_idx = 0
    for i, r in enumerate(results):
        if r["val_bpb"] > 0 and r["val_bpb"] < best_bpb:
            best_bpb = r["val_bpb"]
            best_idx = i

    experiments_since = len(results) - 1 - best_idx

    # Check if best improved in the last `window` experiments
    recent = results[-window:]
    recent_best = min((r["val_bpb"] for r in recent if r["val_bpb"] > 0), default=float("inf"))
    prior_best = min((r["val_bpb"] for r in results[:-window] if r["val_bpb"] > 0), default=float("inf"))

    improvement = prior_best - recent_best
    converged = improvement < epsilon

    return converged, best_bpb, experiments_since


def main():
    parser = argparse.ArgumentParser(description="Convergence monitor for autoresearch")
    parser.add_argument("--results", default="../results.tsv")
    parser.add_argument("--epsilon", type=float, default=0.001, help="Min improvement to reset window")
    parser.add_argument("--window", type=int, default=20, help="Experiments without improvement before stopping")
    parser.add_argument("--pid", type=int, default=None, help="PID of agent process to kill")
    parser.add_argument("--interval", type=float, default=30.0, help="Polling interval in seconds")
    parser.add_argument("--dry-run", action="store_true", help="Report but do not kill")
    args = parser.parse_args()

    results_path = Path(args.results)
    if not results_path.exists():
        results_path = Path(__file__).parent.parent / "results.tsv"

    print(f"Convergence monitor started")
    print(f"  Results : {results_path}")
    print(f"  Epsilon : {args.epsilon}")
    print(f"  Window  : {args.window} experiments")
    print(f"  PID     : {args.pid if args.pid else 'not set (monitor only)'}")
    print(f"  Dry run : {args.dry_run}")
    print()

    last_count = 0

    while True:
        results = load_results(results_path)
        n = len(results)

        if n != last_count:
            converged, best_bpb, since = check_convergence(results, args.epsilon, args.window)
            bpb_str = f"{best_bpb:.6f}" if best_bpb is not None else "n/a"
            print(f"[{time.strftime('%H:%M:%S')}] experiments={n} best_val_bpb={bpb_str} stale_for={since}/{args.window}")

            if converged:
                print(f"\nCONVERGED: no improvement > {args.epsilon} in last {args.window} experiments.")
                print(f"Best val_bpb: {best_bpb:.6f}")
                if args.dry_run:
                    print("Dry run — not killing agent.")
                elif args.pid:
                    print(f"Sending SIGTERM to PID {args.pid}")
                    try:
                        os.kill(args.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        print(f"Process {args.pid} already gone.")
                else:
                    print("No PID set. Stop the agent manually.")
                sys.exit(0)

            last_count = n

        time.sleep(args.interval)


if __name__ == "__main__":
    main()
