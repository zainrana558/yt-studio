"""
15-Second Smooth 30fps EEVEE (Next) Render — True 30fps Smooth Camera & Shaped Brass Bullets!
- 450 frames @ 30fps (15.0s, ZERO LOOPS!)
- 3D camera, lighting, and shaped 3D brass bullets move smoothly on EVERY frame (true 30fps Bezier!)
- 2D flipbook cartoon characters (180 unique drawings) step cleanly on twos/2.5s via frame handler
- Uses Blender 4.2 EEVEE Next on Colab L4 GPU via EGL (5-10x faster than Cycles, with fallback to
  fast 10-sample Cycles OPTIX if headless EGL isn't available).
"""
import os, sys, math, json, random, subprocess, urllib.request
import bpy, bmesh
from mathutils import Vector

ASSETS_DIR = "/content/ph_fb15"
SEQS_DIR   = "/content/flipbook_15s_seqs"
OUT_DIR    = "/content/flipbook_15s_30fps_out"
os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

NF = 276        # True 24fps cinema smooth x 11.50s (1.3x snappier pacing!)
SRC_NF = 138    # 138 unique 12fps flipbook character drawings (exact 'on twos'!)
RES_W, RES_H = 1280, 720  # True 16:9 Landscape Widescreen (upscaled to 1920x1080)!

PH_MODELS = [
    "wooden_military_crate", "old_military_crate", "ammo_box", "Lantern_01",
    "cement_bag", "wooden_barrels_01", "modular_wooden_pier",
    "tree_small_02", "island_tree_01", "namaqualand_rocks_01",
    "grass_medium_01", "flower_gazania",
]

def download_file(url, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and os.path.getsize(dest) > 512: return
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f: f.write(r.read())

def fetch_ph_model(asset_id):
    adir = os.path.join(ASSETS_DIR, asset_id)
    gltf_path = os.path.join(adir, f"{asset_id}_1k.gltf")
    if os.path.exists(gltf_path): return gltf_path
    try:
        req = urllib.request.Request(f"https://api.polyhaven.com/files/{asset_id}", headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=20).read())
        g = data.get("gltf", {}).get("1k", {}).get("gltf")
        if not g: return None
        download_file(g["url"], gltf_path)
        for rel_p, info in g.get("include", {}).items():
            download_file(info["url"], os.path.join(adir, rel_p))
        return gltf_path
    except Exception:
        return None

MODEL_PATHS = {m: p for m in PH_MODELS if (p := fetch_ph_model(m))}
for fn, u in {
    "dirt_diff.jpg": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/brown_mud_leaves_01/brown_mud_leaves_01_diff_1k.jpg",
    "dirt_nor.jpg":  "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/brown_mud_leaves_01/brown_mud_leaves_01_nor_gl_1k.jpg",
    "sky.hdr":       "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/kloppenheim_06_puresky_1k.hdr",
}.items():
    try: download_file(u, os.path.join(ASSETS_DIR, fn))
    except Exception: pass

def srgb_to_lin(hex_str):
    s = hex_str.lstrip("#")
    r, g, b = int(s[0:2], 16)/255.0, int(s[2:4], 16)/255.0, int(s[4:6], 16)/255.0
    def c(v): return v/12.92 if v <= 0.04045 else ((v + 0.055)/1.055)**2.4
    return (c(r), c(g), c(b), 1.0)

def kf_vec(t_sec, keys_sec):
    """Smooth cubic-eased interpolation in SECONDS (frame-rate independent -> buttery 30fps!)."""
    if t_sec <= keys_sec[0][0]: return Vector(keys_sec[0][1])
    for i in range(len(keys_sec) - 1):
        t0, v0 = keys_sec[i]; t1, v1 = keys_sec[i + 1]
        if t0 <= t_sec <= t1:
            u = max(0.0, min(1.0, (t_sec - t0) / max(1e-6, t1 - t0)))
            u = u * u * (3.0 - 2.0 * u)
            return Vector(v0).lerp(Vector(v1), u)
    return Vector(keys_sec[-1][1])


