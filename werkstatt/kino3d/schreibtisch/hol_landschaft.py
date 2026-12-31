# Echte Landschaft von swisstopo holen: python hol.py NAME E0 E1 N0 N1 (km) NAHE0 NAHE1 NAHN0 NAHN1   -> NAME/dem_*.npy, ortho_*.jpg
import sys,os,json,urllib.request,numpy as np,rasterio,concurrent.futures as cf
from rasterio.enums import Resampling
from PIL import Image
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='2')
if os.path.exists(os.path.expanduser('~/.ccr/ca-bundle.crt')):os.environ['CURL_CA_BUNDLE']=os.path.expanduser('~/.ccr/ca-bundle.crt')
N=sys.argv[1];E0,E1,N0,N1,a,b,c,d=map(int,sys.argv[2:10]);os.makedirs(N,exist_ok=True);B='https://data.geo.admin.ch/api/stac/v0.9/collections/'
from pyproj import Transformer
T=Transformer.from_crs(2056,4326,always_xy=True)
def items(col):
    x0,y0=T.transform(E0*1000+5,N0*1000+5);x1,y1=T.transform(E1*1000-5,N1*1000-5);u=f'{B}{col}/items?bbox={x0},{y0},{x1},{y1}&limit=100';o={}
    while u:
        j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'hoverpoint'}),timeout=60))
        for f in j['features']:
            j_,k=f['id'].split('_')[-2:]
            if k not in o or o[k][0]<j_:o[k]=(j_,f['assets'])
        u=next((l['href'] for l in j.get('links',[]) if l['rel']=='next'),None)
    return o
OR,AL,SU=[items('ch.swisstopo.'+c) for c in('swissimage-dop10','swissalti3d','swisssurface3d-raster')];print(len(OR),len(AL),len(SU),{v[0] for v in OR.values()})
pick=lambda A,s:next((v['href'] for k,v in A[1].items() if s in k and k.endswith('.tif')),None) if A else None
def lade(u,px,rs):
    for i in range(3):
        try:
            with rasterio.open('/vsicurl/'+u) as r:return r.read(out_shape=(r.count,px,px),resampling=rs)
        except Exception as e:x=e
    print('FEHLT',u,x);return None
def tu(k):
    e,n=map(int,k.split('-'))
    if not(E0<=e<E1 and N0<=n<N1):return
    nah=a<=e<b and c<=n<d
    if not os.path.exists(f'{N}/ortho_{k}.jpg') and k in OR:
        g_=(8192 if k in os.environ.get('GROSS','').split(',') else 4096) if nah else 500;o=lade(pick(OR[k],'_0.1_' if nah else '_2_'),g_,Resampling.average)
        if o is not None:Image.fromarray(o[:3].transpose(1,2,0)).save(f'{N}/ortho_{k}.jpg',quality=93)
    if not os.path.exists(f'{N}/dem_{k}.npy') and k in AL:
        h=lade(pick(AL[k],'_2_'),500,Resampling.average)
        if h is not None:np.save(f'{N}/dem_{k}.npy',h[0].astype('f4'))
    if nah and k in SU and not os.path.exists(f'{N}/dsm_{k}.npy'):
        h=lade(pick(SU[k],'_0.5_'),1000,Resampling.nearest)
        if h is not None:np.save(f'{N}/dsm_{k}.npy',h[0].astype('f4'))
with cf.ThreadPoolExecutor(6) as p:list(p.map(tu,sorted(set(OR)|set(AL))))
