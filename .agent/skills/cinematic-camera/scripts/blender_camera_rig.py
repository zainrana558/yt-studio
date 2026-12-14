"""
blender_camera_rig.py - build Blender cameras from yt-studio camera data (cinematic-camera skill).

Run inside Blender (4.2 LTS or newer, background mode is fine):

  # A) one camera per shot from a universal shotlist (film-director format), bound to timeline markers
  blender -b world.blend -P blender_camera_rig.py -- --shotlist shotlist.json \
          [--profile camera_profile.json] [--anchors anchors.json] [--unit-m 1.0] [--save out.blend]

  # B) one camera that follows a flipbook camera.json, so a Blender background lines up with the
  #    transparent character layers from pipeline/flipbook_rig/studio/scene.py
  blender -b world.blend -P blender_camera_rig.py -- --flipbook camera.json --mode persp --lens 35 \
          --unit-m 1.6 [--plane-y 0] [--shotlist shotlist.json] [--save out.blend]

Universal: nothing here is scene-specific. Subjects are found as Blender objects named like the shotlist
subject ids, or by an anchors JSON {"id": [x, y, z]} in metres, or by the camera profile (x_u * unit_m).

World mapping (flipbook <-> Blender): flipbook x -> Blender +X, flipbook y (up) -> Blender +Z,
the subject plane sits at Blender Y = --plane-y, the camera looks along +Y from negative Y (side A of the
action line). Side B (crossing the line) puts the camera at positive Y.

Lens convention: sensor_fit AUTO + sensor_width 36 mm, so the 36 mm always spans the frame's long side
(a full-frame camera turned on its side for 9:16). Lens numbers then feel the same in 16:9 and 9:16.

This script only creates cameras, markers, keys and render camera settings. It never deletes objects.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camera_math as CM  # noqa: E402  (pure Python, ships next to this file)


# ------------------------------------------------------------------ helpers
def args():
    import argparse
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--shotlist")
    ap.add_argument("--flipbook")
    ap.add_argument("--profile")
    ap.add_argument("--anchors")
    ap.add_argument("--mode", default="persp", choices=["persp", "ortho"])
    ap.add_argument("--lens", type=float, default=35.0)
    ap.add_argument("--unit-m", type=float, default=1.0, help="metres per scene unit (camera.json 'units')")
    ap.add_argument("--plane-y", type=float, default=0.0, help="Blender Y of the subject plane")
    ap.add_argument("--frame-start", type=int, default=1, help="Blender frame for scene frame 0")
    ap.add_argument("--motion-blur", type=float, default=0.0, help="shutter (0 = leave render settings alone)")
    ap.add_argument("--prefix", default="CAM_")
    ap.add_argument("--save")
    return ap.parse_args(argv)


def fcurves_of(obj_or_data):
    """F-curves of an ID's action, for Blender 4.2 (legacy) and 4.4+/5.x (slotted actions)."""
    ad = obj_or_data.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        from bpy_extras.anim_utils import action_get_channelbag_for_slot
        cb = action_get_channelbag_for_slot(act, ad.action_slot)
        if cb is not None:
            return list(cb.fcurves)
    except Exception:
        pass
    return list(getattr(act, "fcurves", []))


def look_rotation(cam_pos, target, roll_deg=0.0, prev=None):
    d = Vector(target) - Vector(cam_pos)
    if d.length < 1e-6:
        d = Vector((0, 1, 0))
    if abs(d.normalized().z) > 0.999:          # straight down / up: nudge to avoid a gimbal flip
        d.y += 1e-3
    q = d.to_track_quat("-Z", "Y")
    if roll_deg:
        from mathutils import Quaternion
        q = q @ Quaternion((0, 0, 1), math.radians(roll_deg))
    return q.to_euler("XYZ", prev) if prev is not None else q.to_euler("XYZ")


def new_camera(name, lens, scene):
    data = bpy.data.cameras.new(name)
    data.sensor_fit = "AUTO"
    data.sensor_width = 36.0
    data.lens = lens
    data.clip_start = 0.05
    data.clip_end = 2000.0
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.rotation_mode = "XYZ"
    return obj


