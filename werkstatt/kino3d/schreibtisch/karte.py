# Grafikkarte einschalten (GPU=1). Ohne Karte bricht der Lauf ab, statt langsam weiterzurechnen.
import os,bpy
def an(sc):
    if not os.environ.get('GPU'):return
    p=bpy.context.preferences.addons['cycles'].preferences
    for art in('OPTIX','CUDA'):
        try:p.compute_device_type=art;p.get_devices()
        except Exception as e:print(art,e);continue
        g=[d for d in p.devices if d.type==art]
        if g:
            for d in p.devices:d.use=d.type==art
            sc.cycles.device='GPU';sc.cycles.denoiser='OPENIMAGEDENOISE'
            if hasattr(sc.cycles,'denoising_use_gpu'):sc.cycles.denoising_use_gpu=True
            print('Karte',art,[d.name for d in g],flush=True);return
    raise SystemExit('KEINE GRAFIKKARTE')
