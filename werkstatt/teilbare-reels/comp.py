import json,subprocess,sys
R=json.load(open('/home/claude/pfc/rows.json'))
A={'Grundlagen':'Grundlagen','STS':'STS','BOS':'BOS','A2':'A2-vor-Ort','Refresh':'A2-Refresh'}
C={'Grundlagen':[(483,13),(505,1),(502,2),(473,1),(483,20),(372,5)],
'A2':[(353,5),(505,6),(411,9),(372,9),(428,6),(408,5)],
'STS':[(437,1),(505,2),(428,8),(388,2),(551,1),(442,7)],
'BOS':[(12,1),(505,6),(437,8),(526,5),(526,9),(526,0)],
'Refresh':[(385,2),(505,1),(483,2),(473,1),(372,25),(408,5)]}
DU=[3.9,3.9,3.9,3.9,3.9,7.8]
T=[('bar',0,27.3),('g1',0,11.7),('s1a',0,3.9),('s1b',.7,3.9),('s2a',3.9,11.7),('s2b',4.7,11.7),('s2c',5.8,11.7),('g2',11.7,19.5),('s3a',11.7,19.5),('s3f0',12.3,19.5),('s3f1',12.9,19.5),('s3f2',13.5,19.5),('s3f3',14.1,19.5),('s4a',19.5,27.3),('s4b',19.8,27.3),('s4c0',20.6,27.3),('s4c1',21.6,27.3),('s4c2',22.6,27.3)]
for k in sys.argv[1:]:
    c=['ffmpeg','-v','error','-y'];f=[]
    for i,((n,s),d) in enumerate(zip(C[k],DU)):
        x=R[n];s=max(0,min(s,x['dur']-d-.1));av=x['dur']-s
        c+=['-ss',str(s),'-t',str(d+.2),'-i',x['file']]
        slow=max(1,d/av*1.02)
        f.append(f'[{i}:v]setpts={slow}*(PTS-STARTPTS),scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=duration={d},setpts=PTS-STARTPTS,format=yuv420p[c{i}]')
    c+=['-framerate','30','-i','lay/end/%03d.jpg','-i',f'/home/claude/kr/{A[k]}.mp4']
    f.append('[6:v]setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=9,trim=duration=9.1,setpts=PTS-STARTPTS[c6]')
    f.append(''.join(f'[c{i}]' for i in range(7))+'concat=n=7:v=1:a=0[b0]')
    # Reihenfolge: Verlaeufe unten, Leiste oben
    o=[t for t in T if t[0][0]=='g' or t[0]=='s4a']+[t for t in T if t[0][0]=='s' and t[0]!='s4a']+[T[0]]
    for j,(l,a,z) in enumerate(o):
        c+=['-loop','1','-framerate','30','-t','28','-i',f'lay/{k}/{l}.png']
        q=8+j;fade='' if a in(0,3.9,11.7,19.5) else f',fade=in:st={a}:d=0.3:alpha=1'
        dy='0' if not fade else f"'if(lt(t,{a}+0.3),30*(1-(t-{a})/0.3),0)'"
        f.append(f'[{q}:v]format=rgba{fade}[l{j}]')
        f.append(f"[b{j}][l{j}]overlay=0:{dy}:enable='gte(t,{a})*lt(t,{z})':eof_action=pass[b{j+1}]")
    c+=['-filter_complex',';'.join(f),'-map',f'[b{len(o)}]','-map','7:a','-c:a','copy','-t','36.4','-c:v','libx264','-crf','20','-maxrate','4.8M','-bufsize','9M','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',f'out/{k}.mp4']
    subprocess.run(c,check=True);print(k,flush=True)
