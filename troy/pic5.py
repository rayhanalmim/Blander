"""Extras for the YouTube picture of film 5: light for Medusa, burning green eyes, green sparks. The film itself does not use it."""
from giants5 import *; from far import cards, blob; import snake as sn
def pic(q, t, d, C):
    W = C.to_quaternion().to_matrix(); F0 = C.translation; rt, up, fw = W.col[0].normalized(), W.col[1].normalized(), -W.col[2].normalized(); T = math.tan(math.radians(d["cam"]["fov"]) / 2); view = lambda x, y, z: F0 + (fw + rt * x * T * 16 / 9 + up * y * T) * z
    for at, to, size, col, w in q.get("lights", ()): area("piclight", tuple(view(*at)), tuple(view(*to)), size, tuple(col), w)
    G = (.10, 1., .26)
    if q.get("sun"): sun(tuple(q["sun"][:3]), q["sun"][3], (1., .60, .30), 1.)   # evening light on the city, the horse and the faces
    for m in bpy.data.materials:   # her eyes burn: more light in the iris, a green shine and a long flare in front of them
        if not m.use_nodes: continue
        e = {n.label: Vector([k.default_value for k in n.inputs]) for n in m.node_tree.nodes if n.type == "COMBXYZ" and n.label in ("cl", "cr")}
        if len(e) < 2 or (e["cl"] - F0).length > 3: continue
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); f = b.inputs["Emission Strength"]
        if not m.get("pic"): m["pic"] = 1; L = f.links[0].from_socket if f.is_linked else None; u = m.node_tree.nodes.new("ShaderNodeMath"); u.operation = "MULTIPLY"; u.inputs[1].default_value = q.get("burn", 2.2); (m.node_tree.links.new(L, u.inputs[0]) if L else setattr(u.inputs[0], "default_value", f.default_value)); m.node_tree.links.new(u.outputs[0], f)
        for k, c in e.items(): p = c + (F0 - c).normalized() * .06; r = q.get("shine", .045); cards("eyeglow" + k, blob(2.4), [(p, rt * r, up * r, G)], q.get("glow", .42)); cards("eyeflare" + k, blob(3.), [(p + (F0 - c).normalized() * .004, rt * r * 2.6, up * r * .09, G)], q.get("glow", .42) * 2.2); o = bpy.data.lights.new("eyel", "POINT"); o.energy = q.get("eyew", .05); o.color = G; o.shadow_soft_size = .01; l = bpy.data.objects.new("eyel", o); bpy.context.scene.collection.objects.link(l); l.location = p
    rg = np.random.default_rng(3); n = int(q.get("sparks", 0))
    if n: z = rg.uniform(.7, 12, n); sn.dots(A([tuple(view(rg.uniform(-1.05, 1.05), rg.uniform(-1, 1), k)) for k in z]), z * .0010 * rg.uniform(.5, 2.2, n), m_glow("#5dff7a", 7.), 1.6, "sparks")
