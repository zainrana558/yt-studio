# Production Storyboard Schema (`storyboard.json`)

Every Remotion explainer video in `~/yt-studio` is driven by a declarative `storyboard.json` file that binds audio word timestamps (`assets/vo.json`), backdrops, camera choreography, keyword-synced props, rigged animals, parametric crowd extras, ambient FX, and host/sidekick acting.

---

## Top-Level Structure

```json
{
  "id": "setdress_test_15s",
  "title": "6 Worlds in 15 Seconds",
  "fps": 60,
  "width": 1080,
  "height": 1920,
  "voAudio": "setdress_vo.wav",
  "voWords": "setdress_vo.json",
  "beats": [ /* BeatSpec[] */ ]
}
```

---

## Beat Schema (`BeatSpec`)

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique beat identifier (e.g., `"beat_1_rome"`). |
| `startSec` | `number` | Beat start time in seconds (aligned to `vo.json` phrase boundary). |
| `endSec` | `number` | Beat end time in seconds (`1.2–3.0s` per beat). |
| `title` | `string?` | Optional BigTitle HUD slam text (`~6–10%` from top). |
| `backdrop` | `BackdropId \| { id: BackdropId, variant?: 'day' \| 'night', useSprite?: boolean }` | Backdrop scene ID from `kit/backdrops` (pre-rendered PNG sprite used automatically when `useSprite !== false`). |
| `camera` | `{ shot: 'wide' \| 'medium' \| 'close', move: 'static' \| 'push' \| 'pull' \| 'pan_left' \| 'pan_right' \| 'rack_close', focusY?: number }` | Framing preset (`medium` = host `45–55%` height) + continuous 60 fps camera move. |
| `host` | `{ gesture: GestureName, x?: number, lookTarget?: { x: number, y: number } }` | Hero Cyrus (`1.00 u`) grounded at `y = 1480`; automatically reacts (eyes → head → gesture) when any prop with `reaction` enters! |
| `sidekick` | `{ visible: boolean, mood?: SidekickMood, x?: number }` | Deadpan sidekick Crumb (`0.30 u`) grounded at `y = 1480`. |
| `props` | `StoryboardProp[]` | Keyword-synced or beat-dressed props (see below). |
| `extras` | `CrowdSpec?` | Parametric background crowd `{ preset: 'ancient' \| 'medieval' \| '1800s' \| 'modern' \| 'scientist', count: number, action: 'sway' \| 'cheer' \| 'gasp' \| 'walk', layer?: 'back' \| 'mid', seed?: number }`. |
| `animals` | `StoryboardAnimal[]` | Rigged vector animals `[{ id: 'owl' \| 'pigeon' \| 'crab' \| 'octopus', x, y, action: 'idle' \| 'signature', scale?, flipX? }]`. |
| `ambient` | `AmbientFxId[]` | One or more ambient FX layers: `'dust_motes' \| 'bubbles' \| 'sparkles' \| 'rain' \| 'snow' \| 'smoke' \| 'steam' \| 'fire' \| 'leaves' \| 'stars' \| 'confetti' \| 'lightning'`. |

---

## Prop Placement Schema (`StoryboardProp`)

```json
{
  "id": "amphora",
  "noun": "amphora",
  "at": 2,
  "pos": { "layer": "mid", "x": 185, "y": 860 },
  "enter": "pop",
  "idle": "wobble",
  "reaction": "point",
  "scale": 1.0
}
```

- **`id` | `noun`:** Explicit prop ID from `assets/library/props.json`, OR a spoken `noun` resolved automatically by `scripts/prop_mapper.py`.
- **`at`:** Either a `wordIndex` (integer index into `vo.json`, preferred for exact lip-synced pop-in!) or `{ "time": number }` (seconds).
- **`pos`:**
  - `layer`: `'back'` (behind host/crowd, `zIndex: 15`), `'mid'` (stage props beside host, `zIndex: 32`), `'front'` (foreground accent cards/props outside host & caption safe zones, `zIndex: 48`).
  - `x`: `80..920` (avoiding right `12%` YouTube UI rail `x > 950`).
  - `y`: `320..1420` (strictly above caption safe-zone floor `y = 1480`, and outside the host body box `x ∈ [340..700], y ∈ [540..1480]` unless `layer === 'back'`).
- **`enter`:** `'pop' | 'drop-bounce' | 'slide-in' | 'spin-in'`
- **`idle`:** `'bob' | 'spin' | 'pulse' | 'wobble' | 'flicker'`
- **`reaction`:** Optional host reaction (`'look' | 'point' | 'idea' | 'shock' | 'emphasize' | 'present' | 'nod'`) triggered within `≤ 10 frames @ 60fps` (`≤ 167 ms`) of the prop's `at` frame!

---

## Safe Zones & Scale Chart (`1080×1920`)

| Zone | Bounding Box (`1080×1920`) | Rule |
| :--- | :--- | :--- |
| **BigTitle HUD** | `y: 70..230` | Keep props below `y = 260`. |
| **Host Hero Zone** | `x: 350..690, y: 510..1480` (`1.00 u ≈ 980px`) | Never place `mid`/`front` props over Cyrus's face or torso. |
| **Left Prop Stage** | `x: 90..310, y: 380..1360` | Primary prop pop-in column (left of host). |
| **Right Prop Stage** | `x: 740..930, y: 380..1240` | Secondary prop pop-in column (right of host, clear of Crumb at `y: 1200..1480` and YouTube right rail `x > 950`). |
| **Caption Safe Zone** | `y: 1490..1760` (`~77.8%`) | Strictly zero props or HUD cards overlapping captions; bottom `20%` (`y > 1536`) stays clean of interactive UI clutter. |
