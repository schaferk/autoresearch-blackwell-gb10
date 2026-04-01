# Next Steps

## Immediate (next startup)

### 1. Archive results and run overnight
- Archive old results: `mv ~/MDLOPS/repos/autoresearch-blackwell-gb10/results.tsv ~/MDLOPS/repos/autoresearch-blackwell-gb10/results.tsv.run1`
- Launch: `cd ~/MDLOPS/repos/autoresearch-blackwell-gb10/code && ./run_agent.sh`
- Validates Fix 2 (journal format) in a real run
- Target: push past current best (1.225181) toward Johnson's 1.134565
- Unexplored by agent so far: MLP expansion, highway connections, RoPE tuning, Muon beta2, softcap

## On Next Startup

- Clean up watchdog output:
  - `thermal_guard.py`: suppress "Monitoring train.py PID" or use `\r` (noisy on every re-acquire)
  - `convergence_monitor.py`: suppress output until window (20 experiments) is reached, or replace `n/a` with a quieter status

- Fix `thermal_guard.py` dependency: change `pynvml` to `nvidia-ml-py` in the `# /// script` block (deprecation warning, harmless but clean)
- Add timestamp column to results.tsv: update agent prompt in `run_agent.sh` to append `strftime('%Y-%m-%d %H:%M')` as column 6 when logging results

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
