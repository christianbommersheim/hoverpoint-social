# baut film6.js: Die letzte Minute (Wiese, Zeit friert ein)
exec(open('nacht.py').read().split("f=open('film2.js')")[0])
f=open('film2.js').read().replace('./world2.js','./world4.js').replace('./sky2.js','./sky4.js')
f="import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {biene,fell,strae} from './biene.js';\n"+f
i=f.index("window.start=async");f=f[:i]+open('m.js').read()+"\n"+f[i:]
f=f.replace('F=films[id]()','await ladeN();F=films[id]()');assert 'U.time.value=tt;' in f
f=f.replace('U.time.value=tt;','U.time.value=f.zeit??tt;');open('film6.js','w').write(f)
