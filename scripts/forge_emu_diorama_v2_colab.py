"""
Dense Miniature Toy-Diorama 3D Scene Renderer for 'The Great Emu War' (v2).
Renders 16 unique handcrafted 3D dioramas in Blender Cycles OPTIX with:
- Real 2D cartoon puppets (puppets_v2/*.png) placed INSIDE the 3D world with
  real cast shadows, gentle bob/sway/squash-stretch, blinking & mouth animation
- 12-20+ chunky beveled miniature diorama props per frame (sandbags, wood planks,
  duckboards, ammo crates, Lewis gun, 1930s truck, canvas tents, brass lanterns,
  hay bales, wheat clusters, red poppies, blue wildflowers, lollipop trees,
  water tank, barbed wire, map table, newspapers, smoke puffs, dust motes)
- 4 rotating lighting moods (golden_day, dusty_sepia, night_blue, tension_green_red)
  + cool blue rim light on every scene
- Strong shallow DOF (f-stop 1.4-2.0) with lush blurred foreground clutter
- 7 rotating camera angles (never repeated back-to-back) + subtle handheld drift
"""
import os
import sys
import math
import json
import random
import subprocess
import urllib.request
import bpy
import bmesh
from mathutils import Vector, Euler

WORK_DIR = "/content/emu_v2"
PUPPET_DIR = "/content/puppets_v2"
TEX_DIR = "/content/tex_cc0"
OUT_ROOT = "/content/emu_v2_out"
os.makedirs(WORK_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(OUT_ROOT, exist_ok=True)

N_FRAMES = 45
RES_W, RES_H = 720, 1280
SAMPLES = 28

# ---------- 1. DOWNLOAD CC0 POLY HAVEN PBR TEXTURES ----------
CC0_URLS = {
    "dirt_diff.jpg": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/brown_mud_leaves_01/brown_mud_leaves_01_diff_1k.jpg",
    "dirt_nor.jpg":  "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/brown_mud_leaves_01/brown_mud_leaves_01_nor_gl_1k.jpg",
    "wood_diff.jpg": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/weathered_brown_planks/weathered_brown_planks_diff_1k.jpg",
    "wood_nor.jpg":  "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/weathered_brown_planks/weathered_brown_planks_nor_gl_1k.jpg",
    "sky.hdr":       "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/kloppenheim_06_puresky_1k.hdr",
}

def ensure_cc0():
    for fn, url in CC0_URLS.items():
        p = os.path.join(TEX_DIR, fn)
        if not os.path.exists(p) or os.path.getsize(p) < 1024:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=25) as r, open(p, "wb") as f:
                    f.write(r.read())
            except Exception as e:
                print(f"[warn] CC0 fetch {fn} failed: {e}")

ensure_cc0()


def srgb_to_lin(hex_str):
    s = hex_str.lstrip("#")
    r, g, b = int(s[0:2], 16)/255.0, int(s[2:4], 16)/255.0, int(s[4:6], 16)/255.0
    def c(v): return v/12.92 if v <= 0.04045 else ((v + 0.055)/1.055)**2.4
    return (c(r), c(g), c(b), 1.0)


# ---------- 2. SCENE RESET & CYCLES OPTIX SETUP ----------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    try:
        prefs.compute_device_type = "OPTIX"
    except Exception:
        prefs.compute_device_type = "CUDA"
    prefs.refresh_devices()
    for d in prefs.devices:
        d.use = (d.type in ("OPTIX", "CUDA"))

    scene.cycles.samples = SAMPLES
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.volume_bounces = 0

    scene.render.resolution_x = RES_W
    scene.render.resolution_y = RES_H
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = N_FRAMES
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.1
    return scene


# ---------- 3. TACTILE MINIATURE MATERIALS ----------
MAT_CACHE = {}

def get_pbr_mat(name, hex_col, roughness=0.78, metallic=0.0, tex_key=None, tex_scale=4.0, bump_str=0.25, emission=0.0):
    if name in MAT_CACHE:
        return MAT_CACHE[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = srgb_to_lin(hex_col)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = srgb_to_lin(hex_col)
        bsdf.inputs["Emission Strength"].default_value = emission
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Add real CC0 image texture if available, else procedural tactile noise/grain
    diff_p = os.path.join(TEX_DIR, f"{tex_key}_diff.jpg") if tex_key else ""
    nor_p  = os.path.join(TEX_DIR, f"{tex_key}_nor.jpg") if tex_key else ""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (tex_scale, tex_scale, tex_scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    if tex_key and os.path.exists(diff_p):
        img_d = nt.nodes.new("ShaderNodeTexImage")
        img_d.image = bpy.data.images.load(diff_p, check_existing=True)
        img_d.projection = "BOX"
        img_d.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], img_d.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.65
        mix.inputs[6].default_value = srgb_to_lin(hex_col)
        nt.links.new(img_d.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        if os.path.exists(nor_p):
            img_n = nt.nodes.new("ShaderNodeTexImage")
            img_n.image = bpy.data.images.load(nor_p, check_existing=True)
            img_n.image.colorspace_settings.name = "Non-Color"
            img_n.projection = "BOX"
            img_n.projection_blend = 0.25
            nt.links.new(mp.outputs["Vector"], img_n.inputs["Vector"])
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.inputs["Strength"].default_value = bump_str * 1.4
            nt.links.new(img_n.outputs["Color"], nmap.inputs["Color"])
            nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 18.0
        noise.inputs["Detail"].default_value = 6.0
        nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    MAT_CACHE[name] = mat
    return mat


def make_materials():
    MAT_CACHE.clear()
    return {
        "dirt":       get_pbr_mat("dirt",       "#8B5A36", 0.90, 0.0, "dirt", 0.45, 0.45),
        "dirt_dark":  get_pbr_mat("dirt_dark",  "#5C3A22", 0.92, 0.0, "dirt", 0.60, 0.50),
        "wood":       get_pbr_mat("wood",       "#9A6838", 0.72, 0.0, "wood", 1.20, 0.35),
        "wood_dark":  get_pbr_mat("wood_dark",  "#684321", 0.76, 0.0, "wood", 1.40, 0.35),
        "wood_light": get_pbr_mat("wood_light", "#B98A55", 0.70, 0.0, "wood", 1.10, 0.30),
        "sandbag":    get_pbr_mat("sandbag",    "#C9A872", 0.92, 0.0, None,   8.0,  0.42),
        "sandbag_d":  get_pbr_mat("sandbag_d",  "#A68552", 0.94, 0.0, None,   8.0,  0.45),
        "wheat":      get_pbr_mat("wheat",      "#E3B848", 0.78, 0.0, None,   6.0,  0.22),
        "wheat_hi":   get_pbr_mat("wheat_hi",   "#F2CA5E", 0.75, 0.0, None,   6.0,  0.20),
        "grass":      get_pbr_mat("grass",      "#7FAE3F", 0.80, 0.0, None,   6.0,  0.22),
        "tree_a":     get_pbr_mat("tree_a",     "#8FC96B", 0.82, 0.0, None,   4.0,  0.30),
        "tree_b":     get_pbr_mat("tree_b",     "#A6DC7A", 0.80, 0.0, None,   4.0,  0.28),
        "tree_c":     get_pbr_mat("tree_c",     "#5E9A47", 0.85, 0.0, None,   4.0,  0.32),
        "poppy":      get_pbr_mat("poppy",      "#D8332F", 0.65, 0.0, None,   4.0,  0.10),
        "blueflower": get_pbr_mat("blueflower", "#4A7BD0", 0.65, 0.0, None,   4.0,  0.10),
        "brass":      get_pbr_mat("brass",      "#C9A227", 0.35, 0.82, None,  4.0,  0.12),
        "iron":       get_pbr_mat("iron",       "#34363C", 0.45, 0.78, None,  4.0,  0.18),
        "khaki_met":  get_pbr_mat("khaki_met",  "#656B45", 0.55, 0.25, None,  4.0,  0.20),
        "canvas":     get_pbr_mat("canvas",     "#D4C098", 0.90, 0.0, None,   8.0,  0.30),
        "paper":      get_pbr_mat("paper",      "#EFE6D2", 0.85, 0.0, None,   4.0,  0.12),
        "red_stamp":  get_pbr_mat("red_stamp",  "#C8302B", 0.50, 0.0, None,   4.0,  0.10),
        "lantern":    get_pbr_mat("lantern",    "#FFB347", 0.20, 0.0, None,   1.0,  0.0, emission=14.0),
        "water":      get_pbr_mat("water",      "#2B5B6E", 0.08, 0.05, None,  4.0,  0.06),
        "smoke":      get_pbr_mat("smoke",      "#D8CFC4", 0.95, 0.0, None,   3.0,  0.25),
        "pebble":     get_pbr_mat("pebble",     "#7A6A5A", 0.88, 0.0, None,   6.0,  0.40),
        "flag_blue":  get_pbr_mat("flag_blue",  "#1F3A93", 0.80, 0.0, None,   4.0,  0.15),
    }


# ---------- 4. CHUNKY MINIATURE PROP BUILDERS ----------
def add_beveled_box(name, loc, scale, rot=(0,0,0), mat=None, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    if mat:
        obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def add_terrain(mats, size=28.0, hill_h=0.35, seed=1):
    rng = random.Random(seed)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=48, size=size, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = "Terrain"
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for v in bm.verts:
        d = math.hypot(v.co.x, v.co.y)
        # Keep center playable flat-ish, add rolling hills & subtle ruts outside
        rim = max(0.0, (d - 3.0) / 10.0)
        z = (math.sin(v.co.x * 0.45 + seed) * math.cos(v.co.y * 0.42 - seed) * hill_h * (0.25 + rim))
        z += rng.uniform(-0.025, 0.025)
        v.co.z = z
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.append(mats["dirt"])
    bpy.ops.object.shade_smooth()
    return obj


def add_sandbag_wall(mats, start_pt, end_pt, rows=3, seed=1):
    rng = random.Random(seed)
    p0, p1 = Vector(start_pt), Vector(end_pt)
    diff = p1 - p0
    length = diff.length
    ang = math.atan2(diff.y, diff.x)
    bag_len = 0.52
    n_bags = max(2, int(length / (bag_len * 0.88)))
    for r in range(rows):
        for i in range(n_bags):
            t = (i + 0.5 + (0.35 if r % 2 else 0.0)) / max(1, n_bags)
            if t > 1.02:
                continue
            pos = p0.lerp(p1, min(1.0, t))
            pos.z += 0.11 + r * 0.19
            pos.x += rng.uniform(-0.03, 0.03)
            pos.y += rng.uniform(-0.03, 0.03)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.28, location=pos)
            b = bpy.context.active_object
            b.scale = (1.05, 0.62, 0.40)
            b.rotation_euler = (rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), ang + rng.uniform(-0.12, 0.12))
            b.data.materials.append(mats["sandbag"] if (i + r) % 2 == 0 else mats["sandbag_d"])
            bpy.ops.object.shade_smooth()


def add_duckboards(mats, start_pt, end_pt, width=1.25):
    p0, p1 = Vector(start_pt), Vector(end_pt)
    diff = p1 - p0
    ang = math.atan2(diff.y, diff.x)
    n = max(4, int(diff.length / 0.24))
    for i in range(n):
        pos = p0.lerp(p1, i / max(1, n - 1))
        pos.z += 0.03
        add_beveled_box(f"Duck_{i}", pos, (0.18, width, 0.05), (0, 0, ang),
                        mats["wood"] if i % 2 == 0 else mats["wood_dark"], bevel=0.012)


def add_ammo_crate(mats, loc, rot_z=0.0, scale=1.0):
    x, y, z = loc
    s = scale
    add_beveled_box("Crate", (x, y, z + 0.24*s), (0.68*s, 0.44*s, 0.46*s), (0, 0, rot_z), mats["wood"], bevel=0.025*s)
    add_beveled_box("CrateLid", (x, y, z + 0.48*s), (0.72*s, 0.48*s, 0.07*s), (0, 0, rot_z), mats["wood_light"], bevel=0.015*s)
    # Iron corner bands
    for dx in (-0.28*s, 0.28*s):
        ca, sa = math.cos(rot_z), math.sin(rot_z)
        add_beveled_box("CrateStrap", (x + dx*ca, y + dx*sa, z + 0.25*s), (0.05*s, 0.46*s, 0.48*s), (0, 0, rot_z), mats["iron"], bevel=0.006*s)


def add_lewis_gun(mats, loc, rot_z=0.0):
    x, y, z = loc
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    def wp(lx, ly, lz): return (x + lx*ca - ly*sa, y + lx*sa + ly*ca, z + lz)
    # Tripod legs
    for ang_l in (-0.45, 0.45, 3.14):
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.022, depth=0.72,
            location=wp(math.cos(ang_l)*0.18, math.sin(ang_l)*0.18, 0.34),
            rotation=(0.35*math.sin(ang_l), -0.35*math.cos(ang_l), rot_z))
        bpy.context.active_object.data.materials.append(mats["iron"])
    # Chunky cooling barrel shroud
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.075, depth=0.95,
        location=wp(0.32, 0, 0.72), rotation=(0, math.pi/2, rot_z))
    bpy.context.active_object.data.materials.append(mats["iron"])
    bpy.ops.object.shade_smooth()
    # Top pan magazine (iconic Lewis gun silhouette!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.16, depth=0.07,
        location=wp(0.05, 0, 0.83), rotation=(0, 0, rot_z))
    bpy.context.active_object.data.materials.append(mats["brass"])
    bpy.ops.object.shade_smooth()
    # Wooden stock
    add_beveled_box("Stock", wp(-0.34, 0, 0.68), (0.38, 0.08, 0.14), (0, 0.12, rot_z), mats["wood_dark"], bevel=0.02)


