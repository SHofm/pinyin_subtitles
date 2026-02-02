#!/bin/bash
# Convenience script to run the Pinyin subtitle converter
# Usage: ./run_convert.sh <input.mp4> [output.mp4] [--no-dutch]
#
# Options:
#   --no-dutch    Skip Dutch translations (faster, Pinyin only)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"

# Check if virtual environment exists
if [ ! -d "$VENV_DIR" ]; then
    echo "Setting up virtual environment..."
    python3 -m venv "$VENV_DIR"
    "$VENV_DIR/bin/pip" install -r "$SCRIPT_DIR/requirements.txt"
fi

# Run the converter
"$VENV_DIR/bin/python" "$SCRIPT_DIR/convert_to_pinyin.py" "$@"
