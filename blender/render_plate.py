"""
Headless Blender 3D Plate Renderer (`blender/render_plate.py`).

Run:
  blender -b -P blender/render_plate.py -- --spec shot_spec.json --out-dir out_dir

Outputs inside --out-dir:
  - plate.mp4       (720x1280 @ 30fps, Cycles GPU + OIDN denoise)
  - anchors.json    (per-frame normalized x, y [top-left origin], depth, scale, visible for every anchor_*)
  - fg_matte.webm   (optional alpha-channel video of FG collection for foreground occlusion over puppets)
"""
import argparse
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent


def configure_cycles(scene, samples=24):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.volume_bounces = 0

    # Prefer CUDA / OPTIX GPU when available
    prefs = bpy.context.preferences.addons["cycles"].preferences
    device_set = False
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type in ("CUDA", "OPTIX")]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type in ("CUDA", "OPTIX")
                scene.cycles.device = "GPU"
                device_set = True
                print(f"[render_plate] Cycles GPU enabled ({backend}: {gpus[0].name})", flush=True)
                break
        except Exception:
            continue
    if not device_set:
        scene.cycles.device = "CPU"
        print("[render_plate] Cycles using CPU fallback", flush=True)


def setup_lighting(scene, preset: str):
    # Remove any old sun lights
    for obj in list(bpy.data.objects):
        if obj.type == "LIGHT" and obj.data.type == "SUN":
            bpy.data.objects.remove(obj, do_unlink=True)

    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    vol = nt.nodes.new("ShaderNodeVolumeScatter")

    presets = {
        "night_moon": {
            "sky": (0.018, 0.038, 0.095, 1.0),
            "sky_str": 0.9,
            "sun_color": (0.62, 0.78, 1.0),
            "sun_energy": 1.6,
            "sun_rot": (math.radians(42), math.radians(-18), math.radians(25)),
            "fog_color": (0.14, 0.24, 0.45, 1.0),
            "fog_density": 0.018,
            "fog_aniso": 0.55,
            "exposure": 0.15,
        },
        "golden_hour": {
            "sky": (0.48, 0.58, 0.78, 1.0),
            "sky_str": 1.35,
            "sun_color": (1.0, 0.76, 0.46),
            "sun_energy": 5.2,
            "sun_rot": (math.radians(66), math.radians(12), math.radians(-35)),
            "fog_color": (0.95, 0.78, 0.56, 1.0),
            "fog_density": 0.008,
            "fog_aniso": 0.65,
            "exposure": 0.0,
        },
        "lantern_night": {
            "sky": (0.012, 0.022, 0.055, 1.0),
            "sky_str": 0.55,
            "sun_color": (0.45, 0.62, 0.92),
            "sun_energy": 0.75,
            "sun_rot": (math.radians(38), math.radians(20), math.radians(-20)),
            "fog_color": (0.28, 0.22, 0.16, 1.0),
            "fog_density": 0.022,
            "fog_aniso": 0.60,
            "exposure": 0.25,
        },
        "overcast": {
            "sky": (0.46, 0.52, 0.58, 1.0),
            "sky_str": 1.4,
            "sun_color": (0.92, 0.94, 0.98),
            "sun_energy": 2.4,
            "sun_rot": (math.radians(52), math.radians(5), math.radians(15)),
            "fog_color": (0.58, 0.62, 0.66, 1.0),
            "fog_density": 0.012,
            "fog_aniso": 0.35,
            "exposure": 0.0,
        },
    }
    cfg = presets.get(preset, presets["golden_hour"])

    bg.inputs["Color"].default_value = cfg["sky"]
    bg.inputs["Strength"].default_value = cfg["sky_str"]
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Fast, noise-free atmospheric depth mist via Cycles Mist Pass + Compositor
    # (10x faster than unbounded World VolumeScatter with cleaner moody depth)
    scene.view_layers[0].use_pass_mist = True
    world.mist_settings.start = 4.0
    world.mist_settings.depth = 26.0
    world.mist_settings.falloff = "QUADRATIC"

    scene.use_nodes = True
    cnt = scene.node_tree
    cnt.nodes.clear()
    rl = cnt.nodes.new("CompositorNodeRLayers")
    mix = cnt.nodes.new("CompositorNodeMixRGB")
    mix.blend_type = "MIX"
    mix.inputs[2].default_value = cfg["fog_color"]
    mul = cnt.nodes.new("CompositorNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = min(0.75, cfg["fog_density"] * 24.0)
    comp = cnt.nodes.new("CompositorNodeComposite")
    cnt.links.new(rl.outputs["Mist"], mul.inputs[0])
    cnt.links.new(mul.outputs["Value"], mix.inputs["Fac"])
    cnt.links.new(rl.outputs["Image"], mix.inputs[1])
    cnt.links.new(mix.outputs["Image"], comp.inputs["Image"])

    sun_data = bpy.data.lights.new(name="KeySun", type="SUN")
    sun_data.energy = cfg["sun_energy"]
    sun_data.color = cfg["sun_color"]
    sun_data.angle = math.radians(2.2)
    sun_obj = bpy.data.objects.new(name="KeySun", object_data=sun_data)
    sun_obj.rotation_euler = cfg["sun_rot"]
    scene.collection.objects.link(sun_obj)

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = cfg["exposure"]


def setup_camera(scene, preset: str, total_frames: int, focus_target: Vector):
    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.lens = 36.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.4

    cam = bpy.data.objects.new("MainCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # Track-to empty for rock-solid aiming
    target_empty = bpy.data.objects.new("CamTarget", None)
    scene.collection.objects.link(target_empty)
    track = cam.constraints.new(type="TRACK_TO")
    track.target = target_empty
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    cam_data.dof.focus_object = target_empty

    # Every camera preset moves smoothly from frame 1 to total_frames
    fx, fy, fz = focus_target.x, focus_target.y, focus_target.z
    paths = {
        "aerial_tilt": {
            "c0": Vector((fx - 0.8, fy - 6.8, fz + 6.2)),
            "c1": Vector((fx + 0.4, fy - 4.8, fz + 3.2)),
            "t0": Vector((fx, fy + 4.5, fz + 1.8)),
            "t1": Vector((fx, fy + 1.0, fz + 0.9)),
            "lens": 32.0,
        },
        "dolly_in": {
            "c0": Vector((fx + 0.25, fy - 5.2, fz + 1.85)),
            "c1": Vector((fx - 0.15, fy - 3.3, fz + 1.55)),
            "t0": Vector((fx, fy + 0.8, fz + 1.05)),
            "t1": Vector((fx, fy + 0.6, fz + 1.05)),
            "lens": 38.0,
        },
        "corridor_dolly": {
            "c0": Vector((fx, fy - 5.8, fz + 1.15)),
            "c1": Vector((fx, fy - 2.6, fz + 1.20)),
            "t0": Vector((fx, fy + 4.0, fz + 1.05)),
            "t1": Vector((fx, fy + 3.0, fz + 1.05)),
            "lens": 30.0,
        },
        "orbit": {
            "c0": Vector((fx - 2.1, fy - 4.0, fz + 1.75)),
            "c1": Vector((fx + 2.1, fy - 4.0, fz + 1.75)),
            "t0": Vector((fx, fy + 0.5, fz + 1.0)),
            "t1": Vector((fx, fy + 0.5, fz + 1.0)),
            "lens": 38.0,
        },
        "face_push": {
            "c0": Vector((fx + 0.1, fy - 3.2, fz + 1.45)),
            "c1": Vector((fx, fy - 2.1, fz + 1.38)),
            "t0": Vector((fx, fy, fz + 1.25)),
            "t1": Vector((fx, fy, fz + 1.25)),
            "lens": 50.0,
        },
        "top_down": {
            "c0": Vector((fx, fy - 1.4, fz + 8.8)),
            "c1": Vector((fx, fy - 0.5, fz + 6.4)),
            "t0": Vector((fx, fy + 1.5, fz + 0.2)),
            "t1": Vector((fx, fy + 1.5, fz + 0.2)),
            "lens": 34.0,
        },
    }
    p = paths.get(preset, paths["dolly_in"])
    cam_data.lens = p["lens"]

    # Keyframe camera & target across 3 points (linear/smooth interpolation)
    for frac, fnum in [(0.0, 1), (0.5, max(2, total_frames // 2)), (1.0, max(2, total_frames))]:
        if preset == "orbit":
            ang = math.radians(-26.0 + 52.0 * frac)
            rad = 4.4
            cam.location = Vector((fx + math.sin(ang) * rad, fy - math.cos(ang) * rad, fz + 1.75))
        else:
            cam.location = p["c0"].lerp(p["c1"], frac)
        target_empty.location = p["t0"].lerp(p["t1"], frac)
        cam.keyframe_insert(data_path="location", frame=fnum)
        target_empty.keyframe_insert(data_path="location", frame=fnum)

    return cam


def export_anchors(scene, cam, total_frames: int, out_path: Path, ref_dist: float = 4.5):
    anchor_objs = sorted([o for o in bpy.data.objects if o.name.startswith("anchor_")], key=lambda o: o.name)
    frames_out = []
    for f in range(1, total_frames + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        cam_pos = cam.matrix_world.translation
        frame_map = {}
        for obj in anchor_objs:
            world_pos = obj.matrix_world.translation
            co = world_to_camera_view(scene, cam, world_pos)
            depth = float((world_pos - cam_pos).length)
            # Normalized top-left origin for Remotion (co.y is bottom-up in Blender)
            nx = float(co.x)
            ny = float(1.0 - co.y)
            scale = round(ref_dist / max(depth, 0.8), 4)
            visible = bool(co.z > 0.1 and -0.35 <= nx <= 1.35 and -0.35 <= ny <= 1.35)
            frame_map[obj.name] = {
                "x": round(nx, 5),
                "y": round(ny, 5),
                "depth": round(depth, 3),
                "scale": scale,
                "visible": visible,
            }
        frames_out.append(frame_map)

    payload = {
        "fps": scene.render.fps,
        "width": scene.render.resolution_x,
        "height": scene.render.resolution_y,
        "total_frames": total_frames,
        "ref_dist": ref_dist,
        "anchors": [o.name for o in anchor_objs],
        "frames": frames_out,
    }
    out_path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--kits-dir", default=str(SCRIPT_DIR / "kits"))
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--render-fg-matte", action="store_true")
    args = ap.parse_args(argv)

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    kits_dir = Path(args.kits_dir)
    kit_name = spec["kit"]
    kit_blend = kits_dir / f"{kit_name}.blend"

    if not kit_blend.is_file():
        print(f"[render_plate] Kit {kit_blend} missing; building via build_kits.py...", flush=True)
        subprocess.run(
            [bpy.app.binary_path, "-b", "-P", str(SCRIPT_DIR / "build_kits.py"), "--", "--out-dir", str(kits_dir), "--kit", kit_name],
            check=True,
        )

    bpy.ops.wm.open_mainfile(filepath=str(kit_blend))
    scene = bpy.context.scene
    fps = int(spec.get("fps", 30))
    duration = float(spec.get("duration", 3.0))
    total_frames = max(2, int(round(duration * fps)))

    scene.render.fps = fps
    scene.render.resolution_x = int(spec.get("width", 720))
    scene.render.resolution_y = int(spec.get("height", 1280))
    scene.render.resolution_percentage = 100
    scene.frame_start = 1
    scene.frame_end = total_frames

    configure_cycles(scene, samples=args.samples)
    setup_lighting(scene, spec.get("lighting_preset", "golden_hour"))

    a1 = bpy.data.objects.get("anchor_1")
    focus_vec = a1.matrix_world.translation.copy() if a1 else Vector((0.0, 1.0, 0.0))
    cam = setup_camera(scene, spec.get("camera_preset", "dolly_in"), total_frames, focus_vec)

    # Export per-frame 2D anchors FIRST (instant)
    export_anchors(scene, cam, total_frames, out_dir / "anchors.json")

    # Render main 3D plate to MP4
    plate_mp4 = out_dir / "plate.mp4"
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.render.filepath = str(plate_mp4)

    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    spf = dt / total_frames
    print(f"[render_plate] Rendered {plate_mp4} ({total_frames} frames in {dt:.1f}s -> {spf:.3f} s/frame)", flush=True)

    # Optional FG matte pass (transparent alpha WebM VP9 of FG collection only)
    fg_col = bpy.data.collections.get("FG")
    if args.render_fg_matte and fg_col and len(fg_col.objects) > 0:
        scene.use_nodes = False
        for col in bpy.data.collections:
            if col.name != "FG":
                col.hide_render = True
        scene.render.film_transparent = True
        scene.cycles.samples = 8
        fg_frames = out_dir / "_fg_frames"
        fg_frames.mkdir(exist_ok=True)
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.filepath = str(fg_frames / "fg_")
        bpy.ops.render.render(animation=True)
        fg_webm = out_dir / "fg_matte.webm"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-framerate", str(fps),
                "-i", str(fg_frames / "fg_%04d.png"),
                "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "1M",
                str(fg_webm),
            ],
            check=True,
        )
        for p in fg_frames.glob("*.png"):
            p.unlink()
        fg_frames.rmdir()
        print(f"[render_plate] Rendered alpha matte {fg_webm}", flush=True)


if __name__ == "__main__":
    main()