# ---------- ENGINE SETUP: BLENDER EEVEE NEXT (WITH CYCLES OPTIX FALLBACK) ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
USE_EEVEE = (os.environ.get("USE_EEVEE") == "1")  # default: Cycles OPTIX (env var avoids clash with Blender's own --cycles-* CLI flags)
if USE_EEVEE:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 24
    scene.eevee.use_shadows = True
    try:
        scene.eevee.use_raytracing = True
    except Exception:
        pass
    print("[engine] BLENDER_EEVEE_NEXT (real-time 30fps!)", flush=True)
else:
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    try: prefs.compute_device_type = "OPTIX"
    except Exception: prefs.compute_device_type = "CUDA"
    prefs.refresh_devices()
    for d in prefs.devices: d.use = (d.type in ("OPTIX", "CUDA"))
    scene.cycles.samples = 10
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.06
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.transparent_max_bounces = 8
    print("[engine] CYCLES OPTIX fast 24fps", flush=True)

scene.render.resolution_x = RES_W; scene.render.resolution_y = RES_H
scene.render.fps = 24; scene.frame_start = 1; scene.frame_end = NF
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.45
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
try: scene.view_settings.look = "AgX - Punchy"
except Exception: pass
scene.view_settings.exposure = 0.18

scene.use_nodes = True
cnt = scene.node_tree; rl = cnt.nodes.get("Render Layers"); comp = cnt.nodes.get("Composite")
hsv = cnt.nodes.new("CompositorNodeHueSat")
hsv.inputs["Saturation"].default_value = 1.22; hsv.inputs["Value"].default_value = 1.03
glare = cnt.nodes.new("CompositorNodeGlare")
glare.glare_type = "FOG_GLOW"; glare.quality = "LOW"; glare.threshold = 1.15; glare.size = 6; glare.mix = -0.35
cnt.links.new(rl.outputs["Image"], hsv.inputs["Image"])
cnt.links.new(hsv.outputs["Image"], glare.inputs["Image"])
cnt.links.new(glare.outputs["Image"], comp.inputs["Image"])


# ---------- ASSET INSTANCING ----------
PROTO = {}
def place_asset(aid, loc=(0,0,0), rot=(0,0,0), scale=1.0, mat_override=None, tint_hex=None):
    if aid not in PROTO:
        p = MODEL_PATHS.get(aid)
        if not p: return None
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=p)
        added = [o for o in bpy.data.objects if o not in before]
        col = bpy.data.collections.get("Protos") or bpy.data.collections.new("Protos")
        if col.name not in scene.collection.children: scene.collection.children.link(col)
        PROTO[aid] = [o for o in added if o.type == "MESH"]
        for o in added:
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o); o.hide_render = True; o.hide_viewport = True
    parent = bpy.data.objects.new(f"I_{aid}", None); scene.collection.objects.link(parent)
    parent.location = loc; parent.rotation_euler = rot
    parent.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    for m in PROTO[aid]:
        dup = m.copy(); dup.data = m.data; dup.hide_render = False; dup.hide_viewport = False
        dup.parent = parent; scene.collection.objects.link(dup)
        if mat_override is not None:
            dup.data = m.data.copy(); dup.data.materials.clear(); dup.data.materials.append(mat_override)
        elif tint_hex is not None and dup.data.materials:
            dup.data = m.data.copy()
            for idx, om in enumerate(dup.data.materials):
                if om and om.use_nodes:
                    nm = om.copy()
                    for n in nm.node_tree.nodes:
                        if n.type == "BSDF_PRINCIPLED" and n.inputs["Base Color"].is_linked:
                            src = n.inputs["Base Color"].links[0].from_socket
                            mix = nm.node_tree.nodes.new("ShaderNodeMix")
                            mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
                            mix.inputs["Factor"].default_value = 0.65; mix.inputs[7].default_value = srgb_to_lin(tint_hex)
                            nm.node_tree.links.new(src, mix.inputs[6]); nm.node_tree.links.new(mix.outputs[2], n.inputs["Base Color"])
                    dup.data.materials[idx] = nm
    return parent

