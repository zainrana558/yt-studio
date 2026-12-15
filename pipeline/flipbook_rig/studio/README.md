# studio: universal flipbook library

Code-drawn characters, animals, weapons, props and their movements (pycairo). Everything is plain Python and
JSON on a few fixed skeletons; no GPU, no AI model. See PLAN.md for the design.

## Quick start

```
pip install pycairo numpy pillow
python3 check.py                                   # check the whole library (about 10 s); --no-draw is faster
python3 testsheet.py catalog --out sheets          # contact sheets of everything
python3 testsheet.py character medieval knight 3   # one generated person
python3 testsheet.py prop sword_arming             # one item: angles, held through a swing, worn
python3 testsheet.py species dog                   # one animal: every move
python3 testsheet.py motion sword_slash            # one move on three bodies
python3 tools/motion_check.py                      # every body clip: foot slide, ground contact, joint limits
python3 tools/preview.py walk run stagger          # short mp4 per move (needs ffmpeg); --grid, --vehicles
```

In code:

```python
from generate import Generator
from motionlib import Motions
g, m = Generator(), Motions()
knight = g.character("medieval", "knight", seed=3, scale=380)   # same seed = same person
clip = m.clip("biped", "sword_slash")
pose, root = m.sample(clip, t)                                   # t in seconds
knight.draw(ctx, x, y, t, pose, yaw=1.15, rot=root["rot"], squash=root["squash"])
legs_walk_arms_slash = m.layer(m.sample(m.clip("biped", "walk"), t)[0], pose, "upper")
react_at = m.react_start(clip, start, m.clip("biped", "hit_head"))  # reaction lands on the impact frame
```

Animals: `beast.Beast(lib.raw("species", "dog"))` or `bird.Bird(...)`, posed with `m.drive(rig, clip, t)`.

Vehicles: `import vehicles as VH`; `st, root = VH.sample(clip, t, spec)` gives the moving parts (wheels, tracks,
propeller, gun recoil, oars), `VH.seat(spec, name)` where a rider sits and in which pose, `VH.hitch(spec)` where
a horse pulls. Draw by layer (ground_back, body, ground, front) so riders sit inside the hull.
See `draw_vehicle_scene` in testsheet.py for a full example with riders and a horse.

## Library folders

```
library/skeletons/  biped, beast, bird, horse, item, vehicle: joint names, attach points, channels and limits
library/bodies/     11 builds (slim, heavy, stocky, tall, elder, youth, woman, child ...)
library/eras/       20 eras, 60 roles: wardrobe pools, palettes, hand and worn items
library/looks/      hand-made characters ("extends" another look and change a few keys)
library/species/    beasts and birds: proportions, ears, horns, tail, foot, pattern, colours
library/props/      102 weapons, props and set pieces (chair, table, barrel): shape parts + grip, tip, mount
library/vehicles/   11: tank, biplane, jeep, cart, chariot, cannon, rowboat, bicycle, motorcycle,
                    helicopter, longship: parts by layer, channels, seats (sit, stand, pedal, ride), hitch
library/motions/    biped/_poses.json (named poses) and clips per skeleton
tools/              make_*.py write the library files; edit the script or the JSON, then run check.py
```

## Conventions (read before writing a motion)

- Angles in files are degrees; in code, radians. Side view: yaw pi/2 faces right; sheets use yaw 1.15.
- `sh_sw` swings the arm from the torso, so the arm's world angle is about `sh_sw + lean`. 90 = straight out
  in front of the chest.
- `twist` + brings the left shoulder forward, - the right. A right punch or slash uses twist -.
- `r_grip` / `l_grip`: the held item's angle against the forearm (90 = fist grip, 0 = continues the forearm).
  `r_aim` / `l_aim`: the item's absolute direction (0 = forward, + = up), for rifles and throws. Both have no
  rest value: unset means the item's own `hold`.
- A pose named in a clip key is a whole pose (missing channels at rest); a key without `use` only changes
  channels on top of the previous key.
- Root motion is in body heights. Events: `impact` (hits sync to it), `plant` (feet), `release` (thrown item;
  add `"thrown": true` and `Motions.thrown(clip, t)` tells the drawer which hand is now empty), `click`.
- Walks and runs use gait IK (feet follow a stride curve). Keyed clips use a foot lock: a planted foot stays
  put and the body travels only as far as the legs carry it, so a stepping move needs keys that lift a foot.
  `tools/motion_check.py` fails a clip whose feet slide or sink.
- Headgear that covers the face (a closed helmet) sets `ch._face_hidden = True`, so brows and mouth are skipped.

