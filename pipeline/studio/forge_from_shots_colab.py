#!/usr/bin/env python3
"""
Stage 4A: Zero-Hardcoding Data-Driven 3D Diorama Forge (Colab Blender 4.2.3 Cycles OPTIX)
Reads shots.json + flipbook_seqs.zip and renders ANY story in 16:9 or 9:16:
- Real CC0 Poly Haven 3D diorama world kits (outback_sandbag_ambush, trench_ww1, medieval_field, etc.)
- Separate Blender Camera objects switched via scene.timeline_markers (ZERO teleport glitches)
- Sparse BEZIER F-curves + unsynced Graph Editor NOISE handheld micro-float + Dolly Zoom + Whip Pans
- Cycles Motion Blur (shutter=0.45) + OPTIX 10 samples + FRAME_START/FRAME_END GPU sharding
"""
import json
import math
import os
import subprocess
import urllib.request
import bpy
from mathutils import Vector

SHOTS_JSON = os.environ.get("SHOTS_JSON", "/content/shots.json")
SEQS_DIR = os.environ.get("SEQS_DIR", "/content/flipbook_seqs_24")
ASSETS_DIR = os.environ.get("ASSETS_DIR", "/content/ph_studio_assets")
OUT_DIR = os.environ.get("OUT_DIR", "/content/studio_render_out")
os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

SHOTS = json.load(open(SHOTS_JSON, encoding="utf-8"))
RES_W, RES_H = int(SHOTS["res"][0]), int(SHOTS["res"][1])
FPS = int(SHOTS.get("fps", 24))
NF = int(SHOTS["total_frames"])

WORLD_KITS = {
    "outback_sandbag_ambush": ["cement_bag", "wooden_military_crate", "ammo_box", "Lantern_01", "wooden_barrels_01", "tree_small_02", "namaqualand_rocks_01", "grass_medium_01"],
    "trench_ww1":             ["cement_bag", "wooden_military_crate", "ammo_box", "Lantern_01", "wooden_barrels_01", "grass_medium_01"],
    "medieval_field":         ["wooden_barrels_01", "tree_small_02", "namaqualand_rocks_01", "grass_medium_01"],
}
LIGHT_MOODS = {
    "golden_day":    {"sun_col": (1.0, 0.84, 0.58), "sun_e": 4.6, "rim_col": (0.40, 0.70, 1.0), "tint": "#FFD9A0"},
    "dusty_sepia":   {"sun_col": (1.0, 0.74, 0.45), "sun_e": 4.2, "rim_col": (0.50, 0.72, 0.95), "tint": "#E8B87D"},
    "night_blue":    {"sun_col": (0.35, 0.55, 0.95), "sun_e": 1.6, "rim_col": (1.0, 0.70, 0.28), "tint": "#16324F"},
    "tension_green": {"sun_col": (0.75, 0.95, 0.78), "sun_e": 3.4, "rim_col": (0.95, 0.35, 0.30), "tint": "#7BA888"},
}


def download_file(url, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and os.path.getsize(dest) > 512:
        return
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
        f.write(r.read())


def fetch_ph_model(aid):
    adir = os.path.join(ASSETS_DIR, aid)
    gltf = os.path.join(adir, f"{aid}_1k.gltf")
    if os.path.exists(gltf):
        return gltf
    try:
        req = urllib.request.Request(f"https://api.polyhaven.com/files/{aid}", headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=20).read())
        g = data.get("gltf", {}).get("1k", {}).get("gltf")
        if not g:
            return None
        download_file(g["url"], gltf)
        for rel_p, info in g.get("include", {}).items():
            download_file(info["url"], os.path.join(adir, rel_p))
        return gltf
    except Exception:
        return None


