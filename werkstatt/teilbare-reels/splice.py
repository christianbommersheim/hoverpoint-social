import subprocess,sys,os
# splice.py <eingang.mp4> <schnitt_s> <ausgang.mp4> : Inhalt bis Schnitt + Schlussbild (out/endcard.mp4, out/endcard_n.wav)
src,cut,dst=sys.argv[1],float(sys.argv[2]),sys.argv[3];EC=sys.argv[4] if len(sys.argv)>4 else 'endcard'
r=lambda c:subprocess.run(c,shell=True,check=True)
enc='-c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -r 30'
r(f'ffmpeg -v error -y -i "{src}" -t {cut} -an {enc} /tmp/sp_a.mp4')
r(f'ffmpeg -v error -y -i out/{EC}.mp4 {enc} /tmp/sp_b.mp4')
open('/tmp/sp.txt','w').write("file '/tmp/sp_a.mp4'\nfile '/tmp/sp_b.mp4'\n")
r('ffmpeg -v error -y -f concat -safe 0 -i /tmp/sp.txt -c copy /tmp/sp_v.mp4')
r(f'ffmpeg -v error -y -i "{src}" -i out/{EC}_n.wav -filter_complex "[0:a]atrim=0:{cut},afade=t=out:st={cut-0.35}:d=0.35,asetpts=N/SR/TB[a0];[1:a]aresample=48000[a1];[a0][a1]concat=n=2:v=0:a=1[a]" -map "[a]" -c:a aac -b:a 192k /tmp/sp_a.m4a')
r(f'ffmpeg -v error -y -i /tmp/sp_v.mp4 -i /tmp/sp_a.m4a -map 0:v -map 1:a -c copy -shortest -movflags +faststart "{dst}.tmp.mp4"')
os.rename(dst+'.tmp.mp4',dst)
