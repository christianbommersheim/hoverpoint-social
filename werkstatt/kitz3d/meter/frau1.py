# Anna, Fassung 2: eigenes Gesicht (MakeHuman-Formen, CC0) -> frau.blend
s=open('/home/claude/mh/frau0.py').read()
s=s.replace("age=.50","age=.58").replace("muscle=.50","muscle=.52").replace("weight=.46","weight=.50").replace("cupsize=.42","cupsize=.36")
a,b=s.split("r=HumanService.add_builtin_rig",1)
a+='''
import os
T='/home/claude/mh/mpfb2/src/mpfb/data/targets/'
F={'head/head-oval':.35,'head/head-age-incr':.10,'head/head-fat-incr':.08,'chin/chin-width-decr':.15,'chin/chin-height-decr':.12,'chin/chin-prominent-incr':.12,'chin/chin-jaw-drop-decr':.15,
'nose/nose-scale-horiz-decr':.30,'nose/nose-hump-incr':.16,'nose/nose-point-up':.18,'nose/nose-point-width-decr':.25,'nose/nose-scale-depth-decr':.10,
'mouth/mouth-scale-horiz-incr':.22,'mouth/mouth-upperlip-volume-incr':.30,'mouth/mouth-lowerlip-volume-incr':.38,'mouth/mouth-cupidsbow-incr':.35,'mouth/mouth-angles-up':.20,'mouth/mouth-laugh-lines-in':.22,'mouth/mouth-dimples-in':.15,
'expression/units/caucasian/mouth-corner-puller':.16,'expression/units/caucasian/eyebrows-left-up':.14,'expression/units/caucasian/eyebrows-right-inner-up':.10}
for s_,k in(('l',1.0),('r',.86)):
  F.update({f'cheek/{s_}-cheek-bones-incr':.40*k,f'cheek/{s_}-cheek-volume-incr':.10,f'eyes/{s_}-eye-scale-incr':.30,f'eyes/{s_}-eye-height2-incr':.20*k,f'eyes/{s_}-eye-bag-incr':.22*k,f'eyes/{s_}-eye-corner2-up':.15*k})
F.update({'expression/units/caucasian/eye-left-closure':.20,'expression/units/caucasian/eye-right-closure':.22})
for n,w in F.items():
  p=T+n+'.target.gz'
  if not os.path.exists(p):print('FEHLT',n);continue
  TargetService.load_target(h,p,weight=w,name=n.split('/')[-1])
'''
exec(a+"r=HumanService.add_builtin_rig"+b)