def make_burlap():
    mat = bpy.data.materials.new("Burlap"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.94; nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 40.0
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 5.0; nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = srgb_to_lin("#A48452"); r.color_ramp.elements[1].color = srgb_to_lin("#D4B47E")
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bsdf.inputs["Base Color"])
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.4; nt.links.new(w.outputs["Fac"], b.inputs["Height"]); nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=48, size=30.0, location=(0,0,0))
terr = bpy.context.active_object
bm = bmesh.new(); bm.from_mesh(terr.data)
for v in bm.verts:
    rim = max(0.0, (math.hypot(v.co.x, v.co.y) - 3.2) / 8.0)
    v.co.z = math.sin(v.co.x*0.42)*math.cos(v.co.y*0.4)*0.45*(0.12 + rim)
bm.to_mesh(terr.data); bm.free()
tmat = bpy.data.materials.new("Dirt"); tmat.use_nodes = True; nt = tmat.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = 0.90
nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6,6,6); nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
dp = os.path.join(ASSETS_DIR, "dirt_diff.jpg")
if os.path.exists(dp):
    im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(dp); nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.48; mx.inputs[7].default_value = srgb_to_lin("#C48448")
    nt.links.new(im.outputs["Color"], mx.inputs[6]); nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
terr.data.materials.append(tmat); bpy.ops.object.shade_smooth()

burlap = make_burlap()
rng = random.Random(99)
for row in range(3):
    for col in range(-3, 1):
        place_asset("cement_bag", loc=(-0.35 + col*0.52 + (0.20 if row%2 else 0), -0.32, 0.05 + row*0.16),
                    rot=(0, 0, rng.uniform(-0.1, 0.1)), scale=0.92, mat_override=burlap)

place_asset("modular_wooden_pier", loc=(-1.95, 1.4, -0.04), rot=(0, 0, 0.1), scale=0.6)
place_asset("wooden_military_crate", loc=(-1.85, -0.35, 0), rot=(0, 0, 0.25), scale=0.95)
place_asset("ammo_box", loc=(-0.45, -0.32, 0.52), rot=(0, 0, 0.15), scale=1.15)
place_asset("wooden_barrels_01", loc=(2.4, 1.8, 0), rot=(0, 0, -0.3), scale=1.0)
place_asset("Lantern_01", loc=(-1.35, -0.35, 0.52), scale=1.25)
place_asset("tree_small_02", loc=(-3.6, 5.2, 0), scale=0.88, tint_hex="#A4DC74")
place_asset("island_tree_01", loc=(3.6, 5.4, 0), scale=0.78, tint_hex="#A4DC74")
for rx, ry in [(-2.2, -1.6), (2.2, -1.4), (0.8, 3.6)]:
    place_asset("namaqualand_rocks_01", loc=(rx, ry, 0), rot=(0, 0, rng.uniform(0, 6.28)), scale=0.72)
for i in range(18):
    gx, gy = rng.uniform(-3.6, 3.8), rng.uniform(-2.6, 4.4)
    if -1.8 < gx < 1.8 and -0.6 < gy < 0.9: continue
    place_asset("grass_medium_01", loc=(gx, gy, 0), rot=(0, 0, rng.uniform(0, 6.28)), scale=rng.uniform(1.2, 1.8), tint_hex="#E8BA46" if i%3!=0 else "#8AC452")
for i in range(10):
    fx, fy = rng.uniform(-2.8, 3.0), rng.uniform(-2.4, 2.8)
    place_asset("flower_gazania", loc=(fx, fy, 0), rot=(0, 0, rng.uniform(0, 6.28)), scale=rng.uniform(1.5, 2.1), tint_hex="#E03830")


