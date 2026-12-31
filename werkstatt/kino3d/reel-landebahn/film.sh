# Film aus voll/ (Bilder), tv2/ (Titel), ende.png (ende.html), ton.wav: bash film.sh END-SCREEN.mp4 ZIEL.mp4
F="[0]format=gbrp,scale=1080:1920[b];[1]format=gbrap[o];[b][o]overlay=format=gbrp:shortest=1,setsar=1[a];[3]format=gbrap,fade=in:st=1.5:d=0.5:alpha=1[t];[2:v]fps=24,format=gbrp,scale=1080:1920[e0];[e0][t]overlay=format=gbrp:shortest=1,setsar=1[e];[a][e]concat=n=2:v=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"
C="-c:v libx264 -preset slow -b:v 4950k -maxrate 8500k -bufsize 14M -r 24 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
I="-framerate 24 -i voll/%04d.jpg -framerate 24 -i tv2/%04d.png -i $1 -loop 1 -framerate 24 -t 6 -i ende.png"
ffmpeg -y -v error $I -filter_complex "$F" -map "[v]" $C -pass 1 -an -f null /dev/null
ffmpeg -y -v error $I -i ton.wav -filter_complex "$F" -map "[v]" -map 4:a $C -pass 2 -c:a aac -b:a 192k -shortest -movflags +faststart "$2"
