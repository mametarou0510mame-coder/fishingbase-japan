# 模型だけを白い所で横から写す（参考画像との見くらべ用）： python3 studio.py jig|jigb|minnow|pencil 出力.png [persp]
import bpy, sys, math; import os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, "..")]; import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); import models
k = sys.argv[1]; bk = k == "jigb"; k = k[:3] if bk else k; r = models.build(k); sc = bpy.context.scene
root = bpy.data.objects.new("r", None); sc.collection.objects.link(root)
for o in r["parts"]: o.parent = root
if k == "jig":
    for e, _ in r["swing"]:
        for c_ in e.children: c_.hide_render = len(sys.argv) < 4
for i, (e, tl) in enumerate(r["swing"]): e.parent = root; e.rotation_euler = (0, 0, 0 if k == "jig" else -.35 if k=="minnow" else -.9)
root.rotation_euler = (math.pi/2, 0, math.pi if not bk else 0); 
if bk: pass
sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.render.resolution_x = 1400; sc.render.resolution_y = 560
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; bg = next(x for x in n if x.type == "BACKGROUND")
# 撮影用の箱：明るい天井・暗い帯
g = n.new("ShaderNodeNewGeometry"); s = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Incoming"], s.inputs[0]); m = n.new("ShaderNodeMapRange"); m.inputs[1].default_value = 1; m.inputs[2].default_value = -1; l.new(s.outputs["Z"], m.inputs[0]); c = n.new("ShaderNodeValToRGB"); l.new(m.outputs[0], c.inputs[0]); e = c.color_ramp.elements; e[0].color = (.25, .25, .27, 1); e[1].color = (1, 1, 1, 1)
for q, v in ((.40, .5), (.50, .9), (.62, .45), (.74, 1.)): x = e.new(q); x.color = (v, v, v, 1)
lp = n.new("ShaderNodeLightPath"); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(lp.outputs["Is Camera Ray"], mx.inputs["Factor"]); l.new(c.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (1, 1, 1, 1); l.new(mx.outputs[2], bg.inputs[0])
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(48), math.radians(-12), 0)); bpy.context.object.data.energy = 2.2; bpy.context.object.data.angle = .1
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.type = "ORTHO"; cd.clip_start = .001
cd.ortho_scale = {"jig": .130, "minnow": .185, "pencil": .225}[k]; cam.location = ({"jig": 0, "minnow": -.003, "pencil": .010}[k], -1, {"jig": 0, "minnow": -.016, "pencil": -.02}[k]); cam.rotation_euler = (math.pi/2, 0, 0)
if len(sys.argv) > 3: cd.type = "PERSP"; cd.lens = 60; cam.location = (-.16, -.30, .12); cam.rotation_mode = "QUATERNION"; import mathutils; cam.rotation_quaternion = (mathutils.Vector((-.01, 0, -.008))-cam.location).to_track_quat("-Z", "Y")
sc.render.filepath = sys.argv[2]; bpy.ops.render.render(write_still=True)
