# fertig.sh ROHFILM ZIEL.mp4 : Bilder zerlegen -> Überschriften -> 3D-End-Screen -> Ton. Arbeitsplatz: Kopie von werkstatt/teilbare-reels mit npm install
set -e
W=/home/claude/w/tr; H=$(cd $(dirname $0); pwd); cp $H/heizwerk.html $H/shot24.py $W/; cd $W; mkdir -p out hwk /tmp/l; rm -f hwk/*
ffmpeg -v error -i $1 -q:v 1 hwk/f%04d.jpg; ls hwk | wc -l
curl -s -o /dev/null localhost:8123 || (nohup setsid python3 -m http.server 8123 >/dev/null 2>&1 &); sleep 2
python3 shot24.py heizwerk full; python3 $H/ton.py out/heizwerk.wav
ES=/home/claude/hoverpoint-social/werkstatt/kino3d/end-screen/End-Screen-3D.mp4
ffmpeg -v error -y -i out/heizwerk.mp4 -i $ES -i out/heizwerk.wav -filter_complex "[0:v]setsar=1,fps=24[a];[1:v]setsar=1,fps=24,trim=duration=6,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -b:v 3900k -maxrate 7500k -bufsize 9000k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest "$2"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of csv=p=0 "$2"