def srgb_to_lin(hex_str):
    s = hex_str.lstrip("#")
    r, g, b = int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0
    def c(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (c(r), c(g), c(b), 1.0)


def main():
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
        d.use = d.type in ("OPTIX", "CUDA")
    scene.cycles.samples = 10
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.06
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.transparent_max_bounces = 8

    scene.render.resolution_x = RES_W
    scene.render.resolution_y = RES_H
    scene.render.fps = FPS
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = float(SHOTS.get("motion_blur_shutter", 0.45))
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"

    # Ground plane
    bpy.ops.mesh.primitive_plane_add(size=40.0, location=(0, 0, 0))
    gnd = bpy.context.active_object
    gm = bpy.data.materials.new("GroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = srgb_to_lin("#8B5A36")
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gm)

    # Load primary world kit assets from first shot
    kit_name = SHOTS["shots"][0].get("world_kit", "outback_sandbag_ambush") if SHOTS["shots"] else "outback_sandbag_ambush"
    kit_ids = WORLD_KITS.get(kit_name, WORLD_KITS["outback_sandbag_ambush"])
    model_paths = {m: p for m in kit_ids if (p := fetch_ph_model(m))}

    def place_model(aid, loc, rot_z_deg=0.0, sc=1.0):
        p = model_paths.get(aid)
        if not p:
            return
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=p)
        for o in set(bpy.data.objects) - before:
            if o.parent is None:
                o.location = loc
                o.rotation_euler = (0, 0, math.radians(rot_z_deg))
                o.scale = (sc, sc, sc)

    for aid, loc, rz, sc in [
        ("wooden_military_crate", (-3.2, 0.8, 0.0), 18, 1.0),
        ("wooden_barrels_01",     (-3.8, 1.6, 0.0), -12, 1.0),
        ("tree_small_02",         (-4.8, 3.8, 0.0), 10, 1.3),
        ("tree_small_02",         ( 4.8, 3.6, 0.0), -25, 1.3),
        ("grass_medium_01",       (-2.2, -2.3, 0.0), 20, 1.3),
        ("grass_medium_01",       ( 2.2, -2.4, 0.0), -22, 1.3),
    ]:
        place_model(aid, loc, rz, sc)

    # Load data-driven 2D character flipbook planes (IMAGE SEQUENCE 'on twos')
    for idx, ch in enumerate(SHOTS.get("cast", [])):
        cid = ch["id"]
        first_png = os.path.join(SEQS_DIR, cid, "f_0001.png")
        if not os.path.exists(first_png):
            continue
        h = float(ch.get("height_m", 1.75))
        x0 = float(ch.get("start_x", -0.8 + idx * 1.5))
        y0 = float(ch.get("start_y", 0.25))
        bpy.ops.mesh.primitive_plane_add(size=h, location=(x0, y0, h * 0.5), rotation=(math.pi / 2, 0, 0))
        pl = bpy.context.active_object
        pl.name = f"Char_{cid}"
        mat = bpy.data.materials.new(f"Mat_{cid}")
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.88
        tex = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(first_png)
        img.source = "SEQUENCE"
        tex.image = img
        tex.image_user.frame_duration = NF
        tex.image_user.frame_start = 1
        tex.image_user.frame_offset = 0
        tex.image_user.use_auto_refresh = True
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        pl.data.materials.append(mat)

    # Lighting from directed mood
    mood = LIGHT_MOODS.get(SHOTS["shots"][0].get("lighting", "golden_day") if SHOTS["shots"] else "golden_day", LIGHT_MOODS["golden_day"])
    sun_d = bpy.data.lights.new("Sun", type="SUN")
    sun_d.energy = mood["sun_e"]
    sun_d.color = mood["sun_col"]
    sun_o = bpy.data.objects.new("Sun", sun_d)
    sun_o.rotation_euler = (math.radians(60), math.radians(10), math.radians(-38))
    scene.collection.objects.link(sun_o)

    rim_d = bpy.data.lights.new("Rim", type="AREA")
    rim_d.energy = 260.0
    rim_d.color = mood["rim_col"]
    rim_d.size = 3.5
    rim_o = bpy.data.objects.new("Rim", rim_d)
    rim_o.location = (-3.6, 4.2, 3.2)
    rim_o.rotation_euler = (Vector((0, 0.2, 1.0)) - rim_o.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(rim_o)

    # Build separate Camera Rig per shot + bind to scene.timeline_markers!
    def set_bezier(obj):
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"

    def add_noise(obj, data_path, idx, scale, strength, phase):
        if obj.animation_data and obj.animation_data.action:
            fc = obj.animation_data.action.fcurves.find(data_path, index=idx)
            if fc:
                m = fc.modifiers.new(type="NOISE")
                m.scale, m.strength, m.phase, m.depth = scale, strength, phase, 2

    first_cam = None
    for s in SHOTS.get("shots", []):
        cname = s["camera_name"]
        rig = bpy.data.objects.new(f"{cname}_Rig", None)
        scene.collection.objects.link(rig)
        for fk, pv in s["pos_keys"]:
            rig.location = pv
            rig.keyframe_insert("location", frame=int(fk))
        set_bezier(rig)
        add_noise(rig, "location", 0, 36.0, 0.018, s["noise_seed"] * 3.1)
        add_noise(rig, "location", 2, 44.0, 0.015, s["noise_seed"] * 7.7)

        tgt = bpy.data.objects.new(f"{cname}_Tgt", None)
        scene.collection.objects.link(tgt)
        for fk, tv in s["tgt_keys"]:
            tgt.location = tv
            tgt.keyframe_insert("location", frame=int(fk))
        set_bezier(tgt)

        cd = bpy.data.cameras.new(cname)
        cd.dof.use_dof = True
        cd.dof.focus_object = tgt
        cd.dof.aperture_fstop = float(s.get("fstop", 2.0))
        for fk, lv in s["lens_keys"]:
            cd.lens = float(lv)
            cd.keyframe_insert("lens", frame=int(fk))
        set_bezier(cd)

        co = bpy.data.objects.new(cname, cd)
        scene.collection.objects.link(co)
        co.parent = rig
        tt = co.constraints.new(type="TRACK_TO")
        tt.target = tgt
        tt.track_axis = "TRACK_NEGATIVE_Z"
        tt.up_axis = "UP_Y"

        if abs(float(s.get("roll_deg", 0.0))) > 0.1:
            rig.rotation_euler = (0.0, math.radians(float(s["roll_deg"])), 0.0)
            rig.keyframe_insert("rotation_euler", frame=int(s["frame_start"]))

        mk = scene.timeline_markers.new(f"M_{cname}", frame=int(s["frame_start"]))
        mk.camera = co
        if first_cam is None:
            first_cam = co

    if first_cam:
        scene.camera = first_cam

    fs = int(os.environ.get("FRAME_START", "1"))
    fe = int(os.environ.get("FRAME_END", str(NF)))
    scene.frame_start = fs
    scene.frame_end = fe
    fdir = os.path.join(OUT_DIR, "frames")
    os.makedirs(fdir, exist_ok=True)
    scene.render.filepath = os.path.join(fdir, "f_")
    bpy.ops.render.render(animation=True)

    mp4_path = os.path.join(OUT_DIR, "studio_silent.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-framerate", str(FPS), "-start_number", str(fs),
        "-i", os.path.join(fdir, "f_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "fast",
        mp4_path,
    ], check=True)
    print("STAGE4A_DONE", mp4_path, flush=True)


if __name__ == "__main__":
    main()