def add_lantern(mats, loc, power=110.0, color=(1.0, 0.62, 0.22)):
    x, y, z = loc
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.09, depth=0.22, location=(x, y, z + 0.14))
    bpy.context.active_object.data.materials.append(mats["lantern"])
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.12, depth=0.04, location=(x, y, z + 0.02))
    bpy.context.active_object.data.materials.append(mats["brass"])
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.14, radius2=0.04, depth=0.09, location=(x, y, z + 0.28))
    bpy.context.active_object.data.materials.append(mats["brass"])
    ld = bpy.data.lights.new("LanternLight", type="POINT")
    ld.energy = power
    ld.color = color
    ld.shadow_soft_size = 0.25
    lo = bpy.data.objects.new("LanternLight", ld)
    lo.location = (x, y, z + 0.22)
    bpy.context.collection.objects.link(lo)


def add_lollipop_tree(mats, loc, scale=1.0, seed=1):
    rng = random.Random(seed)
    x, y, z = loc
    s = scale
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.18*s, depth=1.8*s, location=(x, y, z + 0.9*s))
    tr = bpy.context.active_object
    tr.data.materials.append(mats["wood_dark"])
    bpy.ops.object.shade_smooth()
    greens = [mats["tree_a"], mats["tree_b"], mats["tree_c"]]
    puffs = [(0, 0, 2.2), (-0.55, 0.25, 1.9), (0.55, -0.2, 1.95), (0.15, 0.55, 1.85), (-0.25, -0.5, 1.88), (0.05, 0.05, 2.65)]
    for idx, (dx, dy, dz) in enumerate(puffs):
        r = rng.uniform(0.62, 0.88) * s
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=r,
            location=(x + dx*s, y + dy*s, z + dz*s))
        p = bpy.context.active_object
        p.scale = (1.05, 0.98, 0.88)
        p.data.materials.append(greens[idx % 3])
        bpy.ops.object.shade_smooth()


def add_hay_bale(mats, loc, rot_z=0.0, scale=1.0):
    x, y, z = loc
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.42*scale, depth=0.88*scale,
        location=(x, y, z + 0.40*scale), rotation=(0, math.pi/2, rot_z))
    o = bpy.context.active_object
    o.data.materials.append(mats["wheat"])
    bpy.ops.object.shade_smooth()


def add_fence_row(mats, start_pt, end_pt, posts=6):
    p0, p1 = Vector(start_pt), Vector(end_pt)
    diff = p1 - p0
    ang = math.atan2(diff.y, diff.x)
    for i in range(posts):
        pos = p0.lerp(p1, i / max(1, posts - 1))
        add_beveled_box(f"Post_{i}", (pos.x, pos.y, pos.z + 0.45), (0.11, 0.11, 0.95), (0, 0, ang), mats["wood_dark"], bevel=0.015)
    mid = p0.lerp(p1, 0.5)
    for rz in (0.35, 0.72):
        add_beveled_box(f"Rail_{rz}", (mid.x, mid.y, mid.z + rz), (diff.length, 0.07, 0.09), (0, 0, ang), mats["wood"], bevel=0.015)


def add_canvas_tent(mats, loc, rot_z=0.0, scale=1.0, glow=True):
    x, y, z = loc
    s = scale
    bm = bmesh.new()
    # A-frame prism
    w, l, h = 1.15*s, 1.65*s, 1.35*s
    v0 = bm.verts.new((-l, -w, 0)); v1 = bm.verts.new((l, -w, 0))
    v2 = bm.verts.new((l,  w, 0));  v3 = bm.verts.new((-l, w, 0))
    v4 = bm.verts.new((-l, 0, h));  v5 = bm.verts.new((l, 0, h))
    bm.faces.new((v0, v1, v5, v4))
    bm.faces.new((v2, v3, v4, v5))
    bm.faces.new((v3, v0, v4))
    bm.faces.new((v1, v2, v5))
    me = bpy.data.meshes.new("TentMesh")
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new("Tent", me)
    obj.location = (x, y, z)
    obj.rotation_euler = (0, 0, rot_z)
    obj.data.materials.append(mats["canvas"])
    bpy.context.collection.objects.link(obj)
    if glow:
        add_lantern(mats, (x, y, z + 0.25), power=160.0)


