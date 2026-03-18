#!/usr/bin/env bash
# Simple agent launcher — workaround for launch_agent.sh hanging silently.
# See ISSUE.md for details.
#
# Usage: ./run_agent.sh [--prefix-repo /path/to/repos]
#   --prefix-repo  Base directory containing autoresearch and autoresearch-blackwell-gb10 repos
#                  Default: ~/MDLOPS/repos
#
# Monitor progress in another terminal:
#   cat <prefix-repo>/autoresearch-blackwell-gb10/results.tsv
#   ls -lt <prefix-repo>/autoresearch-blackwell-gb10/results/logs/
#   tail -f <prefix-repo>/autoresearch-blackwell-gb10/results/logs/<latest>.log
#   watch -n10 cat <prefix-repo>/autoresearch-blackwell-gb10/results.tsv
#   nvidia-smi  (GPU should be at ~80C when training)

set -euo pipefail

PREFIX_REPO="${HOME}/MDLOPS/repos"
while [[ $# -gt 0 ]]; do
    case $1 in
        --prefix-repo) PREFIX_REPO="$2"; shift 2 ;;
        -h|--help)
            grep '^#' "$0" | sed 's/^# \{0,1\}//'
            exit 0 ;;
        *) echo "Unknown argument: $1"; exit 1 ;;
    esac
done

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ANGLE_DIR="$(cd "$PREFIX_REPO/autoresearch-blackwell-gb10" && pwd)"
REPO_DIR="$(cd "$PREFIX_REPO/autoresearch" && pwd)"
LOGS_DIR="$ANGLE_DIR/results/logs"
RESULTS_TSV="$ANGLE_DIR/results.tsv"
JOURNAL_DIR="$ANGLE_DIR/results/journal"

mkdir -p "$LOGS_DIR" "$JOURNAL_DIR" "$ANGLE_DIR/results/charts"

BRANCH=$(git -C "$REPO_DIR" rev-parse --abbrev-ref HEAD)

"$SCRIPT_DIR/thermal_guard.py" &
THERMAL_PID=$!

echo "============================================================"
echo "  Autoresearch GB10 Agent (run_agent.sh)"
echo "============================================================"
echo "  Repo:    $REPO_DIR (branch: $BRANCH)"
echo "  Results: $RESULTS_TSV"
echo "  Logs:    $LOGS_DIR"
echo ""
echo "  Monitor progress in another terminal:"
echo "    watch -n10 cat $RESULTS_TSV"
echo "    ls -lt $LOGS_DIR"
echo "    nvidia-smi"
echo ""
echo "  Stop: Ctrl+C"
echo "============================================================"
echo ""

cd "$REPO_DIR"
claude --dangerously-skip-permissions \
    -p "Setup is already done (branch: $BRANCH, data prepared). Read program.md for the experiment loop logic, then run experiments indefinitely without stopping or asking for confirmation. Log all training runs to $LOGS_DIR/<descriptive_name>.log, record all results (keep/discard/crash) to $RESULTS_TSV, and write a journal entry to $JOURNAL_DIR/exp_NNN.json after each experiment. Run the baseline first: uv run train.py > $LOGS_DIR/exp000_baseline.log 2>&1

Journal entry format (write as JSON to $JOURNAL_DIR/exp_NNN.json):
{
  \"id\": 1,
  \"description\": \"short description of what was tried\",
  \"timestamp\": \"YYYY-MM-DDTHH:MM:SS+00:00\",
  \"hypothesis\": \"why you think this will improve val_bpb\",
  \"config_changes\": [{\"param\": \"TOTAL_BATCH_SIZE\", \"old\": \"2**19\", \"new\": \"2**18\"}],
  \"commit\": \"abc1234 or null if discarded\",
  \"results\": {\"val_bpb\": 1.234, \"memory_gb\": 2.5, \"mfu_percent\": 5.4, \"num_steps\": 1069, \"num_params_M\": 19.7},
  \"decision\": \"keep|discard|crash\",
  \"decision_reasoning\": \"why you kept or discarded this experiment\",
  \"agent_notes\": [\"any observations worth recording\"],
  \"error\": null
}

IMPORTANT: Write results.tsv AND journal entries AFTER EVERY experiment. NEVER STOP." \
    --allowedTools "Bash,Read,Edit,Write,Glob,Grep" \
    --output-format text \
    --no-session-persistence \
    --model sonnet &
AGENT_PID=$!

"$SCRIPT_DIR/convergence_monitor.py" --results "$RESULTS_TSV" --pid "$AGENT_PID" &
CONV_PID=$!

trap 'kill $THERMAL_PID $CONV_PID 2>/dev/null' EXIT

wait $AGENT_PID

echo ""
echo "Agent stopped. To analyze results:"
echo "  cd $SCRIPT_DIR && ./analyze.py --results $RESULTS_TSV"
echo "  ./show_best_config.py"
