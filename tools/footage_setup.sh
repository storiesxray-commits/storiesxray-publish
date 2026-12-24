#!/usr/bin/env bash
# Python 3.11 venv for tools/footage.py: this mediapipe version ships its body models inside the wheel (no download at run time).
set -e; command -v uv >/dev/null || pip install --break-system-packages -q uv
[ -x /opt/fv/bin/python ] || uv venv -q -p 3.11 /opt/fv
VIRTUAL_ENV=/opt/fv uv pip install -q mediapipe==0.10.21 "numpy<2" opencv-contrib-python cairocffi; echo ok