def add_truck(mats, loc, rot_z=0.0, scale=1.0):
    x, y, z = loc
    s = scale
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    def wp(lx, ly, lz): return (x + lx*ca - ly*sa, y + lx*sa + ly*ca, z + lz)
    # Chassis & cab
    add_beveled_box("TruckBed", wp(-0.55*s, 0, 0.72*s), (2.2*s, 1.45*s, 0.26*s), (0, 0, rot_z), mats["wood"], bevel=0.04*s)
    add_beveled_box("TruckCab", wp(0.95*s, 0, 1.12*s), (1.05*s, 1.38*s, 0.92*s), (0, 0, rot_z), mats["khaki_met"], bevel=0.08*s)
    add_beveled_box("TruckHood", wp(1.75*s, 0, 0.85*s), (0.85*s, 1.15*s, 0.56*s), (0, 0, rot_z), mats["khaki_met"], bevel=0.07*s)
    # Side wooden bed slats
    for sy in (-0.68*s, 0.68*s):
        add_beveled_box("BedRail", wp(-0.55*s, sy, 1.05*s), (2.15*s, 0.08*s, 0.42*s), (0, 0, rot_z), mats["wood_light"], bevel=0.02*s)
    # 4 chunky knobby wheels
    for wx, wy in [(-1.15*s, -0.78*s), (-1.15*s, 0.78*s), (1.45*s, -0.78*s), (1.45*s, 0.78*s)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.40*s, depth=0.26*s,
            location=wp(wx, wy, 0.40*s), rotation=(math.pi/2, 0, rot_z))
        bpy.context.active_object.data.materials.append(mats["iron"])
        bpy.ops.object.shade_smooth()
    # Brass headlights
    for hy in (-0.42*s, 0.42*s):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.11*s, location=wp(2.18*s, hy, 0.88*s))
        bpy.context.active_object.data.materials.append(mats["lantern"])
    # Lewis gun mounted in truck bed
    add_lewis_gun(mats, wp(-0.35*s, 0, 0.86*s), rot_z=rot_z + 0.2)


def add_water_tank_and_dam(mats, loc):
    x, y, z = loc
    # Corrugated water tank on timber legs
    for dx in (-0.55, 0.55):
        for dy in (-0.55, 0.55):
            add_beveled_box("TankLeg", (x + dx, y + dy, z + 0.65), (0.14, 0.14, 1.3), (0,0,0), mats["wood_dark"], bevel=0.02)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.88, depth=1.15, location=(x, y, z + 1.85))
    bpy.context.active_object.data.materials.append(mats["iron"])
    bpy.ops.object.shade_smooth()
    # Reflective dam pond next to it
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=2.6, depth=0.08, location=(x + 3.2, y - 0.6, z + 0.04))
    bpy.context.active_object.data.materials.append(mats["water"])


def add_wheat_and_flowers(mats, center=(0,0,0), radius=8.5, count=140, poppy_count=26, blue_count=18, seed=1):
    rng = random.Random(seed)
    cx, cy, cz = center
    # Clustered stylized wheat & grass stalks (fast merged bmesh!)
    bm_w = bmesh.new()
    bm_g = bmesh.new()
    for i in range(count):
        a = rng.uniform(0, 2*math.pi)
        r = math.sqrt(rng.uniform(0.02, 1.0)) * radius
        px, py = cx + math.cos(a)*r, cy + math.sin(a)*r
        h = rng.uniform(0.45, 0.98)
        bm = bm_w if i % 3 != 0 else bm_g
        for k in range(3):
            ox, oy = rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08)
            lean_x, lean_y = rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14)
            w = 0.032
            v0 = bm.verts.new((px + ox - w, py + oy, cz))
            v1 = bm.verts.new((px + ox + w, py + oy, cz))
            v2 = bm.verts.new((px + ox + lean_x + w*0.4, py + oy + lean_y, cz + h))
            v3 = bm.verts.new((px + ox + lean_x - w*0.4, py + oy + lean_y, cz + h))
            bm.faces.new((v0, v1, v2, v3))
    for name, bm, mat in [("WheatField", bm_w, mats["wheat"]), ("GrassTufts", bm_g, mats["grass"])]:
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me)
        o.data.materials.append(mat)
        bpy.context.collection.objects.link(o)

    # Red poppies & blue flower accents (just like ref_3d_contact_sheet.jpg!)
    for fcount, mat, r_pet in [(poppy_count, mats["poppy"], 0.09), (blue_count, mats["blueflower"], 0.065)]:
        bm_f = bmesh.new()
        for _ in range(fcount):
            a = rng.uniform(0, 2*math.pi)
            r = math.sqrt(rng.uniform(0.03, 1.0)) * radius
            px, py = cx + math.cos(a)*r, cy + math.sin(a)*r
            pz = cz + rng.uniform(0.18, 0.36)
            bmesh.ops.create_icosphere(bm_f, subdivisions=1, radius=r_pet,
                                       matrix=Vector((px, py, pz)).to_track_quat('Z', 'Y').to_matrix().to_4x4())
            # Shift vertices directly
        bm_f.free()
        # Clean individual flower heads in one merged mesh
        bm_f = bmesh.new()
        for _ in range(fcount):
            a = rng.uniform(0, 2*math.pi)
            r = math.sqrt(rng.uniform(0.03, 1.0)) * radius
            px, py = cx + math.cos(a)*r, cy + math.sin(a)*r
            pz = cz + rng.uniform(0.18, 0.38)
            ret = bmesh.ops.create_icosphere(bm_f, subdivisions=1, radius=r_pet)
            for v in ret["verts"]:
                v.co.z *= 0.45
                v.co += Vector((px, py, pz))
        me = bpy.data.meshes.new("Flowers")
        bm_f.to_mesh(me); bm_f.free()
        o = bpy.data.objects.new("Flowers", me)
        o.data.materials.append(mat)
        bpy.context.collection.objects.link(o)


def add_pebbles(mats, center=(0,0,0), radius=7.0, count=45, seed=2):
    rng = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        a = rng.uniform(0, 2*math.pi)
        r = math.sqrt(rng.uniform(0.02, 1.0)) * radius
        px, py = center[0] + math.cos(a)*r, center[1] + math.sin(a)*r
        rad = rng.uniform(0.05, 0.14)
        ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rad)
        for v in ret["verts"]:
            v.co.z *= 0.55
            v.co += Vector((px, py, center[2] + rad*0.25))
    me = bpy.data.meshes.new("Pebbles")
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("Pebbles", me)
    o.data.materials.append(mats["pebble"])
    bpy.context.collection.objects.link(o)


def add_smoke_puffs(mats, loc, count=5, scale=1.0, seed=1):
    rng = random.Random(seed)
    for i in range(count):
        p = (loc[0] + rng.uniform(-0.18, 0.18)*scale,
             loc[1] + rng.uniform(-0.18, 0.18)*scale,
             loc[2] + i * 0.28 * scale)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=rng.uniform(0.18, 0.34)*scale, location=p)
        o = bpy.context.active_object
        o.data.materials.append(mats["smoke"])
        bpy.ops.object.shade_smooth()


def add_flag(mats, loc):
    x, y, z = loc
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.035, depth=2.3, location=(x, y, z + 1.15))
    bpy.context.active_object.data.materials.append(mats["wood_dark"])
    add_beveled_box("FlagCloth", (x + 0.45, y, z + 1.98), (0.88, 0.04, 0.52), (0, 0, 0.12), mats["flag_blue"], bevel=0.01)


def add_fg_bokeh_clutter(mats, cam_pos, cam_target, kind="wheat", seed=1):
    """Places lush out-of-focus miniature objects right near the camera edges for rich foreground bokeh!"""
    rng = random.Random(seed)
    cpos, ctgt = Vector(cam_pos), Vector(cam_target)
    fwd = (ctgt - cpos).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(fwd).normalized()

    for side in (-1, 1):
        for k in range(3):
            dist = rng.uniform(1.05, 1.65)
            lat = side * rng.uniform(0.38, 0.72)
            vert = rng.uniform(-0.55, -0.18)
            p = cpos + fwd * dist + right * lat + up * vert
            if kind == "sandbags":
                bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.22, location=p)
                o = bpy.context.active_object
                o.scale = (1.1, 0.65, 0.45)
                o.data.materials.append(mats["sandbag"])
                bpy.ops.object.shade_smooth()
            elif kind == "office":
                add_beveled_box(f"FgPaper_{side}_{k}", p, (0.32, 0.24, 0.14), (0, 0, rng.uniform(-0.4, 0.4)), mats["paper"], bevel=0.01)
            else:
                # Tall wheat stalks + red poppies right at bottom edges!
                bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.025, depth=0.65, location=p,
                    rotation=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0))
                bpy.context.active_object.data.materials.append(mats["wheat"] if k % 2 == 0 else mats["grass"])
                if k == 1:
                    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.09, location=p + up * 0.28)
                    bpy.context.active_object.data.materials.append(mats["poppy"])


