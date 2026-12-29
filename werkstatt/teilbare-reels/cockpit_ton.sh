#!/bin/bash
# Ton fuer cockpit.html: House-Groove auf den Schnitten, danach auf ca. -20 LUFS, Schlussbild anhaengen
python3 audio_schnitt.py '{"cockpit":[44,[5.5,13,17.5,23,29,36,40],[27.4,31.9,34.2],"c"]}'
ffmpeg -v error -y -i out/cockpit_schnitt.wav -af volume=-6dB -ar 48000 out/cockpit_n.wav
cp out/endcard.mp4 out/endcardq.mp4; ffmpeg -v error -y -i out/endcard_n.wav -af volume=-6dB out/endcardq_n.wav
