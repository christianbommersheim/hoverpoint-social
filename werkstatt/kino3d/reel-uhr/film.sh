set -e
f(){ echo "[$1:v]format=rgba,fade=in:st=$2:d=0.5:alpha=1,fade=out:st=$(python3 -c "print(round($3-.45,3))"):d=0.45:alpha=1[x$1];"; }
FC="[0:v]trim=end_frame=1776,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[2:v]trim=end=6,setpts=PTS-STARTPTS,fps=24,format=yuv420p[c];[a][b][c]concat=n=3:v=1,fps=24[v0];"
FC+="$(f 3 3.6 7.3)$(f 4 12.9 16.9)$(f 5 37.0 45.6)$(f 6 58.4 61.9)$(f 7 75.0 83.7)"
FC+="[v0][x3]overlay=enable='between(t,3.6,7.3)'[v1];[v1][x4]overlay=enable='between(t,12.9,16.9)'[v2];[v2][x5]overlay=enable='between(t,37,45.6)'[v3];[v3][x6]overlay=enable='between(t,58.4,61.9)'[v4];[v4][x7]overlay=enable='between(t,75,83.7)',format=yuv420p[v];[8:a]volume=3.4dB,alimiter=limit=0.84:level=false[a1]"
L="-loop 1 -framerate 24 -t 90 -i"
ffmpeg -v error -y -i roh.mp4 -i s12.mp4 -i ende.mp4 $L t1.png $L t2.png $L t3.png $L t4.png $L t5.png -i ton_roh.wav -filter_complex "$FC" -map '[v]' -map '[a1]' -t 90 -c:v libx264 -preset medium -crf 20 -maxrate 9M -bufsize 18M -c:a aac -b:a 192k -movflags +faststart fertig.mp4