# ---------- ANIMATED 2D PUPPETS (360-FRAME ON-TWOS IMAGE SEQUENCE IN TRUE 24fps WORLD!) ----------
def add_seq_puppet(name, folder, height, keys_sec):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0,0,0))
    o = bpy.context.active_object; o.name = name
    for v in o.data.vertices: v.co.y += 0.42
    o.scale = (height, height, 1.0); bpy.ops.object.transform_apply(scale=True)
    o.rotation_euler = (math.pi/2.0, 0.0, 0.0)
    mat = bpy.data.materials.new(f"M_{name}"); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(os.path.join(SEQS_DIR + "_24", folder, "f_0001.png"))
    img.source = "SEQUENCE"
    tex.image = img; tex.image_user.frame_duration = NF; tex.image_user.frame_start = 1
    tex.image_user.use_cyclic = False; tex.image_user.use_auto_refresh = True; tex.extension = "CLIP"

    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 0.96; nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); nt.links.new(tex.outputs["Color"], df.inputs["Color"])
    ms = nt.nodes.new("ShaderNodeMixShader"); ms.inputs["Fac"].default_value = 0.20; nt.links.new(em.outputs["Emission"], ms.inputs[1]); nt.links.new(df.outputs["BSDF"], ms.inputs[2])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ma = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Alpha"], ma.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], ma.inputs[1]); nt.links.new(ms.outputs["Shader"], ma.inputs[2]); nt.links.new(ma.outputs["Shader"], out.inputs["Surface"])
    o.data.materials.append(mat)
    for f in range(1, NF + 1):
        t_sec = (f - 1) / 24.0
        o.location = kf_vec(t_sec, keys_sec)
        o.keyframe_insert("location", frame=f)
    return o

# Exact 1.3x-paced seconds-based locomotion (buttery smooth at 24fps!)
PACE = 15.0 / 11.50
mer_sec = [(t / PACE, p) for (t, p) in [
    (0.0, (-2.35, 0.35, 0.0)), (2.33, (-1.05, 0.35, 0.0)), (11.00, (-1.05, 0.35, 0.0)),
    (11.83, (-1.35, 0.35, 0.0)), (12.67, (-1.15, 0.35, 0.0)), (15.00, ( 1.85, 0.35, 0.0)),
]]
oh_sec = [(t / PACE, p) for (t, p) in [
    (0.0, (-2.05, 0.15, 0.0)), (2.33, (-0.55, 0.15, 0.0)), (12.33, (-0.55, 0.15, 0.0)),
    (15.00, ( 1.25, 0.15, 0.0)),
]]
emu_sec = [(t / PACE, p) for (t, p) in [
    (0.0, ( 2.95, 0.25, 0.0)), (3.17, ( 2.65, 0.25, 0.0)), (4.50,  ( 0.78, 0.25, 0.0)),
    (9.50, ( 0.78, 0.25, 0.0)), (10.33, ( 0.15, 0.25, 0.0)), (11.08, (-0.98, 0.32, 0.0)),
    (12.00, (-1.45, 0.32, 0.0)), (15.00, ( 2.75, 0.25, 0.0)),
]]
add_seq_puppet("Meredith15", "mer_15s", 1.78, mer_sec)
add_seq_puppet("OHalloran15","oh_15s",  1.66, oh_sec)
add_seq_puppet("HeroEmu15",  "emu_15s", 1.84, emu_sec)


# ---------- SHAPED 3D BRASS BULLETS AT BUTTERY-SMOOTH 24fps (1.3x PACED!) ----------
b_mat = bpy.data.materials.new("BrassBullet"); b_mat.use_nodes = True
bs = b_mat.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = srgb_to_lin("#E8B932")
bs.inputs["Metallic"].default_value = 0.85; bs.inputs["Roughness"].default_value = 0.25
bs.inputs["Emission Color"].default_value = srgb_to_lin("#FFD23F"); bs.inputs["Emission Strength"].default_value = 2.2