# ---------- 5. 2D CARTOON PUPPET IN 3D SPACE ----------
def make_puppet_material(sprite_name, mood_tint=(1.0, 0.98, 0.94)):
    key = f"pup_{sprite_name}_{mood_tint[0]:.2f}"
    if key in MAT_CACHE:
        return MAT_CACHE[key]
    img_path = os.path.join(PUPPET_DIR, f"{sprite_name}.png")
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(img_path, check_existing=True)
    tex.extension = "CLIP"

    # Tint sprite slightly by scene lighting mood while preserving crisp 2D cel look
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 1.0
    tint.inputs[7].default_value = (mood_tint[0], mood_tint[1], mood_tint[2], 1.0)
    nt.links.new(tex.outputs["Color"], tint.inputs[6])

    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Strength"].default_value = 0.95
    nt.links.new(tint.outputs[2], emis.inputs["Color"])

    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    nt.links.new(tint.outputs[2], diff.inputs["Color"])

    # Mix 78% crisp unshaded 2D emission + 22% scene diffuse bounce (so lanterns & night light touch them!)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    mix_sh.inputs["Fac"].default_value = 0.22
    nt.links.new(emis.outputs["Emission"], mix_sh.inputs[1])
    nt.links.new(diff.outputs["BSDF"], mix_sh.inputs[2])

    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix_a = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Alpha"], mix_a.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_a.inputs[1])
    nt.links.new(mix_sh.outputs["Shader"], mix_a.inputs[2])
    nt.links.new(mix_a.outputs["Shader"], out.inputs["Surface"])

    MAT_CACHE[key] = mat
    return mat


def add_puppet_in_3d(name, sprite_name, loc, height=1.55, cam_pos=(0, -6, 2),
                     mood_tint=(1.0, 0.98, 0.94), bob_amp=0.04, sway_deg=2.2,
                     pop_in=False, phase=0.0, top_down=False):
    """Places a crisp 2D cartoon puppet directly into the 3D diorama with real shadows & living motion."""
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name

    # Shift pivot to bottom center (feet on ground at z=0!)
    if not top_down:
        for v in obj.data.vertices:
            v.co.y += 0.44  # sprite feet are near bottom of 800x800 PNG
    obj.scale = (height, height, 1.0)
    bpy.ops.object.transform_apply(scale=True)

    obj.location = Vector(loc)
    if top_down:
        obj.rotation_euler = (0, 0, 0)
        obj.location.z += 0.16
    else:
        # Face camera horizontally (upright card standing in 3D world)
        dx = cam_pos[0] - loc[0]
        dy = cam_pos[1] - loc[1]
        yaw = math.atan2(dy, dx) - math.pi / 2.0
        obj.rotation_euler = (math.pi / 2.0, 0.0, yaw)

    mat = make_puppet_material(sprite_name, mood_tint)
    obj.data.materials.append(mat)

    # Living animation: gentle bob, slight sway, optional squash-stretch pop-in
    base_z = obj.location.z
    base_rx, base_ry, base_rz = obj.rotation_euler
    for f in range(1, N_FRAMES + 1, 3):
        t = (f - 1) / 30.0
        bob = abs(math.sin(t * 4.5 + phase)) * bob_amp
        sway = math.radians(math.sin(t * 3.1 + phase) * sway_deg)
        obj.location.z = base_z + bob
        obj.rotation_euler = (base_rx, base_ry + sway, base_rz)
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_euler", frame=f)
        if pop_in and f <= 7:
            if f == 1:
                obj.scale = (1.16, 0.80, 1.0)
            elif f == 4:
                obj.scale = (0.94, 1.07, 1.0)
            else:
                obj.scale = (1.0, 1.0, 1.0)
            obj.keyframe_insert("scale", frame=f)
    return obj


# ---------- 6. LIGHTING MOODS (4 ROTATING + COOL BLUE RIM LIGHT) ----------
def setup_lighting(scene, mood="golden_day", hero_pos=(0, 0, 0.9)):
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    hdr_p = os.path.join(TEX_DIR, "sky.hdr")
    if mood in ("golden_day", "dusty_sepia") and os.path.exists(hdr_p):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdr_p, check_existing=True)
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.85 if mood == "golden_day" else 0.65
    elif mood == "night_blue":
        bg.inputs["Color"].default_value = srgb_to_lin("#16324F")
        bg.inputs["Strength"].default_value = 0.45
    else:  # tension_green_red
        bg.inputs["Color"].default_value = srgb_to_lin("#1C3834")
        bg.inputs["Strength"].default_value = 0.50

    # Key Sun
    sun_d = bpy.data.lights.new("KeySun", type="SUN")
    if mood == "golden_day":
        sun_d.energy = 4.5
        sun_d.color = (1.0, 0.85, 0.63)  # #FFD9A0
        sun_rot = (math.radians(58), math.radians(12), math.radians(-38))
        mood_tint = (1.0, 0.97, 0.91)
    elif mood == "dusty_sepia":
        sun_d.energy = 4.2
        sun_d.color = (1.0, 0.72, 0.45)
        sun_rot = (math.radians(66), math.radians(8), math.radians(-52))
        mood_tint = (1.0, 0.91, 0.79)
    elif mood == "night_blue":
        sun_d.energy = 1.3
        sun_d.color = (0.42, 0.68, 1.0)
        sun_rot = (math.radians(48), math.radians(-18), math.radians(42))
        mood_tint = (0.78, 0.86, 0.98)
    else:  # tension_green_red
        sun_d.energy = 2.4
        sun_d.color = (0.72, 0.95, 0.78)
        sun_rot = (math.radians(55), math.radians(15), math.radians(-28))
        mood_tint = (0.88, 0.95, 0.88)

    sun_d.angle = math.radians(3.5)
    sun_o = bpy.data.objects.new("KeySun", sun_d)
    sun_o.rotation_euler = sun_rot
    bpy.context.collection.objects.link(sun_o)

    # ALWAYS add a cool blue rim light opposite key light!
    rim_d = bpy.data.lights.new("CoolRim", type="AREA")
    rim_d.energy = 260.0 if mood != "night_blue" else 180.0
    rim_d.color = (0.42, 0.72, 1.0)
    rim_d.size = 3.5
    rim_o = bpy.data.objects.new("CoolRim", rim_d)
    rim_o.location = (hero_pos[0] - 3.8, hero_pos[1] + 4.2, hero_pos[2] + 3.2)
    direction = Vector(hero_pos) - rim_o.location
    rim_o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(rim_o)

    # Extra warm danger accent for tension_green_red
    if mood == "tension_green_red":
        rd = bpy.data.lights.new("DangerRed", type="POINT")
        rd.energy = 220.0
        rd.color = (1.0, 0.28, 0.18)
        ro = bpy.data.objects.new("DangerRed", rd)
        ro.location = (hero_pos[0] + 2.4, hero_pos[1] + 1.5, hero_pos[2] + 1.8)
        bpy.context.collection.objects.link(ro)

    return mood_tint


def setup_camera(scene, pos0, pos1, tgt0, tgt1, lens=42.0, fstop=1.6, dutch_deg=0.0, handheld=0.04):
    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = lens
    cam_d.dof.use_dof = True
    cam_d.dof.aperture_fstop = fstop
    cam_o = bpy.data.objects.new("Cam", cam_d)
    bpy.context.collection.objects.link(cam_o)
    scene.camera = cam_o

    # Focus empty locked on hero target
    foc = bpy.data.objects.new("FocusTgt", None)
    bpy.context.collection.objects.link(foc)
    cam_d.dof.focus_object = foc

    p0, p1 = Vector(pos0), Vector(pos1)
    t0, t1 = Vector(tgt0), Vector(tgt1)
    for f in range(1, N_FRAMES + 1, 2):
        u = (f - 1) / max(1, N_FRAMES - 1)
        # Smooth ease
        eu = u * u * (3 - 2 * u)
        pos = p0.lerp(p1, eu)
        tgt = t0.lerp(t1, eu)
        # Subtle handheld drift
        pos.x += math.sin(u * 6.28) * handheld
        pos.z += math.cos(u * 9.42) * handheld * 0.6
        cam_o.location = pos
        foc.location = tgt
        q = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_o.rotation_euler = (q.x, q.y + math.radians(dutch_deg), q.z)
        cam_o.keyframe_insert("location", frame=f)
        cam_o.keyframe_insert("rotation_euler", frame=f)
        foc.keyframe_insert("location", frame=f)
    return cam_o


