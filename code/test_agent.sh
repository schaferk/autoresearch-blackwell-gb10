#!/usr/bin/env bash
cd ~/MDLOPS/repos/autoresearch
claude \
    --dangerously-skip-permissions \
    -p "Read program.md then run the baseline experiment: uv run train.py > /home/schaferk/MDLOPS/repos/autoresearch-blackwell-gb10/results/logs/exp000_baseline.log 2>&1 then report val_bpb" \
    --allowedTools "Bash,Read,Edit,Write,Glob,Grep" \
    --output-format text \
    --no-session-persistence \
    --model sonnet
