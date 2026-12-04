# lightproxy.py (Blender): WORK/fig4.obj (the sculpt, ~350 000 triangles, one 'g' per part) -> the LIGHT shape landstalker/data/proxies/ship_493_fig.obj:
# body / head / dress collapse-decimated to LP_<PART> triangles each (the light works on 4 unit columns and game pixels; the old figure was ~50 000 in total),
# wings and spear kept as they are (thin feather blades and a thin shaft break under decimation).  env LP_IN, LP_OUT.
import bpy, os
E = os.environ.get; T = {"body": int(E("LP_BODY", "7000")), "head": int(E("LP_HEAD", "7000")), "dress": int(E("LP_DRESS", "9000"))}
groups = {}; cur = None; V = []
for l in open(E("LP_IN")):
    if l.startswith("g "): cur = l.split()[1]; groups[cur] = []
    elif l.startswith("v "): V.append(tuple(map(float, l.split()[1:4])))
    elif l.startswith("f "): groups[cur].append([int(t) - 1 for t in l.split()[1:]])
bpy.ops.wm.read_factory_settings(use_empty=True)
out = open(E("LP_OUT"), "w"); out.write("# ship figurehead, rooms 493..497: LIGHT shape of the sculpt (remake/recipes/figurehead_493: sculpt3.py -> lightproxy.py), game coordinates\n"); base = 1; tot = 0
for name, F in groups.items():
    used = sorted({i for f in F for i in f}); idx = {v: k for k, v in enumerate(used)}
    me = bpy.data.meshes.new(name); me.from_pydata([V[i] for i in used], [], [[idx[i] for i in f] for f in F]); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if name in T and len(F) > T[name]:
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        d = ob.modifiers.new("d", "DECIMATE"); d.ratio = T[name] / len(F); bpy.ops.object.modifier_apply(modifier="d")
        t = ob.modifiers.new("t", "TRIANGULATE"); bpy.ops.object.modifier_apply(modifier="t"); ob.select_set(False)
    m = ob.data; out.write("g %s\n" % name)
    for v in m.vertices: out.write("v %.3f %.3f %.3f\n" % tuple(v.co))
    for p in m.polygons: out.write("f " + " ".join(str(base + i) for i in p.vertices) + "\n")
    base += len(m.vertices); tot += len(m.polygons); print("part", name, len(F), "->", len(m.polygons))
out.close(); print("lightproxy done", tot)
