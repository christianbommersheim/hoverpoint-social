# fertig24.sh name ziel : EXR entwickeln -> Überschriften -> 3D-End-Screen -> Ton
set -e
pgrep -f "http.server 8123" >/dev/null || (nohup setsid python3 -m http.server 8123 >/dev/null 2>&1 &); sleep 2
python3 shot24.py $1 full
ES=/home/claude/hoverpoint-social/werkstatt/kino3d/end-screen/End-Screen-3D.mp4
ffmpeg -v error -y -i out/$1.mp4 -i $ES -i out/$2.wav -filter_complex "[0:v]setsar=1,fps=24[a];[1:v]setsar=1,fps=24,trim=duration=6,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -b:v 3900k -maxrate 7500k -bufsize 9000k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest "out/$3"
ffmpeg -v error -y -i out/$1.mp4 -vf "crop=1080:900:0:700,blackdetect=d=0.03:pix_th=0.06" -an -f null - 2>&1 | grep black_start || true
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of csv=p=0 "out/$3"
ffmpeg -v error -y -i "out/$3" -vf "fps=1/2,scale=250:-1,tile=8x3" -frames:v 1 /tmp/l/kb_$1.jpg