def key_cam(obj, f, pos, rot, lens=None, focus=None):
    obj.location = pos
    obj.rotation_euler = rot
    obj.keyframe_insert("location", frame=f)
    obj.keyframe_insert("rotation_euler", frame=f)
    if lens is not None:
        obj.data.lens = lens
        obj.data.keyframe_insert("lens", frame=f)
    if focus is not None:
        obj.data.dof.focus_distance = max(0.05, focus)
        obj.data.dof.keyframe_insert("focus_distance", frame=f)


def add_noise(obj, strength_m, strength_rad, seed, scale=40.0):
    """Handheld: unsynced NOISE modifiers on location and rotation channels."""
    for i, fc in enumerate(fcurves_of(obj)):
        if fc.data_path not in ("location", "rotation_euler"):
            continue
        m = fc.modifiers.new("NOISE")
        m.scale = scale + 7.0 * fc.array_index
        m.strength = strength_m if fc.data_path == "location" else strength_rad
        m.phase = seed * 3.1 + i * 11.7
        m.blend_in = 0.0


# ------------------------------------------------------------------ mode B: follow a flipbook camera.json
def rig_from_flipbook(a, scene):
    cj = json.load(open(a.flipbook))
    fmt = cj["format"]
    W, H, fps = int(fmt["w"]), int(fmt["h"]), float(fmt.get("fps", 24))
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.fps = int(round(fps))
    lens_by_shot = {}
    if a.shotlist:
        sl = json.load(open(a.shotlist))
        voc = CM.load_vocab()
        for sh in sl.get("shots", []):
            size = (sh.get("camera", {}).get("size") or sh.get("size") or "MS").upper()
            lens_by_shot[sh["id"]] = float(sh.get("camera", {}).get("lens_mm") or voc["size_default_lens"].get(size, a.lens))
    obj = new_camera(a.prefix + "flipbook", a.lens, scene)
    if a.mode == "ortho":
        obj.data.type = "ORTHO"
    frames = sorted(cj["frames"].items(), key=lambda kv: int(kv[0]))
    rot = Euler((math.radians(90), 0, 0), "XYZ")     # look along +Y, Z up
    u = a.unit_m
    for k, fr in frames:
        f = int(k) + a.frame_start
        x, y, z = fr["x"] * u, fr["y"] * u, fr["zoom"]
        sid = (fr.get("shot") or "").split(" ")[0]
        lens = lens_by_shot.get(sid, a.lens)
        if a.mode == "ortho":
            obj.location = (x, a.plane_y - 50.0, y)
            obj.data.ortho_scale = CM.ortho_scale_from_zoom(z, W, H, u)
            obj.data.keyframe_insert("ortho_scale", frame=f)
        else:
            d = CM.blender_distance_from_zoom(lens, z, W, H, u)
            obj.location = (x, a.plane_y - d, y)
            obj.data.lens = lens
            obj.data.keyframe_insert("lens", frame=f)
        obj.rotation_euler = rot
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_euler", frame=f)
    for fc in fcurves_of(obj) + fcurves_of(obj.data):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"           # the flipbook already eased every frame
    scene.camera = obj
    scene.frame_start = a.frame_start
    scene.frame_end = a.frame_start + len(frames) - 1
    return {"camera": obj.name, "frames": len(frames), "mode": a.mode}


# ------------------------------------------------------------------ mode A: one camera per shot
def subject_pos(sid, profile, anchors, a, voc):
    """World position (metres) of a subject's ground point and its info dict."""
    info = CM.subject_info(profile, sid)
    u = a.unit_m
    if sid in anchors:
        p = Vector(anchors[sid])
    elif sid in bpy.data.objects:
        p = bpy.data.objects[sid].matrix_world.translation.copy()
    else:
        p = Vector((info.get("x_u", 0.0) * u, a.plane_y, info.get("ground_u", 0.0) * u))
    return p, info


