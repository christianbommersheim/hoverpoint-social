# fertig.sh name ziel  -> Überschriften, Schlussbild, Ton
set -e
python3 shot.py $1 full
printf "file '$PWD/out/$1.mp4'\nfile '$PWD/out/endcard.mp4'\n" > /tmp/c_$1.txt
ffmpeg -v error -y -f concat -safe 0 -i /tmp/c_$1.txt -i out/$1.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 4000k -maxrate 7000k -bufsize 9000k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest "out/$2"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of csv=p=0 "out/$2"
ffmpeg -v error -y -i "out/$2" -vf "fps=1/2,scale=250:-1,tile=8x3" -frames:v 1 /tmp/l/kb_$1.jpg
