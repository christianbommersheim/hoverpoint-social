# Film aus voll/ (Bilder), tv/ (Titel), ton.wav, End-Screen: bash film.sh END-SCREEN.mp4 ZIEL.mp4
F="[0]format=gbrp,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4[b];[1]format=gbrap[o];[b][o]overlay=format=gbrp:shortest=1,setsar=1[a];[2:v]fps=24,format=gbrp,scale=1080:1920,setsar=1[e];[a][e]concat=n=2:v=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"
C="-c:v libx264 -preset slow -b:v 5000k -maxrate 8500k -bufsize 14M -r 24 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
I="-framerate 24 -i voll/%04d.jpg -framerate 24 -i tv/%04d.png -i $1"
ffmpeg -y -v error $I -filter_complex "$F" -map "[v]" $C -pass 1 -an -f null /dev/null
ffmpeg -y -v error $I -i ton.wav -filter_complex "$F" -map "[v]" -map 3:a $C -pass 2 -c:a aac -b:a 192k -shortest -movflags +faststart "$2"