def rig_from_shotlist(a, scene):
    sl = json.load(open(a.shotlist))
    voc = CM.load_vocab()
    meta = sl.get("meta", {})
    W, H = int(meta.get("w", 1080)), int(meta.get("h", 1920))
    fps = float(meta.get("fps", 24))
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.fps = int(round(fps))
    profile = json.load(open(a.profile)) if a.profile else None
    anchors = json.load(open(a.anchors)) if a.anchors else {}
    u = a.unit_m
    made, notes = [], []
    last_frame = 0
    for i, sh in enumerate(sl["shots"]):
        cam = sh.get("camera", {}) or {}
        size = (cam.get("size") or sh.get("size") or "MS").upper()
        f0, f1 = sh["f"] if "f" in sh else (int(round(sh["t"][0] * fps)), int(round(sh["t"][1] * fps)))
        last_frame = max(last_frame, f1)
        b0, b1 = f0 + a.frame_start, max(f0, f1 - 1) + a.frame_start
        sids = sh.get("subjects") or ["_default"]
        pos_info = [subject_pos(s, profile, anchors, a, voc) for s in sids]
        subs = []
        for (p, info) in pos_info:
            info = dict(info)
            info["x_u"] = p.x / u
            info["ground_u"] = p.z / u
            subs.append(info)
        fr = CM.frame_shot(size, W, H, subs, voc, x_third=CM.third_for(cam),
                           headroom=(cam.get("frame") or {}).get("headroom"),
                           span_u=(cam.get("frame") or {}).get("span_u"),
                           prop_u=(cam.get("frame") or {}).get("prop_u"))
        depth = sum(p.y for p, _ in pos_info) / len(pos_info)
        target = Vector((fr["x"] * u, depth, fr["y"] * u))
        lens = float(cam.get("lens_mm") or voc["size_default_lens"].get(size, 35))
        fstop = float(cam.get("fstop") or voc["size_default_fstop"].get(size, 4.0))
        vis_long = max(fr["visible_w"], fr["visible_h"]) * u
        d = CM.distance_for_visible(lens, vis_long)
        # angle -> camera height and direction
        ang = cam.get("angle", "eye")
        aspec = voc["angles"].get(ang, voc["angles"]["eye"])
        s0 = subs[0]
        top_z = CM.world_y(s0, "top", voc) * u
        if "camera_h" in aspec:
            cz = CM.world_y(s0, aspec["camera_h"], voc) * u
        else:
            cz = top_z + aspec.get("camera_h_over_top", 0.6) * s0["height_u"] * u
        if ang == "overhead":
            cz = target.z + d
        yaw = math.radians(float(cam.get("yaw_deg", 0.0)) + (180.0 if cam.get("side", "A") == "B" else 0.0))
        dz = cz - target.z
        horiz = math.sqrt(max(d * d - dz * dz, (0.15 * d) ** 2))
        if ang == "overhead":
            horiz = 0.001 * d
        cpos = Vector((target.x - math.sin(yaw) * horiz, target.y - math.cos(yaw) * horiz, cz))
        roll = float(cam.get("roll_deg", aspec.get("roll_deg", 0.0)))

        name = f"{a.prefix}{sh['id']}"
        obj = new_camera(name, lens, scene)
        obj.data.dof.use_dof = fstop < 16
        obj.data.dof.aperture_fstop = fstop
        mv = cam.get("move") or {"type": "static"}
        if isinstance(mv, str):
            mv = {"type": mv}
        kind = mv.get("type", "static")
        amt = float(mv.get("amount", voc["moves"].get(kind, {}).get("amount", 0.0)))
        right = Vector((math.cos(yaw), -math.sin(yaw), 0.0))
        up = Vector((0, 0, 1))
        vw, vh = fr["visible_w"] * u, fr["visible_h"] * u
        p0, t0, p1, t1, l0, l1 = cpos.copy(), target.copy(), cpos.copy(), target.copy(), lens, lens
        foc0 = foc1 = (target - cpos).length
        view = (target - cpos).normalized()
        if kind == "push_in":
            p1 = target - view * (d / (1 + amt))
        elif kind == "pull_out":
            p1 = target - view * (d * (1 + amt))
        elif kind == "zoom":
            l1 = lens * (1 + amt)
        elif kind == "pan":
            t1 = target + right * amt * vw
        elif kind == "truck":
            p1, t1 = cpos + right * amt * vw, target + right * amt * vw
        elif kind == "tilt":
            t1 = target + up * amt * vh
        elif kind == "pedestal":
            p1, t1 = cpos + up * amt * vh, target + up * amt * vh
        elif kind == "crane_up":
            p1, t1 = cpos + up * amt * vh * 2.0, target + up * amt * vh * 0.4
        elif kind == "crane_down":
            p0, t0 = cpos + up * amt * vh * 2.0, target + up * amt * vh * 0.4
        elif kind == "dolly_zoom":
            l1 = lens * amt
            p1 = target - view * CM.dolly_zoom_distance(d, lens, l1)
        elif kind == "whip_pan":
            pass                                   # keyed below
        elif kind == "rack_focus" and len(pos_info) > 1:
            pb = pos_info[1][0] + Vector((0, 0, CM.world_y(subs[1], "eyes", voc) * u - pos_info[1][0].z))
            foc1 = (pb - cpos).length
        foc0 = (t0 - p0).length
        foc1 = foc1 if kind == "rack_focus" else (t1 - p1).length
        r0 = look_rotation(p0, t0, roll)
        if kind == "orbit":
            n = 6
            for j in range(n + 1):
                uj = j / n
                ang_j = yaw + uj * amt * 2 * math.pi
                pj = Vector((target.x - math.sin(ang_j) * horiz, target.y - math.cos(ang_j) * horiz, cz))
                fj = round(b0 + uj * (b1 - b0))
                r0 = look_rotation(pj, target, roll, r0)
                key_cam(obj, fj, pj, r0, lens, (target - pj).length)
        elif kind == "whip_pan":
            nfr = int(mv.get("frames", 5))
            sign = -1.0 if mv.get("direction", "right") == "left" else 1.0
            fw = max(b0, b1 - nfr)
            key_cam(obj, b0, p0, r0, lens, foc0)
            key_cam(obj, fw, p0, r0, lens, foc0)
            tw = target + right * sign * amt * vw * 2.0
            key_cam(obj, b1, p0, look_rotation(p0, tw, roll, r0), lens, foc0)
            notes.append(f"{sh['id']}: whip_pan wants motion blur (render.use_motion_blur, shutter 0.5-1.0).")
        else:
            key_cam(obj, b0, p0, r0, l0, foc0)
            key_cam(obj, b1, p1, look_rotation(p1, t1, roll, r0), l1, foc1)
        if kind == "handheld":
            k = amt / 100.0
            add_noise(obj, strength_m=k * vh * 0.6, strength_rad=k * 0.6, seed=i + 1)
        if kind == "follow":
            tgt = bpy.data.objects.get(sids[0])
            if tgt is not None:
                c = obj.constraints.new("COPY_LOCATION")
                c.target = tgt
                c.use_offset = True
                c.use_y = c.use_z = False          # track along the travel axis only
                c.use_x = True
                # keys hold the offset from the subject's position at the first frame
                for fc in fcurves_of(obj):
                    if fc.data_path == "location" and fc.array_index == 0:
                        for kp in fc.keyframe_points:
                            kp.co.y -= tgt.matrix_world.translation.x
                            kp.handle_left.y -= tgt.matrix_world.translation.x
                            kp.handle_right.y -= tgt.matrix_world.translation.x
            else:
                notes.append(f"{sh['id']}: follow needs a Blender object named {sids[0]!r}; camera left static.")
        m = scene.timeline_markers.new(sh["id"], frame=b0)
        m.camera = obj
        made.append({"shot": sh["id"], "camera": name, "frames": [b0, b1], "lens": lens, "fstop": fstop,
                     "move": kind, "distance_m": round(d, 3)})
    if made:
        scene.camera = bpy.data.objects[made[0]["camera"]]
    scene.frame_start = a.frame_start
    scene.frame_end = a.frame_start + max(0, last_frame - 1)
    return {"cameras": made, "notes": notes}


def main():
    a = args()
    scene = bpy.context.scene
    if a.motion_blur > 0:
        scene.render.use_motion_blur = True
        scene.render.motion_blur_shutter = a.motion_blur
    if a.flipbook:
        rep = rig_from_flipbook(a, scene)
    elif a.shotlist:
        rep = rig_from_shotlist(a, scene)
    else:
        raise SystemExit("give --shotlist or --flipbook")
    print("[camera_rig] " + json.dumps(rep), flush=True)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))


if __name__ == "__main__":
    main()
