# Our Run vs Johnson's Run: Detailed Comparison

## Setup

| | Our Run | Johnson's Run |
|---|---|---|
| Hardware | NVIDIA DGX Spark, GB10 Blackwell | NVIDIA DGX Spark, GB10 Blackwell |
| Agent | Claude Sonnet 4.6 | Claude Sonnet 4.5 |
| Modifications | FA3 → SDPA, gpu_flops=213e12 | FA3 → SDPA, gpu_flops=213e12 |

## Starting Baseline

This is the critical difference. Johnson started from the vanilla H100 config applied to GB10 — a badly mismatched starting point. We started from an already-adapted GB10 config.

| | Our Baseline | Johnson's Baseline |
|---|---|---|
| val_bpb | 1.305564 | 1.463472 |
| Model depth | 4 layers | 8 layers |
| Batch size | 2^15 (32K tokens) | 2^19 (524K tokens) |
| VRAM used | 2.6 GB | ~44 GB |
| Steps in 5 min | ~558 | ~93 |

Johnson's baseline model ran only 93 steps on GB10 — not enough to learn anything useful. Ours ran 558 steps from the start. We began closer to optimal.

## Results

| | Our Run | Johnson's Run |
|---|---|---|
| Baseline val_bpb | 1.305564 | 1.463472 |
| Best val_bpb | 1.225181 | 1.134565 |
| Absolute improvement | 0.080383 | 0.328907 |
| Relative improvement | 6.16% | 22.47% |
| Total experiments | 45 | 151 |
| Kept | 7 (16%) | 26 (17%) |
| Discarded | 38 | 122 |
| Crashes | 0 | 3 |
| Run duration | ~8 hours (stopped by convergence monitor) | ~16 hours (overnight) |

## Why Johnson Got More Improvement

Johnson's 22.47% came from a large, easy optimization surface: his baseline was so badly mismatched (H100 config on GB10) that obvious changes — cutting batch size by 8x, halving model depth — each produced massive gains. Phase 1 alone (batch reduction) accounted for 91% of his total improvement.

Our baseline had already incorporated those fixes. We were tuning on top of an already-adapted config, so gains were smaller and harder to find.

## Combined Picture

If we measure from Johnson's true H100-config baseline to our best result:

- Johnson's baseline: 1.463472
- Our best: 1.225181
- Combined improvement: **16.3%**

We haven't yet matched Johnson's best (1.134565). The gap is 0.090616 val_bpb — likely recoverable with more experiments exploring architecture changes (MLP expansion, highway connections, RoPE tuning) that Johnson found in experiments 45–128, which we haven't reached yet.

## What Our Agent Found

Our 7 keeps, in order:

| Exp | Change | val_bpb | Delta |
|---|---|---|---|
| baseline | DEPTH=4, batch=2^15 already set | 1.305564 | — |
| 4 | TOTAL_BATCH_SIZE=2^15 (already was) | 1.233130 | -0.072434 |
| 8 | FINAL_LR_FRAC=0.1 | 1.231562 | -0.001568 |
| 10 | WEIGHT_DECAY=0.1 | 1.230003 | -0.001559 |
| 11 | WEIGHT_DECAY=0.05 | 1.229808 | -0.000195 |
| 13 | WINDOW_PATTERN=L (all global) | 1.227754 | -0.002054 |
| 45 | EMBEDDING_LR=0.9 | 1.225181 | -0.002573 |

The agent correctly identified LR schedule, weight decay, and attention pattern as the levers — consistent with Johnson's Phase 3 findings.

## What To Try Next

Johnson's biggest remaining wins (experiments 24–45, 65–96, 115–119) that we haven't explored:
- Depth/dimension search (DEPTH=6, DEPTH=7 with dim=384)
- MLP expansion ratio (7x was Johnson's best)
- Highway connections (x0/x1 lambdas tuning)
- RoPE base frequency (50000 was Johnson's best)
- Muon beta2 tuning (0.9 beat 0.95)
- Softcap value (12 beat 15)

Running another overnight session with convergence window widened to 30 would likely close much of the gap to Johnson's 1.134565.