## Add an asset

- Person type: add a role to an era file (`bodies`, wardrobe pools, `colors`, `hands`, `worn`), then
  `python3 testsheet.py character <era> <role> 1`.
- Item: copy a prop JSON with the same category, change the shape parts and points, then `testsheet.py prop <name>`.
- Animal: copy a species JSON on the same skeleton (beast or bird), change numbers and enums, then
  `testsheet.py species <name>`.
- Move: add a clip to `library/motions/<skeleton>/` (or to `tools/make_motions.py`), then `testsheet.py motion <name>`,
  `tools/motion_check.py` and `tools/preview.py <name>`.
- Vehicle: copy a file in `library/vehicles/` (or edit `tools/make_vehicles.py`); parts name a layer and a channel.
- Always finish with `python3 check.py`: it names the file, the key and the fix, with did-you-mean hints.

---

# Older parts: the horse-duel scene pipeline

`motions.py`, `scene.py`, `sheets.py`, `scenes/` and `rig/quadruped.py` are the earlier mounted-duel tools. They
still work and are kept for the horse; the sections below describe them.


Code-drawn characters, animals and props (pycairo), driven by a shot list, rendered to layered PNGs and alpha video
that drop into Blender over a separate background. Everything is plain Python and JSON; no GPU, no AI model.
A 15 s, 360-frame duel renders in about 2 minutes on a CPU.

```
studio/
  rig/            skeletons and drawing (rig2d -> rig_toon -> rig_ww1 -> rig_stick; quadruped; face_styles)
  biped.py        Biped: the human character, built from a look + parts + props
  parts.py        wardrobe: helmets, beards, armour, boots... one function per part, registered by slot
  props.py        hand props by kind (spear, shield); Prop.state holds angle and grip
  library.py      loads library/*.json into Biped / Quadruped / Prop objects
  library/
    species/      skeleton proportions for an animal kind (horse.json)
    animals/      one animal: species + coat + build + tack (horse_bay.json, horse_grey.json)
    looks/        one character: build, face, colours, parts, hand props (rider_heavy.json, rider_quick.json)
    props/        one prop: kind + sizes + colours (spear_leaf, lance_long, shield_round, buckler)
  motions.py      moves as functions of time (mounted spear moves, gaits, face tracks, fall/propped)
  scene.py        renders a shot list (scenes/*.json) to color / shadow / preview layers + camera.json
  sheets.py       approval sheets: horses, riders (turnaround + 6 expressions), storyboard (one still per shot)
  scenes/         shot lists, and the Python builders that write them (build_horsemen_duel.py)
```

Setup: `pip install pycairo numpy pillow` and ffmpeg on PATH. Run every command from any folder; the scripts
add their own folder and `rig/` to `sys.path`.

## Units and conventions

- World units: 1.0 = a horse's withers height. Riders scale with `scale_vs_horse` (1.6) in their look.
- Rig angles are radians. In a side view (yaw = pi/2) +x is forward:
  `hip_sw +` puts the thigh forward, `knee +` bends the shin back, `sh_sw +` swings the arm forward
  (relative to the torso, so lean moves the arms too), `el +` bends the elbow forward, `lean +` leans forward.
- Yaw 0 faces the camera, +pi/2 faces screen right, -pi/2 faces left. Turning between them is smooth.
- Face keys (face style "A"): `brow` -1 angry .. +1 worried, `eyes_open` (1 normal, 1.4 wide, 0.6 squint),
  `pupil_x`, `pupil_y` (where the eyes look), `viseme` mouth shape: rest, M, small, E, A, O, F.
- Body acting keys on the biped: `lean`, `spine` (curl), `head_pitch`, `head_tilt`, `head_yaw`, `hem` (tunic trail),
  `hat_jig`, `hat_lift`, `<side>_whip` (limb drag bow), `bob`.

## Add a character (biped)

1. Copy `library/looks/rider_quick.json` to `library/looks/<name>.json` (or write `"extends": "rider_quick"` and
   change only the keys you need; dicts merge key by key).
2. `build`: `belly`, `head_w`, `head_h`, and `proportions` (thigh, shin, spine, upper, fore, hip_w, sh_w, head_r).
   Change silhouette first: height, head size, shoulder width. Two characters must differ in outline, not only colour.
3. `face`: `style` "A", `lid` (0.1 alert .. 0.35 hooded), `tweak` for eye size (rx, ry), pupil (pr), brow weight and gap,
   mouth width (mw).
