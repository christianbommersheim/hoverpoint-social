# CityGML (swissBUILDINGS3D 3.0) -> gebaeude_zuerich.npz: Dreiecke, Dach/Wand, Gebaeudenummer. Koordinaten relativ zu 2683600/1257400
import re,glob,numpy as np,mapbox_earcut as ec
EC,NC=2683600,1257400;CX,CY=2683350,1256020;V=[];T=[];K=[];B=[];nv=0;nb=0
for f in sorted(glob.glob('c4*/*.gml')):
    s=open(f).read()
    for b in re.split(r'<bldg:Building ',s)[1:]:
        m=re.search(r'<gml:posList>([\d.]+) ([\d.]+)',b)
        if not m:continue
        x,y=float(m[1]),float(m[2])
        if np.hypot(x-CX,y-CY)>3300 or (x<CX-250):continue
        nb+=1
        for art,t in re.findall(r'<bldg:(Roof|Wall)Surface(.*?)</bldg:\1Surface>',b,re.S):
            for pg in re.findall(r'<gml:Polygon.*?</gml:Polygon>',t,re.S):
                R=[np.array(q.split(),float).reshape(-1,3)[:-1] for q in re.findall(r'<gml:posList>(.*?)</gml:posList>',pg,re.S)];R=[r for r in R if len(r)>2]
                if not R:continue
                P=np.concatenate(R)-[EC,NC,0]
                if len(P)==3:tr=np.array([[0,1,2]])
                else:
                    a=R[0];n=np.abs(np.sum(np.cross(a-a[0],np.roll(a,-1,0)-a[0]),0));ax=int(n.argmax());Q=np.delete(P,ax,1);tr=ec.triangulate_float64(Q,np.cumsum([len(r) for r in R]).astype('u4')).reshape(-1,3)
                V.append(P);T.append(tr+nv);K+=[art=='Wall']*len(tr);B+=[nb]*len(tr);nv+=len(P)
V=np.concatenate(V).astype('f4');T=np.concatenate(T).astype('i4');np.savez_compressed('/home/claude/geo/gebaeude_zuerich.npz',v=V,t=T,wand=np.array(K),b=np.array(B,'i4'));print(nb,len(V),len(T),V.min(0),V.max(0))
