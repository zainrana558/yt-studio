# Universal flipbook library: plan

One standard, many assets. Every character, animal, prop, weapon and motion is a data file that plugs into a
small set of fixed skeletons. Code draws and checks; data decides what you get. Change any file and the
checker tells you exactly what is wrong before anything renders.

## 1. The skeleton standard (the base everything plugs into)

Four skeleton types, each with fixed joint names that never change:

| type        | joints (names are the contract)                                                                 | used by |
|-------------|--------------------------------------------------------------------------------------------------|---------|
| `biped`     | hip, neck, head, l/r_hip, l/r_knee, l/r_ankle, l/r_toe, l/r_sh, l/r_elbow, l/r_wrist              | people of any era, any build |
| `horse`     | the existing horse rig (withers, saddle, hooves, head, tail)                                     | horses, ponies, mules |
| `beast`     | spine_hip, spine_chest, neck, head, jaw, tail, fl/fr/hl/hr _top, _knee, _foot                    | dogs, wolves, cattle, camels, deer, goats, pigs, bears, elephants, cats |
| `bird`      | body, neck, head, beak, tail, l/r_wing (shoulder, elbow, tip), l/r_leg (knee, foot)               | crows, chickens, eagles, ducks, owls |

Each type also publishes named **attach points**, worked out every frame from the joints:

- biped: `hand_l`, `hand_r` (grip), `back` (quiver, cape, sheathed weapon), `hip_l`, `hip_r` (scabbard, pouch), `head_top` (hat plume), `seat` (riding)
- horse/beast: `saddle`, `pack`, `mouth`, `head_top`
- bird: `perch` (where it lands), `beak` (what it carries)

Rules that keep it error-free:

- An asset may only name joints and attach points that its skeleton type publishes.
- Motions are written against joint names, in degrees, never pixels, so one motion fits every body of that type
  (a child, a giant, a stocky soldier). Root motion is in body heights.
- A weapon or prop names its own points: `grip` (where the hand holds), optional `grip2` (second hand), `tip`
  (where it hits), `mount` (where it hangs when worn). Holding = snap `grip` to `hand_r`; wearing = snap `mount`
  to `back`/`hip_l`.
- Everything has a safe default. A missing colour, part or angle falls back and the checker warns; only a broken
  file (wrong skeleton, unknown joint, bad number) stops the render, with a message that names the file, the key and
  the fix.

## 2. Library layout

```
library/
  skeletons/   biped.json, beast.json, bird.json        joints, limits, attach points (the standard above)
  bodies/      slim, average, heavy, stocky, tall, child, elder, woman ...   proportions for a skeleton
  eras/        ww1, medieval, roman, viking, samurai, mughal, wild_west, napoleonic, villager ...
               wardrobe pools per slot + colour palettes; the generator draws characters from these
  looks/       hand-made characters (rider_heavy, ...)  "extends" another file and changes a few keys
  species/     beast and bird species: proportions + head, ears, horns, tail, coat pattern
  animals/     one animal: species + coat colours
  props/       weapons and props: shape list + grip, grip2, tip, mount
  motions/     clips: keyframes on joint names (degrees), events (impact, plant), loops, masks
```

## 3. How variety is made

- **Characters**: skeleton + body + era wardrobe + palette + seed. `generate("medieval", role="soldier", seed=7)`
  picks a body, hair, beard, hat, clothes, colours and weapons from the era's pools. 10 eras x 8 bodies x
  dozens of parts x palettes gives thousands of distinct people; a seed always gives the same person.
- **Animals**: one beast rig drawn from species numbers (snout length, ear type, horns, hump, tail, pattern),
  so a new species is a new JSON file.
- **Props and weapons**: one generic drawer for a list of shapes, so a new sword or bucket is a JSON file.
- **Motions**: keyframe clips plus procedural cycles (walk, run, sneak, march, limp), layered by mask
  (legs walk while the arms swing a sword). Attacks carry an `impact` event; reactions start on that frame,
  so hits land on time. Feet raise dust only on a moving plant, never while standing.

## 4. Checking

- `python3 check.py` validates every file in the library against its skeleton and schema, and prints
  warnings and errors with file, key and fix.
- `python3 testsheet.py <asset>` draws an approval sheet for one asset (views, grips, motion strip).

## 5. First batch (approved Dec 15)

- Rig fixes from the Antigravity fight clip: chest twist, arm layering, shoulders, beard in profile.
- Characters: 14 eras, 31 roles, 10 bodies; every seed gives a new person (`sheets/1_*`).
- Animals: 14 four-legged on the beast skeleton, 10 birds on the bird skeleton, plus the horse rig (`sheets/2_*`).
- Weapons and props: 59 items on one drawer, each with grip, tip and mount (`sheets/3_props.png`).
- Motions: 53 named poses, 43 body clips, 10 animal and 9 bird clips; layering and hit timing (`sheets/4_*`).
- Skeleton files, `check.py` (whole library: 0 errors) and `testsheet.py` (one sheet per asset).

## 6. Second batch (approved Dec 15)

- Fixes: beards wrap the jaw, tricorne rebuilt, owl beak, closed helmets hide the face, long items clipped to
  their cell on sheets.
- Motion quality: gait IK for walks and runs, foot lock for keyed clips, `tools/motion_check.py` (56 of 56 pass),
  `tools/preview.py` (mp4 per move).
- Characters: 3 new eras (Egypt, Greece, Arabia), new roles in WW2 and modern, a child body; 17 eras, 47 roles,
  11 bodies (`sheets/batch2/1_characters_new.png`).
- New headgear (nemes, keffiyeh, Corinthian helmet, beret, combat helmet, peaked cap) and a plate carrier.
- Items: 85 in all, old and modern (`sheets/batch2/3_props.png`).
- Motions: 76 poses, 56 body clips, including stagger, crawl, drink, grenade throw (`4_moves_5_new.png`).
- Vehicles: a vehicle skeleton and 7 vehicles with moving parts, seats and a horse hitch
  (`sheets/batch2/5_vehicles.png`). check.py covers them: 0 errors.

## 7. Third batch (Dec 15, waiting for your OK)

- Fixes from batch 2: sit_chair now has a chair under it (a clip can name a set piece, `"set"`), the crawl
  keeps its head in the frame, the modern soldier is darker with short stubble, the biplane's tail skid is short
  and the plane sits nose up when taxiing.
- Characters: 3 new eras (Aztec, China, Persia) and modern doctor, firefighter and builder; 20 eras, 60 roles.
  New headgear: hard hat, fire helmet, Chinese futou, feather crown, tall crown (`sheets/batch3/1_characters_new.png`).
- Animals: tiger, leopard, fox, boar, llama, zebra, seagull, goose; 20 beasts and 12 birds.
- Items: 102 in all. Set pieces (chair, stool, table, crate, barrel), macuahuitl, dao, guandao, akinakes, atlatl
  dart, briefcase, clipboard, megaphone, extinguisher, umbrella, fan, fishing rod, whip, lyre, quill, teapot.
- Motions: 100 poses, 69 body clips. New: sweep, hammer at an anvil, cast a fishing line, fan, clap, dance,
  hands up, pray, sleep, stretch, beckon, cower, pedal (`4_moves_5_new.png`); motion_check 69 of 69 pass.
- Vehicles: bicycle (the rider pedals in time with the crank), motorcycle, helicopter (flat main rotor), Viking
  longship (oars, sail); 11 vehicles, 19 clips. `tools/preview.py --vehicles` makes one video of all of them.
- check.py: 300 files, 0 errors, 0 warnings.

Not in these steps: scenes, backgrounds, Blender, video renders.
