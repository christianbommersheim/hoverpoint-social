from uhr import *
bpy.ops.wm.read_factory_settings(use_empty=True);himmel(-60);s=bildner(2560,720,16,-.5);bpy.context.scene.camera.data.sensor_height=36
s('/tmp/live.png',(0,0,0),(.25,-1,-.16),40,22)
