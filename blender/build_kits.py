"""
Build 4 stylized CC0 procedural 3D starter kits (.blend) for YT-Studio 3D Hybrid Reels:
  1. night_sky_plane
  2. trench
  3. castle_courtyard
  4. desert_ruins

Each kit includes:
  - Rich procedural PBR materials (bump, roughness, color variation)
  - Dedicated `FG` collection for foreground occlusion matte rendering
  - 6-8 named Empty anchors (`anchor_1` .. `anchor_8`) positioned on walkable ground/surfaces
  - Practical light fixtures (lanterns / wing lights / braziers)

Usage:
  blender -b -P blender/build_kits.py -- --out-dir blender/kits [--kit trench]
"""
import argparse
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name: str, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(col)
    return col


def link_to(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_pbr_mat(name, base_rgba, roughness=0.75, metallic=0.0, bump_scale=12.0, bump_strength=0.18, emission_rgba=None, emission_strength=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = base_rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission_rgba is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = emission_rgba
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if bump_strength > 0:
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.6
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.08
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.25
        mix.inputs[6].default_value = base_rgba
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.55, 0.52, 0.48, 1.0)
        ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_box(name, loc, scale, mat, col, rot=(0, 0, 0), bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    link_to(obj, col)
    return obj


def add_cylinder(name, loc, radius, depth, mat, col, rot=(0, 0, 0), verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    link_to(obj, col)
    return obj


def add_sphere(name, loc, radius, mat, col, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    link_to(obj, col)
    return obj


def add_anchor(name, loc, col):
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = 0.5
    empty.location = loc
    col.objects.link(empty)
    return empty


def add_practical_lantern(name, loc, col, energy=95.0, color=(1.0, 0.68, 0.28)):
    bulb_mat = make_pbr_mat("Mat_LanternGlow", (1.0, 0.85, 0.5, 1.0), roughness=0.2, bump_strength=0.0, emission_rgba=(1.0, 0.72, 0.3, 1.0), emission_strength=14.0)
    iron_mat = make_pbr_mat("Mat_DarkIron", (0.12, 0.12, 0.14, 1.0), roughness=0.45, metallic=0.8)
    add_cylinder(f"{name}_cap", (loc[0], loc[1], loc[2] + 0.18), 0.11, 0.08, iron_mat, col)
    add_cylinder(f"{name}_glass", loc, 0.085, 0.24, bulb_mat, col)
    ld = bpy.data.lights.new(name=f"{name}_light", type="POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = 0.18
    lo = bpy.data.objects.new(name=f"{name}_light", object_data=ld)
    lo.location = (loc[0], loc[1], loc[2] - 0.02)
    col.objects.link(lo)


def build_trench(out_path: Path):
    clear_scene()
    rng = random.Random(101)
    env = get_or_create_collection("ENV")
    fg = get_or_create_collection("FG")
    anc = get_or_create_collection("ANCHORS")

    mat_mud = make_pbr_mat("Mud", (0.28, 0.20, 0.13, 1.0), roughness=0.88, bump_scale=8.0, bump_strength=0.35)
    mat_grass = make_pbr_mat("Grass", (0.24, 0.34, 0.16, 1.0), roughness=0.85, bump_scale=14.0, bump_strength=0.25)
    mat_wood = make_pbr_mat("Timber", (0.34, 0.23, 0.14, 1.0), roughness=0.78, bump_scale=18.0, bump_strength=0.25)
    mat_bag = make_pbr_mat("Sandbag", (0.64, 0.56, 0.40, 1.0), roughness=0.92, bump_scale=22.0, bump_strength=0.22)
    mat_poppy = make_pbr_mat("Poppy", (0.78, 0.14, 0.12, 1.0), roughness=0.6, bump_strength=0.05)

    # Outer battlefield terrain banks (left & right of trench corridor y in [-14, 18])
    add_box("Bank_Left", (-5.5, 2.0, 0.9), (8.2, 34.0, 2.2), mat_grass, env, bevel=0.15)
    add_box("Bank_Right", (5.5, 2.0, 0.9), (8.2, 34.0, 2.2), mat_grass, env, bevel=0.15)
    add_box("Trench_Floor", (0.0, 2.0, -0.35), (3.6, 34.0, 0.5), mat_mud, env, bevel=0.02)

    # Wooden duckboards along corridor
    for i in range(42):
        y = -12.0 + i * 0.72
        add_box(f"Duckboard_{i}", (0.0, y, -0.05), (1.75, 0.55, 0.08), mat_wood, env, rot=(0, 0, rng.uniform(-0.02, 0.02)), bevel=0.015)

    # Timber wall revetments + vertical posts
    for side in (-1, 1):
        x = side * 1.48
        add_box(f"Wall_Planks_{side}", (x, 2.0, 0.95), (0.16, 32.0, 2.0), mat_wood, env, bevel=0.02)
        for j in range(18):
            y = -11.5 + j * 1.7
            add_box(f"Post_{side}_{j}", (side * 1.36, y, 1.05), (0.18, 0.18, 2.25), mat_wood, env, bevel=0.02)
            # Sandbag rows along top parapet
            for row in range(2):
                add_sphere(
                    f"Bag_{side}_{j}_{row}",
                    (side * (1.72 + row * 0.22), y + rng.uniform(-0.15, 0.15), 2.05 + row * 0.28),
                    0.35,
                    mat_bag,
                    env,
                    scale=(0.85, 1.35, 0.45),
                )

    # Practical lanterns hanging down the corridor
    for idx, y in enumerate([-6.0, -1.5, 3.0, 7.5, 12.0]):
        side = -1 if idx % 2 == 0 else 1
        add_practical_lantern(f"TrenchLantern_{idx}", (side * 1.18, y, 1.48), env, energy=85.0)

    # Red poppies on outer banks
    for k in range(36):
        side = -1 if k % 2 == 0 else 1
        px = side * rng.uniform(2.5, 7.2)
        py = rng.uniform(-8.0, 14.0)
        add_sphere(f"Poppy_{k}", (px, py, 2.05), 0.11, mat_poppy, env, scale=(1.0, 1.0, 0.45))

    # FG collection (foreground occluding sandbags + timber post near camera)
    add_sphere("FG_Bag_L1", (-1.15, -3.2, 1.05), 0.42, mat_bag, fg, scale=(0.9, 1.1, 0.55))
    add_sphere("FG_Bag_L2", (-1.05, -3.1, 1.42), 0.38, mat_bag, fg, scale=(0.9, 1.1, 0.5))
    add_box("FG_Post_R", (1.22, -2.9, 1.0), (0.24, 0.24, 2.4), mat_wood, fg, bevel=0.03)
    add_sphere("FG_Poppy_R", (0.95, -2.8, 0.45), 0.14, mat_poppy, fg, scale=(1.0, 1.0, 0.5))

    # 8 Anchors along trench floor
    anchor_coords = [
        ("anchor_1", (0.0, 1.0, 0.02)),
        ("anchor_2", (-0.65, 2.2, 0.02)),
        ("anchor_3", (0.65, 2.4, 0.02)),
        ("anchor_4", (-0.55, 4.2, 0.02)),
        ("anchor_5", (0.55, 4.6, 0.02)),
        ("anchor_6", (0.0, 6.4, 0.02)),
        ("anchor_7", (-0.5, 8.2, 0.02)),
        ("anchor_8", (0.5, 8.6, 0.02)),
    ]
    for name, loc in anchor_coords:
        add_anchor(name, loc, anc)

    bpy.ops.wm.save_as_mainfile(filepath=str(out_path))


def build_castle_courtyard(out_path: Path):
    clear_scene()
    rng = random.Random(202)
    env = get_or_create_collection("ENV")
    fg = get_or_create_collection("FG")
    anc = get_or_create_collection("ANCHORS")

    mat_meadow = make_pbr_mat("Meadow", (0.36, 0.44, 0.18, 1.0), roughness=0.86, bump_scale=10.0, bump_strength=0.25)
    mat_cobble = make_pbr_mat("Cobble", (0.58, 0.50, 0.39, 1.0), roughness=0.82, bump_scale=24.0, bump_strength=0.30)
    mat_stone = make_pbr_mat("EstateStone", (0.72, 0.62, 0.46, 1.0), roughness=0.80, bump_scale=14.0, bump_strength=0.24)
    mat_roof = make_pbr_mat("SlateRoof", (0.22, 0.27, 0.36, 1.0), roughness=0.65, bump_scale=16.0, bump_strength=0.15)
    mat_wood = make_pbr_mat("FenceWood", (0.38, 0.25, 0.14, 1.0), roughness=0.78, bump_scale=16.0, bump_strength=0.22)
    mat_hay = make_pbr_mat("Hay", (0.78, 0.64, 0.28, 1.0), roughness=0.92, bump_scale=30.0, bump_strength=0.35)
    mat_cypress = make_pbr_mat("Cypress", (0.14, 0.28, 0.14, 1.0), roughness=0.85, bump_scale=20.0, bump_strength=0.30)

    # Expansive sunlit French estate meadow & cobblestone courtyard
    add_box("Meadow_Base", (0.0, 6.0, -0.45), (50.0, 60.0, 0.8), mat_meadow, env, bevel=0.0)
    add_box("Courtyard_Path", (0.0, 3.0, -0.02), (6.5, 22.0, 0.08), mat_cobble, env, bevel=0.02)

    # Chateau / Estate arched stone wall in background
    add_box("Chateau_Main", (0.0, 14.5, 3.2), (16.0, 3.0, 6.4), mat_stone, env, bevel=0.08)
    add_box("Chateau_Roof", (0.0, 14.5, 7.2), (16.8, 3.8, 1.8), mat_roof, env, bevel=0.05)
    for tx in (-7.2, 7.2):
        add_cylinder(f"Tower_{tx}", (tx, 13.8, 4.2), 1.6, 8.4, mat_stone, env, verts=20)
        bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=1.9, depth=3.2, location=(tx, 13.8, 9.8))
        cone = bpy.context.active_object
        cone.data.materials.append(mat_roof)
        link_to(cone, env)

    # Flanking wooden hunting fences + stone pillars + hay bales
    for side in (-1, 1):
        for i in range(9):
            y = -5.0 + i * 2.1
            add_box(f"FencePost_{side}_{i}", (side * 3.4, y, 0.65), (0.16, 0.16, 1.3), mat_wood, env, bevel=0.02)
        add_box(f"FenceRailTop_{side}", (side * 3.4, 3.4, 1.05), (0.10, 18.0, 0.12), mat_wood, env, bevel=0.01)
        add_box(f"FenceRailBot_{side}", (side * 3.4, 3.4, 0.55), (0.10, 18.0, 0.12), mat_wood, env, bevel=0.01)

    # Hay bales & cypress trees
    for idx, (hx, hy) in enumerate([(-2.4, 5.5), (2.6, 6.8), (-2.6, 9.0), (2.5, 3.5)]):
        add_cylinder(f"Hay_{idx}", (hx, hy, 0.52), 0.55, 0.95, mat_hay, env, rot=(0, math.pi / 2, rng.uniform(-0.3, 0.3)))
    for idx, (cx, cy) in enumerate([(-6.5, 4.0), (-7.8, 8.5), (6.5, 5.0), (8.0, 9.5), (-4.8, 11.5), (4.8, 11.5)]):
        add_cylinder(f"Cypress_{idx}", (cx, cy, 2.8), 0.75, 5.6, mat_cypress, env, verts=12)

    # Practical estate lanterns
    for idx, (lx, ly) in enumerate([(-3.2, 0.5), (3.2, 0.5), (-3.2, 6.5), (3.2, 6.5)]):
        add_practical_lantern(f"EstateLantern_{idx}", (lx, ly, 1.55), env, energy=90.0)

    # FG collection (foreground wooden fence post & bush near camera)
    add_box("FG_FencePost_L", (-1.55, -2.9, 0.75), (0.24, 0.24, 1.6), mat_wood, fg, bevel=0.03)
    add_sphere("FG_Bush_R", (1.55, -2.7, 0.55), 0.65, mat_cypress, fg, scale=(1.1, 0.8, 0.85))

    # 8 Anchors across courtyard
    for name, loc in [
        ("anchor_1", (0.0, 1.0, 0.02)),
        ("anchor_2", (-1.2, 2.2, 0.02)),
        ("anchor_3", (1.2, 2.2, 0.02)),
        ("anchor_4", (-1.8, 4.2, 0.02)),
        ("anchor_5", (1.8, 4.4, 0.02)),
        ("anchor_6", (0.0, 5.8, 0.02)),
        ("anchor_7", (-1.3, 7.6, 0.02)),
        ("anchor_8", (1.3, 7.8, 0.02)),
    ]:
        add_anchor(name, loc, anc)

    bpy.ops.wm.save_as_mainfile(filepath=str(out_path))


def build_desert_ruins(out_path: Path):
    clear_scene()
    rng = random.Random(303)
    env = get_or_create_collection("ENV")
    fg = get_or_create_collection("FG")
    anc = get_or_create_collection("ANCHORS")

    mat_sand = make_pbr_mat("TravertineSand", (0.76, 0.64, 0.45, 1.0), roughness=0.88, bump_scale=12.0, bump_strength=0.28)
    mat_travertine = make_pbr_mat("Travertine", (0.82, 0.74, 0.58, 1.0), roughness=0.76, bump_scale=16.0, bump_strength=0.22)
    mat_terracotta = make_pbr_mat("Terracotta", (0.72, 0.34, 0.21, 1.0), roughness=0.78, bump_scale=18.0, bump_strength=0.20)
    mat_sea = make_pbr_mat("Mediterranean", (0.14, 0.38, 0.56, 1.0), roughness=0.18, bump_scale=24.0, bump_strength=0.08)

    # Roman stone plaza + distant sea / volcanic silhouette
    add_box("Plaza_Ground", (0.0, 5.0, -0.35), (44.0, 50.0, 0.7), mat_sand, env, bevel=0.0)
    add_box("Sea_Plane", (0.0, 32.0, -0.55), (90.0, 40.0, 0.2), mat_sea, env, bevel=0.0)

    # Flanking colonnade of Roman fluted columns + architrave
    for side in (-1, 1):
        for i in range(6):
            y = -1.5 + i * 2.8
            add_box(f"Plinth_{side}_{i}", (side * 3.1, y, 0.22), (0.95, 0.95, 0.44), mat_travertine, env, bevel=0.04)
            add_cylinder(f"Col_{side}_{i}", (side * 3.1, y, 2.35), 0.34, 3.9, mat_travertine, env, verts=16)
            add_box(f"Cap_{side}_{i}", (side * 3.1, y, 4.35), (0.92, 0.92, 0.28), mat_travertine, env, bevel=0.04)
        add_box(f"Beam_{side}", (side * 3.1, 5.5, 4.82), (0.95, 16.5, 0.68), mat_travertine, env, bevel=0.04)

    # Background Pantheon-like arched rotunda wall + terracotta cornice
    add_cylinder("Rotunda_Base", (0.0, 14.5, 3.0), 5.5, 6.0, mat_travertine, env, verts=28)
    add_sphere("Rotunda_Dome", (0.0, 14.5, 5.9), 5.4, mat_terracotta, env, scale=(1.0, 1.0, 0.58))

    # Practical glowing Roman braziers
    for idx, (bx, by) in enumerate([(-2.2, 0.8), (2.2, 0.8), (-2.2, 6.5), (2.2, 6.5)]):
        add_cylinder(f"Brazier_{idx}", (bx, by, 0.55), 0.28, 1.1, mat_terracotta, env)
        add_practical_lantern(f"BrazierGlow_{idx}", (bx, by, 1.25), env, energy=110.0, color=(1.0, 0.58, 0.22))

    # FG collection (broken column drum & rubble near camera)
    add_cylinder("FG_BrokenCol_L", (-1.45, -2.8, 0.55), 0.42, 1.15, mat_travertine, fg, rot=(0.15, 0.35, 0.2), verts=16)
    add_box("FG_StoneBlock_R", (1.42, -2.7, 0.48), (0.95, 0.72, 0.96), mat_travertine, fg, rot=(0, 0, -0.25), bevel=0.05)

    for name, loc in [
        ("anchor_1", (0.0, 1.0, 0.02)),
        ("anchor_2", (-1.2, 2.2, 0.02)),
        ("anchor_3", (1.2, 2.3, 0.02)),
        ("anchor_4", (-1.5, 4.4, 0.02)),
        ("anchor_5", (1.5, 4.6, 0.02)),
        ("anchor_6", (0.0, 6.2, 0.02)),
        ("anchor_7", (-1.1, 8.2, 0.02)),
        ("anchor_8", (1.1, 8.4, 0.02)),
    ]:
        add_anchor(name, loc, anc)

    bpy.ops.wm.save_as_mainfile(filepath=str(out_path))


def build_night_sky_plane(out_path: Path):
    clear_scene()
    rng = random.Random(404)
    env = get_or_create_collection("ENV")
    fg = get_or_create_collection("FG")
    anc = get_or_create_collection("ANCHORS")

    mat_metal = make_pbr_mat("Fuselage", (0.28, 0.33, 0.36, 1.0), roughness=0.45, metallic=0.65, bump_scale=20.0, bump_strength=0.12)
    mat_cloud = make_pbr_mat("Cloud", (0.62, 0.72, 0.88, 1.0), roughness=0.95, bump_scale=4.0, bump_strength=0.25)
    mat_moon = make_pbr_mat("Moon", (0.92, 0.96, 1.0, 1.0), roughness=0.2, bump_strength=0.0, emission_rgba=(0.82, 0.90, 1.0, 1.0), emission_strength=9.0)

    # Stylized twin-engine vintage fuselage deck & broad wings
    add_box("Fuselage_Deck", (0.0, 2.5, -0.25), (2.6, 14.0, 0.5), mat_metal, env, bevel=0.08)
    add_box("Wing_Left", (-5.5, 3.2, -0.1), (9.0, 3.2, 0.25), mat_metal, env, bevel=0.06)
    add_box("Wing_Right", (5.5, 3.2, -0.1), (9.0, 3.2, 0.25), mat_metal, env, bevel=0.06)
    add_box("Tail_Fin", (0.0, 9.2, 1.6), (0.25, 2.4, 3.2), mat_metal, env, bevel=0.05)

    # Glowing moon high in background + cloud bank below
    add_sphere("Giant_Moon", (3.5, 26.0, 11.5), 3.4, mat_moon, env)
    for i in range(24):
        cx = rng.uniform(-16.0, 16.0)
        cy = rng.uniform(-4.0, 24.0)
        cz = rng.uniform(-3.8, -1.8)
        add_sphere(f"Cloud_{i}", (cx, cy, cz), rng.uniform(1.6, 3.4), mat_cloud, env, scale=(1.6, 1.2, 0.5))

    # Practical cockpit & wingtip lights
    add_practical_lantern("CockpitGlow", (0.0, 0.2, 0.9), env, energy=120.0, color=(1.0, 0.76, 0.35))
    add_practical_lantern("WingLight_L", (-6.2, 2.5, 0.3), env, energy=80.0, color=(1.0, 0.25, 0.20))
    add_practical_lantern("WingLight_R", (6.2, 2.5, 0.3), env, energy=80.0, color=(0.25, 1.0, 0.45))

    # FG collection (cockpit canopy strut frame)
    add_box("FG_Strut_L", (-1.15, -2.5, 1.0), (0.14, 0.14, 2.6), mat_metal, fg, rot=(0.1, 0.18, 0), bevel=0.02)
    add_box("FG_Strut_R", (1.15, -2.5, 1.0), (0.14, 0.14, 2.6), mat_metal, fg, rot=(0.1, -0.18, 0), bevel=0.02)

    for name, loc in [
        ("anchor_1", (0.0, 1.0, 0.02)),
        ("anchor_2", (-0.8, 2.2, 0.02)),
        ("anchor_3", (0.8, 2.2, 0.02)),
        ("anchor_4", (-1.8, 3.4, 0.05)),
        ("anchor_5", (1.8, 3.4, 0.05)),
        ("anchor_6", (0.0, 5.0, 0.02)),
    ]:
        add_anchor(name, loc, anc)

    bpy.ops.wm.save_as_mainfile(filepath=str(out_path))


BUILDERS = {
    "night_sky_plane": build_night_sky_plane,
    "trench": build_trench,
    "castle_courtyard": build_castle_courtyard,
    "desert_ruins": build_desert_ruins,
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="blender/kits")
    ap.add_argument("--kit", default="all")
    args = ap.parse_args(argv)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    targets = list(BUILDERS.keys()) if args.kit == "all" else [args.kit]
    for name in targets:
        p = out_dir / f"{name}.blend"
        BUILDERS[name](p)
        print(f"[build_kits] Built {p}", flush=True)


if __name__ == "__main__":
    main()