4. `colors`: every key a part reads (shirt, pants, boots, leather, steel, hair, ...). Keep 2-3 main hues per character.
5. `parts`: pick by slot from `parts.py` (helmet, hair_back, facial_hair, coat, armour, waist, collar, shoulder,
   bracer, legwear). A value can be a name or `{"kind": name, ...options}`.
6. `hands`: `{"l": "<prop>", "r": "<prop>"}`.
7. Check it: `python3 sheets.py riders out.png <look>:<horse>` and look at the turnaround and 6 expressions.

A new part: write a function in `parts.py` decorated with `@part("<slot>", "<name>")`. It gets `(ch, ctx, frame, opt)`;
the frame holds the screen points for that slot (head, torso, arm or leg). Use `ch.col("<colour key>")` for colours and
`fillink` for ink outlines, so it matches the house style.

## Add an animal

1. Species (a new kind of animal): `library/species/<kind>.json` with `proportions` (body_len, hip, shoulder,
   neck_len/angle, head_len/angle, fore_leg, hind_leg, pastern, saddle_h). A pony or mule is the horse with shorter
   legs and neck. A dog or camel also needs new body or head drawing in `rig/quadruped.py`.
2. Individual: `library/animals/<name>.json` with `species`, `coat` (colours, socks, blaze, dapple, feather, build,
   leg_w, neck_w, dish, eye_lid) and `tack`.
3. Check it: `python3 sheets.py horses out.png <name> [<name> ...]` (stand, 6-frame gallop, trot, rear, walk).

## Add a prop

1. `library/props/<name>.json` with an existing `kind` (spear or shield) and its sizes and colours.
2. A new kind: write `draw_<kind>(pr, st, ch, ctx, wrist, elbow, sc, t, lw)` in `props.py` and list it in `KINDS`.
   `st` is the live state (angle, grip, hidden) that motions and scenes set.

## Write a scene

A shot list is JSON (see `scenes/horsemen_duel.json`); write it with a small Python builder so timings are computed,
not typed (see `scenes/build_horsemen_duel.py`).

```
format     {"w": 1080, "h": 1920, "fps": 24, "frames": 360}
timewarp   [{"f": [a, b], "rate": r}]   story-clock speed for frames a..b (0 = hit-stop, 0.35 = slow motion)
lanes      [{"scale": 1.0, "lift": 0.0}, {"scale": 0.9, "lift": 0.32}]   depth rows, far = smaller and higher
cast       id -> {"animal": file, "lane": n, "seed": s} | {"character": file, "mount": animal id, "seed": s}
tracks     id -> [{"t": [a, b], ...}]                   story seconds
           animal:  gait stand|walk|trot|gallop, x (number or [from, to]), ease, facing 1|-1,
                    turn (flip facing; flip_at, flip_len), rear (+rear_t), toss (+toss_n), ears, step_speed, cadence
           rider:   do = ride|ready|spear_up|couch|thrust|jab|parry|block|dodge|overhead|knocked|raise|point_down|twirl,
                    plus that move's params (aim, reach, n, from, to, jolt_at, arrive, ang, turns)
           "<id>.face": brow, eyes_open, viseme, pupil_x, pupil_y (blends in over 0.15 s)
           "<id>.body": {"do": "fall", from, to, arc, spin, facing} | {"do": "propped", at, rot, facing}
shots      [{"name", "f": [a, b], "cam": [{"f", "x", "y", "zoom", "follow": id | [ids]}]}]   cuts at shot edges
fx         [{"t", "do": impact|spark|dust_burst|prop_fly, "at": "<id>.tip|.shield|.head|.hip" | [x, y], ...}]
```

Render:

```
python3 scene.py scenes/my_scene.json out/ --stills 30,120,250 --preview-only   # stills to approve first
python3 sheets.py board out/board.png scenes/my_scene.json                      # one still per shot
python3 scene.py scenes/my_scene.json out/                                      # full render
```

Output: `color/####.png` (RGBA, characters + dust + sparks on transparent), `shadow/####.png` (contact shadows only),
`preview/####.png` (both over grey), `camera.json` (per frame: shot, x, y, zoom, shake, and per lane the screen
ground line `ground_y_px` and `px_per_unit`, so a Blender background can follow the same pans and zooms).

Encode:

```
ffmpeg -framerate 24 -i out/preview/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 preview.mp4
ffmpeg -framerate 24 -i out/color/%04d.png -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le color_alpha.mov
ffmpeg -framerate 24 -i out/color/%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 30 color_alpha.webm
```

See `../../../skills/flipbook-animator/SKILL.md` for the full method: motion rules, acting, and the review loop.
