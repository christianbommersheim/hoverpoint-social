# Zusammenbau Fassung 2: vorhandene Szenen aus roh.mp4 (Fassung 1), neue aus r_*.mp4 (film2.py schnitt); dann Titel, Ton, End-Screen. 84,5 s
set -e
E_="-an -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -r 24"
s(){ ffmpeg -v error -y -i roh.mp4 -vf "trim=start_frame=$2:end_frame=$3,setpts=PTS-STARTPTS$4,fps=24" $E_ r_$1.mp4; }
s S1 0 72 ""; s S2 72 156 ""; s S3 180 276 ""
s START 1133 1229 ",reverse"; s HELI 1548 1644 ""; s LAND 1176 1236 ""
ffmpeg -v error -y -i ende.mp4 -vf "trim=end=6,setpts=PTS-STARTPTS,fps=24" -frames:v 144 $E_ r_ENDE.mp4
rm -f l.txt; for k in S1 S2 S3 K L V A T START H HELI W LAND E Q Z ENDE; do echo "file r_$k.mp4" >> l.txt; echo -n "$k $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 r_$k.mp4)  "; done; echo
ffmpeg -v error -y -f concat -safe 0 -i l.txt -c copy bild.mp4
I="";FC="";v="0:v";n=1
while read k a b; do I+=" -loop 1 -framerate 24 -t 84.5 -i $k.png"; FC+="[$n:v]format=rgba,fade=in:st=$a:d=0.4:alpha=1,fade=out:st=$(python3 -c "print(round($b-.4,3))"):d=0.4:alpha=1[x$n];[$v][x$n]overlay=enable='between(t,$a,$b)'[v$n];"; v="v$n"; n=$((n+1)); done <<T
t01 10.9 14.3
t02 21.0 24.8
t03 25.2 27.5
t04 28.0 30.8
t05 33.5 37.2
t06 42.4 44.9
t07 46.6 49.3
t08 55.8 59.8
t09 64.8 67.3
t10 68.1 71.8
t11 72.8 78.3
T
ffmpeg -v error -y -i bild.mp4 $I -i ton_roh.wav -filter_complex "${FC}[$v]format=yuv420p[v];[$n:a]volume=${DB:-3}dB,alimiter=limit=0.84:level=false[a]" -map '[v]' -map '[a]' -t 84.5 -c:v libx264 -preset medium -crf 20 -maxrate 9M -bufsize 18M -c:a aac -b:a 192k -movflags +faststart fertig.mp4
