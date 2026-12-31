# Prueft, ob Chromium im Container die Nvidia-Karte fuer WebGL nutzt, und misst einen schweren Shader
import time,subprocess,glob,os
from playwright.sync_api import sync_playwright
print(subprocess.run('nvidia-smi -L; ls /usr/local/nvidia/lib64 | grep -i -E "egl|glx|vulkan|GLES" | head -20; ls /usr/share/glvnd/egl_vendor.d /etc/vulkan/icd.d 2>&1',shell=True,capture_output=True,text=True).stdout,flush=True)
H='''<canvas id=c width=1080 height=1920></canvas><script>
const g=c.getContext('webgl2',{preserveDrawingBuffer:true});const e=g&&g.getExtension('WEBGL_debug_renderer_info');window.R=g?(e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER)):'kein webgl2';
if(g){const s=(t,x)=>{const q=g.createShader(t);g.shaderSource(q,x);g.compileShader(q);return q};const p=g.createProgram();g.attachShader(p,s(g.VERTEX_SHADER,'#version 300 es\\nvoid main(){vec2 v=vec2(gl_VertexID%2*4-1,gl_VertexID/2*4-1);gl_Position=vec4(v,0,1);}'));g.attachShader(p,s(g.FRAGMENT_SHADER,'#version 300 es\\nprecision highp float;out vec4 o;uniform float t;void main(){vec3 q=vec3(gl_FragCoord.xy*.01,t);float a=0.;for(int i=0;i<160;i++){q=sin(q.yzx*1.7+q)+.3*cos(q.zxy*2.1);a+=dot(q,q);}o=vec4(fract(a*.01),q.x,q.y,1);}'));g.linkProgram(p);g.useProgram(p);window.F=n=>{const u=g.getUniformLocation(p,'t'),b=new Uint8Array(4),t=performance.now();for(let i=0;i<n;i++){g.uniform1f(u,i);g.drawArrays(g.TRIANGLES,0,3);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,b)}return (performance.now()-t)/n}}
</script>'''
V={'software':['--use-angle=swiftshader','--enable-unsafe-swiftshader'],'egl':['--use-angle=gl-egl','--use-gl=angle'],'vulkan':['--use-angle=vulkan','--enable-features=Vulkan','--disable-vulkan-surface']}
with sync_playwright() as p:
    for n,a in V.items():
        try:
            b=p.chromium.launch(channel='chromium',args=a+['--ignore-gpu-blocklist','--no-sandbox']);g=b.new_page();g.set_content(H);r=g.evaluate('R');z=g.evaluate('window.F?F(3):-1');print('WEBGL',n,'|',r,'|',round(z,1),'ms je Bild',flush=True);b.close()
        except Exception as e:print('WEBGL',n,'FEHLER',str(e)[:300],flush=True)
