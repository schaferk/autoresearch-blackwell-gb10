# Next Steps

## Immediate (before next overnight run)

### 1. Watchdog integration
- Copy `thermal_guard.py` from `~/MDLOPS/repos/nanoGPT/` to `code/`
- Update `run_agent.sh` to launch `thermal_guard.py` and `convergence_monitor.py` in background
- Kill both watchdogs on agent exit (trap EXIT)
- Pattern: same as `run_with_watchdog.sh` in nanoGPT

### 2. Run overnight
- Launch `run_agent.sh` with watchdog active
- Target: reproduce Johnson's 22.47% improvement (baseline 1.305564 → ~1.012)
- Current best: val_bpb=1.229808 (5.8% improvement, 13 experiments)

## Medium Priority

### 3. Ollama agent support
- Replace `claude` CLI in `run_agent.sh` with a local Ollama model to reduce API cost
- Candidate models: `devstral:latest`, `qwen2.5-coder:7b-instruct`, `qwen3-coder:latest`
- Requires tool-use wrapper (Bash, Read, Edit, Write, Glob, Grep)
- See `~/MDLOPS/repos/autonomous-researcher` for prior Ollama integration work

### 4. Fix launch_agent.sh
- Root cause of `launch_agent.sh` hanging silently is still unknown
- See ISSUE.md for full debug history
- `run_agent.sh` is the working workaround

## Reference
- Best config at any time: `./code/show_best_config.py`
- Results: `results.tsv`
- Johnson's target: `results/charts/SUMMARY.md` on `main` branch