# ---------- 7. ALL 16 UNIQUE MINIATURE DIORAMA SCENES ----------
def build_scene(scene_id):
    scene = reset_scene()
    mats = make_materials()

    if scene_id == "d01_aerial_farm":
        # Top-down high tilt-shift aerial over wheat farm with giant emu footprints & poppies
        add_terrain(mats, seed=11)
        tint = setup_lighting(scene, "golden_day", (0, 0, 0.5))
        add_fence_row(mats, (-4.5, -2.5, 0), (4.5, -2.5, 0), 7)
        add_fence_row(mats, (-4.5, 2.8, 0), (4.5, 2.8, 0), 7)
        add_duckboards(mats, (-0.2, -4.5, 0), (0.2, 4.5, 0), width=1.1)
        for loc in [(-2.8, 0.8, 0), (-2.2, 1.5, 0), (2.6, -0.8, 0), (3.1, 1.2, 0)]:
            add_hay_bale(mats, loc, rot_z=0.4)
        for loc in [(-3.8, -3.5, 0), (3.9, 3.6, 0), (-4.0, 3.4, 0), (4.2, -3.2, 0)]:
            add_lollipop_tree(mats, loc, scale=1.1, seed=int(abs(loc[0]*10)))
        add_water_tank_and_dam(mats, (2.8, 2.2, 0))
        add_flag(mats, (-1.8, -1.8, 0))
        add_ammo_crate(mats, (-1.2, -0.8, 0), 0.3)
        add_wheat_and_flowers(mats, (0, 0, 0), radius=7.5, count=180, poppy_count=34, blue_count=22, seed=11)
        add_pebbles(mats, (0, 0, 0), 6.0, 50, seed=11)
        cam_p = (0.3, -4.2, 6.2)
        add_puppet_in_3d("MerTop", "meredith_top", (-0.6, -1.0, 0), 1.35, cam_p, tint, top_down=True)
        add_puppet_in_3d("EmuTop1", "emu_reg_top", (0.7, 0.6, 0), 1.45, cam_p, tint, top_down=True, phase=1.0)
        add_puppet_in_3d("EmuTop2", "emu_reg_top", (-0.9, 1.5, 0), 1.35, cam_p, tint, top_down=True, phase=2.0)
        add_puppet_in_3d("EmuTop3", "emu_reg_top", (1.4, -0.4, 0), 1.35, cam_p, tint, top_down=True, phase=3.0)
        setup_camera(scene, (0.3, -4.4, 6.4), (-0.2, -3.6, 5.8), (0, 0.2, 0.1), (0, 0.2, 0.1), lens=44, fstop=1.8)

    elif scene_id == "d02_meredith_hero":
        # Low hero angle behind sandbags, ammo crates, Lewis gun & glowing poppies
        add_terrain(mats, seed=12)
        tint = setup_lighting(scene, "golden_day", (0, 0, 1.0))
        add_sandbag_wall(mats, (-3.4, -0.6, 0), (3.4, -0.6, 0), rows=3, seed=12)
        add_ammo_crate(mats, (-1.5, -1.2, 0), 0.25)
        add_ammo_crate(mats, (1.4, -1.1, 0), -0.3)
        add_lewis_gun(mats, (0.95, -0.9, 0.45), rot_z=-1.3)
        add_canvas_tent(mats, (-3.2, 3.8, 0), 0.4, 1.0, glow=False)
        add_flag(mats, (2.2, 2.8, 0))
        for loc in [(-4.2, 4.5, 0), (4.0, 4.2, 0), (0.8, 6.5, 0)]:
            add_lollipop_tree(mats, loc, 1.15, seed=int(abs(loc[0]*7)))
        add_wheat_and_flowers(mats, (0, 1.0, 0), 8.0, 160, 32, 20, seed=12)
        add_pebbles(mats, (0, -1.0, 0), 5.0, 45, seed=12)
        cam_p = (0.0, -4.4, 1.05)
        add_puppet_in_3d("Meredith", "meredith_front_shout", (-0.15, 0.2, 0), 1.85, cam_p, tint, pop_in=True)
        add_puppet_in_3d("Blond", "blond_3q_right", (1.25, 0.9, 0), 1.60, cam_p, tint, phase=1.4)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.2, 1.0), "wheat", seed=12)
        setup_camera(scene, (0.15, -4.5, 1.02), (-0.1, -3.9, 1.15), (0, 0.2, 1.05), (0, 0.2, 1.12), lens=48, fstop=1.5)

    elif scene_id == "d03_wheat_stampede":
        # Wide establishing pull-back in dusty sepia as 8 scruffy Emus wreck the wheat farm
        add_terrain(mats, seed=13)
        tint = setup_lighting(scene, "dusty_sepia", (0, 0, 1.0))
        add_fence_row(mats, (-4.5, 1.5, 0), (4.5, 1.8, 0), 7)
        for loc in [(-2.2, 2.2, 0), (2.4, 2.5, 0), (-3.1, -0.5, 0)]:
            add_hay_bale(mats, loc, 0.5)
        for loc in [(-4.8, 5.2, 0), (4.6, 5.5, 0), (0.5, 7.2, 0)]:
            add_lollipop_tree(mats, loc, 1.2, seed=int(abs(loc[0]*9)))
        add_wheat_and_flowers(mats, (0, 0.5, 0), 8.5, 220, 36, 20, seed=13)
        add_smoke_puffs(mats, (0, 0.5, 0.2), count=6, scale=1.4, seed=13)
        cam_p = (0.0, -5.2, 1.65)
        emus = [
            ("EmuH", "emu_hero_front_smug", (0.0, 0.0, 0), 1.85, 0.0),
            ("Emu1", "emu_reg_3q_right", (-1.45, 0.8, 0), 1.65, 0.8),
            ("Emu2", "emu_reg_3q_left", (1.45, 0.6, 0), 1.65, 1.6),
            ("Emu3", "emu_reg_front", (-0.85, 2.1, 0), 1.55, 2.4),
            ("Emu4", "emu_reg_3q_right", (0.95, 2.4, 0), 1.55, 3.1),
            ("Emu5", "emu_reg_3q_left", (-2.2, 2.8, 0), 1.50, 3.8),
            ("Emu6", "emu_reg_front", (2.1, 3.0, 0), 1.50, 4.4),
        ]
        for nm, sp, lp, h, ph in emus:
            add_puppet_in_3d(nm, sp, lp, h, cam_p, tint, bob_amp=0.09, sway_deg=4.5, phase=ph)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.2, 1.0), "wheat", seed=13)
        setup_camera(scene, (0.0, -4.6, 1.55), (0.0, -5.6, 1.85), (0, 0.3, 1.0), (0, 0.3, 1.05), lens=38, fstop=1.6)

    elif scene_id == "d04_farmer_hat":
        # Over-the-shoulder orbit: Farmer Jack furious while Hero Emu wears stolen slouch hat!
        add_terrain(mats, seed=14)
        tint = setup_lighting(scene, "golden_day", (0, 0, 1.0))
        add_fence_row(mats, (-4.0, 1.2, 0), (4.0, 1.2, 0), 6)
        add_hay_bale(mats, (-2.0, 1.8, 0), 0.2)
        add_hay_bale(mats, (2.2, 1.6, 0), -0.4)
        add_water_tank_and_dam(mats, (-3.2, 4.2, 0))
        add_lollipop_tree(mats, (3.6, 4.5, 0), 1.25, seed=14)
        add_wheat_and_flowers(mats, (0, 0.5, 0), 7.5, 160, 28, 18, seed=14)
        add_pebbles(mats, (0, -0.5, 0), 5.0, 40, seed=14)
        cam_p = (0.4, -4.2, 1.35)
        add_puppet_in_3d("Farmer", "farmer_front_angry", (-0.95, 0.3, 0), 1.75, cam_p, tint, pop_in=True)
        add_puppet_in_3d("EmuHat", "emu_hero_hat_front", (0.72, -0.25, 0), 1.92, cam_p, tint, phase=1.2)
        add_fg_bokeh_clutter(mats, cam_p, (0.2, 0.0, 1.05), "wheat", seed=14)
        setup_camera(scene, (0.8, -4.3, 1.35), (-0.4, -4.1, 1.42), (0.0, 0.0, 1.08), (0.0, 0.0, 1.08), lens=46, fstop=1.5)

    elif scene_id == "d05_vets_guns":
        # Corridor dolly down farm lane with sandbags, crates & veterans demanding machine guns
        add_terrain(mats, seed=15)
        tint = setup_lighting(scene, "dusty_sepia", (0, 0.5, 1.0))
        add_duckboards(mats, (0, -4.0, 0), (0, 5.5, 0), width=1.45)
        add_fence_row(mats, (-1.8, -3.5, 0), (-1.8, 5.5, 0), 7)
        add_fence_row(mats, (1.8, -3.5, 0), (1.8, 5.5, 0), 7)
        add_sandbag_wall(mats, (-2.6, 0.5, 0), (-1.2, 0.5, 0), rows=3, seed=15)
        add_ammo_crate(mats, (1.15, -0.6, 0), 0.2)
        add_ammo_crate(mats, (1.25, 0.2, 0), -0.15)
        add_hay_bale(mats, (-2.8, 3.2, 0), 0.4)
        add_lollipop_tree(mats, (3.2, 5.2, 0), 1.2, seed=15)
        add_wheat_and_flowers(mats, (0, 1.0, 0), 8.0, 170, 30, 18, seed=15)
        cam_p = (0.0, -4.5, 1.5)
        add_puppet_in_3d("Farmer", "farmer_3q_right", (-0.85, 0.0, 0), 1.75, cam_p, tint, pop_in=True)
        add_puppet_in_3d("Meredith", "meredith_3q_left", (0.75, 0.4, 0), 1.82, cam_p, tint, phase=1.1)
        add_puppet_in_3d("Mac", "mac_3q_right", (-0.1, 1.8, 0), 1.68, cam_p, tint, phase=2.2)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.3, 1.0), "sandbags", seed=15)
        setup_camera(scene, (0.0, -4.8, 1.55), (0.0, -3.7, 1.45), (0, 0.3, 1.05), (0, 0.3, 1.05), lens=44, fstop=1.5)

    elif scene_id == "d06_minister_desk":
        # Cozy night-blue wood office with warm brass banker's lamp & LOW mahogany desk so Minister is fully visible!
        add_terrain(mats, seed=16)
        tint = setup_lighting(scene, "night_blue", (0, 0, 1.1))
        # Wood paneled office floor & back wall
        add_beveled_box("Floor", (0, 0, 0.02), (8.0, 8.0, 0.08), (0,0,0), mats["wood_dark"], bevel=0.01)
        add_beveled_box("BackWall", (0, 2.4, 2.2), (8.0, 0.25, 4.6), (0,0,0), mats["wood"], bevel=0.02)
        # Map frame & flag on back wall
        add_beveled_box("WallMap", (0, 2.22, 2.2), (2.2, 0.06, 1.35), (0,0,0), mats["paper"], bevel=0.02)
        add_flag(mats, (-2.0, 1.8, 0))
        # LOW mahogany desk (height 0.58 so Minister's full torso & head stand clearly above!)
        add_beveled_box("Desk", (0, -0.55, 0.30), (2.5, 0.95, 0.58), (0,0,0), mats["wood_dark"], bevel=0.04)
        add_beveled_box("DeskTop", (0, -0.55, 0.61), (2.65, 1.05, 0.08), (0,0,0), mats["wood_light"], bevel=0.02)
        # Paper stacks, giant red rubber stamp & glowing warm brass lamp on desk!
        add_beveled_box("PapersL", (-0.85, -0.45, 0.72), (0.45, 0.34, 0.16), (0, 0, 0.2), mats["paper"], bevel=0.01)
        add_beveled_box("RedStamp", (0.65, -0.55, 0.72), (0.28, 0.20, 0.14), (0, 0, -0.3), mats["red_stamp"], bevel=0.02)
        add_lantern(mats, (-0.95, -0.65, 0.65), power=175.0)
        add_lantern(mats, (1.15, 0.85, 0.65), power=120.0)
        cam_p = (0.0, -3.9, 1.48)
        add_puppet_in_3d("Minister", "minister_front_smug", (0.0, 0.15, 0.12), 1.92, cam_p, (1.0, 0.94, 0.85), pop_in=True)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.1, 1.18), "office", seed=16)
        setup_camera(scene, (0.12, -4.1, 1.52), (-0.08, -3.5, 1.44), (0, 0.1, 1.18), (0, 0.1, 1.18), lens=48, fstop=1.5)

    elif scene_id == "d07_army_camp":
        # Tilted Dutch night-blue army camp with glowing canvas tents, brass lanterns, ammo crates & 2 Lewis guns!
        add_terrain(mats, seed=17)
        tint = setup_lighting(scene, "night_blue", (0, 0.5, 1.0))
        add_duckboards(mats, (0, -3.5, 0), (0, 4.5, 0), width=1.4)
        add_sandbag_wall(mats, (-3.2, 1.8, 0), (3.2, 1.8, 0), rows=3, seed=17)
        add_canvas_tent(mats, (-2.6, 3.6, 0), 0.35, 1.05, glow=True)
        add_canvas_tent(mats, (2.7, 3.8, 0), -0.35, 1.05, glow=True)
        add_ammo_crate(mats, (-1.2, -0.8, 0), 0.18)
        add_ammo_crate(mats, (-1.15, -0.8, 0.48), -0.12)
        add_ammo_crate(mats, (1.25, -0.7, 0), -0.25)
        add_lewis_gun(mats, (-0.75, -0.2, 0), rot_z=-1.4)
        add_lewis_gun(mats, (0.85, -0.2, 0), rot_z=-1.7)
        add_lantern(mats, (-1.2, -0.8, 0.96), power=160.0)
        add_lantern(mats, (1.25, -0.7, 0.50), power=160.0)
        add_lollipop_tree(mats, (-4.4, 5.2, 0), 1.2, seed=17)
        add_lollipop_tree(mats, (4.4, 5.2, 0), 1.2, seed=18)
        add_wheat_and_flowers(mats, (0, 0, 0), 7.5, 110, 16, 14, seed=17)
        cam_p = (0.2, -4.6, 1.55)
        add_puppet_in_3d("Meredith", "meredith_front_neutral", (0.0, 0.35, 0), 1.82, cam_p, (0.95, 0.92, 0.88), pop_in=True)
        add_puppet_in_3d("Blond", "blond_front_scared", (-1.15, 0.75, 0), 1.65, cam_p, (0.92, 0.90, 0.88), phase=1.3)
        add_puppet_in_3d("Mac", "mac_front_angry", (1.15, 0.75, 0), 1.65, cam_p, (0.92, 0.90, 0.88), phase=2.4)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.3, 1.05), "sandbags", seed=17)
        setup_camera(scene, (0.3, -4.7, 1.42), (-0.2, -4.1, 1.85), (0, 0.35, 1.0), (0, 0.35, 1.08), lens=42, fstop=1.5, dutch_deg=4.5)

    elif scene_id == "d08_nov4_dam":
        # High top-down aerial over reflective dam pond, water tank & sandbag bunker as emus walk straight in!
        add_terrain(mats, seed=18)
        tint = setup_lighting(scene, "golden_day", (0, 0, 0.5))
        add_water_tank_and_dam(mats, (-1.8, 0.8, 0))
        add_sandbag_wall(mats, (-2.6, -2.2, 0), (2.6, -2.2, 0), rows=3, seed=18)
        add_ammo_crate(mats, (-1.2, -2.8, 0), 0.2)
        add_lewis_gun(mats, (0.0, -2.1, 0.45), rot_z=1.57)
        for loc in [(-4.0, -3.0, 0), (4.2, -2.5, 0), (-3.8, 3.8, 0), (4.4, 3.6, 0)]:
            add_lollipop_tree(mats, loc, 1.15, seed=int(abs(loc[0]*11)))
        add_wheat_and_flowers(mats, (0, 0, 0), 8.0, 170, 26, 20, seed=18)
        cam_p = (0.0, -4.6, 6.4)
        add_puppet_in_3d("MerT", "meredith_top", (-0.5, -2.8, 0), 1.25, cam_p, tint, top_down=True)
        add_puppet_in_3d("BldT", "blond_top", (0.6, -2.8, 0), 1.20, cam_p, tint, top_down=True, phase=1.0)
        for idx, (ex, ey) in enumerate([(-0.9, 1.6), (0.3, 1.1), (1.3, 1.9), (-0.2, 2.7), (0.9, 3.1)]):
            add_puppet_in_3d(f"ET{idx}", "emu_reg_top", (ex, ey, 0), 1.35, cam_p, tint, top_down=True, phase=idx*0.7)
        setup_camera(scene, (-0.3, -4.8, 6.5), (0.3, -4.1, 5.9), (0, 0.0, 0.1), (0, 0.0, 0.1), lens=44, fstop=1.8)

    elif scene_id == "d09_ambush_corridor":
        # Trench-like sandbag ambush corridor in tension green/red + glowing warm lanterns (ZERO black frames!)
        add_terrain(mats, seed=19)
        tint = setup_lighting(scene, "tension_green_red", (0, 0.5, 1.0))
        add_duckboards(mats, (0, -4.0, 0), (0, 5.5, 0), width=1.45)
        add_sandbag_wall(mats, (-1.15, -3.5, 0), (-1.15, 5.0, 0), rows=4, seed=19)
        add_sandbag_wall(mats, (1.15, -3.5, 0), (1.15, 5.0, 0), rows=4, seed=20)
        add_lantern(mats, (-1.0, -0.5, 0.85), power=150.0)
        add_lantern(mats, (1.0, 1.6, 0.85), power=150.0)
        add_lantern(mats, (-1.0, 3.4, 0.85), power=140.0)
        add_ammo_crate(mats, (0.65, -0.6, 0), 0.15, 0.85)
        add_lewis_gun(mats, (-0.2, 0.2, 0.55), rot_z=1.55)
        add_smoke_puffs(mats, (0.0, 2.5, 0.8), count=5, scale=1.2, seed=19)
        cam_p = (0.0, -4.2, 1.72)
        add_puppet_in_3d("Mer", "meredith_3q_left", (-0.42, 0.0, 0.06), 1.75, cam_p, (0.95, 0.94, 0.88), pop_in=True)
        add_puppet_in_3d("Blond", "blond_front_scared", (0.45, 0.9, 0.06), 1.65, cam_p, (0.95, 0.94, 0.88), phase=1.1)
        add_puppet_in_3d("Mac", "mac_front_angry", (-0.38, 1.9, 0.06), 1.62, cam_p, (0.95, 0.94, 0.88), phase=2.2)
        add_puppet_in_3d("Emu", "emu_hero_front_smug", (0.2, 3.3, 0.06), 1.85, cam_p, (0.95, 0.94, 0.88), phase=3.0)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.5, 1.05), "sandbags", seed=19)
        setup_camera(scene, (0.0, -4.4, 1.82), (0.0, -3.4, 1.62), (0, 0.8, 1.05), (0, 0.8, 1.05), lens=42, fstop=1.5)

    elif scene_id == "d10_gun_jam":
        # Tight close-up handheld shake: Lewis gun smoking & jammed, Mac & Blond panicking!
        add_terrain(mats, seed=20)
        tint = setup_lighting(scene, "tension_green_red", (0, 0, 1.05))
        add_sandbag_wall(mats, (-2.8, -0.7, 0), (2.8, -0.7, 0), rows=3, seed=21)
        add_lewis_gun(mats, (0.0, -0.55, 0.42), rot_z=-1.57)
        add_smoke_puffs(mats, (0.0, -0.45, 1.22), count=7, scale=0.85, seed=20)
        add_ammo_crate(mats, (-1.3, -0.5, 0), 0.3)
        add_lantern(mats, (1.35, -0.5, 0.65), power=160.0)
        add_wheat_and_flowers(mats, (0, 1.5, 0), 6.5, 120, 22, 14, seed=20)
        cam_p = (0.0, -3.7, 1.32)
        add_puppet_in_3d("Mac", "mac_front_scared", (-0.65, 0.2, 0), 1.82, cam_p, (0.96, 0.94, 0.90), pop_in=True, bob_amp=0.07)
        add_puppet_in_3d("Blond", "blond_front_shout", (0.72, 0.25, 0), 1.80, cam_p, (0.96, 0.94, 0.90), phase=1.5, bob_amp=0.07)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.1, 1.1), "sandbags", seed=20)
        setup_camera(scene, (0.0, -3.8, 1.32), (0.0, -3.5, 1.36), (0, 0.1, 1.15), (0, 0.1, 1.15), lens=50, fstop=1.4, handheld=0.08)

    elif scene_id == "d11_emu_scatter":
        # Low hero tracking pan: Emus dodging & sprinting in all directions through poppies & wheat!
        add_terrain(mats, seed=21)
        tint = setup_lighting(scene, "dusty_sepia", (0, 0, 0.95))
        add_fence_row(mats, (-4.5, 2.2, 0), (4.5, 2.2, 0), 7)
        add_hay_bale(mats, (-2.6, 2.8, 0), 0.3)
        add_hay_bale(mats, (2.8, 2.6, 0), -0.5)
        add_lollipop_tree(mats, (-4.2, 5.2, 0), 1.2, seed=21)
        add_lollipop_tree(mats, (4.0, 5.4, 0), 1.2, seed=22)
        add_wheat_and_flowers(mats, (0, 0.5, 0), 8.5, 190, 38, 24, seed=21)
        add_smoke_puffs(mats, (-0.8, 0.2, 0.2), count=5, scale=1.1, seed=21)
        cam_p = (-0.5, -4.5, 1.05)
        add_puppet_in_3d("EmuDodge", "emu_hero_dodge", (0.1, 0.0, 0), 1.88, cam_p, tint, bob_amp=0.11, sway_deg=6.0)
        add_puppet_in_3d("EmuL", "emu_reg_3q_left", (-1.5, 1.1, 0), 1.65, cam_p, tint, bob_amp=0.10, phase=1.2)
        add_puppet_in_3d("EmuR", "emu_reg_3q_right", (1.6, 1.3, 0), 1.65, cam_p, tint, bob_amp=0.10, phase=2.4)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.2, 1.0), "wheat", seed=21)
        setup_camera(scene, (-0.9, -4.5, 1.02), (0.6, -4.3, 1.10), (0, 0.2, 1.0), (0.3, 0.2, 1.0), lens=44, fstop=1.5)

    elif scene_id == "d12_truck_planb":
        # Over-the-shoulder bumpy tracking: 1930s military truck bouncing over dirt ruts while Emu easily outruns it!
        add_terrain(mats, seed=22, hill_h=0.55)
        tint = setup_lighting(scene, "golden_day", (0, 0, 1.2))
        add_truck(mats, (-0.3, 0.3, 0), rot_z=0.18, scale=1.08)
        add_fence_row(mats, (-5.0, 3.0, 0), (5.0, 3.0, 0), 7)
        add_hay_bale(mats, (3.2, 2.2, 0), 0.3)
        add_lollipop_tree(mats, (-4.2, 4.8, 0), 1.2, seed=23)
        add_lollipop_tree(mats, (4.2, 5.2, 0), 1.2, seed=24)
        add_wheat_and_flowers(mats, (0, 0.5, 0), 8.5, 160, 28, 18, seed=22)
        add_pebbles(mats, (0, -0.5, 0), 6.0, 65, seed=22)
        add_smoke_puffs(mats, (-2.2, 0.0, 0.4), count=5, scale=1.0, seed=22)
        cam_p = (0.4, -5.0, 1.75)
        add_puppet_in_3d("MerTrk", "meredith_front_shout", (-0.8, 0.2, 0.85), 1.55, cam_p, tint, bob_amp=0.12, sway_deg=5.0)
        add_puppet_in_3d("BldTrk", "blond_front_scared", (0.05, 0.35, 0.85), 1.48, cam_p, tint, bob_amp=0.14, sway_deg=6.0, phase=1.0)
        add_puppet_in_3d("EmuRun", "emu_hero_3q_right", (2.05, -0.6, 0), 1.78, cam_p, tint, bob_amp=0.09, phase=2.0)
        add_fg_bokeh_clutter(mats, cam_p, (0.2, 0.2, 1.3), "wheat", seed=22)
        setup_camera(scene, (0.6, -5.2, 1.75), (-0.2, -4.8, 1.82), (0.2, 0.2, 1.32), (0.2, 0.2, 1.32), lens=42, fstop=1.6, handheld=0.09)

    elif scene_id == "d13_scoreboard_camp":
        # Wide night-blue camp with warm lantern glow, ammo crate stacks, canvas tent & defeated soldiers
        add_terrain(mats, seed=23)
        tint = setup_lighting(scene, "night_blue", (0, 0.3, 1.0))
        add_duckboards(mats, (-2.5, 0, 0), (2.5, 0, 0), width=1.4)
        add_canvas_tent(mats, (0.0, 3.6, 0), 0.0, 1.15, glow=True)
        for dx, dz in [(-1.8, 0), (-1.8, 0.48), (-1.8, 0.96), (1.8, 0), (1.8, 0.48)]:
            add_ammo_crate(mats, (dx, 0.8, dz), 0.12)
        add_lantern(mats, (-1.8, 0.8, 1.44), power=170.0)
        add_lantern(mats, (1.8, 0.8, 0.96), power=170.0)
        add_sandbag_wall(mats, (-3.4, -1.6, 0), (3.4, -1.6, 0), rows=2, seed=23)
        add_lollipop_tree(mats, (-4.2, 4.8, 0), 1.2, seed=25)
        add_lollipop_tree(mats, (4.2, 4.8, 0), 1.2, seed=26)
        cam_p = (0.0, -4.8, 1.62)
        add_puppet_in_3d("Mer", "meredith_front_scared", (0.0, 0.2, 0.06), 1.82, cam_p, (0.94, 0.92, 0.88))
        add_puppet_in_3d("Blond", "blond_front_neutral", (-1.05, 0.4, 0.06), 1.65, cam_p, (0.92, 0.90, 0.88), phase=1.2)
        add_puppet_in_3d("Mac", "mac_front_angry", (1.05, 0.4, 0.06), 1.65, cam_p, (0.92, 0.90, 0.88), phase=2.4)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.3, 1.05), "sandbags", seed=23)
        setup_camera(scene, (0.0, -5.0, 1.65), (0.0, -4.3, 1.58), (0, 0.3, 1.05), (0, 0.3, 1.05), lens=42, fstop=1.6)

    elif scene_id == "d14_newspaper_mock":
        # Tilted Dutch dusty-sepia farm porch with newspapers, brass lantern & smug Emu + laughing Farmer
        add_terrain(mats, seed=24)
        tint = setup_lighting(scene, "dusty_sepia", (0, 0, 1.0))
        add_fence_row(mats, (-4.0, 1.6, 0), (4.0, 1.6, 0), 6)
        # Wooden table covered in newspapers
        add_beveled_box("NewsTable", (0, -0.5, 0.38), (1.8, 0.9, 0.72), (0,0,0), mats["wood"], bevel=0.03)
        for nx, ny, rot in [(-0.45, -0.45, 0.2), (0.15, -0.55, -0.15), (0.55, -0.42, 0.35)]:
            add_beveled_box("Paper", (nx, ny, 0.78), (0.48, 0.36, 0.04), (0, 0, rot), mats["paper"], bevel=0.008)
        add_lantern(mats, (-0.75, -0.6, 0.76), power=120.0)
        add_hay_bale(mats, (-2.6, 2.4, 0), 0.2)
        add_lollipop_tree(mats, (3.4, 4.4, 0), 1.2, seed=27)
        add_wheat_and_flowers(mats, (0, 0.5, 0), 7.5, 150, 30, 18, seed=24)
        cam_p = (0.3, -4.1, 1.48)
        add_puppet_in_3d("Farmer", "farmer_front_angry", (-0.85, 0.35, 0), 1.75, cam_p, tint)
        add_puppet_in_3d("EmuNews", "emu_hero_front_smug", (0.72, 0.25, 0), 1.85, cam_p, tint, phase=1.4)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.2, 1.05), "wheat", seed=24)
        setup_camera(scene, (0.5, -4.3, 1.48), (-0.3, -4.0, 1.42), (0, 0.2, 1.05), (0, 0.2, 1.05), lens=46, fstop=1.5, dutch_deg=-4.0)

    elif scene_id == "d15_army_retreat":
        # Golden sunset corridor pull-back: soldiers' backs retreating toward truck while Emus watch smugly!
        add_terrain(mats, seed=25)
        tint = setup_lighting(scene, "golden_day", (0, 0.5, 1.0))
        add_fence_row(mats, (-2.2, -3.5, 0), (-2.2, 6.0, 0), 7)
        add_fence_row(mats, (2.2, -3.5, 0), (2.2, 6.0, 0), 7)
        add_truck(mats, (0.2, 4.2, 0), rot_z=1.45, scale=0.95)
        add_lollipop_tree(mats, (-3.6, 4.5, 0), 1.2, seed=28)
        add_lollipop_tree(mats, (3.8, 4.8, 0), 1.2, seed=29)
        add_wheat_and_flowers(mats, (0, 1.0, 0), 8.5, 180, 32, 20, seed=25)
        add_smoke_puffs(mats, (0.2, 3.6, 0.5), count=5, scale=1.2, seed=25)
        cam_p = (0.0, -4.5, 1.45)
        add_puppet_in_3d("MerBk", "meredith_back", (-0.65, 1.5, 0), 1.65, cam_p, tint)
        add_puppet_in_3d("BldBk", "blond_back", (0.55, 1.8, 0), 1.58, cam_p, tint, phase=1.0)
        add_puppet_in_3d("EmuVic", "emu_hero_hat_front", (-0.9, -0.5, 0), 1.88, cam_p, tint, phase=2.0)
        add_puppet_in_3d("EmuVic2", "emu_reg_front", (0.95, -0.4, 0), 1.72, cam_p, tint, phase=3.0)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.2, 1.0), "wheat", seed=25)
        setup_camera(scene, (0.0, -4.3, 1.42), (0.0, -5.2, 1.62), (0, 0.4, 1.05), (0, 0.4, 1.05), lens=44, fstop=1.5)

    elif scene_id == "d16_emu_victory_crowd":
        # Exact match to Reference Tile 15 ("COMMENT ZERO"): dimmed night-blue diorama crowd
        # of angry/scared soldiers & smug Emus behind sandbags & lanterns, clean top-center space for COMMENT EMU!
        add_terrain(mats, seed=26)
        tint = setup_lighting(scene, "night_blue", (0, 0.3, 0.9))
        add_sandbag_wall(mats, (-3.5, 2.2, 0), (3.5, 2.2, 0), rows=3, seed=26)
        add_duckboards(mats, (0, -3.5, 0), (0, 4.0, 0), width=1.8)
        add_lantern(mats, (-1.8, -0.4, 0.35), power=150.0)
        add_lantern(mats, (1.8, -0.4, 0.35), power=150.0)
        add_lantern(mats, (0.0, 2.3, 0.85), power=160.0)
        add_ammo_crate(mats, (-1.9, -0.4, 0), 0.2, 0.85)
        add_ammo_crate(mats, (1.9, -0.4, 0), -0.2, 0.85)
        add_flag(mats, (2.2, 2.6, 0))
        cam_p = (0.0, -4.8, 1.55)
        # Foreground row: angry/defeated soldiers (lower half of frame!)
        add_puppet_in_3d("MerEnd", "meredith_front_shout", (0.68, -0.45, 0), 1.68, cam_p, (0.92, 0.90, 0.88))
        add_puppet_in_3d("BldEnd", "blond_front_scared", (-0.68, -0.45, 0), 1.62, cam_p, (0.92, 0.90, 0.88), phase=1.1)
        add_puppet_in_3d("MacEnd", "mac_front_angry", (-1.55, 0.45, 0), 1.55, cam_p, (0.88, 0.88, 0.90), phase=2.0)
        add_puppet_in_3d("FrmEnd", "farmer_front_angry", (1.55, 0.45, 0), 1.55, cam_p, (0.88, 0.88, 0.90), phase=2.8)
        # Mid/Back row: smug victorious Emus towering behind!
        add_puppet_in_3d("EmuEnd1", "emu_hero_hat_front", (0.0, 1.35, 0), 1.95, cam_p, (0.92, 0.90, 0.88), phase=0.6)
        add_puppet_in_3d("EmuEnd2", "emu_reg_front", (-1.15, 1.65, 0), 1.78, cam_p, (0.86, 0.88, 0.92), phase=1.8)
        add_puppet_in_3d("EmuEnd3", "emu_hero_front_smug", (1.15, 1.65, 0), 1.78, cam_p, (0.86, 0.88, 0.92), phase=2.9)
        add_fg_bokeh_clutter(mats, cam_p, (0, 0.2, 1.05), "sandbags", seed=26)
        setup_camera(scene, (0.0, -5.0, 1.65), (0.0, -4.4, 1.58), (0, 0.3, 1.15), (0, 0.3, 1.15), lens=40, fstop=1.6)

    return scene


