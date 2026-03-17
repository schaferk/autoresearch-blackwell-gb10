#!/usr/bin/env python3
import json
from pathlib import Path

PATH = Path("/home/schaferk/MDLOPS/repos/autoresearch-blackwell-gb10/results/metrics/agent_session_20260316_221631.jsonl")


def main():
    with PATH.open() as f:
        data = [json.loads(l) for l in f]

    gpus = [
        (d["timestamp"], d.get("gpu_util_pct", 0))
        for d in data
        if "gpu_util_pct" in d
    ]

    print(f"Samples: {len(gpus)}")
    if gpus:
        print(f"Max GPU util: {max(g[1] for g in gpus):.1f}%")
        print(f"Any >5%: {any(g[1] > 5 for g in gpus)}")
    else:
        print("No gpu_util_pct samples found")


if __name__ == "__main__":
    main()
