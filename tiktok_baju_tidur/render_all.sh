#!/bin/bash
# Render the four silent video tracks (two at a time to stay within memory).
cd "$(dirname "$0")"
python3 video1.py out/v1_silent.mp4 & python3 video2.py out/v2_silent.mp4 & wait
python3 video3.py out/v3_silent.mp4 & python3 video4.py out/v4_silent.mp4 & wait
