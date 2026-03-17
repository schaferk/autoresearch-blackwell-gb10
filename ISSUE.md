# GB10 Reproduction Issue Report

## Status
**WORKAROUND FOUND** — running claude directly from terminal works. `launch_agent.sh` remains broken for unknown reasons.

## Environment
- Hardware: NVIDIA DGX Spark, GB10 Blackwell (sm_121), 128GB unified memory
- Claude Code: 2.1.77
- Repo: `autoresearch-blackwell-gb10`, branch `repro/gb10-blackwell`
- Training repo: `autoresearch`, branch `gb10-modifications`

## Changes from Johnson's Setup

### `autoresearch` (`gb10-modifications` vs `master`)
1. **FA3 removed** — replaced with PyTorch SDPA (`F.scaled_dot_product_attention`, `is_causal=True`, `enable_gqa=True`). Blackwell (sm_121) does not support FA3.
2. **FLOPS constant** — `H100_BF16_PEAK_FLOPS = 989.5e12` → `GB10_BF16_PEAK_FLOPS = 213e12`
3. **Env vars** — `TORCH_CUDA_ARCH_LIST=12.0` and `PYTORCH_CUDA_SDPA_ENABLE_FLASH_ATTENTION=1` set before torch import
4. **Step-limited config** — `DEPTH=4`, `DEVICE_BATCH_SIZE=16`, `TOTAL_BATCH_SIZE=2**16`, `ASPECT_RATIO=96` (shrunk to maximize steps in 5-min window; GB10 is ~10x slower than H100)

### `autoresearch-blackwell-gb10` (`repro/gb10-blackwell` vs `main`)
1. **Repo path fix** — `../repo` → `../autoresearch` in `launch_agent.sh`
2. **Helper scripts added** — `test_agent.sh` (smoke test), `check_gpu_util.py` (GPU utilization monitor)

## Confirmed Baseline
`val_bpb = 1.302829` — confirmed working via `test_agent.sh`. Note: lower than Johnson's baseline of 1.463472 because the step-limited config is already applied.

## The Issue

`launch_agent.sh` runs the agent for the full 2-hour timeout with GPU at 0% utilization throughout. Zero experiments launched, zero results written.

**What works:** `test_agent.sh` — short direct prompt, agent runs baseline in ~10 minutes.

**What doesn't:** `launch_agent.sh` — long complex prompt, agent hangs silently for 2 hours.

**Attempts so far:**
- Disabled `alwaysThinkingEnabled: true` in `~/.claude/settings.json` — no effect
- Switched `--output-format json` to `text` — no effect
- Removed stdout redirect to see live output — nothing streams
- Simplified and shortened the prompt — still investigating
- Fixed wrong branch name in prompt (`autoresearch/blackwell-mar11` → `gb10-modifications`)

**Root cause: UNKNOWN.**

Exhaustive debugging found no explanation:
- `bash -x` trace of `launch_agent.sh` shows the claude command is correct and prompt expands properly
- `unset CLAUDECODE` is a no-op (not set in user's terminal)
- No CLAUDE.md in `~/MDLOPS/repos/autoresearch` or parent directories
- `--dangerously-skip-permissions` should bypass any approval requirements
- stderr files are 0 bytes — no error output from claude
- GPU at 0% for entire 2-hour runs — claude never launched a training run
- Simplified prompt made no difference

**Workaround:** Use `run_agent.sh` — a simplified script with the working command. See `code/run_agent.sh`.

This produces identical behavior to `launch_agent.sh` but works. Differences: no `timeout`, no monitor process, no output/error file capture.

## Future Work: Ollama Models as Agent

Running 151 experiments with Claude Sonnet has significant API token cost. A local Ollama model could replace Claude as the research agent to reduce cost.

`~/MDLOPS/repos/autonomous-researcher` already has Ollama support (`--model ollama:<model-name>`) but uses a different research framework. To use Ollama with this autoresearch loop would require a wrapper that gives the Ollama model the same tool-use capability (Bash, Read, Edit, Write, Glob, Grep) that the `claude` CLI provides.

Candidate models available locally: `devstral:latest`, `qwen2.5-coder:7b-instruct`, `qwen3-coder:latest`.