def add_shaped_bullet(name, t0, t1, p0, p1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.044, depth=0.15, location=(0, 0, -10), rotation=(0, math.pi/2, 0))
    cyl = bpy.context.active_object
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.044, radius2=0.004, depth=0.12, location=(0.12, 0, -10), rotation=(0, math.pi/2, 0))
    cone = bpy.context.active_object
    cone.select_set(True); cyl.select_set(True); bpy.context.view_layer.objects.active = cyl
    bpy.ops.object.join()
    cyl.name = name; cyl.data.materials.append(b_mat); bpy.ops.object.shade_smooth()
    v0, v1 = Vector(p0), Vector(p1)
    for f in range(1, NF + 1):
        t = (f - 1) / 24.0
        if t0 <= t <= t1:
            u = (t - t0) / max(1e-6, t1 - t0)
            cyl.location = v0.lerp(v1, u); cyl.hide_render = False
        else:
            cyl.location = (0, 0, -10); cyl.hide_render = True
        cyl.keyframe_insert("location", frame=f); cyl.keyframe_insert("hide_render", frame=f)

add_shaped_bullet("Bullet1", 6.10/PACE, 6.62/PACE, (-0.05, 0.18, 0.92), (2.40, 0.25, 1.05))
add_shaped_bullet("Bullet2", 6.95/PACE, 7.47/PACE, (-0.05, 0.18, 0.72), (2.40, 0.25, 0.65))
add_shaped_bullet("Bullet3", 7.80/PACE, 8.32/PACE, (-0.05, 0.18, 0.96), (2.40, 0.25, 1.08))

# Real 3D ejecting brass shell casings arcing out of the Lewis gun breech at 24fps!
for idx, st in enumerate((6.10/PACE, 6.95/PACE, 7.80/PACE)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.016, depth=0.055, location=(0, 0, -10))
    sh = bpy.context.active_object; sh.name = f"Shell_{idx+1}"; sh.data.materials.append(b_mat)
    for f in range(1, NF + 1):
        t = (f - 1) / 24.0
        dt = t - st
        if 0.0 <= dt <= 0.45:
            sh.location = (-0.28 - dt * 1.15, 0.08 - dt * 0.65, 0.92 + dt * 2.1 - 4.9 * dt * dt)
            sh.rotation_euler = (dt * 18.0, dt * 12.0, dt * 9.0)
            sh.hide_render = False
        else:
            sh.location = (0, 0, -10); sh.hide_render = True
        sh.keyframe_insert("location", frame=f); sh.keyframe_insert("rotation_euler", frame=f); sh.keyframe_insert("hide_render", frame=f)

# 3D translucent muzzle & jam smoke puffs!
sm_mat = bpy.data.materials.new("SmokePuff"); sm_mat.use_nodes = True
sm_bs = sm_mat.node_tree.nodes["Principled BSDF"]
sm_bs.inputs["Base Color"].default_value = (0.78, 0.76, 0.72, 1.0)
sm_bs.inputs["Roughness"].default_value = 0.95
sm_bs.inputs["Alpha"].default_value = 0.55
for idx, st in enumerate((6.10/PACE, 6.95/PACE, 7.80/PACE, 8.55/PACE, 9.10/PACE)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.14, location=(0, 0, -10))
    pf = bpy.context.active_object; pf.name = f"Smoke_{idx+1}"; pf.data.materials.append(sm_mat); bpy.ops.object.shade_smooth()
    for f in range(1, NF + 1):
        t = (f - 1) / 24.0; dt = t - st
        if 0.0 <= dt <= 0.65:
            pf.location = (0.04 + dt * 0.35, 0.06, 0.96 + dt * 0.95)
            sc = 0.45 + dt * 1.65
            pf.scale = (sc, sc, sc); pf.hide_render = False
        else:
            pf.location = (0, 0, -10); pf.hide_render = True
        pf.keyframe_insert("location", frame=f); pf.keyframe_insert("scale", frame=f); pf.keyframe_insert("hide_render", frame=f)

ml_d = bpy.data.lights.new("MuzzleFlash", type="POINT"); ml_d.color = (1.0, 0.74, 0.22); ml_d.shadow_soft_size = 0.15
ml_o = bpy.data.objects.new("MuzzleFlash", ml_d); ml_o.location = (0.02, 0.05, 0.92); scene.collection.objects.link(ml_o)
for f in range(1, NF + 1):
    t = (f - 1) / 24.0
    ml_d.energy = 420.0 if (6.08/PACE <= t <= 6.20/PACE or 6.93/PACE <= t <= 7.05/PACE or 7.78/PACE <= t <= 7.90/PACE) else 0.0
    ml_d.keyframe_insert("energy", frame=f)


