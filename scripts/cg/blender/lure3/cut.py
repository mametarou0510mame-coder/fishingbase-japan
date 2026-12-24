# ルアーを透明な背景で1枚： python3 cut.py jig|minnow|pencil 出力.png 向き(yaw,pitch,roll 度) 幅 高さ 写す幅m [針の角度]
import bpy, sys, math; sys.path.insert(0, "/home/user/lure3"); import numpy as np
from mathutils import Matrix, Vector
k, out = sys.argv[1:3]; ya, pi_, ro = [math.radians(float(v)) for v in sys.argv[3].split(",")]; W, H = int(sys.argv[4]), int(sys.argv[5]); span = float(sys.argv[6]); hk = float(sys.argv[7]) if len(sys.argv) > 7 else -.6
bpy.ops.wm.read_factory_settings(use_empty=True); import models; r = models.build(k); sc = bpy.context.scene
root = bpy.data.objects.new("r", None); sc.collection.objects.link(root)
for o in r["parts"]: o.parent = root
for i, (e, _) in enumerate(r["swing"]): e.parent = root; e.rotation_euler = (0, .05*(-1 if i else 1), hk if i else -.04) if k == "jig" else (.25*(1 if i else -1), .3, hk*(1 if i else .8))
root.matrix_world = Matrix.Rotation(ya, 4, "Z")@Matrix.Rotation(-pi_, 4, "Y")@Matrix.Rotation(math.pi/2, 4, "X")@Matrix.Rotation(ro, 4, "X")
sc.render.engine = "CYCLES"; sc.cycles.samples = 96; sc.cycles.use_denoising = True; sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - High Contrast"; sc.view_settings.exposure = .0
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; bg = next(x for x in n if x.type == "BACKGROUND")
g = n.new("ShaderNodeNewGeometry"); s = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Incoming"], s.inputs[0]); m = n.new("ShaderNodeMapRange"); m.inputs[1].default_value = 1; m.inputs[2].default_value = -1; l.new(s.outputs["Z"], m.inputs[0]); c = n.new("ShaderNodeValToRGB"); l.new(m.outputs[0], c.inputs[0]); e = c.color_ramp.elements; e[0].color = (.01, .06, .10, 1); e[1].color = (1.5, 1.75, 1.85, 1)
for q, v in ((.42, (.05, .10, .14)), (.55, (.55, .66, .72)), (.70, (.14, .28, .36)), (.82, (.8, .95, 1.0))): x = e.new(q); x.color = (*v, 1)
l.new(c.outputs[0], bg.inputs[0])
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(40), math.radians(-20), 0)); bpy.context.object.data.energy = 4.5; bpy.context.object.data.angle = .05
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_start = .001; cd.lens = 50
d = span*50/36; cam.location = (0, -d, 0); cam.rotation_euler = (math.pi/2, 0, 0)
bpy.ops.object.light_add(type="AREA", location=(-.15, -d*.9, .25)); a = bpy.context.object; a.data.energy = 2.2; a.data.size = .25; a.rotation_mode = "QUATERNION"; a.rotation_quaternion = (-a.location).to_track_quat("-Z", "Y")
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
bpy.context.view_layer.update(); from bpy_extras.object_utils import world_to_camera_view as wv; p = wv(sc, cam, root.matrix_world@Vector(r["eye"])); print("EYE", round(p.x*W), round((1-p.y)*H))
