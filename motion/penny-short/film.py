"""PENNY — a 20-second animated short built entirely in code with Blender (bpy).

Everything is procedural: models, materials, lighting, cameras, animation.

    python3 film.py --blend                 # build scene, save penny.blend
    python3 film.py --frames 1,150,240      # render stills
    python3 film.py --range 1 480 --out DIR # render PNG sequence
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
END = 480
YAW0 = math.radians(-17)


# ---------------------------------------------------------------- helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, color, rough=0.5, metal=0.0, sss=0.0, coat=0.0, emit=None, emit_s=0.0):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.4, 0.15, 0.1)
        b.inputs["Subsurface Scale"].default_value = 0.3
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_s
    return m


def finish(o, name, material=None, parent=None, smooth=True, subsurf=0, bevel=0.0):
    o.name = name
    if smooth and o.type == "MESH":
        o.data.shade_smooth()
    if bevel:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 4
        md.limit_method = "ANGLE"
    if subsurf:
        md = o.modifiers.new("sub", "SUBSURF")
        md.levels = md.render_levels = subsurf
    if material:
        o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def sphere(name, loc, r=1.0, scale=(1, 1, 1), **kw):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24)
    o = bpy.context.active_object
    o.scale = scale
    return finish(o, name, **kw)


def cyl(name, loc, r=1.0, depth=1.0, rot=(0, 0, 0), verts=48, **kw):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    return finish(bpy.context.active_object, name, **kw)


def cone(name, loc, r1, r2, depth, rot=(0, 0, 0), caps=True, **kw):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot,
                                    vertices=48, end_fill_type="NGON" if caps else "NOTHING")
    return finish(bpy.context.active_object, name, **kw)


def cube(name, loc, scale, rot=(0, 0, 0), **kw):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = scale
    kw.setdefault("smooth", False)
    return finish(o, name, **kw)


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def tube(name, pts, radius, material, parent=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    sp.use_endpoint_u = True
    sp.order_u = 4
    cu.resolution_u = 12
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(material)
    if parent:
        o.parent = parent
    return o


def aim(o, target, axis="-Z"):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat(axis, "Y").to_euler()


def K(o, path, frame, value, index=-1):
    """Set a property and keyframe it."""
    if index >= 0:
        getattr(o, path)[index] = value
    else:
        setattr(o, path, value)
    o.keyframe_insert(path, frame=frame, index=index)


def KS(o, frame, s):
    """Keyframe scale; s is a float or 3-tuple."""
    K(o, "scale", frame, (s, s, s) if isinstance(s, (int, float)) else s)


def squash(o, frame, z):
    """Volume-preserving squash/stretch along Z."""
    xy = 1 / math.sqrt(z)
    KS(o, frame, (xy, xy, z))


# ---------------------------------------------------------------- set
def build_set():
    # desk
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    desk = bpy.context.active_object
    desk.name = "Desk"
    m = mat("Wood", (0.25, 0.12, 0.05), rough=0.55, coat=0.08)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.35, 5.0, 1)
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(12))
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2
    nz.inputs["Detail"].default_value = 9
    nz.inputs["Distortion"].default_value = 1.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.32
    ramp.color_ramp.elements[0].color = (0.11, 0.045, 0.018, 1)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.36, 0.17, 0.07, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    desk.data.materials.append(m)

    # wall
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 9, 10), rotation=(math.radians(90), 0, 0))
    wall = bpy.context.active_object
    wall.name = "Wall"
    wall.data.materials.append(mat("Wall", (0.035, 0.075, 0.11), rough=0.9))

    # fairy lights (bokeh)
    cols = [(1.0, 0.55, 0.2), (1.0, 0.8, 0.45), (1.0, 0.4, 0.3), (0.5, 0.8, 1.0)]
    mats = [mat(f"Fairy{i}", (0, 0, 0), emit=c, emit_s=14) for i, c in enumerate(cols)]
    pts = []
    for i in range(26):
        t = i / 25
        x = -13 + 26 * t
        z = 6.3 + 1.1 * math.cos(t * math.pi * 6) * 0.5 + 0.4 * math.sin(t * 17)
        pts.append((x, 8.7, z + 0.12))
        sphere(f"Bulb{i}", (x, 8.7, z), r=0.11, material=mats[i % len(mats)])
    tube("Wire", pts, 0.012, mat("Wire", (0.02, 0.02, 0.02)))

    # desk lamp
    metal = mat("LampMetal", (0.75, 0.16, 0.08), rough=0.3, metal=0.0, coat=0.6)
    chrome = mat("Chrome", (0.8, 0.8, 0.82), rough=0.2, metal=1.0)
    cyl("LampBase", (-4.9, 1.0, 0.08), r=0.75, depth=0.16, material=metal, bevel=0.05)
    tube("LampArm", [(-4.9, 1.0, 0.15), (-5.1, 1.1, 2.4), (-4.6, 1.0, 4.7), (-2.5, 1.0, 5.35)], 0.07, chrome)
    head = Vector((-2.2, 1.0, 5.1))
    shade = cone("LampShade", head, 0.95, 0.28, 0.9, caps=False, material=metal)
    aim(shade, (0.2, 0, 0.6), "-Z")
    sd = shade.modifiers.new("solid", "SOLIDIFY")
    sd.thickness = 0.04
    bulb = sphere("LampBulb", head + (Vector((0.2, 0, 0.6)) - head).normalized() * 0.15, r=0.22,
                  material=mat("BulbGlow", (1, 1, 1), emit=(1.0, 0.72, 0.4), emit_s=30))

    # books
    for i, (c, w, rz) in enumerate([((0.08, 0.25, 0.3), 2.3, 8), ((0.55, 0.3, 0.08), 2.0, -6), ((0.3, 0.1, 0.25), 1.7, 14)]):
        cube(f"Book{i}", (3.4, 3.6, 0.2 + i * 0.4), (w, 1.5, 0.36), rot=(0, 0, math.radians(rz)),
             material=mat(f"BookM{i}", c, rough=0.6), bevel=0.03)
        cube(f"Pages{i}", (3.4, 3.6, 0.2 + i * 0.4), (w - 0.05, 1.52, 0.28), rot=(0, 0, math.radians(rz)),
             material=mat(f"PagesM{i}", (0.85, 0.8, 0.68), rough=0.9))

    # mug
    mugm = mat("Mug", (0.9, 0.87, 0.8), rough=0.25, coat=0.5)
    mug = cyl("Mug", (-3.4, 3.4, 0.55), r=0.55, depth=1.1, material=mugm, bevel=0.06)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.33, minor_radius=0.08, location=(-3.95, 3.4, 0.55),
                                     rotation=(math.radians(90), 0, 0))
    finish(bpy.context.active_object, "MugHandle", material=mugm)
    cyl("Coffee", (-3.4, 3.4, 1.09), r=0.48, depth=0.03, material=mat("Coffee", (0.07, 0.03, 0.015), rough=0.1))


def build_lights():
    sc = bpy.context.scene

    def light(name, kind, loc, target, energy, color, **props):
        d = bpy.data.lights.new(name, kind)
        d.energy = energy
        d.color = color
        for k, v in props.items():
            setattr(d, k, v)
        o = bpy.data.objects.new(name, d)
        o.location = loc
        sc.collection.objects.link(o)
        aim(o, target, "-Z")
        return o

    light("Key", "SPOT", (-2.0, 0.9, 4.85), (0.3, -0.1, 0.5), 6000, (1.0, 0.74, 0.46),
          spot_size=math.radians(95), spot_blend=0.6, shadow_soft_size=0.35)
    light("Rim", "AREA", (-5, 6, 4.5), (0, 0, 1.2), 900, (0.35, 0.55, 1.0), size=4)
    light("Fill", "AREA", (6, -7, 3), (0, 0, 1), 420, (1.0, 0.82, 0.7), size=6)
    light("Kicker", "AREA", (5, 5, 2.5), (0, 0, 1.2), 350, (1.0, 0.5, 0.3), size=3)

    w = bpy.data.worlds.new("World")
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.012, 0.022, 0.045, 1)
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w


# ---------------------------------------------------------------- characters
def build_pig():
    pink = mat("PigPink", (0.95, 0.36, 0.42), rough=0.3, coat=0.5)
    dpink = mat("PigDark", (0.8, 0.22, 0.3), rough=0.35, coat=0.4)
    eye = mat("Eye", (0.01, 0.008, 0.012), rough=0.05, coat=1.0)
    glint = mat("Glint", (1, 1, 1), emit=(1, 1, 1), emit_s=4)
    black = mat("Slot", (0.01, 0.005, 0.008), rough=0.6)
    blush = mat("Blush", (1.0, 0.16, 0.25), rough=0.6, emit=(1.0, 0.1, 0.2), emit_s=0.25)

    root = empty("Pig")
    sq = empty("PigSquash", parent=root)
    P = {"root": root, "sq": sq}

    sphere("Body", (0, 0, 1.08), r=1.0, scale=(1.22, 1.03, 0.98), material=pink, parent=sq, subsurf=1)
    cyl("Snout", (1.2, 0, 1.0), r=0.37, depth=0.36, rot=(0, math.radians(90), 0),
        material=dpink, parent=sq, bevel=0.09)
    for s in (-1, 1):
        sphere(f"Nostril{s}", (1.375, 0.12 * s, 1.03), r=0.06, scale=(0.4, 0.8, 1.3), material=black, parent=sq)
        cyl(f"Leg{s}F", (0.62, 0.45 * s, 0.22), r=0.25, depth=0.44, material=dpink, parent=sq, bevel=0.08)
        cyl(f"Leg{s}B", (-0.62, 0.45 * s, 0.22), r=0.25, depth=0.44, material=dpink, parent=sq, bevel=0.08)
        ear = cone(f"Ear{s}", (0.5, 0.52 * s, 1.98), 0.3, 0.02, 0.55, material=dpink, parent=sq, subsurf=1)
        ear.scale = (0.45, 1, 1)
        ear.rotation_euler = (math.radians(-28 * s), math.radians(22), 0)
        P[f"ear{s}"] = ear
        e = sphere(f"Eye{s}", (0.98, 0.42 * s, 1.5), r=0.165, scale=(0.75, 1, 1.15), material=eye, parent=sq)
        sphere(f"Glint{s}", (0.13, -0.035, 0.07), r=0.045, material=glint, parent=e)
        sphere(f"GlintB{s}", (0.14, 0.045, -0.05), r=0.02, material=glint, parent=e)
        P[f"eye{s}"] = e
        ch = sphere(f"Cheek{s}", (0.93, 0.6 * s, 1.14), r=0.2, scale=(0.5, 0.8, 0.6), material=blush, parent=sq)
        P[f"cheek{s}"] = ch
    cube("CoinSlot", (0, 0, 2.045), (0.8, 0.1, 0.06), material=black, parent=sq)
    pts = []
    for i in range(40):
        t = i / 39
        a = t * math.pi * 4.5
        r = 0.16 * (1 - 0.3 * t)
        pts.append((-1.15 - 0.42 * t, r * math.cos(a), 1.25 + r * math.sin(a) + 0.15 * t))
    P["tail"] = tube("Tail", pts, 0.045, dpink, parent=sq)
    root.rotation_euler = (0, 0, YAW0)
    return P


def build_coin():
    gold = mat("Gold", (1.0, 0.72, 0.2), rough=0.25, metal=0.8, emit=(1.0, 0.6, 0.12), emit_s=0.35)
    gold2 = mat("GoldDark", (0.85, 0.55, 0.12), rough=0.3, metal=0.8, emit=(1.0, 0.55, 0.1), emit_s=0.15)
    path = empty("CoinPath")
    path.rotation_euler = (0, 0, YAW0)
    root = empty("CoinRoot", parent=path)
    tilt = empty("CoinTilt", parent=root)
    R = 0.34
    coin = cyl("Coin", (0, 0, 0), r=R, depth=0.07, rot=(math.radians(90), 0, 0), material=gold, bevel=0.012)
    # bake the 90° so the coin's axis is local Y and it can spin about Y
    coin.data.transform(coin.matrix_world)
    coin.matrix_world.identity()
    coin.parent = tilt
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=R - 0.05, minor_radius=0.018, location=(0, 0.035 * s, 0),
                                         rotation=(math.radians(90), 0, 0))
        finish(bpy.context.active_object, f"CoinRim{s}", material=gold2, parent=coin)
        cu = bpy.data.curves.new(f"Dollar{s}", "FONT")
        cu.body = "$"
        cu.size = 0.42
        cu.extrude = 0.012
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        t = bpy.data.objects.new(f"Dollar{s}", cu)
        bpy.context.scene.collection.objects.link(t)
        t.location = (0, 0.036 * s, 0)
        t.rotation_euler = (math.radians(90), 0, 0 if s < 0 else math.radians(180))
        cu.materials.append(gold2)
        t.parent = coin
    return {"root": root, "tilt": tilt, "spin": coin, "R": R}


def build_sprout():
    terracotta = mat("Terracotta", (0.62, 0.25, 0.13), rough=0.75)
    green = mat("Leaf", (0.12, 0.62, 0.2), rough=0.35, coat=0.3)
    base = (-1.55, -1.45, 0)
    cone("Pot", (base[0], base[1], 0.36), 0.42, 0.58, 0.72, material=terracotta, bevel=0.03)
    cyl("PotRim", (base[0], base[1], 0.7), r=0.63, depth=0.14, material=terracotta, bevel=0.04)
    cyl("Soil", (base[0], base[1], 0.75), r=0.55, depth=0.05, material=mat("Soil", (0.05, 0.03, 0.02), rough=1))
    grow = empty("Sprout", (base[0], base[1], 0.76))
    tube("Stem", [(0, 0, 0), (0.03, 0.02, 0.35), (-0.04, 0, 0.7), (0.02, -0.02, 1.05)], 0.04, green, parent=grow)
    leaves = []
    for i, (rz, ry, z, s) in enumerate([(-35, -25, 0.98, 1.6), (150, -30, 0.84, 1.35), (60, -75, 1.05, 0.6)]):
        h = empty(f"LeafPivot{i}", (0, 0, z), parent=grow)
        h.rotation_euler = (0, math.radians(ry), math.radians(rz))
        lf = sphere(f"Leaf{i}", (0, 0, 0), r=1, scale=(0.36, 0.2, 0.035), material=green)
        lf.data.transform(Matrix.Diagonal((0.36, 0.2, 0.035, 1)))
        lf.scale = (1, 1, 1)
        for v in lf.data.vertices:  # origin at stem, pointed tip
            v.co.x += 0.36
            v.co.y *= 1.0 - 0.6 * max(0, (v.co.x - 0.36) / 0.36) ** 2
            v.co.z += 0.12 * (v.co.x / 0.72) ** 2 - 0.06 * abs(v.co.y) / 0.2
        lf.parent = h
        lf.scale = (s, s, s)
        leaves.append((h, s))
    return {"grow": grow, "leaves": leaves}


# ---------------------------------------------------------------- animation
def animate(P, C, S):
    root, sq = P["root"], P["sq"]
    eyes = [P["eye-1"], P["eye1"]]
    cheeks = [P["cheek-1"], P["cheek1"]]
    EYE = (0.75, 1, 1.15)

    def eye(f, openness, size=1.0):
        for e in eyes:
            KS(e, f, (EYE[0] * size, EYE[1] * size, EYE[2] * size * openness))

    def blink(f):
        eye(f - 3, 1)
        eye(f, 0.08)
        eye(f + 3, 1)

    def pitch(f, deg):
        K(root, "rotation_euler", f, math.radians(deg), index=1)

    def yaw(f, deg):
        K(root, "rotation_euler", f, YAW0 + math.radians(deg), index=2)

    def z(f, h):
        K(root, "location", f, h, index=2)

    # -- sleeping (1..130): slow breathing, eyes shut
    eye(1, 0.08)
    for f in range(1, 131, 24):
        squash(sq, f, 1.0)
        squash(sq, f + 12, 1.045)
    for c in cheeks:
        KS(c, 1, 0.01)
        KS(c, 316, 0.01)
    pitch(1, 4)
    pitch(128, 4)
    yaw(1, 0)
    z(1, 0)

    # -- coin rolls in and taps the snout
    R = C["R"]
    cr, ct, cs = C["root"], C["tilt"], C["spin"]
    x0, x1 = 9.5, 1.42 + R
    K(cr, "location", 60, (x0, 0, R))
    K(cs, "rotation_euler", 60, 0, index=1)
    K(cr, "location", 96, (x0 - (x0 - x1) * 0.42, 0, R))
    K(cs, "rotation_euler", 96, -(x0 - x1) * 0.42 / R, index=1)
    K(cr, "location", 130, (x1, 0, R))
    K(cs, "rotation_euler", 130, -(x0 - x1) / R, index=1)
    K(ct, "rotation_euler", 130, 0, index=0)
    # rebound + topple flat
    K(cr, "location", 142, (2.35, 0, R))
    K(cs, "rotation_euler", 142, -(x0 - x1) / R + 1.6, index=1)
    K(ct, "rotation_euler", 142, math.radians(12), index=0)
    K(cr, "location", 152, (2.55, -0.05, 0.05))
    K(ct, "rotation_euler", 152, math.radians(96), index=0)
    K(cr, "location", 156, (2.57, -0.05, 0.09))
    K(ct, "rotation_euler", 156, math.radians(84), index=0)
    K(cr, "location", 160, (2.58, -0.05, 0.04))
    K(ct, "rotation_euler", 160, math.radians(90), index=0)
    K(cr, "location", 247, (2.58, -0.05, 0.04))
    K(ct, "rotation_euler", 247, math.radians(90), index=0)

    # -- pig jolts awake
    squash(sq, 130, 1.0)
    squash(sq, 133, 0.9)
    pitch(133, -3)
    squash(sq, 138, 1.08)
    squash(sq, 146, 1.0)
    pitch(146, 0)
    eye(134, 0.08)
    eye(139, 1.0, 1.25)
    eye(146, 1.0, 1.0)
    blink(158)
    blink(170)
    # leans in to look at the coin
    pitch(176, 0)
    pitch(190, 11)
    eye(178, 1.0, 1.0)
    eye(190, 1.0, 1.12)
    pitch(204, 11)

    # -- anticipation, jump, land
    squash(sq, 204, 1.0)
    squash(sq, 220, 0.72)
    pitch(220, 6)
    z(222, 0)
    squash(sq, 226, 1.25)
    pitch(232, -6)
    z(234, 1.75)
    squash(sq, 234, 1.05)
    z(245, 0)
    squash(sq, 244, 1.2)
    squash(sq, 248, 0.66)
    pitch(248, 3)
    squash(sq, 254, 1.1)
    squash(sq, 260, 0.96)
    squash(sq, 266, 1.0)
    eye(246, 1, 1.12)
    eye(249, 0.5, 1.12)
    eye(254, 1, 1.15)
    # looks up at the flipping coin
    pitch(256, 0)
    pitch(270, -16)
    pitch(298, -16)
    eye(300, 1, 1.2)

    # -- coin launched by the landing, flips, drops into the slot
    def arc(f0, f1, p0, p1, apex, steps=8):
        for i in range(steps + 1):
            t = i / steps
            f = f0 + (f1 - f0) * t
            h = p0[2] + (p1[2] - p0[2]) * t + apex * 4 * t * (1 - t)
            K(cr, "location", f, (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, h))

    arc(248, 302, (2.58, -0.05, 0.04), (0, 0, 2.55), 2.6)
    K(ct, "rotation_euler", 248, math.radians(90), index=0)
    K(ct, "rotation_euler", 300, math.radians(90 + 360 * 5 - 90), index=0)
    KS(cr, 302, 1)
    K(cr, "location", 308, (0, 0, 1.75))
    KS(cr, 309, 0.01)
    K(ct, "rotation_euler", 308, math.radians(360 * 5), index=0)

    # -- coin lands inside: happy
    pitch(304, -12)
    squash(sq, 304, 1.0)
    squash(sq, 309, 0.86)
    pitch(310, 0)
    squash(sq, 315, 1.1)
    squash(sq, 322, 1.0)
    eye(308, 1, 1.2)
    eye(314, 0.3, 1.1)
    for c in cheeks:
        KS(c, 328, (0.5, 0.8, 0.6))
    # wiggle + two little hops
    for i, f in enumerate(range(322, 378, 8)):
        K(root, "rotation_euler", f, math.radians(7 * (1 if i % 2 else -1)), index=0)
    K(root, "rotation_euler", 380, 0, index=0)
    for f0 in (334, 352):
        z(f0, 0)
        squash(sq, f0, 0.88)
        z(f0 + 6, 0.45)
        squash(sq, f0 + 6, 1.1)
        z(f0 + 12, 0)
        squash(sq, f0 + 13, 0.88)
        squash(sq, f0 + 17, 1.0)
    eye(376, 0.3, 1.1)
    eye(382, 1, 1.0)

    # -- sprout grows; pig turns to look
    g = S["grow"]
    KS(g, 1, 0.001)
    KS(g, 392, 0.001)
    KS(g, 414, (1.0, 1.0, 1.25))
    KS(g, 422, (1.1, 1.1, 0.92))
    KS(g, 430, 1.0)
    for i, (h, s) in enumerate(S["leaves"]):
        f = 410 + i * 7
        KS(h, 1, 0.001)
        KS(h, f, 0.001)
        KS(h, f + 9, 1.3)
        KS(h, f + 15, 0.92)
        KS(h, f + 20, 1.0)
    yaw(386, 0)
    z(398, 0)
    squash(sq, 398, 0.85)
    z(404, 0.5)
    squash(sq, 404, 1.1)
    yaw(410, -62)
    z(410, 0)
    squash(sq, 411, 0.85)
    squash(sq, 417, 1.0)
    pitch(400, 0)
    pitch(418, 7)
    eye(412, 1, 1.0)
    eye(420, 1, 1.2)
    blink(440)
    eye(452, 1, 1.2)
    eye(460, 0.3, 1.1)
    squash(sq, 452, 1.0)
    squash(sq, 460, 0.94)
    squash(sq, 468, 1.0)

    # ear flicks on the beats
    for s in (-1, 1):
        e = P[f"ear{s}"]
        base = math.radians(22)
        for f, d in [(1, 0), (134, 0), (139, -20), (146, 6), (152, 0), (246, 0), (250, 22), (258, -8), (264, 0),
                     (306, 0), (311, 20), (318, -8), (324, 0), (416, 0), (421, -16), (428, 0)]:
            K(e, "rotation_euler", f, base + math.radians(d), index=1)


def build_cameras():
    sc = bpy.context.scene
    shots = [
        # start, lens, cam from, cam to, target from, target to, fstop, end
        (1, 50, (8.0, -9.5, 3.6), (6.6, -7.9, 3.0), (0.5, 0.2, 1.3), (0.5, 0.2, 1.2), 2.8, 96),
        (97, 62, (5.6, -4.4, 0.95), (5.2, -4.1, 1.0), (1.5, -0.3, 1.0), (1.4, -0.3, 1.05), 2.2, 200),
        (201, 42, (4.2, -10.5, 1.6), (4.0, -10.2, 1.9), (1.0, 0, 1.9), (0.9, 0, 2.3), 4.0, 290),
        (291, 60, (4.4, -4.0, 2.7), (3.9, -3.6, 2.4), (0.3, -0.1, 1.45), (0.4, -0.1, 1.3), 2.2, 384),
        (385, 48, (3.6, -7.2, 2.3), (5.2, -9.6, 3.3), (-0.5, -0.3, 1.1), (-0.5, -0.3, 1.2), 2.8, 480),
    ]
    for i, (f0, lens, c0, c1, t0, t1, fstop, f1) in enumerate(shots):
        tgt = empty(f"Target{i}", t0)
        cd = bpy.data.cameras.new(f"Cam{i}")
        cd.lens = lens
        cd.dof.use_dof = True
        cd.dof.focus_object = tgt
        cd.dof.aperture_fstop = fstop
        cam = bpy.data.objects.new(f"Cam{i}", cd)
        sc.collection.objects.link(cam)
        con = cam.constraints.new("TRACK_TO")
        con.target = tgt
        con.track_axis = "TRACK_NEGATIVE_Z"
        con.up_axis = "UP_Y"
        K(cam, "location", f0, c0)
        K(cam, "location", f1, c1)
        K(tgt, "location", f0, t0)
        K(tgt, "location", f1, t1)
        mk = sc.timeline_markers.new(f"Shot{i + 1}", frame=f0)
        mk.camera = cam
        if i == 0:
            sc.camera = cam


RT = [False]


def a_rt():
    return RT[0]


def configure(samples):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, END
    sc.render.fps = FPS
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
    sc.render.image_settings.file_format = "PNG"
    ee = sc.eevee
    for k, v in dict(taa_render_samples=samples, use_raytracing=a_rt(), use_shadows=True,
                     shadow_ray_count=2, shadow_step_count=6, use_gtao=True).items():
        try:
            setattr(ee, k, v)
        except Exception:
            pass
    sc.render.use_motion_blur = False
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass


def build(samples=24):
    reset()
    configure(samples)
    build_set()
    build_lights()
    P = build_pig()
    C = build_coin()
    S = build_sprout()
    animate(P, C, S)
    build_cameras()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", action="store_true")
    ap.add_argument("--frames", default="")
    ap.add_argument("--range", nargs=2, type=int)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--out", default=os.path.join(HERE, "frames"))
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--rt", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)

    RT[0] = a.rt
    build(a.samples)
    sc = bpy.context.scene
    sc.render.resolution_percentage = a.scale
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "penny.blend"))
    frames = [int(f) for f in a.frames.split(",") if f]
    if a.range:
        frames += list(range(a.range[0], a.range[1] + 1, a.step))
    os.makedirs(a.out, exist_ok=True)
    for f in frames:
        path = os.path.join(a.out, f"f{f:04d}.png")
        if os.path.exists(path):
            continue
        sc.frame_set(f)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
