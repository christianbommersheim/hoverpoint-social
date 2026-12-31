import look
def karte():
  if os.environ.get('GPU')!='1':return 'CPU'
  p=bpy.context.preferences.addons['cycles'].preferences
  for art in('OPTIX','CUDA'):
    try:p.compute_device_type=art;p.refresh_devices();d=[x for x in p.devices if x.type==art]
    except Exception as e:print(art,e,flush=True);continue
    if d:
      for x in p.devices:x.use=x.type==art
      S.cycles.device='GPU';return art
  raise SystemExit('keine Grafikkarte')
r=S.render;r.engine='CYCLES';print('Karte',karte(),flush=True);B_=int(os.environ.get('W','1080'));r.resolution_x=B_;r.resolution_y=B_*16//9;r.resolution_percentage=100;r.fps=24
cy=S.cycles;cy.samples=int(os.environ.get('SP','224'));cy.use_adaptive_sampling=True;cy.adaptive_threshold=float(os.environ.get('RAUSCH','.012'));cy.use_denoising=True;cy.max_bounces=6;cy.diffuse_bounces=2;cy.transparent_max_bounces=16;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=6
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(os.environ.get('EX',dict(A=-.5,H=.35,K=.5,F=.6,G=.6,P=.6,M=.2).get(EI,dict(D=-.25,E=-.25).get(EI,-.4))));cd.dof.aperture_blades=9
r.use_motion_blur=True;r.motion_blur_shutter=.5;r.use_persistent_data=True;r.image_settings.file_format='PNG'
ZI=os.environ.get('ZIEL','/tmp/film');os.makedirs(ZI,exist_ok=True)
if os.environ.get('BILDER'):F=[int(x) for x in os.environ['BILDER'].split(',')]
else:F=list(range(F0,F1+1));n=int(os.environ.get('CLOUD_RUN_TASK_COUNT',1));i=int(os.environ.get('CLOUD_RUN_TASK_INDEX',0));F=F[len(F)*i//n:len(F)*(i+1)//n]
F=[f for f in F if not os.path.exists(f'{ZI}/f{f:04d}.jpg')];print(EI,len(F),'Bilder, Aufbau %.0f s'%(time.time()-t_start),flush=True)
for f in F:
  a=time.time();S.frame_set(f);z_=time.time()-a
  if EI=='A':u_=max(0,min(1,(f/24-3.1)/2.0));S.view_settings.exposure=-.5+1.25*u_*u_*(3-2*u_)   # Blende öffnet, wenn die Kamera ins Gras taucht
  cy.seed=f;r.filepath=f'/tmp/b_{EI}.png';bpy.ops.render.render(write_still=True);look.ent(f'/tmp/b_{EI}.png',f'/tmp/b_{EI}.jpg',f);shutil.copyfile(f'/tmp/b_{EI}.jpg',f'{ZI}/f{f:04d}.jpg');print('BILD',EI,f,'%.1f s, davon Szene %.1f'%(time.time()-a,z_),flush=True)