ALL_SCENES = [
    "d01_aerial_farm", "d02_meredith_hero", "d03_wheat_stampede", "d04_farmer_hat",
    "d05_vets_guns", "d06_minister_desk", "d07_army_camp", "d08_nov4_dam",
    "d09_ambush_corridor", "d10_gun_jam", "d11_emu_scatter", "d12_truck_planb",
    "d13_scoreboard_camp", "d14_newspaper_mock", "d15_army_retreat", "d16_emu_victory_crowd",
]


def render_one(scene_id):
    out_dir = os.path.join(OUT_ROOT, scene_id)
    frames_dir = os.path.join(out_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    plate_mp4 = os.path.join(out_dir, "plate.mp4")
    if os.path.exists(plate_mp4) and os.path.getsize(plate_mp4) > 20000:
        print(f"[skip] {scene_id} already rendered")
        return

    scene = build_scene(scene_id)
    scene.render.filepath = os.path.join(frames_dir, "f_")
    bpy.ops.render.render(animation=True)

    # Encode seamless 30fps H.264 plate (exact N_FRAMES frames)
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "30",
        "-i", os.path.join(frames_dir, "f_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "fast",
        plate_mp4
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Save exact anchors.json with total_frames = N_FRAMES so Remotion <Loop> NEVER hits black!
    with open(os.path.join(out_dir, "anchors.json"), "w") as f:
        json.dump({"fps": 30, "width": RES_W, "height": RES_H, "total_frames": N_FRAMES, "anchors": [], "frames": []}, f)
    # Clean raw PNG frames to keep zip compact
    for fn in os.listdir(frames_dir):
        os.remove(os.path.join(frames_dir, fn))
    print(f"[done] {scene_id} -> {plate_mp4} ({os.path.getsize(plate_mp4)//1024} KB)", flush=True)


if __name__ == "__main__":
    targets = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ALL_SCENES
    for sid in targets:
        render_one(sid)
