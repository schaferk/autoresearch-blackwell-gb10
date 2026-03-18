#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pynvml"]
# ///
"""
thermal_guard.py - GPU temperature watchdog for nanoGPT training runs.

Monitors GPU temperature via pynvml and sends SIGTERM to the training
process if the temperature exceeds THRESHOLD_TEMP. Launched as a
background process by run_with_watchdog.sh.

Usage:
    thermal_guard.py [-h] [--threshold C] [--interval S] [--pid PID]

Options:
    --threshold C   Kill temperature in Celsius (default: 85)
    --interval S    Seconds between checks (default: 10)
    --pid PID       PID of training process (default: auto-detect train.py)

Example:
    thermal_guard.py --threshold 83 --interval 5
"""
import argparse
import time
import subprocess
import os
import signal

THRESHOLD_TEMP = 85
CHECK_INTERVAL = 10
STREAK_REQUIRED = 3
TRAINING_PID = None

def kill_training(pid):
    print(f"\nCRITICAL: Temperature limit reached! Killing PID {pid}...")
    os.kill(pid, signal.SIGTERM)

def wait_for_pid(interval=5):
    """Block until train.py appears, return its PID."""
    while True:
        try:
            result = subprocess.check_output("pgrep -f train.py", shell=True)
            pid = int(result.split()[0])
            print(f"[thermal_guard] Monitoring train.py PID: {pid}")
            return pid
        except subprocess.CalledProcessError:
            print(f"[thermal_guard] Waiting for train.py...", end='\r')
            time.sleep(interval)

def main():
    global TRAINING_PID
    import pynvml
    pynvml.nvmlInit()
    handle = pynvml.nvmlDeviceGetHandleByIndex(0)

    if not TRAINING_PID:
        TRAINING_PID = wait_for_pid()

    streak = 0
    try:
        while True:
            try:
                os.kill(TRAINING_PID, 0)
            except ProcessLookupError:
                streak = 0
                TRAINING_PID = wait_for_pid()

            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            if temp >= THRESHOLD_TEMP:
                streak += 1
                print(f"\nWARNING: GPU Temp {temp}°C >= {THRESHOLD_TEMP}°C (streak {streak}/{STREAK_REQUIRED})")
                if streak >= STREAK_REQUIRED:
                    kill_training(TRAINING_PID)
                    streak = 0
                    TRAINING_PID = wait_for_pid()
            else:
                streak = 0
                print(f"Current GPU Temp: {temp}°C", end='\r')
            time.sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")
    finally:
        pynvml.nvmlShutdown()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="GPU temperature watchdog for nanoGPT training runs.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Launched as a background process by run_with_watchdog.sh.

Note: currently kills on a single poll >= THRESHOLD_TEMP. For overnight
runs, consider adding streak logic (e.g. 3 consecutive polls ~30s) to
guard against momentary sensor jitter before killing the process."""
    )
    parser.add_argument("--threshold", type=int, default=THRESHOLD_TEMP,
                        metavar="C", help=f"kill temperature in Celsius (default: {THRESHOLD_TEMP})")
    parser.add_argument("--interval", type=int, default=CHECK_INTERVAL,
                        metavar="S", help=f"seconds between checks (default: {CHECK_INTERVAL})")
    parser.add_argument("--pid", type=int, default=None,
                        metavar="PID", help="PID of training process (default: auto-detect train.py)")
    parser.add_argument("--streak", type=int, default=STREAK_REQUIRED,
                        metavar="N", help=f"consecutive polls >= threshold before kill (default: {STREAK_REQUIRED})")
    args = parser.parse_args()
    THRESHOLD_TEMP = args.threshold
    CHECK_INTERVAL = args.interval
    STREAK_REQUIRED = args.streak
    TRAINING_PID = args.pid
    main()
