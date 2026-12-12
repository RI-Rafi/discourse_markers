#!/bin/sh
cd "$(dirname "$0")" || exit 1
python3 -B setup_capture.py
printf 'Press Return to close.\n'
read -r answer
