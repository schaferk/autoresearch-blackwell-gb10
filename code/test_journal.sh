#!/usr/bin/env bash
# One-shot test: run baseline, validate journal format.
cd ~/MDLOPS/repos/autoresearch

JOURNAL=~/MDLOPS/repos/autoresearch-blackwell-gb10/results/journal/test_exp.json

claude --dangerously-skip-permissions --allowedTools "Bash,Read,Edit,Write,Glob,Grep" --output-format text --no-session-persistence --model sonnet -p "Read program.md. Run ONE experiment only: the baseline. Log to /tmp/test_baseline.log. Write journal entry to $JOURNAL using this format: {\"id\": 0, \"description\": \"...\", \"timestamp\": \"...\", \"hypothesis\": \"...\", \"config_changes\": [], \"commit\": \"...\", \"results\": {\"val_bpb\": 1.23, \"memory_gb\": 2.5, \"mfu_percent\": 5.0, \"num_steps\": 1000, \"num_params_M\": 19.7}, \"decision\": \"keep|discard|crash\", \"decision_reasoning\": \"...\", \"agent_notes\": [], \"error\": null}. Then stop."
