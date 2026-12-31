# Poly Haven (CC0): python3 hol.py model|hdri|tex NAME AUFLOESUNG
import sys,json,os,urllib.request
A,N,R=sys.argv[1:4];g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'hoverpoint-teaser'}),timeout=120).read()
j=json.loads(g(f'https://api.polyhaven.com/files/{N}'));os.makedirs(N,exist_ok=True)
def s(u,p):
    if not os.path.exists(p):os.makedirs(os.path.dirname(p) or '.',exist_ok=True);open(p,'wb').write(g(u))
if A=='hdri':f=j['hdri'][R]['hdr'];s(f['url'],f'{N}/{N}.hdr')
elif A=='model':
    f=j['blend'][R]['blend'];s(f['url'],f'{N}/{N}.blend')
    for k,v in f['include'].items():s(v['url'],f'{N}/{k}')
else:
    for m in('Diffuse','Rough','nor_gl','Displacement'):
        if m in j:e=j[m][R];f=e.get('jpg') or e.get('png');s(f['url'],f"{N}/{m}.{f['url'].split('.')[-1]}")
print(N,sum(os.path.getsize(os.path.join(d,q)) for d,_,x in os.walk(N) for q in x)//1000000,'MB')
