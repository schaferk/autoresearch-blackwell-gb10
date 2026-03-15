# Angle 5: Blackwell Discovery

**Status:** Phase 3 Complete (2hr + 16hr autonomous sessions)
**Branch:** `autoresearch/blackwell-mar11`
**Dates:** 2026-03-11 (Phase 2, 2hr) + 2026-03-13/14 (Phase 3, 16hr overnight)
**Goal:** Run Karpathy's autoresearch on DGX Spark's GB10 (sm_121) and let an AI agent autonomously discover Blackwell-optimal training configurations.

## TL;DR

A Claude Sonnet agent ran autonomously for ~18 hours across two sessions on an NVIDIA DGX Spark (GB10 Blackwell GPU), completing **151 experiments** and improving val_bpb by **22.5%** (1.463 to 1.135). The key discovery: GB10 is **step-limited, not VRAM-limited**. The agent figured this out on its own, then went through four distinct optimization phases: batch size reduction, model shrinking, hyperparameter sweeps, and architectural innovations (highway connections). Peak VRAM dropped from 44 GB to 6.1 GB (7x reduction) while quality improved dramatically.

## Hypothesis

The GB10 has 128 GB VRAM but only ~213 TFLOPS BF16 (vs H100's ~990 TFLOPS). With a fixed 5-minute training budget, the agent is severely step-limited. We hypothesized the agent would discover this constraint and optimize for steps-per-dollar rather than model size, finding configurations very different from H100-optimal ones.

**Result: Confirmed.** The agent independently discovered the step-limitation, pivoted to smaller batches and smaller models, and never once tried to scale up model size to use the available VRAM.

## Key Modifications from Upstream

1. **FA3 replaced with SDPA**: Flash Attention 3 not supported on sm_121 (Blackwell). PyTorch SDPA is ~2% faster on GB10 per community benchmarks.
2. **FLOPS constant corrected**: H100 989.5 TFLOPS to GB10 213 TFLOPS (measured BF16 tensor core peak).
3. **CUDA index**: cu128 to cu130 for system CUDA 13.0.
4. **kernels dependency removed**: No longer needed without FA3.
5. **Window attention lost**: SDPA has no sliding window equivalent to FA3's `window_size`. Acceptable tradeoff.

## Results: Combined Sessions (2hr + 16hr)

### Summary

| Metric | Value |
|--------|-------|
| Total experiments | 151 |
| Kept (improved) | 26 |
| Discarded (no improvement) | 122 |
| Crashed | 3 |
| Baseline val_bpb | 1.463472 |
| Best val_bpb | **1.134565** |
| Total improvement | **22.5%** |
| Peak VRAM (baseline) | 44.0 GB |
| Peak VRAM (final) | 6.1 GB (7x reduction) |
| Baseline model | 50.3M params, 93 steps/run |
| Final model | 23.2M params, ~1300 steps/run |
| Agent model | Claude Sonnet 4.5 |
| Wall clock | ~18 hours (2hr + 16hr) |
| Compute cost | $0 (local GPU) |

### Kept Experiments (26 improvements)

| # | Commit | val_bpb | VRAM (GB) | Description |
|---|--------|---------|-----------|-------------|
| 0 | 0d0ae7b | 1.4635 | 44.0 | Baseline (FA3 to SDPA, cu130, GB10 FLOPS) |
| 1 | 68947e0 | 1.2400 | 43.8 | Halve batch 2^19 to 2^18, 2x more steps |
| 2 | 498c438 | 1.1856 | 22.1 | Quarter batch to 2^17, 4x more steps |
| 3 | 8c000a9 | 1.1640 | 11.3 | Batch 2^16, ~630 steps |
| 11 | 3cafe91 | 1.1616 | 11.3 | warmdown_ratio=0.7, longer annealing |
| 14 | 775b973 | 1.1611 | 11.3 | embedding_lr=1.0 |
| 15 | c587216 | 1.1603 | 11.3 | window_pattern=SSLL, 4 full-context layers |
| 16 | 25bbdd2 | 1.1602 | 11.3 | window_pattern=SLLL, 6 full-context layers |
| 23 | 4ad9716 | 1.1595 | 10.1 | depth=7, one fewer layer |
| 24 | 9051f2c | 1.1452 | 6.8 | **depth=6, dim=384, 26.3M params** (massive jump) |
| 26 | c148fe5 | 1.1446 | 4.9 | depth=4, 1594 steps |
| 29 | 0c4fcd0 | 1.1444 | 4.9 | LLLL (all full-context at depth=4) |
| 31 | 21d4243 | 1.1440 | 6.4 | MLP 8x expansion |
| 45 | 0323fc6 | 1.1426 | 6.1 | MLP 7x (sweet spot) |
| 52 | 73fdccb | 1.1417 | 6.1 | embedding_lr=1.5 |
| 55 | 689f29e | 1.1408 | 6.1 | FINAL_LR_FRAC=0.05 |
| 65 | 4390135 | 1.1392 | 6.1 | x0_lambdas init=0.0 |
| 78 | 8ac32a2 | 1.1387 | 6.1 | Muon beta2=0.9 |
| 82 | bd633eb | 1.1379 | 6.1 | weight_decay=0.15 |
| 83 | cc000bc | 1.1374 | 6.1 | weight_decay=0.1 |
| 90 | eaf8541 | 1.1369 | 6.1 | softcap=12 |
| 96 | 56d2677 | 1.1364 | 6.1 | RoPE base=50000 |
| 115 | -- | 1.1359 | 6.1 | x1 highway connections (layers 1,2,3) |
| 118 | -- | 1.1355 | 6.1 | x1 highway to last layer only |
| 119 | -- | 1.1353 | 6.1 | x1 highway to last 2 layers |
| 128 | 73e254e | **1.1346** | 6.1 | **embedding_lr=1.6 with x1 highway** |

### Improvement Breakdown (Waterfall)

The 0.329 total improvement breaks down into five distinct phases:

1. **Batch size optimization** (exp 1-3): **+0.299** (90.9% of total)
   - Dominant insight. Halving batch size = 2x more steps = dramatically better val_bpb.
   - Sweet spot was 2^16 (11.3 GB, ~630 steps). Going smaller (2^15) introduced too much gradient noise.

2. **Model shrinking** (exp 23-26): **+0.020** (6.1%)
   - Reducing depth from 8 to 4 layers and dim from 512 to 384.
   - Traded model capacity for 2x more training steps (628 to 1300+).
   - VRAM dropped from 11.3 GB to 4.9 GB.

3. **MLP and attention tuning** (exp 29-45): **+0.002** (0.6%)
   - MLP expansion 7x found as sweet spot between compute and capacity.
   - Full-context attention (LLLL) better at depth=4 (different from depth=8 where SLLL won).

4. **Hyperparameter sweeps** (exp 52-96): **+0.006** (1.8%)
   - Systematic binary-search refinement of: embedding_lr (1.5), weight_decay (0.1), softcap (12), RoPE base (50000), Muon beta2 (0.9), FINAL_LR_FRAC (0.05).
   - Each individual change was tiny (0.001-0.002), but they accumulated.

5. **Highway connections** (exp 115-128): **+0.002** (0.6%)
   - x1_lambdas: connecting early layer outputs to later layers.
   - Best config: highway from layer-0 to last 2 layers only.

### What the Agent Tried and Failed

The agent's 122 discarded experiments reveal systematic exploration:

- **Larger models** (depth 12, dim 640): Both crashed on sm_121 torch.compile. Even when fixed, 135M params was strictly worse due to fewer steps.
- **Batch 2^15**: More steps (1175) but too noisy. Gradient noise overwhelmed the signal.
- **SwiGLU activation**: No improvement over ReLU^2 at compute parity.
- **MQA (single KV head)**: SDPA's GQA path is slow on GB10, halving steps.
- **Label smoothing**: Catastrophic. Inflated val_bpb back to baseline levels.
- **EMA (decay=0.999)**: Catastrophic with only 1300 steps. Initial weights dominated.
- **Tied embeddings**: Tying value embeddings to wte degraded quality. VEs need separate representations.
- **Aggressive warmdown** (>0.7): Diminishing returns past 0.7.
- **Alternative optimizers**: Various AdamW/Muon beta permutations, all worse than the discovered optimum.

### Final Optimal Configuration

```python
# Architecture
depth = 4
n_embd = 384         # dim
n_head = 3           # HEAD_DIM=128
mlp_expansion = 7    # ~7x hidden dim
window_pattern = "LLLL"  # all full-context at depth=4

# Training
total_batch = 2**16
device_batch = 32
warmdown_ratio = 0.7
final_lr_frac = 0.05
embedding_lr = 1.6
matrix_lr = 0.04
unembedding_lr = 0.004
scalar_lr = 0.5

# Optimizer
muon_beta2 = 0.9     # NorMuon normalization
adam_betas = (0.8, 0.95)
weight_decay = 0.1

# Misc
softcap = 12
rope_base = 50000
x0_lambdas_init = 0.0
x1_lambdas = True    # highway from layer-0 to last 2 layers
```

### GB10 vs H100 Comparison

| Metric | GB10 (this run) | H100 (Karpathy reference) |
|--------|-----------------|---------------------------|
| val_bpb (baseline) | 1.463 | 0.998 |
| val_bpb (best) | 1.135 | ~1.04* |
| Improvement | 22.5% | ~4%* |
| Peak VRAM | 6.1 GB | ~44 GB |
| Steps in 5 min | ~1300 | ~953 |
| Optimal model | 23M params, depth=4 | 50M+ params, depth=8+ |
| Key insight | Smaller batch + smaller model = more steps | Larger model + FA3 |
| Optimal batch | 2^16 | 2^19 |

*H100 reference numbers are approximate from community runs.

The GB10 achieved a larger relative improvement because the baseline was so much worse (step-starved). The agent's strategy was fundamentally different from H100 runs: instead of scaling up, it scaled down both batch size and model size to maximize learning per wall-clock minute. The final model uses only 6.1 GB of 128 GB available VRAM.

## Visualizations

All charts use a dark theme optimized for blog embedding. Generated from all 151 experiments.

### val_bpb Progression
![val_bpb progression](results/charts/val_bpb_progression.png)
Clear diminishing returns across 151 experiments. The first 3 experiments (batch size reduction) and experiment 24 (depth reduction) delivered the majority of improvement. The final ~60 experiments show the agent in systematic hyperparameter refinement mode.

### Peak GPU Memory
![Memory usage](results/charts/memory_usage.png)
VRAM dropped 7x from baseline (44 GB to 6.1 GB). The agent chose to trade memory for steps. On a 128 GB GPU, using only 6.1 GB might seem wasteful, but the step-limitation makes it the right call.

### Improvement Waterfall
![Improvement waterfall](results/charts/improvement_waterfall.png)
Batch size and model shrinking dominate. Hyperparameter tuning and architectural innovations contributed ~3% combined.

### Quality vs Memory (Pareto Frontier)
![Pareto frontier](results/charts/pareto_frontier.png)
The Pareto-optimal configs cluster in the bottom-left: low memory, low val_bpb. The baseline (top-right) used 7x more memory for much worse quality.

### System Metrics (2-Hour Session)
![System metrics session 1](results/charts/system_metrics_agent_session_20260311_173019.png)
GPU temperature oscillated between 60-85C across training runs, with clear gaps during the agent's thinking time. Power draw peaked at ~80W during training and dropped to ~20W between experiments.

### System Metrics (16-Hour Overnight Session)
![System metrics session 2](results/charts/system_metrics_agent_session_20260313_130333.png)
The overnight session shows consistent GPU utilization patterns across 130+ experiments. Temperature and power cycling is regular, indicating stable autonomous operation throughout the night.

## Architecture

### How It Works

```
launch_agent.sh
  |
  +-- Spawns fresh Claude Code session (--dangerously-skip-permissions)
  |     |
  |     +-- Reads program.md (experiment loop instructions)
  |     +-- Edits train.py with a hypothesis
  |     +-- Runs: uv run train.py (5 min training)
  |     +-- Reads val_bpb from output
  |     +-- Decides: keep (git commit) or discard (git checkout)
  |     +-- Repeats until timeout
  |
  +-- monitor.py captures per-second system metrics
  +-- Extracts agent stats (tokens, cost) from JSON output
```

The agent runs as a subprocess with `--model sonnet`, `--no-session-persistence`, and `--output-format json`. It has access to Bash, Read, Edit, Write, Glob, and Grep tools. No human intervention during the run.

### Key Design Decisions

1. **Fresh session per launch**: Matches Karpathy's original design. The agent starts with no memory of previous runs, only the current state of train.py and results.tsv.
2. **Sonnet model**: Good balance of speed and reasoning ability for code edits and experiment design.
3. **5-minute training budget**: Matches upstream. On GB10 this yields ~93 steps at default batch size, or ~1300 steps at the optimized depth=4 config.
4. **System monitoring**: 1-second resolution JSONL metrics via nvidia-smi and /proc parsing.

## Monitoring Infrastructure

- `code/monitor.py`: Daemon process collecting GPU temp, utilization, power, clocks, CPU load, RAM usage at 1-second intervals
- `code/analyze.py`: Dark-themed chart generator (matplotlib) producing blog-ready PNGs
- `code/run_with_monitor.sh`: Single-run wrapper with metrics capture
- `code/launch_agent.sh`: Full agent launcher with output capture and stats extraction
- `code/experiment_journal.py`: Structured per-experiment JSON records
- `code/backfill_data.py`: Data consolidation (journal backfill + TSV merge)

## Data Inventory

| Artifact | Count | Size | Coverage |
|----------|-------|------|----------|
| Journal JSON files | 151 | 516 KB | exp 0-150 (complete) |
| Training log files | 130 | 20 MB | exp 0-129 (exp 130-150 in journal only) |
| Unified results.tsv | 151 rows | 12 KB | All experiments |
| System metrics (session 1) | 7200 samples | 1.1 MB | 2hr, 1-sec resolution |
| System metrics (session 2) | ~58000 samples | 8.8 MB | 16hr, 1-sec resolution |
| System metrics (baseline) | ~300 samples | 64 KB | Baseline only |
| Charts | 8 PNGs | 1.4 MB | All experiments |
| SUMMARY.md | 1 | 15 KB | All experiments |
| JOURNAL.md | 1 | 95 KB | All experiments |
| Git commits | 98 | -- | Kept experiments + some discards |

## Reproducing This

```bash
# 1. Clone and prepare
cd /path/to/autoresearch/repo
git checkout autoresearch/blackwell-mar11

# 2. Install deps and prepare data
uv sync
uv run prepare.py --num-shards 10

# 3. Run the agent (2-hour default)
cd ../05-blackwell-discovery/code
./launch_agent.sh

# 4. For an overnight run
./launch_agent.sh --timeout 57600

# 5. Generate charts
python3 analyze.py --results ../results/unified_results.tsv
```

## Known Issues

1. **Agent output JSON was 0 bytes**: The `--output-format json` flag didn't capture the transcript. Token usage/cost data was lost for both sessions.
2. **results.tsv not auto-updated**: The agent didn't write to results.tsv during the run. Had to rebuild using `backfill_data.py`.
3. **torch.compile crashes on non-standard architectures**: Depth 12 and dim 640 both crashed on sm_121. The ptxas fix helps but doesn't fully resolve all configurations.
4. **Log files missing for exp 130-150**: The overnight session's later experiments only have journal JSON, not individual training logs. The monitor.py metrics JSONL covers the full session.

## Roadmap

- [x] Phase 0: Port to Blackwell (SDPA, correct FLOPS, cu130)
- [x] Phase 1: Baseline (val_bpb: 1.463472, MFU: 16.12%)
- [x] Phase 2: Autonomous discovery (2hr session, 18 experiments, 20.7% improvement)
- [x] Phase 3: Overnight run (16hr, 133 more experiments, 22.5% total improvement)
- [ ] Phase 4: Blog writeup and comparison with H100/community results

## References

- [NVIDIA Forum: AutoResearch customised for Spark](https://forums.developer.nvidia.com/t/karpathys-autoresearch-customised-for-spark/362949)
- [GitHub: autoresearch-DGX-Spark](https://github.com/David-Barnes-Data-Imaginations/autoresearch-DGX-Spark)
- [FA3 sm_121 issue](https://github.com/Dao-AILab/flash-attention/issues/1969)
- [Karpathy's autoresearch](https://github.com/karpathy/autoresearch)

**Compute cost:** $0 (local DGX Spark GPU) + Claude API (agent sessions, exact cost lost due to JSON capture bug)
