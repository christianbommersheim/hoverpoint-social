# Welt: Foto-Sonnenaufgang mit Bodennebel. Sonne im Bild bei u=.599, Höhe 8 Grad; Zielrichtung: -30 Grad (links) von +y
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;wt=W.node_tree;en=wt.nodes.new('ShaderNodeTexEnvironment');en.image=bpy.data.images.load('/home/claude/ph/spruit_sunrise/sauber2.hdr');bg=wt.nodes['Background'];tcw=wt.nodes.new('ShaderNodeTexCoord');mpw=wt.nodes.new('ShaderNodeMapping')
ZA=math.radians(90+30);UA=math.pi-.599*2*math.pi+0   # Blender: Bildmitte = -x-Richtung wird unten am Bild nachgemessen
mpw.inputs['Rotation'].default_value=(0,0,-(ZA-UA));wt.links.new(tcw.outputs['Generated'],mpw.inputs[0]);wt.links.new(mpw.outputs[0],en.inputs[0]);wt.links.new(en.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1;W.cycles.sampling_method='MANUAL';W.cycles.sample_map_resolution=4096
so=Vector((math.cos(ZA)*math.cos(.14),math.sin(ZA)*math.cos(.14),math.sin(.14)))
sl=bpy.data.lights.new('sonne','SUN');sl.energy=2.4;sl.color=(1,.70,.40);sl.angle=math.radians(1.2);o=bpy.data.objects.new('sonne',sl);C.objects.link(o);o.rotation_euler=(-so).to_track_quat('-Z','Y').to_euler()
for n in('kz_sonne','kz_himmel','an_gegen','an_himmel'):
  o=bpy.data.objects.get(n)
  if o and EI=='K':o.data.energy*=1.7
  if o and EI=='Z' and n[:2]=='kz':o.data.energy*=.12
  if o:o.data.energy*=dict(kz_sonne=.45,kz_himmel=.85,an_gegen=.8,an_himmel=.9)[n]
# Traktor steht im Dunst
for m in {m for o in TL if o.type=='MESH' for m in o.data.materials if m and m.node_tree}:
  t=m.node_tree;ou=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL'),None)
  if not ou or not ou.inputs[0].is_linked:continue
  a=ou.inputs[0].links[0].from_socket;em=t.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.75,.50,.30,1);em.inputs[1].default_value=.55;mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.34 if 'glow' not in m.name else .1;t.links.new(a,mx.inputs[1]);t.links.new(em.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],ou.inputs[0])
if EI=='K':
  l_=bpy.data.lights.new('innen','AREA');l_.size=.22;l_.energy=.55;l_.color=(1,.80,.58);o=bpy.data.objects.new('innen',l_);C.objects.link(o);o.location=(-.02,-.235,.30);o.rotation_euler=(Vector((.03,-.05,.05))-o.location).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
if EI=='Z':   # Himmelslicht von vorn auf Kiste und Gras im Schatten
  l_=bpy.data.lights.new('vorn','AREA');l_.size=3;l_.energy=95;l_.color=(.80,.88,1);o=bpy.data.objects.new('vorn',l_);C.objects.link(o);o.location=(1.6,-3.6,3.0);o.rotation_euler=(Vector((.35,-.7,.1))-o.location).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
  l_=bpy.data.lights.new('innen','AREA');l_.size=.34;l_.energy=2.2;l_.color=(1,.80,.58);o=bpy.data.objects.new('innen',l_);C.objects.link(o);o.location=(.06,-.10,.385);o.rotation_euler=(Vector((.0,.0,.05))-o.location).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
