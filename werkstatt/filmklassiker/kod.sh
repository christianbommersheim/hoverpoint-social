cd /home/claude/w; v=$1; Z=out/$2.mp4
C="-colorspace bt709 -color_primaries bt709 -color_trc bt709"; F="-vf hqdn3d=1:0.7:2:2,format=yuv420p"
ffmpeg -v error -y -i out/${v}_tv.mp4 $F -c:v libx264 -preset medium -b:v 1980k -maxrate 5000k -bufsize 8000k $C -pass 1 -passlogfile out/$v -an -f mp4 /dev/null
ffmpeg -v error -y -i out/${v}_tv.mp4 -i out/$v.wav $F -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 1980k -maxrate 5000k -bufsize 8000k $C -pass 2 -passlogfile out/$v -c:a aac -b:a 160k -t 90 -movflags +faststart $Z.tmp.mp4 && mv $Z.tmp.mp4 $Z && ffprobe -v error -show_entries format=duration,size -of csv=p=0 $Z
