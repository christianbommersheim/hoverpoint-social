# Entwicklung: Glanz, Farbe, Vignette, Korn, auf 1080x1920
import cv2,numpy as np,sys
def ent(a,b,t=1,W=1080):
    i=cv2.imread(a).astype('f4')/255;H=W*16//9
    if i.shape[1]!=W:i=cv2.resize(i,(W,H),interpolation=cv2.INTER_LANCZOS4);i=i+(i-cv2.GaussianBlur(i,(0,0),1.1))*.45
    i=np.clip(i,0,1);h=np.clip(i-.70,0,1);k=W/1080;i=i+cv2.GaussianBlur(h,(0,0),14*k)*.22*np.array([.75,.9,1.1],'f4')+cv2.GaussianBlur(h,(0,0),70*k)*.30*np.array([.55,.85,1.15],'f4')
    l=(i@np.array([.07,.72,.21],'f4'))[...,None];s=np.clip(1-l*2.2,0,1);w=np.clip(l*1.6-.6,0,1);i=i+s*np.array([.014,.004,-.006],'f4')+w*np.array([-.095,-.022,.025],'f4')
    i=1-(1-np.clip(i,0,None))/(1+.0);i=np.where(i>.8,.8+.2*np.tanh((i-.8)/.2),i);l=i.mean(-1,keepdims=True);i=l+(i-l)*1.22;i=(i-.42)*1.06+.42
    y,x=np.ogrid[-1:1:H*1j,-1:1:W*1j];i=i*(1-.20*np.clip(x**2*.5+y**2*.5,0,1.1))[...,None].astype('f4');g=np.random.default_rng(t).standard_normal((H,W)).astype('f4');i=i+cv2.GaussianBlur(g,(0,0),.7)[...,None]*.011
    cv2.imwrite(b,np.clip(i*255,0,255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':
    for k in sys.argv[1]:ent(f'/tmp/s_{k}.png',f'/tmp/f_{k}.jpg')
