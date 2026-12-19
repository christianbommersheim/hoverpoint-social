from build import *
def seg(vparts,aud,out):
    tmp=[]
    for i,vp in enumerate(vparts):
        t=f'_v{i}.mp4'
        if vp[0]=='still': still(vp[1],vp[2],t)
        else: clip(V[vp[0]],vp[1],vp[2],t,audio=False)
        tmp.append(t)
    concat(tmp,'_vv.mp4')
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','_vv.mp4']))
    if aud: ain=['-ss',str(aud[1]),'-to',str(aud[2]),'-i',V[aud[0]]]
    else: ain=['-f','lavfi','-t',str(dur),'-i','anullsrc=r=48000:cl=stereo']
    run(['ffmpeg','-v','error','-y','-i','_vv.mp4']+ain+['-map','0:v','-map','1:a','-c:v','copy']+AUD+['-t',str(dur),out])
    return dur
S=[]
S.append(seg([('30',0,7.3)],('30',0,7.3),'a1.mp4'))
S.append(seg([('22',3.5,10.9)],('30',7.3,14.7),'a2.mp4'))
S.append(seg([('30',14.7,20.9)],('30',14.7,20.9),'a3.mp4'))
S.append(seg([('still','photo.png',6.5)],('30',20.9,27.4),'a4.mp4'))
S.append(seg([('30',27.4,30.3)],('30',27.4,30.3),'a5.mp4'))
S.append(seg([('22',12.7,18.3)],('22',12.7,18.3),'a6.mp4'))
S.append(seg([('15',0,7.6)],('15',0,7.6),'a7.mp4'))
S.append(seg([('24',0,2.4),('24',7.2,11.0)],('24',0,6.2),'a8.mp4'))
S.append(seg([('still','cta.png',4.0)],None,'a9.mp4'))
concat([f'a{i}.mp4' for i in range(1,10)],'A_raw.mp4')
import itertools;print('segs',[round(x,2) for x in S],'cum',[round(x,2) for x in itertools.accumulate(S)])