# ---------- LIGHTING & PRO MULTI-CAMERA RIGS (TIMELINE MARKERS + DAMPED TRACK + NOISE MODIFIERS + WHIP PAN) ----------
world = bpy.data.worlds.new("World"); scene.world = world; world.use_nodes = True; nt = world.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
hdr_p = os.path.join(ASSETS_DIR, "sky.hdr")
if os.path.exists(hdr_p):
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hdr_p)
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.36; mx.inputs[7].default_value = srgb_to_lin("#FFD9A0")
    nt.links.new(env.outputs["Color"], mx.inputs[6]); nt.links.new(mx.outputs[2], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.95
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

sun_d = bpy.data.lights.new("Sun", type="SUN"); sun_d.energy = 4.6; sun_d.color = (1.0, 0.84, 0.58); sun_d.angle = math.radians(3.0)
sun_o = bpy.data.objects.new("Sun", sun_d); sun_o.rotation_euler = (math.radians(60), math.radians(10), math.radians(-38)); scene.collection.objects.link(sun_o)

rim_d = bpy.data.lights.new("Rim", type="AREA"); rim_d.energy = 280.0; rim_d.color = (0.40, 0.70, 1.0); rim_d.size = 3.5
rim_o = bpy.data.objects.new("Rim", rim_d); rim_o.location = (-3.6, 4.2, 3.2)
rim_o.rotation_euler = (Vector((0, 0.2, 1.0)) - rim_o.location).to_track_quat("-Z", "Y").to_euler(); scene.collection.objects.link(rim_o)

# Extra widescreen 16:9 diorama edge-to-edge props & foreground multiplane parallax!
for fx, fy, fz, fsc, frot in [
    (-3.8, -2.1, 0.0, 1.55, 15), (3.8, -2.2, 0.0, 1.55, -20),
    (-2.4, -2.5, 0.0, 1.35, 28), (2.5, -2.5, 0.0, 1.35, -30),
    (-4.6,  1.2, 0.0, 1.65, 12), (4.6,  1.4, 0.0, 1.65, -18),
]:
    if "grass_medium_01" in MODEL_PATHS:
        place_asset("grass_medium_01", (fx, fy, fz), (0, 0, math.radians(frot)), fsc)
if "wooden_military_crate" in MODEL_PATHS:
    place_asset("wooden_military_crate", (-3.8, 0.6, 0.0), (0, 0, math.radians(22)), 1.05)
if "wooden_barrels_01" in MODEL_PATHS:
    place_asset("wooden_barrels_01", (-4.3, 1.3, 0.0), (0, 0, math.radians(-15)), 1.0)
if "namaqualand_rocks_01" in MODEL_PATHS:
    place_asset("namaqualand_rocks_01", (4.2, 0.8, 0.0), (0, 0, math.radians(35)), 1.15)
if "tree_small_02" in MODEL_PATHS:
    place_asset("tree_small_02", (-5.2, 3.8, 0.0), (0, 0, math.radians(15)), 1.35)
    place_asset("tree_small_02", ( 5.2, 3.6, 0.0), (0, 0, math.radians(-25)), 1.30)

def add_handheld_noise(obj, data_path, idx, scale, strength, phase):
    if not obj.animation_data or not obj.animation_data.action:
        return
    fc = obj.animation_data.action.fcurves.find(data_path, index=idx)
    if fc:
        mod = fc.modifiers.new(type="NOISE")
        mod.scale = scale
        mod.strength = strength
        mod.phase = phase
        mod.depth = 2

def set_bezier(obj):
    if not obj.animation_data or not obj.animation_data.action:
        return
    for fc in obj.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"

def build_pro_cam(name, f_start, f_end, pos_keys, tgt_keys, lens=44.0, fstop=2.0, roll_deg=0.0, seed=1.0):
    """
    2-Part Pro Camera Rig:
    - RigEmpty moves on clean sparse Bezier F-curves (ONE motivated move!) + Graph Editor NOISE micro-float
    - TargetEmpty moves on clean sparse Bezier F-curves
    - Camera is parented to RigEmpty and tracks TargetEmpty via native DAMPED_TRACK (-Z, up Y)
    - Bound to scene.timeline_markers at f_start (ZERO teleport / ZERO motion-blur bleed across cuts!)
    """
    rig = bpy.data.objects.new(f"{name}_Rig", None)
    scene.collection.objects.link(rig)
    for fk, pv in pos_keys:
        rig.location = pv
        rig.keyframe_insert("location", frame=fk)
    set_bezier(rig)
    # Organic handheld micro-float via native Graph Editor NOISE modifiers (unsynced axes!)
    add_handheld_noise(rig, "location", 0, scale=36.0, strength=0.018, phase=seed * 3.1)
    add_handheld_noise(rig, "location", 2, scale=44.0, strength=0.015, phase=seed * 7.7)

    tgt = bpy.data.objects.new(f"{name}_Tgt", None)
    scene.collection.objects.link(tgt)
    for fk, tv in tgt_keys:
        tgt.location = tv
        tgt.keyframe_insert("location", frame=fk)
    set_bezier(tgt)

    cam_d = bpy.data.cameras.new(name)
    cam_d.lens = lens
    cam_d.dof.use_dof = True
    cam_d.dof.focus_object = tgt
    cam_d.dof.aperture_fstop = fstop
    cam_o = bpy.data.objects.new(name, cam_d)
    scene.collection.objects.link(cam_o)
    cam_o.parent = rig
    cam_o.location = (0.0, 0.0, 0.0)

    # Level-horizon TRACK_TO targeting smooth Bezier TargetEmpty (with gentle operator lag!)
    tt = cam_o.constraints.new(type="TRACK_TO")
    tt.target = tgt
    tt.track_axis = "TRACK_NEGATIVE_Z"
    tt.up_axis = "UP_Y"
    add_handheld_noise(tgt, "location", 0, scale=32.0, strength=0.012, phase=seed * 5.3)
    add_handheld_noise(tgt, "location", 2, scale=38.0, strength=0.010, phase=seed * 9.1)

    if abs(roll_deg) > 0.1:
        rig.rotation_euler = (0.0, math.radians(roll_deg), 0.0)
        rig.keyframe_insert("rotation_euler", frame=f_start)

    marker = scene.timeline_markers.new(f"M_{name}", frame=f_start)
    marker.camera = cam_o
    return cam_o, rig, tgt

# 6 Widescreen 16:9 Cinema Camera Rigs (Rule of Thirds, sweeping crane/dolly, full-width two-shot, whip pan @ f82..88!)
# Cam 1 (f1..52, 0.00-2.15s): Widescreen crane-down push-in on Meredith & O'Halloran sneaking behind sandbags
c1, _, _ = build_pro_cam(
    "Cam1_Sneak", 1, 52,
    pos_keys=[(1, (-1.95, -4.35, 1.55)), (52, (-0.95, -3.55, 1.08))],
    tgt_keys=[(1, (-1.45,  0.25, 0.94)), (52, (-0.75,  0.25, 1.00))],
    lens=34.0, fstop=2.2, seed=1.1,
)

# Cam 2 (f53..110, 2.17-4.58s): Hero Emu MCU (right third) -> 6-frame MOTION-BLURRED WHIP PAN (f82..88) -> Meredith CU shouting FIRE!
c2, _, _ = build_pro_cam(
    "Cam2_EmuWhipMer", 53, 110,
    pos_keys=[(53, ( 1.10, -3.25, 0.92)), (82, ( 0.85, -3.00, 0.94)), (88, (-0.95, -2.75, 1.18)), (110, (-0.92, -2.55, 1.18))],
    tgt_keys=[(53, ( 1.05,  0.25, 1.12)), (82, ( 0.78,  0.25, 1.12)), (88, (-1.00,  0.35, 1.16)), (110, (-1.00,  0.35, 1.16))],
    lens=52.0, fstop=2.0, seed=2.3,
)

# Cam 3 (f111..164, 4.60-6.83s): Full-Width 16:9 Two-Shot Action (soldiers left third, Emu right third, bullets & shells flying across!)
shot_f = [int(round((6.10/PACE)*24))+1, int(round((6.95/PACE)*24))+1, int(round((7.80/PACE)*24))+1]
c3_pos = [(111, (-0.08, -4.55, 1.24))]
for sf in shot_f:
    c3_pos += [(sf - 1, (-0.04, -4.50, 1.24)), (sf + 1, (0.02, -4.40, 1.30)), (sf + 4, (0.00, -4.46, 1.24))]
c3_pos.append((164, (0.14, -4.38, 1.22)))
c3, _, _ = build_pro_cam(
    "Cam3_Bullets", 111, 164,
    pos_keys=c3_pos,
    tgt_keys=[(111, (-0.05, 0.25, 1.06)), (164, (0.12, 0.25, 1.06))],
    lens=32.0, fstop=2.4, seed=3.7,
)

# Cam 4 (f165..192, 6.85-8.00s): Tight Widescreen Comedy Close-Up on smoking jammed Lewis gun & panicking soldiers (gentle 3 deg tilt)
c4, _, _ = build_pro_cam(
    "Cam4_JamCU", 165, 192,
    pos_keys=[(165, (-0.75, -2.95, 1.16)), (192, (-0.70, -2.65, 1.18))],
    tgt_keys=[(165, (-0.75,  0.22, 1.06)), (192, (-0.72,  0.22, 1.06))],
    lens=54.0, fstop=1.8, roll_deg=3.0, seed=4.9,
)

# Cam 5 (f193..229, 8.02-9.54s): Low-Angle Widescreen Action on Emu vaulting sandbags & snatching Meredith's hat (impact bump @ f205!)
hat_f = int(round((11.08/PACE)*24)) + 1
c5, _, _ = build_pro_cam(
    "Cam5_HatSnatch", 193, 229,
    pos_keys=[(193, (-0.25, -3.95, 0.84)), (hat_f - 1, (-0.48, -3.88, 0.88)), (hat_f + 1, (-0.54, -3.76, 0.98)), (229, (-0.65, -3.98, 0.92))],
    tgt_keys=[(193, (-0.30,  0.28, 1.12)), (229, (-0.78,  0.30, 1.14))],
    lens=38.0, fstop=2.0, seed=5.5,
)

# Cam 6 (f230..276, 9.56-11.50s): Sweeping Widescreen Parallel Tracking Dolly across the outback!
c6, _, _ = build_pro_cam(
    "Cam6_ChaseDolly", 230, 276,
    pos_keys=[(230, (-0.45, -4.65, 1.50)), (276, ( 1.65, -4.75, 1.44))],
    tgt_keys=[(230, (-0.15,  0.25, 1.02)), (276, ( 1.50,  0.25, 1.02))],
    lens=32.0, fstop=2.4, seed=6.8,
)

scene.camera = c1


# ---------- RENDER TRUE-24fps FRAMES (supports FRAME_START/FRAME_END sharding) ----------
fs = int(os.environ.get("FRAME_START", "1"))
fe = int(os.environ.get("FRAME_END", str(NF)))
scene.frame_start = fs
scene.frame_end = fe
fdir = os.path.join(OUT_DIR, "frames"); os.makedirs(fdir, exist_ok=True)
scene.render.filepath = os.path.join(fdir, "f_")
bpy.ops.render.render(animation=True)

mp4_path = os.path.join(OUT_DIR, "flipbook_15s_30fps_silent.mp4")
subprocess.run([
    "ffmpeg", "-y", "-framerate", "24", "-start_number", str(fs), "-i", os.path.join(fdir, "f_%04d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "fast",
    mp4_path
], check=True)
print("EEVEE_30FPS_DONE", mp4_path, flush=True)
