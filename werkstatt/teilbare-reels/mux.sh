#!/bin/bash
# mux.sh <seite> <Titel> : fügt Bild (out/<seite>.mp4) und Ton (out/<seite>_n.wav) zusammen
ffmpeg -v error -y -i out/$1.mp4 -i out/$1_n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart out/Hoverpoint-Reel-$2.mp4
