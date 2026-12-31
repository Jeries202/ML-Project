#!/usr/bin/env bash
# Starts the simulated node and the logger together.
#   ./run_demo.sh            -> full replay as fast as possible (builds the dataset)
#   ./run_demo.sh 1.0 60     -> 60 readings at 1 per second (use this for the video)

cd "$(dirname "$0")"
INTERVAL=${1:-0.0}
LIMIT=${2:-0}
OUT=../data/air_quality_stream_log.csv
[ "$LIMIT" != "0" ] && OUT=../data/demo_log.csv
python3 sensor_node.py --interval "$INTERVAL" --limit "$LIMIT" &
python3 data_logger.py --out "$OUT"
wait
