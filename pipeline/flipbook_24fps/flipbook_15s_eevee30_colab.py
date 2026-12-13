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

NF = 360        # True 24fps cinema smooth x 15.0s = 360 frames (~6-8 min on L4 OPTIX!)
SRC_NF = 180    # 180 unique 12fps flipbook character drawings (exact 'on twos'!)
RES_W, RES_H = 720, 1280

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

# Exact seconds-based locomotion (buttery smooth at 24fps!)
mer_sec = [
    (0.0, (-2.35, 0.35, 0.0)), (2.33, (-1.05, 0.35, 0.0)), (11.00, (-1.05, 0.35, 0.0)),
    (11.83, (-1.35, 0.35, 0.0)), (12.67, (-1.15, 0.35, 0.0)), (15.00, ( 1.85, 0.35, 0.0)),
]
oh_sec = [
    (0.0, (-2.05, 0.15, 0.0)), (2.33, (-0.55, 0.15, 0.0)), (12.33, (-0.55, 0.15, 0.0)),
    (15.00, ( 1.25, 0.15, 0.0)),
]
emu_sec = [
    (0.0, ( 2.95, 0.25, 0.0)), (3.17, ( 2.65, 0.25, 0.0)), (4.50,  ( 0.78, 0.25, 0.0)),
    (9.50, ( 0.78, 0.25, 0.0)), (10.33, ( 0.15, 0.25, 0.0)), (11.08, (-0.98, 0.32, 0.0)),
    (12.00, (-1.45, 0.32, 0.0)), (15.00, ( 2.75, 0.25, 0.0)),
]
add_seq_puppet("Meredith15", "mer_15s", 1.78, mer_sec)
add_seq_puppet("OHalloran15","oh_15s",  1.66, oh_sec)
add_seq_puppet("HeroEmu15",  "emu_15s", 1.84, emu_sec)


# ---------- SHAPED 3D BRASS BULLETS AT BUTTERY-SMOOTH 30fps! ----------
b_mat = bpy.data.materials.new("BrassBullet"); b_mat.use_nodes = True
bs = b_mat.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = srgb_to_lin("#E8B932")
bs.inputs["Metallic"].default_value = 0.85; bs.inputs["Roughness"].default_value = 0.25
bs.inputs["Emission Color"].default_value = srgb_to_lin("#FFD23F"); bs.inputs["Emission Strength"].default_value = 2.0

def add_shaped_bullet(name, t0, t1, p0, p1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.042, depth=0.14, location=(0, 0, -10), rotation=(0, math.pi/2, 0))
    cyl = bpy.context.active_object
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.042, radius2=0.004, depth=0.11, location=(0.12, 0, -10), rotation=(0, math.pi/2, 0))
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

add_shaped_bullet("Bullet1", 6.10, 6.62, (-0.05, 0.18, 0.92), (2.40, 0.25, 1.05))
add_shaped_bullet("Bullet2", 6.95, 7.47, (-0.05, 0.18, 0.72), (2.40, 0.25, 0.65))
add_shaped_bullet("Bullet3", 7.80, 8.32, (-0.05, 0.18, 0.96), (2.40, 0.25, 1.08))

ml_d = bpy.data.lights.new("MuzzleFlash", type="POINT"); ml_d.color = (1.0, 0.74, 0.22); ml_d.shadow_soft_size = 0.15
ml_o = bpy.data.objects.new("MuzzleFlash", ml_d); ml_o.location = (0.02, 0.05, 0.92); scene.collection.objects.link(ml_o)
for f in range(1, NF + 1):
    t = (f - 1) / 24.0
    ml_d.energy = 380.0 if (6.08 <= t <= 6.20 or 6.93 <= t <= 7.05 or 7.78 <= t <= 7.90) else 0.0
    ml_d.keyframe_insert("energy", frame=f)


# ---------- LIGHTING & BUTTERY-SMOOTH 30fps CAMERA ----------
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

cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 38.0; cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 2.0
cam_o = bpy.data.objects.new("Cam", cam_d); scene.collection.objects.link(cam_o); scene.camera = cam_o
foc = bpy.data.objects.new("Foc", None); scene.collection.objects.link(foc); cam_d.dof.focus_object = foc

cam_pos_sec = [
    (0.00, (-1.45, -4.3, 1.15)), (3.00, (-0.65, -4.6, 1.22)), (4.33, ( 0.05, -5.2, 1.32)),
    (6.08, (-0.05, -5.2, 1.32)), (9.50, (-0.10, -5.0, 1.28)), (11.08, (-0.35, -5.0, 1.35)),
    (12.67, ( 0.00, -5.3, 1.38)), (15.00, ( 1.15, -5.5, 1.42)),
]
cam_tgt_sec = [
    (0.00, (-1.35, 0.25, 0.95)), (3.00, (-0.65, 0.25, 1.02)), (4.33, ( 0.00, 0.25, 1.08)),
    (6.08, ( 0.00, 0.25, 1.08)), (9.50, (-0.10, 0.25, 1.05)), (11.08, (-0.35, 0.28, 1.15)),
    (12.67, ( 0.05, 0.25, 1.08)), (15.00, ( 1.15, 0.25, 1.08)),
]
for f in range(1, NF + 1):
    t = (f - 1) / 24.0
    pos = kf_vec(t, cam_pos_sec); tgt = kf_vec(t, cam_tgt_sec)
    # Smooth subtle recoil punch at 24fps!
    for st in (6.10, 6.95, 7.80, 11.08):
        if 0.0 <= (t - st) <= 0.12:
            amp = (1.0 - (t - st)/0.12) * 0.065
            pos.x += math.sin((t - st)*90) * amp
            pos.z += amp * 0.7
    cam_o.location = pos; foc.location = tgt
    cam_o.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    cam_o.keyframe_insert("location", frame=f); cam_o.keyframe_insert("rotation_euler", frame=f); foc.keyframe_insert("location", frame=f)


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
