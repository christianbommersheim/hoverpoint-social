from build import *
P=[('22',3.0,7.6),('15',0.3,4.9),('22',11.6,16.2),('15',4.6,9.2),('24',7.0,11.1),('still','photo.png',4.6)]
tmp=[]
for i,p in enumerate(P):
    t=f'b{i}.mp4'
    if p[0]=='still': still(p[1],p[2],t)
    else: clip(V[p[0]],p[1],p[2],t,audio=False)
    tmp.append(t)
card('ctab.png',[('Lust drauf?',110,'white'),('Kurs beim ProFlyCenter,\nder offiziellen DJI Academy.',52,'#F5B23E'),('Jeden Flug planen\nmit Hoverpoint.',52,'#0DB5CB'),('Link in der Beschreibung',40,'#9AA5B1')])
still('ctab.png',4.6,'b6.mp4');tmp.append('b6.mp4')
concat(tmp,'B_raw.mp4')
import itertools
d=[float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',x])) for x in tmp]
cum=list(itertools.accumulate(d));print([round(x,2) for x in cum])
txt=['POV: Du darfst die\\N'+AM+'Matrice 5T'+W+' fliegen.','Wärmebild live\\Nauf der Fernsteuerung.','Vorher in '+AM+'Hoverpoint'+W+':\\NLuftraum checken.','Und hoch auf\\N'+AM+'100 Meter.','Training im '+AM+'ProFlyCenter'+W+',\\Nder DJI Academy.','Holger und ich\\Nnach dem Flug.']
st=[0]+cum
tt=[(st[i]+0.15,st[i+1]-0.1,'Title',txt[i]) for i in range(6)]
make_ass('b.ass',[],tt)
open('cuts.json','w').write(json.dumps([round(x,2) for x in cum]))
