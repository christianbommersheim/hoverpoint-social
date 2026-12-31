# baut film4.js / world4.js / sky4.js (Nacht: Fenster gehen nacheinander an, Sterne, gruenes Blinklicht beleuchtet die Umgebung)
w=open('world2.js').read()
def r(s,a,b,n=1):
    assert s.count(a)>=1,a[:60];return s.replace(a,b)
w=r(w,'*nite*step(.22,h1(vec2(ci*3.+D.w*31.,fl+D.w*7.)))','*smoothstep(0.,.03,nite*.62-h1(vec2(ci*3.+D.w*31.,fl+D.w*7.))-.01)*step(.02,nite)')
w=r(w,'uniform float zt,E,nite;','uniform float zt,E,nite;uniform vec4 bli,schein;uniform vec3 scF;')
w=r(w,'return c;}\n`;','{vec3 q=bli.xyz-P;float d2=dot(q,q);c+=alb*vec3(.03,1.,.22)*bli.w*max(dot(N,normalize(q)),.12)/(d2+.02);q=schein.xyz-P;d2=dot(q,q);c+=alb*scF*schein.w*max(dot(N,normalize(q)),0.)/(d2+.01);}return c;}\n`;')
w=r(w,'export const U={','export const U={bli:{value:new T.Vector4(0,0,0,0)},schein:{value:new T.Vector4(0,0,0,0)},scF:{value:new T.Color(.45,.8,1.)},stern:{value:0},')
open('world4.js','w').write(w)
s=open('sky2.js').read().replace('./world2.js','./world4.js')
s=r(s,'uniform vec3 sun;uniform sampler2D seaT;void main(){','uniform vec3 sun;uniform sampler2D seaT,nt;uniform float stern;float h3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}float st(vec3 r,float n,float th,float sz){vec3 p=r*n,b=floor(p);float s=0.;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){vec3 c=b+vec3(i,j,k);float h=h3(c);if(h<th)continue;vec3 q=normalize(c+.2+.6*vec3(h3(c+7.),h3(c+13.),h3(c+29.)));float d=length(cross(r,q))/sz;s+=exp(-d*d)*pow((h-th)/(1.-th),2.5);}return s;}void main(){')
s=r(s,'if(sea>.5){vec4 v','if(stern>0.){vec3 mw=normalize(vec3(.55,.42,.72));float b=dot(r,mw);float nn=texture(nt,r.xz*.9+r.y*.4).r*.6+texture(nt,r.zy*2.3).g*.4;float band=exp(-b*b*16.)*(.35+1.3*nn*nn);float ho=smoothstep(.05,.45,r.y);c+=stern*ho*(vec3(.95,1.,1.15)*(st(r,46.,.975,.00085)*7.+st(r,120.,.965,.00052)*3.0*(1.+3.*band))+vec3(.30,.36,.52)*band*.055);}if(sea>.5){vec4 v')
s+='''
export function nachtHimmel(rn,o){const rt=new T.WebGLRenderTarget(2048,768,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,wrapS:T.RepeatWrapping});const m=new T.ShaderMaterial({glslVersion:T.GLSL3,depthTest:false,uniforms:{g:{value:o.glow},gc:{value:new T.Color(...o.gc)},z:{value:new T.Color(...o.zen)},h:{value:new T.Color(...o.hor)},k:{value:o.k||1},n3:{value:get3()},cl:{value:o.cl||0}},vertexShader:'out vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`precision highp float;precision highp sampler3D;in vec2 u;out vec4 O;uniform vec3 g,gc,z,h;uniform float k,cl;uniform sampler3D n3;void main(){float az=(u.x-.5)*6.2831853,el=u.y*1.5707963;vec3 r=vec3(cos(el)*cos(az),sin(el),cos(el)*sin(az));vec3 c=mix(h,z,1.-exp(-r.y*3.6));float a=dot(normalize(r.xz),normalize(g.xz))*.5+.5;c+=gc*exp(-r.y*8.5)*pow(a,3.);if(cl>0.){vec2 q=r.xz/(r.y+.12);float n=texture(n3,vec3(q*.10,.3)).r*.6+texture(n3,vec3(q*.31,.6)).g*.4;float m=smoothstep(.50,.72,n+cl*.25-.1)*smoothstep(.0,.10,r.y)*smoothstep(.75,.25,r.y);c=mix(c,c*.55+gc*.16*exp(-r.y*3.)*(.4+a),m*.8);}O=vec4(c*k,1.);}`});const q=new T.Mesh(new T.PlaneGeometry(2,2),m);rn.setRenderTarget(rt);rn.render(q,new T.Camera());const s=[0,1,2].map(i=>(o.zen[i]*.7+o.hor[i]*.3)*(o.k||1)),h=[0,1,2].map(i=>(o.hor[i]*.7+o.gc[i]*.25)*(o.k||1));return{tex:rt.texture,sun:o.mond.clone().normalize(),sky:s,hor:h}}
'''
open('sky4.js','w').write(s)
f=open('film2.js').read().replace('./world2.js','./world4.js').replace('./sky2.js','./sky4.js').replace('import {get3,bakeSky,skyMesh}','import {nachtHimmel,get3,bakeSky,skyMesh}')
f="import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';\n"+f
i=f.index("window.start=async");f=f[:i]+open('n.js').read()+"\n"+f[i:]
f=f.replace('F=films[id]()','await ladeN();F=films[id]()')
open('film4.js','w').write(f)
