# EMBER vs KAGE — Framework Log

The canonical fallback document for this game. Everything in here was read
out of the actual code and atlases on Nov 13, 2026 (v0.4), not from memory.
If the code and this log ever disagree, the code wins — then fix the log.

Short player-facing doc: `README.md`. This file is the long log.

**Mechanics live in their own framework: `MECHAINCS.md`** (the user's
standing rule, Oct 28 2026 — game mechanics live in their OWN per-game
mechanics framework, not in the progression framework). Frame data,
wake-up, mix-ups, air game, anti-air, zoning, character meta — all in
`MECHAINCS.md`. This file covers sprites, structure, and version history.
**Roster: `ROSTER.md`** (42 fighters, 6 factions — the source of truth for
who exists; `main.js` mirrors it in the `ROSTER` table).

---

## 1. What this game is

A traditional 2D fighting game: **Ember** (red-fire brawler, heavy,
close-up) vs **Kage** (masked ninja, fast, long-range katana). Flat ground.
No platforms, no stocks, no launch-KO, no Smash rules. Best of 3 rounds,
99-second timer. One player vs CPU. Pocket 1.0.0 + the
game-shipped VDom, same patterns as RANGER CLASH.

**v0.7: the game is now the full 42-fighter FIGHTING UNIVERSE** (ROSTER.md:
6 factions × 7, eastern urban). Ember and Kage use their REAL sprite
sheets; the other 40 are TEMPORARY canvas-drawn stand-ins (the select
screen says "SPRITE COMING" on every stand-in card) — real sheets are drawn
one fighter at a time later. Two modes: ARCADE tournament (5-opponent
ladder across the factions) and VS CPU single fight. Mechanics are in
`MECHAINCS.md`. Browser delivery only from v0.7 (no APK).

- Project: `~/workspace/fighting-game/` — `index.html`, `main.js`,
  `pocket.js`, `vdom.js`, `assets/`, `apk/`, `verify/`
- Sprites (masters): `~/workspace/fighting-game-spritesheet/v2/clean/`
  (Ember) and `~/workspace/fighting-game-spritesheet/ninja/clean/` (Kage)
- Game asset copies: `~/workspace/fighting-game/assets/ember/` and
  `assets/kage/` (same PNGs + `assets/ember-atlas.js` /
  `assets/kage-atlas.js`, JS-wrapped copies of the atlas JSONs)
- APK: `~/workspace/your_files/EMBER-KAGE-v0.6.apk` was the last APK
  (`com.emberkage.game`, versionCode 6). **v0.7 is browser-only — no APK**
  (user redirect, Dec 4 2026). Deliverable: `index.html` in this folder,
  verified headless in Chromium.

---

## 2. Sprite requirements — the rules every sheet must follow

### 2.1 Grid (non-negotiable)

| Rule | Value |
|---|---|
| Cell size | 512 × 512 px, uniform |
| Ground line in cell | y = 478 (every pose's feet sit on it) |
| Pivot (feet point) | (256, 478) |
| Lift | 0 for ALL poses — airborne poses are bottom-aligned like the rest; float them with a y-offset in code if ever wanted, never by lifting in the sheet |
| Format | RGBA PNG, transparent background |
| Source art | Drawn on a pure black background, no text, no labels, no grid in the shipped sheets (`*-clean-labeled.png` previews are preview-only, never shipped) |

### 2.2 Sheet naming

| Sheet | Contents |
|---|---|
| `01-simple-combos` | 4 simple combo strings |
| `02-special-combos` | 4 special-combo finishers |
| `03-special-moves` | 4 special moves (uppercut / cyclone / ground slam / blast) |
| `04-movement-defense` | duck, block, hurt, jump, dash forward, dash back (+ idle, see §2.10) |
| `05-walk` | Walk — 4 frames (see WALK RULE, §2.4) |

Frame names are `{sheet}-{row}-{col}`, e.g. `01-simple-combos-1-1`.
Animations reference frame names; they never duplicate pixels.

### 2.3 How clean-gridding works

Builders: `fighting-game-spritesheet/v2/build_clean.py` (Ember),
`fighting-game-spritesheet/ninja/clean/build_clean_kage.py` (Kage),
`fighting-game-spritesheet/build_walk.py` (walk, both fighters).
Shared alpha rule: `fighting-game-spritesheet/solid_alpha.py`.

- Detection: connected components on gray > 22, 7×7 elliptical
  morphological close. Tiny detached fragments are dropped (area < 1200,
  or area < 4000 with w < 100 and h < 100 — rocks, sparks, FX bits).
- Split rule: a component taller than 1.7× the nominal row height (Ember)
  or 1.45× (Kage) is split at row boundaries — search ±25px (Ember) /
  ±40px (Kage) for the darkest row (Kage: the LAST low-bright row, so the
  upper pose keeps its feet).
- Poses are scaled to fit a 460px box, then pasted bottom-aligned to
  ground y=478 in their 512px cell.
- Kage sheet 03 is the exception: the purple smoke connects everything
  into one blob at gray > 22, so it is cut on the NOMINAL grid (3 cols ×
  4 rows, one pose per cell). The top 20px of every 03 cell is cleared
  afterwards (faint smoke/grid lines from the cell above; all 03 poses
  start at y ≥ 92, so no pose is touched).
- **Paste rule (v0.3 bug fix): use `Image.alpha_composite`, NEVER
  `sheet.paste(pil, xy, pil)`.** Paste-with-mask squares the alpha of
  every semi-transparent pixel (a pixel at alpha 163 came out at 104),
  so smoke and edge feathers came out doubly faded — and a cell copied
  twice (idle → walk) faded twice. Found Nov 12 when walk frame 1 did
  not match the idle cell.
- Atlas regeneration: `fighting-game-spritesheet/merge_atlas.py` merges
  `_frames.json` + `_walk_frames.json` into the atlas JSON (keeps the
  animation definitions verbatim, replaces the frame list). Then copy
  sheets + atlas JS into `fighting-game/assets/`.

### 2.4 WALK RULE (user direction, v0.3)

**The walk is a variation of the idle stance, not a separate stride.**

- Walk frame 1 **IS the idle cell**, copied pixel-for-pixel from the
  rebuilt `04-movement-defense` clean sheet — not the generator's first
  frame. Verified pixel-identical (0 differing pixels) for both fighters.
- Frames 2–4 are small variations of that same stance: a small weight
  shift, one foot lifts a few inches and takes a short step forward and
  back, then the other foot. Guard stays up the whole time, torso stays
  upright, feet stay near the ground. No big stride, no lean, no run.
- The loop returns seamlessly to idle (frame 4 is a wide guard close to
  idle; frame 1 is idle).
- Facing: the walk faces the SAME way as the fighter's idle. Ember's
  idle faces RIGHT (04-1-1); Kage's idle faces LEFT (04-1-4). The game
  flips sprites with `flipX` from `facing`, so walk and idle always agree
  per fighter.
- Walk timing: 180 ms per step (`main.js` `curFrame`, matches the atlas
  durations). Walk speed is unchanged by the art: Ember 165 px/s,
  Kage 195 px/s.
- Superseded: v0.2's walk was a standalone upright stride cycle (also 4
  frames). The user rejected it — walk must grow out of idle.

### 2.5 FILL RULE (user direction, v0.3)

**A sprite's body must be fully solid — no transparent holes inside the
silhouette. The stage must never show through the fighter.**

- Root cause (found Nov 12, magenta-background check): the old key
  (gray > 22 detection, gray 18 → 55 alpha feather) made dark clothing
  see-through. Kage's navy gi and Ember's dark vest/pants live at
  gray 9–55, so the stage showed through their torsos as pinholes — and
  the v0.2 walk sheets (thin side profiles, mostly dark clothing) were
  nearly fully transparent. Measured: Kage walk opaque pixels 80,766 →
  213,265 after the fix (2.6×); Ember walk 95,700 → 185,261.
- Rule (`solid_alpha.py`): any pixel with gray ≥ 9 that is NOT purple
  shadow-smoke is BODY and gets alpha 255. Pure black (gray < 9) stays
  transparent.
- Purple shadow-smoke is `(B − G > 25) and (R − G > 12)`. Smoke keeps its
  old feathered alpha and stays wispy — do NOT solidify it. Skin, katana,
  red fire/sash and tan dust all fail the smoke test, so they solidify
  (anything gray > 55 was already opaque).
- Real see-through gaps in a pose (arm/torso triangle, gap between legs)
  stay transparent: they are pure black in the source (gray < 9), so the
  solid rule never touches them. No hole-filling is applied on top — a
  pinhole pass (`fill_pinholes.py`, fills enclosed holes < 60px ringed
  ≥ 80% by solid body) found 0 fillable holes after the solid rule; the
  remaining specks are 1–2px edge feather, sub-pixel in-game.
- Verify with the magenta check: composite frames onto bright magenta
  (`fighting-game/verify/magenta_check.py`). Body must show zero magenta;
  smoke may show magenta (it is wispy by design). Ember is fully solid;
  Kage has only pinprick dots left on the mask/sash (edge feather).

### 2.7 SIZE RULE (user direction, v0.4)

**Sprites stay consistent in size across all animations. The renderer
draws the full 512px cell at ONE fixed size for every frame
(`SCALE = 0.46`, `render()` — no per-frame scaling, ever). The fix is in
the art, not the draw code.**

- **The reference is the idle body height.** Ember idle = 368px in the
  cell, Kage idle = 358px (robust body height — see below). Every pose
  is rescaled in its cell so its body height equals its fighter's idle
  body height.
- **Robust body height** = the vertical span of rows whose longest
  contiguous body run is > 25px. Head, boots and torso are wide runs;
  thin FX wisps (ember particles, smoke trails) are not. Body = alpha >
  128, excluding FX (bright orange fire for Ember, purple shadow-smoke
  for Kage). Measured by `fighting-game-spritesheet/normalize_size.py`.
- **What was wrong (v0.3 audit):** every pose had been scaled
  independently to fit a 460px box (`scale = min(460/cw, 460/ch, 1.4)`),
  so a wide pose (extended punch/kick + FX trail) got a much smaller
  scale than a tall pose. Walk steps rendered 449–452 vs idle 368
  (+23% — the fighter visibly GREW when he started walking); Kage's
  sheet-03 special moves rendered 190–262 vs idle 358 (53–73% — the
  fighter visibly SHRANK when he threw a special); Ember/Kage special
  poses rendered 406–460 vs idle ~360 (+15–25%).
- **The fix (`normalize_size.py`, 49 frames rescaled):**
  - robust height > 1.10 × idle → SHRINK by idle/robustH (Ember 16
    frames, Kage 17 — mostly dramatic special poses and the walk steps).
  - robust height < 0.80 × idle AND body area < 0.80 × idle area → GROW
    by idle/robustH, capped so the torso's widest run stays inside the
    cell (factor ≤ 508 / torsoMaxRun) and factor ≤ 1.9 (Kage 16 frames —
    mostly sheet-02 special combos and all of sheet 03). After the fix,
    rescaled frames measure 353–369 (Ember, target 368) and 353–378
    (Kage, target 358) by the same metric, except the three metric
    artefacts below.
  - The pose is re-pasted bottom-aligned to ground y=478, trimmed box
    centred horizontally (same rule as the builders), clipped to the
    cell. The body is never clipped on purpose; FX / a katana tip may
    touch the cell edge. **But "bottom-aligned" means the BODY's bottom
    (§2.8 GROUND RULE), not the cell's lowest opaque pixel — the
    builders' version of this rule was the v0.5 floating bug: it keyed
    off stray fragments instead of the boots.**
- **Left alone by design (not off-size):**
  - Wide horizontal poses (a lunge, a spin, a horizontal kick): low
    robust height but NORMAL body area — the body is the same size, just
    lying sideways. Rescaling them by height would make them enormous.
  - Deep-crouch duck frames (04 R1C2–C3, both fighters): a crouch is
    shorter by design, not a shrunken fighter.
  - Jump frames: tucked airborne bodies are legitimately compact; their
    body area already matches idle.
- **Metric artefacts (not scale errors, checked visually):** Kage
  02-1-4 measures 325 — the frame holds TWO figures (a leaping ninja
  plus a small crouched echo, the generator's rush effect), so the
  metric spans both; the main body reads correctly. Kage 03-1-3 measures
  453 — arms + katana raised overhead legitimately extend above the
  head; head-to-feet is ~410. Kage 03-3-1 measures 378 — the katana held
  overhead; head-to-feet is ~340.
- **How to check a new sprite:** run `normalize_size.py` (dry-run the
  measurement first if unsure) — any frame outside 0.90–1.10 × idle
  robust height gets rescaled. Then run `merge_atlas.py` to regenerate
  the atlases and sync the game assets. **Re-running `build_clean.py` /
  `build_clean_kage.py` / `build_walk.py` alone reintroduces the drift**
  (they fit each pose to the 460 box) — `normalize_size.py` must run
  after any clean rebuild.

### 2.8 GROUND RULE (user direction, v0.5 — "the characters [are] floating")

**Fighters must stand planted on the floor: boots on the stage's ground
line, shadow under the feet. A fighter that floats even a few pixels
reads as wrong instantly.**

- **The rule:** for every GROUNDED pose, the BODY's bottom sits at cell
  y=478. Body = the largest connected component of the alpha>20 mask
  (the torso + limbs + boots as one piece). The renderer anchors the
  cell at pivot (256,478) and `feetY = groundY`, so body-bottom 478 is
  exactly feet-on-floor. (`plant_feet.py` enforces this; 29 frames
  shifted in v0.5.)
- **What was wrong (v0.5 audit, measured not guessed):** the clean
  builders and `normalize_size.py` bottom-aligned each cell by its
  LOWEST opaque pixel — but in several cells the lowest pixel is NOT a
  boot. Ember's idle (04-1-1): body ends at y=462, while a detached
  46×11px dark debris sliver sits at y=467–477. So the body was pasted
  16 cell px (7.4 screen px) above the ground line and Ember floated in
  idle, walk (frame 1 IS the idle cell), duck, block and dash. Kage's
  idle was planted (body 476) — the bug hit Ember hardest. The same
  pattern (body 461–469, stray fragment at 477) was in 29 frames total:
  Ember 20, Kage 9.
- **The fix (`plant_feet.py`):** per frame, body bottom = largest
  component's lowest row; shift the WHOLE cell down by
  (478 − body_bottom) so the body lands at 478. FX moves with the body
  (a ground fire-ring stays at the feet). Tiny detached debris
  (area < 500) that ends up below y=480 after the shift is erased — it
  would render under the floor (Ember's idle sliver was deleted this
  way). Frames whose body bottom is already ≥ 470 (float ≤ 3.7px,
  sub-2px on screen) are left alone.
- **Airborne frames are EXEMPT — a leap reads as air by its shape.**
  Do not plant them: Ember rush launch (02-1-3), Kage rush launch
  (02-1-3), Kage shuriken throw leap (03-4-2, body 412 — a genuine
  mid-air throw, 160 ms), Kage jump tuck (04-3-2). The game has no
  y-offset system, so these frames float by design while `feetY`
  stays on the ground — the tucked/leaping pose is what sells the air.
  Jump landing frames (frame 4) ARE planted — they play as `feetY`
  returns to `groundY`.
- **Stage grounds — the floor line is the painted platform top + 8px.**
  The Ranger stage JPGs are byte-identical to RANGER CLASH's, and
  Ranger measured their platform tops by gradient scan: Solar 338,
  Neon 386, Void 337 (540-space), with collision at painted-top +
  8px (`PLAT_DROP`, "so fighters stand ON the platforms"). The
  fighting game inherited Solar correctly (0.625 ≈ 338/540) but Neon
  (0.645, should be 0.715) and Void (0.665, should be 0.624) wrong —
  on Neon fighters floated ~9px above the platform's back edge (38px
  above the front edge where feet belong); on Void they were sunk
  ~22px into the slab. v0.5 grounds (painted top + 8px, same as
  Ranger's collision line): Dojo 0.80 (unchanged — mid-deck; back edge
  0.755, front lip 0.862, feet land on the wood), Solar 0.641, Neon
  0.730, Void 0.639. `groundY = Math.round(VH × ground)`.
- **Shadow:** a soft ellipse under each fighter (`draw()`, drawn
  BEFORE the fighters so it sits under the boots): `rgba(0,0,0,0.45)`,
  w72 h12, at `groundY + 4`. The v0.4 shadow (0.35 alpha, w64) was
  nearly invisible on dark wood/neon, so the eye had no contact cue —
  part of the floating read. It is the visual anchor that sells
  "planted"; if a fighter ever looks floaty, check the shadow first.
- **How to check a new sprite:** run `plant_feet.py` (it reports every
  frame's body bottom and shift). Any grounded frame with body bottom
  < 470 is a floating bug. Then `merge_atlas.py`. **How to measure a
  new stage's ground:** find the painted top of the main platform
  (gradient scan, or Ranger's measured values if it is a Ranger
  stage), add 8px in 540-space, divide by 540. For a flat floor like
  the Dojo deck, pick a point on the floor plane (back edge 0.755,
  front lip 0.862 — 0.80 is mid-deck) and check the screenshot: feet
  on wood, shadow under them.
- **Spawn is NOT the bug:** p1 spawns at x=330, p2 at x=630, centred.
  Fighters at the far screen edge in verify screenshots are the
  verify script walking them there, not a spawn error.

### 2.9 FRAME FIT RULE (user direction, v0.6 — "make sure the sprites
animations fit into the frame correctly so that the combos can look good")

**Every animation frame's FULL pose — body + weapon + FX — must fit
inside its 512 cell with a small clear margin, so nothing is clipped
at the cell edge mid-combo.**

- **The rule:** in every cell, the kept content fits inside
  [14, 498] on both axes — ~14px clear margin on every edge (12–16px
  in practice; the tightest v0.6 frame, Kage's uppercut, is 13px).
  Measure with the edge-touch test: opaque pixels (alpha>12) within
  4px of a cell edge; >20 px on an edge = touching = fail. A pose can
  also be cramped or off-centre without touching — check the labeled
  preview (`*-clean-labeled.png`, checker background, red ground line)
  by eye, not just by numbers.
- **What was wrong (v0.6 audit, measured not guessed):** the v0.4
  `normalize_size.py` grew Kage's short-bodied special poses to idle
  body height with a torso-only width cap, so FX trails (slash arcs,
  cyclone rings, slam bursts) were pushed past the cell edges — its own
  docstring admitted "FX / a katana tip may touch the cell edge". Edge
  touch on Kage `02-special-combos`: R1C2, R2C1, R4C1, R4C3; on Kage
  `03-special-moves`: R1C1, R1C3, R2C1, R2C2, R2C3, R3C1, R3C2, R3C3,
  R4C2, R4C3 — 14 cells, all of them combo/special frames, so the
  combos were the thing that looked bad. Ember's 01/02/03/04/05 showed
  NO edge-touching cells, and a visual audit found his frames all sit
  at 458–460px wide with 26–27px margins — but with bleed fragments
  (see below). Kage 03 was also cut on a nominal grid (smoke connects
  everything), so it carries adjacent-row bleed.
- **The fix (`fit_frames.py`, sheets 01/02/03 both fighters; 04/05
  already fit, untouched):** per cell, (1) drop bleed components —
  thin strips (h≤16 & w≥150), full-width bands (x≤2 & x+w≥510), small
  <3000px edge fragments not overlapping the largest bbox dilated
  12px, non-largest <15000px not overlapping the largest bbox dilated
  40px; (2) fit-scale about the pivot (256,478) so kept content fits
  [14,498], `s = min(1, …)`, NO horizontal re-centring (the pose
  stays where the fighter stands); (3) re-plant feet per the GROUND
  RULE; (4) re-apply the FILL RULE, gated on alpha>0 so resampling
  halos stay transparent; recompute `trimmed_in_cell` in `_frames.json`.
  Backups: `clean-v05-backup/` in both clean folders.
- **Audit table (v0.6 fix):**

  | Frame | What was wrong | Edge(s) | Fix | Margin after |
  |---|---|---|---|---|
  | Kage 02 R1C2 (rush 2) | slash arc past the cell | L+R | scale 0.945 | 14px |
  | Kage 02 R2C1 (rush 5) | rush FX past the cell | L+R | scale 0.945 | 14px |
  | Kage 02 R4C1 (slam 1) | slam burst past the cell | L+R | scale 0.945 | 14px |
  | Kage 02 R4C3 (slam 3) | slam burst past the cell | L+R | scale 0.945 | 14px |
  | Kage 02 R4C4 (slam 4) | bleed strip, 1156px | — | strip dropped | 14px |
  | Kage 03 R1C1 (uppercut 1) | crouch FX past the cell | L+R | scale 0.945 | 14px |
  | Kage 03 R1C3 (uppercut 3) | uppercut arc off the top-right | R+T | scale 0.949 | 13px |
  | Kage 03 R2C1 (cyclone 1) | adjacent-row bleed bands | L+R | 2 bands dropped | 16px |
  | Kage 03 R2C2 (cyclone 2) | cyclone ring past the cell | L+R | scale 0.945 | 14px |
  | Kage 03 R2C3 (cyclone 3) | ring + bleed bands | L+R | scale 0.945 + 6 bleeds dropped | 14px |
  | Kage 03 R3C1 (slam charge) | charge FX past the cell | L+R | scale 0.945 | 14px |
  | Kage 03 R3C2 (slam 2) | slam FX past the cell | L+R | scale 0.945 | 14px |
  | Kage 03 R3C3 (slam 3) | slam FX + bleed strip | L+R | scale 0.945 + strip dropped | 14px |
  | Kage 03 R4C2 (shuriken leap) | leap FX past the cell | L+R | scale 0.945 | 14px |
  | Kage 03 R4C3 (shuriken 3) | throw FX past the cell | L+R | scale 0.945 | 14px |
  | Ember 03 R3C1 | 1 thin bleed strip at y=121 | — | strip dropped | 22px |

  Ember: no scale change anywhere (all 1.0), no shifts; Kage body
  bottoms unchanged by the fit (474–479, airborne exempt). Frame
  counts unchanged: Ember 71, Kage 67.
- **SIZE RULE tension — stated honestly:** the 13 Kage frames above
  shrank to 0.945–0.949 (5–5.5%) to fit. The fighter reads ~5% smaller
  in those special frames than in idle — about 2.4 screen px on a
  175px-tall fighter, barely visible, and the alternative (a clipped
  slash arc vanishing at the cell edge mid-combo) looks broken. No
  frame shrank more than 5.5%. If a future pose needs more than ~10%
  to fit, that is a redraw signal, not a bigger shrink — do not scale
  a fighter down to a toy.
- **Two more artifacts found by the same audit (`clean_foreign.py`),
  neither caused by the fit fix:**
  - **Kage 02 R1C4 — a SECOND Kage.** A head-and-shoulders component
    (146×84px, area 6710, bbox (171,403)) sat below the airborne
    fighter's feet in the Shadow Rush launch frame — the top of the
    R2C4 pose, grouped into this cell by centroid when the sheet was
    built. It would have flashed a second head at the fighter's feet
    for ~160 ms mid-combo. Deleted (found by bbox match). Only three
    non-largest components >4000px exist in all 01–03 sheets; the
    other two are the poses' own FX and stay: Kage 02 R3C3's vertical
    smoke column (91×286) and Kage 03 R4C2's ground smoke (186×51).
  - **Kage 03 — a straight dark band at the feet.** In R1C1, R1C2,
    R2C2, R3C1, R3C2, R3C3, a near-black, near-neutral band (RGB 6–42,
    |R−B|<15) ran 400–484px wide at cell rows y471–475 — source
    background noise at the bottom of the nominal-grid crops,
    solidified to alpha ~130 by the v0.3 FILL RULE. It rendered as a
    ruler-straight dark line under the fighter's feet. Cleared
    column-aware: in band rows (y468–477) clear only near-black
    neutral pixels in columns with no SOLID pixel below the ground
    line (y479–490) — boots and real ground FX are preserved. The
    band had been part of the largest component's bottom, so the six
    cells were re-planted +4–5px after clearing to put the feet back
    on y=478 (GROUND RULE). A full-width-row scan (≥450 opaque
    px/row) is too blunt to use — wide FX legitimately spans ~450px.
- **Left alone deliberately:** Ember 02 R2C2's red fist fragment and
  Ember 03 R2C2's boots fragment at the cell edges — the v0.3 log
  already records them as reading as FX, and the crops could not
  prove them foreign without risking real FX. Kage 02 R2C4's bottom
  streaks (top of R3C4's ground-burst FX) and Kage 03 R4C3's top
  strip (the pose's own katana tip) — same reason.
- **Not recoverable:** Kage 03 R4C1 (shuriken charge) is still
  excluded — cropped at the waist in the source, no rescale or
  re-centre can recover it. The existing stand-in (R4C3 recovery
  guard) stays; do NOT resurrect the cropped cell and do NOT invent
  a new pose.
- **How to check a new sprite:** run the edge-touch test on the clean
  sheet (alpha>12 within 4px of any edge, >20 px = fail) and read the
  min margin; look at the labeled preview. If a frame touches, run
  `fit_frames.py` (scale about the pivot, never crop the pose), then
  re-plant per the GROUND RULE, then `merge_atlas.py`.
- **SUPERSEDED IN PART (v0.7.15, §2.12 EXTENSION RULE):** the
  fit-scale shrink above is history. Going forward a pose that does
  not fit [14,498] at full body scale is fit by EXTENDING THE FRAME
  (an atlas `ext` rect), never by scaling the body down. The v0.6
  Kage shrink (0.945–0.949, table above) stays recorded as history;
  already-live fighters are not rebuilt/refit under the new rule.

### 2.10 Idle — where it comes from

- **Kage** has a real `idle` animation in his atlas: 1 frame,
  `04-movement-defense-1-4` (R1C4 ready stance, held).
- **Ember has NO idle animation in his atlas** (17 entries + walk).
  `main.js` `buildAnims()` synthesizes one from the duck row's standing
  frame `04-movement-defense-1-1` so the fighter is never invisible.
  The menu preview shows R1C4 for both fighters (`spriteStyle`).
- If Ember ever gets a drawn idle row, delete the synthesis in
  `buildAnims()` and put the real `idle` in his atlas.

### 2.11 CONSISTENCY RULE (user direction, Dec 4 2026 — "make sure you make it
a rule to make things consistent")

One rule governs every character in this game, no exceptions — including the
Ember/Kage animation redo. Consistency is checked, not assumed.

- **Design bible before sprites, always.** No character gets a sheet drawn until
  `characters/<slug>.md` exists. The bible is the source of truth; sprites follow
  the bible, never the reverse. Template: `characters/meilin.md` (the first bible,
  built from the Wing Chun / butterfly-knives research).
- **Same bible structure for everyone:** identity line → real style + weapon
  research (with sources) → games that got this style right / wrong → sprite
  rules → movement (duck, block, jump, dash fwd/back) → A. four simple combos
  (4 hits each) → B. four special combos (4 hits each) → C. four special moves
  → Flags (never list) → game mapping (archetype, buttons, frame-data intent).
- **Same sheet set per character:** 01 simple combos, 02 special combos,
  03 special moves, 04 movement-defense, 05 walk (4 frames; walk frame 1 IS the
  idle cell, §2.4). Same grid rules (§2.1–2.12): 512px cells, ground y=478,
  pivot (256,478), FILL RULE, SIZE RULE, GROUND RULE, FRAME FIT RULE,
  EXTENSION RULE.
- **Same combo arc in every string:** 1 opener → 2 link (other hand / other
  line) → 3 launcher / knockdown (turning elbow, palm, low sweep — never an
  uppercut unless the style genuinely has one) → 4 finisher with a clear end pose.
- **Every move is sourced or flagged.** Each hit names its real technique. A move
  with no real-world source is labelled a GAME INVENTION in the bible, with the
  reason it exists — never presented as the real style.
- **Shared bans, unless a bible justifies an exception in its Flags section with
  a real-world reason:** no spins, no high kicks, no projectiles, no teleports,
  no thrown weapons, no empty-hand strikes while holding a weapon, no weapon
  that teleports / disappears / changes hands / changes length between frames,
  no feet leaving the ground except the one jump attack and the dash. A laser
  sword is not a licence for a fireball; a bat is not a licence for a spin.
- **Double-check, twice.** (1) Every bible is verified against `ROSTER.md` —
  name, faction, style, weapon, archetype must match exactly. (2) Every sheet is
  verified against its bible as the approved example (approved_asset_verification
  skill) before it counts as done: same character, same weapon in every frame,
  stance and moves matching the bible, no banned move smuggled in. A sheet that
  fails either check is redrawn, not shipped.

### 2.12 EXTENSION RULE (user direction, Dec 13 2026 — v0.7.15)

The user's words: "These frames should be able to extend the frame of
the sprite if the character is being morphed into a smaller version
within that frame if they are trying to punch forward. So the size of
the character should remain the same but the frame of the sprite
should be able to extend with the extension of arms or legs without
morphing the character."

**An extended limb extends the sprite FRAME; the body stays the same
scale. Never shrink/morph the body to fit the cell.**

- **Why (measured, Soo-ah's build):** the per-pose fit box every
  pipeline since Mei-Lin used scales each pose into a 360px box, so a
  wide strike (long weapon reach) is scaled down by its WIDTH and the
  body comes out small exactly when the limb extends. Soo-ah 01-1-2
  (A1 hit 2, full nunchaku extension): source pose heights 1-1 vs 1-2
  are identical (303px — same body, only the stick makes 1-2 wider),
  but fit-box gave robust body height 247 vs idle 348 (~71%). That is
  the morph the user named.
- **Pipeline (build_sooah.py is the first built under the rule; future
  builders follow it — §8):** ONE uniform scale per sheet, anchored to
  a reference upright pose drawn at 360px, instead of the per-pose fit
  box. Body scale is set by body height vs idle only (SIZE RULE stage
  D still normalizes upright poses outside the 0.80–1.10× idle band).
  Crouch/dash/tuck poses keep their true relative height instead of
  being inflated to 360px tall. Stage F never fit-scales down: content
  past the [14,498] margin at full body scale emits an extended frame
  rect (below); content past the 512 cell itself fails the build
  loudly (separate-PNG extended storage or a redraw — never a shrink).
  Result for Soo-ah: 01-1-2 robustH 353 vs idle 352; three ext frames
  (01-1-2 content x5–505; 03-4-2/4-3 stick raised overhead, content
  y5–7); every other frame fits [14,498] at full body scale.
- **Atlas format:** an animation entry may carry a per-frame `ext`
  array parallel to `frames` (same convention as `kinds` /
  `knockdowns`). `ext[i]` is `null` for a plain 512 cell, or
  `{w, h, dx, dy}`: source-rect size in sheet px and the offset of the
  rect's origin relative to the nominal 512 cell origin (`dx,dy <= 0`
  when extending left/up). Storage: the pose paints inside its 512
  cell at full scale and the rect extends into the neighbouring
  cells' transparent margin — the builder asserts that overlap is
  fully transparent, so the renderer never draws neighbour pixels.
  Atlases without `ext` behave byte-identically (default 512 cell,
  zero offset). Already-live fighters are NOT rebuilt/refit.
- **Renderer (`main.js`):** `buildAnims()` attaches `ext` to each
  built frame. `Fighter.render()` draws an ext frame with source rect
  = cell origin + (dx,dy), size (w,h), destination size (w,h) × SCALE
  (0.46, unchanged), anchored so the pivot (256,478) maps to the same
  screen point in both facings (Pocket mirrors flipX within the
  destination rect, so the flipped draw X is shifted by
  (1−2·ax)·destW). **Visual only:** gameplay reach, hitboxes, damage
  and timing are unchanged.
- **Verify:** frame-fit checks accept ext frames as correct (margin
  exception only for frames carrying `ext`); body-scale consistency is
  asserted instead (robust body height vs idle within the existing
  0.80–1.10× tolerance — the tolerance is NOT weakened). Renderer math
  is asserted from captured `drawImage` args in both facings, plus a
  plain frame proving the old math is unchanged (`verify_sooah.py`
  §E4/§G).
- **Source art:** check new sheets for frames where the body was drawn
  shrunk to fit an extended limb (body height ≪ idle while the limb
  extends): record in `known_flaws`, use the ext path where the art
  allows, never silently ship a morphed frame.

---

## 3. Fighter inventory (v0.6 — as the atlases stand)

### 3.1 Ember — 71 frames, 19 animations

Sheets: 01 `2560×2048` 5×4, 19 frames · 02 `2048×2048` 4×4, 15 frames ·
03 `1536×2048` 3×4, 12 frames · 04 `2560×2560` 5×5, 21 frames ·
05 `2048×512` 4×1, 4 frames.

| Animation | Sheet / row | Frames | Durations (ms) | Damage per frame | Live height* | Input |
|---|---|---|---|---|---|---|
| simple_combo_1_jab_rush | 01 R1 | 5 | 80,80,90,90,120 | 4,5,6,7,8 | high | J, press again ≤300ms to chain (§4.6) |
| simple_combo_2_hook_kick | 01 R2 | 5 | 90,90,100,90,140 | 5,6,7,5,10 | mid | K, press again ≤300ms to chain (§4.6) |
| simple_combo_3_palm_sweep | 01 R3 | 4 | 100,100,90,150 | 6,7,0,9 | low (sweep) | Punch, Punch, Kick (low) |
| simple_combo_4_step_kick | 01 R4 | 5 | 90,90,90,100,140 | 6,6,5,8,10 | mid | Punch×3, Kick, Kick |
| special_combo_1_ember_rush | 02 R1 | 4 | 140,90,160,160 | 0,4,14,12 | mid | Special, Punch, Special, Special |
| special_combo_2_ember_cyclone | 02 R2 | 3 | 140,160,160 | 0,12,10 | mid | Special, Special, Kick |
| special_combo_3_ember_slam | 02 R3 | 4 | 140,150,200,200 | 0,12,18,18 | mid | Special ×4 |
| special_combo_4_ember_flurry | 02 R4 | 4 | 110,160,200,140 | 7,12,18,0 | mid | Punch, Special×3 |
| special_1_ember_uppercut | 03 R1 | 3 | 140,160,140 | 0,14,0 | high (anti-air) | L alone |
| special_2_ember_cyclone_kick | 03 R2 | 3 | 140,160,120 | 0,12,0 | mid | ← + L |
| special_3_ember_ground_slam | 03 R3 | 3 | 140,180,220 | 0,10,18 | mid | ↓ + L |
| special_4_ember_blast | 03 R4 | 3 | 180,160,120 | 0,10,0 | mid (projectile) | → + L |
| duck | 04 R1 | 5 | 80,80,0,80,80 | — | — | Hold Down |
| block | 04 R2 | 3 | 0,0,0 | — | — | Hold Back / Down+Back |
| hurt | 04 R2C4 | 1 | 200 | — | — | On hit |
| jump | 04 R3 | 4 | 80,0,0,90 | — | — | Up |
| dash_forward | 04 R4 | 4 | 70×4, loop | — | — | Shift / DSH |
| dash_back | 04 R5 | 4 | 70×4, loop | — | — | Shift / DSH |
| walk | 05 R1 | 4 | 180×4, loop | — | — | A/D or ←/→ |

\* Live height = `ATTACK_PROPS` in `main.js`, the heights `takeHit()`
actually blocks against. The dormant `ATTACK_HEIGHT_TAGS` table
(§6.1) tags jab_rush as mid, cyclones as high and ground slam as low —
deliberately different, and NOT in use.

Ember stats: walk 165 px/s, jump velocity −640, Power 0.9, Speed 0.55,
Range 0.5. Heavy damage up close, slower walk.

Ember known flaws (atlas): 02 R2C2 has a small red fist fragment at its
bottom edge (top of the frame below, cut through a trail); 03 R2C2 has a
small red FX fragment at its top edge; 01 R2C3 has a small grey
motion-line fragment at its left edge; airborne poses are bottom-aligned
(add a y-offset in code if they should float). 02 R2C4 is an empty cell;
04 R2C5–R5C5 are empty. 02 R2 is only 3 frames — the diving slam is one
tall frame, R3C3, kept whole, not two. Movement R2C4 is NOT a block —
the generator drew a falling pose; it is repurposed as `hurt`.

### 3.2 Kage — 67 frames, 20 animations

Sheets: 01 `2048×2048` 4×4, 16 frames · 02 `2048×2048` 4×4, 16 frames ·
03 `1536×2048` 3×4, 11 frames (R4C1 blank) · 04 `2048×2560` 4×5, 20 frames ·
05 `2048×512` 4×1, 4 frames.

| Animation | Sheet / row | Frames | Durations (ms) | Damage per frame | Live height* | Input |
|---|---|---|---|---|---|---|
| simple_combo_1_blade_rush | 01 R1 | 4 | 80,80,90,120 | 4,5,6,7 | high | J, press again ≤300ms to chain (§4.6) |
| simple_combo_2_kick_slash | 01 R2 | 4 | 90,90,100,140 | 5,6,7,10 | mid | K, press again ≤300ms to chain (§4.6) |
| simple_combo_3_palm_sweep | 01 R3 | 4 | 100,100,90,150 | 6,7,0,9 | low (sweep) | Punch, Punch, Kick (low) |
| simple_combo_4_step_slash | 01 R4 | 4 | 90,90,100,140 | 6,6,8,10 | mid | Punch×2, Kick, Slash |
| special_combo_1_shadow_rush | 02 R1 | 4 | 140,90,160,160 | 0,4,14,12 | mid | Special, Punch, Special, Special |
| special_combo_2_shadow_cyclone | 02 R2 | 4 | 140,160,160,160 | 0,12,10,12 | mid | Special, Special, Kick |
| special_combo_3_shadow_slam | 02 R3 | 4 | 140,150,200,200 | 0,12,18,18 | mid | Special ×4 |
| special_combo_4_shadow_flurry | 02 R4 | 4 | 110,160,200,140 | 7,12,18,0 | mid | Punch, Special×3 |
| special_1_shadow_uppercut | 03 R1 | 3 | 140,160,140 | 0,14,0 | high (anti-air) | L alone |
| special_2_shadow_cyclone_slash | 03 R2 | 3 | 140,160,120 | 0,12,0 | mid | ← + L |
| special_3_shadow_ground_slam | 03 R3 | 3 | 140,180,220 | 0,10,18 | mid | ↓ + L |
| special_4_shadow_shuriken_blast | 03 R4 | 3 | 180,160,120 | 0,10,0 | mid (projectile) | → + L |
| idle | 04 R1C4 | 1 | 0 (held) | — | — | Standing |
| duck | 04 R1 | 4 | 80,80,0,80 | — | — | Hold Down |
| block | 04 R2 | 4 | 0,0,0,0 | — | — | Hold Back / Down+Back |
| hurt | 04 R2C4 | 1 | 200 | — | — | On hit |
| jump | 04 R3 | 4 | 80,0,0,90 | — | — | Up |
| dash_forward | 04 R4 | 4 | 70×4, loop | — | — | Shift / DSH |
| dash_back | 04 R5 | 4 | 70×4, loop | — | — | Shift / DSH |
| walk | 05 R1 | 4 | 180×4, loop | — | — | A/D or ←/→ |

Kage stats: walk 195 px/s, jump velocity −680, Power 0.65, Speed 0.95,
Range 0.85. Faster, longer katana reach, shuriken projectile.

Kage known flaws (atlas): **03 R4C1 shuriken charge is cropped at the
waist in the source and is EXCLUDED** — R4C1 is blank; the atlas uses
R4C3 recovery guard as the charge pose (charge → throw → recovery).
01 R4C2 shows an X-slash with two katanas at once (reads as a
double-blade flourish; he carries one on his back + one in hand).
02 R2C2 has a small purple smoke sliver at its bottom edge; R4C2 a thin
purple line at its top edge — split bleed, reads as FX. 03 rows 2–4 had
faint horizontal smoke/grid lines at the top of their cells (top 20px
cleared — see §2.3). 04 R2C2 (high block) and R3C2 (tucked jump) were
one merged blob in the source — split at y=542; a white katana-tip
sliver and a dark fragment under the block's feet were painted out by
hand. Airborne poses are bottom-aligned (same note as Ember).

---

## 4. How the game works

### 4.1 Menu flow

1. **Step 1 — pick your fighter.** Ember or Kage cards with live sprite
   previews (idle cell, `spriteStyle`) + stat bars. The CPU plays the
   other one. Gear button (⚙, corner) opens the CPU difficulty popup:
   Easy / Normal / Hard / Training, with APPLY and CANCEL. Choosing a
   fighter then `CHOOSE STAGE →` goes to step 2.
2. **Step 2 — pick a stage.** Thumbnail grid with names. `FIGHT ON
   <stage>` loads assets, then the fight. `← BACK TO FIGHTERS` returns.
3. **Fight → results panel.** `REMATCH` starts a new match with the same
   fighters/stage/difficulty; `CHANGE UP` returns to the menu.
4. Pause: P or Esc, or the `II PAUSE` button → panel with RESUME /
   QUIT TO MENU.

Menus are VDom with `onPointerDown` — never `onClick` (Pocket's
container calls `setPointerCapture` on pointerdown, which retargets the
following click away from the DOM button; VDom `onClick` never fires
inside a Pocket game — verified in RANGER CLASH).

### 4.2 Match rules

- HP 100 each. Best of 3 rounds — first to 2 round wins takes the match.
- Timer 99 seconds, counts down only in `fight` phase. At 0: higher HP
  takes the round (`TIME UP`); equal HP = draw round, no point.
- KO: HP 0 → `K.O.!`, loser state `ko`, winner's `wins++`. Round end
  lasts 1.9s, then next round (HP 100/100, positions reset, timer 99) or
  the match panel (`<name> WINS!`, score, win/loss record saved via
  Pocket Save as `record` {wins, losses}).
- Intro: `ROUND n` 1.1s → `FIGHT!` 0.6s → fight.
- Fighters face each other automatically (facing flips when the foe
  crosses over, except during attack/ko/down). Bodies push apart when
  they overlap (min separation 56px). Fighters clamp to x ∈ [56, 904].

### 4.3 Fighter state machine (`main.js`, class `Fighter`)

States: `idle`, `walk`, `dash`, `jump`, `duck`, `block`, `blockstun`,
`attack`, `hurt`, `down`, `ko`.

- `idle` — standing, idle anim (or synthesized Ember idle).
- `walk` — moving toward/away; anim `walk`, 180 ms/frame; speed from
  `def.walk`.
- `dash` — 0.18s burst at 430 px/s in the input/facing direction,
  cooldown 0.4s. `dash_forward` if dashing toward the foe, else
  `dash_back`.
- `jump` — single jump, `vy = def.jumpV` (−640 Ember, −680 Kage),
  gravity 1500 px/s². Air control 90 px/s. Jump anim picked by `vy`:
  < −200 takeoff frame, > 200 landing frame, else tucked-air frame.
- `duck` — hold Down; shows duck frame `min(2, len−1)`.
- `block` / `blockstun` — see §4.5. Block anim frame: low block → frame
  2, high block → frame 0.
- `attack` — plays the attack anim; the frame whose `damage > 0` and not
  yet hit fires once (`animHitDone`). After the last frame, back to idle.
- `hurt` — hitstun 0.30s (0.45 heavy ≥ 10 dmg, 0.55 special), knockback
  22px (55 heavy), hitstop 0.06s, spark FX. `hurt` anim frame 0.
- `down` — sweep knockdown, 0.85s, then idle. Invulnerable while down.
- `ko` — HP 0, drawn at 0.85 alpha, match/round logic in `FightScene`.

`curFrame()` rules: attack → `animIdx`; walk → `walkAnimT / 0.18`;
jump → by `vy`; duck → frame 2; block → frame 2 (low) / 0 (high);
hurt/down → frame 0; else idle frame 0.

### 4.4 Controls

Keyboard:

| Action | Keys |
|---|---|
| Walk | A / D or ← / → |
| Jump | W / ↑ / Space |
| Duck / crouch | S / ↓ |
| Block | Hold Back (away from foe) or BLK button; crouch + block = low block |
| Dash | Shift (left/right) |
| Punch (combo string) | J — one press = ONE hit; press again ≤ 300 ms to chain (§4.6) |
| Kick (combo string) | K — one press = ONE hit; press again ≤ 300 ms to chain (§4.6) |
| Special | L (alone uppercut, ↓+L ground slam, →+L blast/shuriken, ←+L cyclone) |

Touch (Pocket `Button`s, pointer-driven, `main.js` `FightScene.enter()`):

| Button | Position (VW 960 × VH 540) | Radius | Input |
|---|---|---|---|
| ◀ left | (60, VH−108) | 34 | `left` |
| ▶ right | (160, VH−108) | 34 | `right` |
| ▼ down / crouch | (110, VH−50) | 26 | `down` — centred UNDERNEATH the ◀ ▶ pair |
| JMP | (230, VH−62) | 30 | `up` (pressed) |
| P punch | (VW−230, VH−62) | 32 | `punch` (pressed) |
| K kick | (VW−150, VH−62) | 32 | `kick` (pressed) |
| S special | (VW−70, VH−62) | 32 | `special` (pressed) |
| BLK block | (VW−150, VH−128) | 30 | `block` (held) |
| DSH dash | (VW−70, VH−128) | 30 | `dash` (pressed) |

`input.down` = ArrowDown / KeyS / `btnDown.held`. Edge-triggered
actions (jump/punch/kick/special/dash) fire on press, not hold
(`prev` tracking).

**Xbox controller (v0.7.1, Gamepad API, standard mapping — see
MECHAINCS.md §13 for the full table):** D-pad or left stick (0.30
deadzone, D-pad wins) moves/ducks, A jumps, X punches, Y kicks, RB
specials, LB dashes, B throws, LT (held past ~35%) blocks, Start
pauses/resumes. Right stick, RT and Back/View are unmapped. The pad
feeds the SAME `p.input` fields as keyboard/touch (`Pad` in `main.js`,
polled once per frame at the top of `FightScene.update()` / `MenuScene
.update()`; action buttons are one-frame pressed edges from the previous
frame's button states, directions are held states). Player 1 only — no
local 2-player versus. The menu and HUD show a plain status line
("🎮 Controller connected — <name>" / "No controller connected"); a
disconnect falls back to keyboard/touch with nothing restarting.

### 4.5 Blocking and hits

- Block by holding Back (away from the foe) while the foe attacks, or
  holding the BLK button. `blocking` is `'high'` standing, `'low'` when
  also holding Down.
- **Crouch + block = low block.** Sweep vs crouch-block chips 1 HP per
  hit frame, no knockdown. Sweep vs standing block deals full damage
  and knocks down. Duck-block beats a sweep.
- **Sweep beats a standing block** (low attack vs high block is not
  blocked — see `takeHit`: `blocked` is true for high+high, any mid,
  low+low).
- A **high punch whiffs a ducking foe** (`tryMeleeHit`: `def.ducking &&
  props.height === 'high'` → no hit).
- Air: a melee hit whiffs a jumping foe unless the attack is
  `antiAir` (uppercuts). Projectiles hit at torso height
  (`feetY − 110`, ±110px vertical window).
- Blocked hits chip 1 HP (2 for specials/projectiles) and cause
  `blockstun` 0.22s + 14px pushback. Unblocked hits deal the animation's
  damage, hitstun, knockback, spark FX.
- Reach: melee hits land if the foe is within `props.reach + 34` px and
  in front (`facingOk`, or closer than 40px). Reaches are in
  `ATTACK_PROPS` (§3 tables, `reach` column in the code).
- Projectiles: Ember Blast (fireball, r=16) / Kage Shuriken (r=13),
  speed 400 px/s, 10 HP, removed on hit or off-screen. Spawned from the
  projectile frame of `special_4_*_blast`.

### 4.6 Combo rule — press-per-hit with a chain window (v0.4)

**One press plays ONE hit of the punch/kick string — never the whole
string.** (Before v0.4, one J press played the entire 4–5 frame combo
automatically.)

- **The rule:** press J (punch string) or K (kick string) once → one
  frame of the string plays and lands one hit. Press the SAME button
  again inside the window → the next hit in the string plays. A 3-hit
  string takes 3 presses; a 5-hit string (Ember's jab rush) takes 5.
- **The window:** `COMBO_WINDOW_MS = 300` (`main.js`, top-level
  constant, one place — the only number to change). The window opens
  the moment a hit's frame ends and lasts 300 ms — short on purpose,
  about two frames of the string, a small time after the current hit
  lands. It is a real clock (`game.time`): it lapses whether the
  fighter is standing, walking or ducking.
- **The window lapses → the chain drops.** The next press starts a
  fresh hit 1, never hit 2. Proof in-game: Ember jab hit 1 deals 4,
  hit 2 deals 5 — after a timeout the next hit deals 4 again.
- **The chain never passes the last frame.** After the string's final
  hit, no window opens at all; the next press starts a fresh chain.
- **Range still governs whether a hit CONNECTS.** The chain plays all
  its hits, but each hit still has to be in reach (v0.1 knockback/range
  rule, unchanged). Knockback is +22/hit and the min separation is
  56px, so from a standing start the 5th hit of Ember's jab rush whiffs
  (56 + 4×22 = 144px > 134px reach) — the hit plays, it just doesn't
  connect. In real play the attacker walks forward between hits; the
  verify script proves the full string lands (30 dmg) with D held and
  250 ms press spacing.
- **Mashing fast still only advances one hit per press.** A press that
  lands DURING a hit's frame is QUEUED (`comboQueue`, an array of
  `'punch'`/`'kick'`, capped at `COMBO_QUEUE_MAX = 3`) and chains the
  moment the hit ends — same button continues the chain, the other
  button starts a fresh chain of its own kind. There is no auto-play.
  The queue (not a single slot) matters because one hit plays out in
  ~150 ms (frame + 60 ms hitstop), faster than a player mashes — two
  presses can land inside one hit, and a single slot would collapse
  them into one and drop a hit. A press queued during the string's
  LAST hit starts a fresh hit 1 when the string ends.
- **Hitstop must not eat a chain press.** A hit freezes the scene for
  60 ms (`scene.hitstop`), and the scene update returns early during
  it — `readPlayerInput()` never runs and Pocket clears the one-frame
  key pulse at frame end. So during the freeze the scene still reads
  the input and queues the press on the attacker, exactly as the
  attack branch does. The CPU is NOT read during the freeze (the
  freeze freezes the CPU); only the human's chain press is remembered.
- **What drops the chain:** the window lapsing with no press; getting
  hit or blocking a hit (`takeHit` resets it); jumping; dashing;
  throwing a special or a finisher (`startAttack` resets it); a round
  ending. Pressing during hitstun/blockstun does nothing.
- **The CPU plays by the same rule.** Its combo presses go through
  `tryChainHit` and the same window — it does not bypass it. Its think
  interval (Normal ~0.11–0.18s between decisions) is inside the window,
  so it can chain when it decides to punch again; on Easy (react
  0.24s) it often lets the window lapse.
- **Specials and the finisher are UNCHANGED:** one press = one special
  (full animation, cooldown 2.2s); the finisher still needs the foe
  reeling within 0.7s of your last hit with `comboCount ≥ 1` (§4.7).
  `comboCount` accumulates across a chain's hits (it is only reset when
  a fresh chain starts or a special is thrown), so a 3-hit chain leaves
  `comboCount = 3` for the finisher check.
- **HUD (v0.5): NO on-screen prompt for the window.** The `CHAIN OPEN
  — press J/K again!` text was removed at the user's direction ("I
  don't need the indication of the combo in the hub" — hub = HUD).
  The mechanic is UNCHANGED (press-per-hit, 300 ms window, queue,
  hitstop handling) — you feel the timing, nothing tells you. The
  `FINISHER READY — L` indicator is a different indicator and STAYS.
- **State (Fighter):** `comboStep` = index of the next hit (0 = no
  chain), `comboKind` = `'punch' | 'kick'`, `comboWindowUntil` =
  game.time the window closes, `comboQueue` (queued chain presses,
  max `COMBO_QUEUE_MAX = 3`), `attackSingle` (this attack is one chain
  hit, not a full animation), `comboIsLast` (the hit just played was
  the string's last frame).
- **Tuning:** raise `COMBO_WINDOW_MS` and chains get forgiving, lower
  it and they get strict. The value is the user's call — 300 ms is the
  shipped value, chosen as "a small time within the next frame", not a
  generous buffer. `COMBO_QUEUE_MAX` (3) is the mash depth: raise it
  and faster mashing is honoured, lower it and extra mid-hit presses
  are dropped.

### 4.7 Specials and the finisher

- L alone → uppercut (anti-air). ↓+L → ground slam. →+L → blast /
  shuriken projectile. ←+L → cyclone kick / slash. Special cooldown
  2.2s (1.2s for a finisher).
- **Finisher:** land a punch/kick string, and while the foe is still
  reeling (foe `hurt`/`blockstun`, < 0.7s since your last hit,
  `comboCount ≥ 1`), press L — a special-combo finisher plays
  (Ember/Shadow Rush → Cyclone → Slam → Flurry, cycling in order via
  `finisherIdx`). HUD shows `FINISHER READY — L` when available.

### 4.8 CPU opponent

Difficulty (`DIFFS` in `main.js`):

| Level | react (s) | speed | cdMul | blunder | block |
|---|---|---|---|---|---|
| EASY | 0.24 | 0.82 | 1.6 | 0.25 | 0.25 |
| NORMAL | 0.14 | 1.0 | 1.0 | 0.08 | 0.45 |
| HARD | 0.08 | 1.12 | 0.7 | 0.0 | 0.65 |
| TRAINING | 99 | 0 | 99 | 1 | 0 (idle: stands still) |

CPU thinks every `react` seconds: walks/dashes in when far (> 150px),
punches/kicks/specials up close, picks a special by range (blast far,
ground slam or uppercut near, uppercut vs airborne foe), blocks
reactively when the player attacks in range (< 170px, probability
`block`, holds block 0.4–0.8s), crouch-blocks sometimes, dashes back
sometimes, and whiffs a decision with probability `blunder`. Edge
inputs (punch/kick/special/jump/dash) are re-asserted for exactly one
frame (`_cpuEdge`).

### 4.9 Stages

| Stage | File | Ground line | Note |
|---|---|---|---|
| Neon Dojo Rooftop (home) | `assets/stages/stage-dojo.jpg` | 0.80 × VH | New for this game: flat wooden rooftop, torii gate, lanterns, neon city. One clear ground line, no platforms. |
| Solar Foundry | `stage-solar.jpg` | 0.641 | From RANGER CLASH (painted top 338 + 8) |
| Neon District | `stage-neon.jpg` | 0.730 | From RANGER CLASH (painted top 386 + 8) |
| Void Engine | `stage-void.jpg` | 0.639 | From RANGER CLASH (painted top 337 + 8) |

Ranger stages' floating platforms are background only — the fight
happens on the main platform's flat top. Ground Y in pixels is
`Math.round(VH × ground)`. Grounds are the painted platform tops + 8px
in 540-space (Ranger's `PLAT_DROP` — see §2.8 GROUND RULE). v0.1–v0.4
had Neon 0.645 and Void 0.665, which floated/sank the fighters — fixed
in v0.5. Solar was already right (0.625 ≈ 338/540) and moved only the
8px to 0.641.

### 4.10 Tech

- Pocket 1.0.0 (`pocket.js`) + game-shipped VDom (`vdom.js`), same
  patterns as RANGER CLASH. `file://` forces the Canvas2D renderer
  (WebGL textures taint on `file://`); served over http(s) it uses
  WebGL. Same game either way.
- Render scale: `SCALE = 0.46`, `CELL = 512`, pivot (256, 478) — a
  fighter draws 235px tall on a 960×540 stage. APK bundle uses 256px
  cells at `SCALE = 0.92` (same on-screen size).
- Atlases are embedded as JS (`assets/ember-atlas.js`,
  `assets/kage-atlas.js`) so no fetch is needed on `file://`.
- Drawing: fighters render with `drawImage` (10-arg form). `drawTexture`
  only takes 4 args — a 10-arg `drawTexture` call silently draws the
  whole sheet off-screen (v0.1 bug, fixed).
- Fighters are NOT `scene.add()`ed (the scene would call `update(dt)`
  with no foe) — `FightScene.enter()` wires `fighter.game` /
  `fighter.scene` by hand, and sets `window.__FG` there too (the old
  scene's `exit()` clears it during `replace()`).
- Test hook: open `index.html?test=1` to jump straight into a fight
  (Ember vs Kage CPU, Normal, Dojo). The fight scene is exposed as
  `window.__FG` for automation.
- Audio: `beep()` via Pocket audio (hit/block/jump/KO blips). No music.

### 4.10 File map

```
fighting-game/
  index.html            menu/HUD CSS + script tags
  main.js               the whole game (menu, fighters, fight, CPU, HUD)
  pocket.js, vdom.js    engine + VDom (copied from RANGER CLASH)
  README.md             short player-facing doc
  FRAMEWORK.md          this file — the fallback log
  MECHAINCS.md          the mechanics framework (frame data, wake-up,
                        mix-ups, air, anti-air, zoning, character meta)
  ROSTER.md             the 42-fighter universe — source of truth
  assets/
    ember/ 01-simple-combos.png 02-special-combos.png 03-special-moves.png
           04-movement-defense.png 05-walk.png
    kage/  (same 5 sheets)
    ember-atlas.js, kage-atlas.js   JS-wrapped atlas JSONs
    stages/ stage-dojo.jpg stage-solar.jpg stage-neon.jpg stage-void.jpg
  apk/
    build_apk.sh        manual chain: javac -> d8 -> aapt2 link ->
                        zip classes.dex -> zipalign -> apksigner
    sync_apk_v05.py     syncs the game into apk/app/assets/emberkage
                        (256px cells, halved atlases, SCALE 0.92)
    app/                Android shell (MainActivity.java, manifest, res)
  verify/
    verify_v02.py       headless Playwright checks (v0.2; basis for v0.3)
    verify_v03.py       headless Playwright checks (v0.3)
    verify_v04.py       headless Playwright checks (v0.4: size + combo)
    verify_v05.py       headless Playwright checks (v0.5: ground + no CHAIN OPEN)
    verify_v06.py       headless Playwright checks (v0.6: frame fit + all combos)
    verify_v07.py       headless Playwright checks (v0.7: mechanics + roster + ladder)
    verify_gamepad.py   headless Playwright checks (v0.7.1: Xbox controller, mocked Gamepad API)
    verify_loadbar.py   headless Playwright checks (v0.7.1: startup loading screen, real progress + blocked asset)
    verify_meilin.py    headless Playwright checks (v0.7.2: Mei-Lin real — load bar 19, every bible move, parry, KO)
    verify_renji.py     headless Playwright checks (v0.7.3: Renji real — load bar 24, every bible move, parry, KO)
    verify_akira.py     headless Playwright checks (v0.7.4: Akira real — load bar 29, every bible move, parry, KO)
    verify_yuki.py      headless Playwright checks (v0.7.5: Yuki real — load bar 34, every bible move, parry, grabs, KO)
    magenta_check.py    composite frames onto magenta to check the FILL RULE
    *.png               screenshots from verification runs

fighting-game-spritesheet/
  solid_alpha.py        the FILL RULE (shared by all builders)
  build_walk.py         walk clean-grid (idle frame 1 + generated steps)
  fill_pinholes.py      post-pass: fills <60px holes ringed by solid body
  normalize_size.py     the SIZE RULE (v0.4): rescale every pose in its
                        cell to the idle body height; must run after any
                        clean rebuild
  plant_feet.py         the GROUND RULE (v0.5): shift every grounded pose
                        so its BODY bottom sits at cell y=478; must run
                        after normalize_size.py
  fit_frames.py         the FRAME FIT RULE (v0.6): drop bleed, fit-scale
                        wide poses about the pivot to [14,498], re-plant
                        feet, re-apply FILL; runs after plant_feet.py
  clean_foreign.py      v0.6 cleanup: Kage 02 R1C4 second head + Kage 03
                        dark band at the feet (column-aware clear)
  merge_atlas.py        rebuilds atlas JSONs from _frames.json + _walk_frames.json
  v2/                   Ember raw sheets + media-generation files
    clean/              Ember clean masters + ember-fighter-v2-atlas.json
    clean-v02-backup/   v0.2 clean sheets (pre-fill-rule)
    build_clean.py      Ember clean builder
  ninja/                Kage raw sheets + media-generation files
    clean/              Kage clean masters + kage-fighter-v1-atlas.json
    clean-v02-backup/   v0.2 clean sheets (pre-fill-rule)
    clean/build_clean_kage.py   Kage clean builder
```

---

## 5. Version history

- **v0.1 (Nov 12):** Game built. Kage clean-gridded (63 frames). Neon
  Dojo Rooftop stage + 3 Ranger alternates. Traditional rules (HP 100,
  best of 3, 99s). Verified headless: menus flow, punches 100→72, kicks
  →60, blast 10 HP, KO → round 2, Ember wins 2–0, rematch works, zero
  console errors. Bugs fixed during verification: wrong `drawTexture`
  call made fighters invisible; Ember's atlas has no `idle` (synthesized
  from the duck-row stand frame); fighters not `scene.add()`ed caused
  `takeHit` to throw on `this.game.time` so a fireball hit every frame
  until the foe died; `window.__FG` cleared by the old scene's `exit()`
  on REMATCH. APK v0.1 (`com.emberkage.game`, versionCode 1).
- **v0.2 (Nov 12):** NEW drawn 4-frame walk cycles for both fighters
  (upright, relaxed stride; Ember 67→71 frames, Kage 63→67; dash frames
  no longer used for walk). Touch ▼ button at (110, VH−50), centred
  under the ◀ ▶ pair (moved up to VH−108), wired to `input.down` like
  keyboard S. Crouch + block (BLK or hold-away) = low block; sweep vs
  crouch-block chips 1 HP/frame, no knockdown. Low/mid/high tags added
  to the code but NOT wired up (see §6.1). Verified headless: walk anim
  confirmed on the new frames, ▼ hold crouches, KO → round 2 → EMBER
  WINS 2–0 → rematch, zero console errors. APK v0.2 (versionCode 2).
- **v0.4 (Nov 13):** SIZE RULE (§2.7): every pose rescaled in its cell
  to the idle body height — 49 frames rescaled by
  `fighting-game-spritesheet/normalize_size.py` (Ember walk steps were
  +23% over idle, Kage sheet-03 specials were 53–73% of idle). Wide
  horizontal poses and deep-crouch duck frames left alone by design.
  COMBO RULE (§4.6): punch/kick strings are now press-per-hit with a
  300 ms chain window (`COMBO_WINDOW_MS` in `main.js`) — one press =
  one hit, press again inside the window to chain, wait past it and the
  chain drops to hit 1. Presses landing mid-hit are QUEUED
  (`comboQueue`, max `COMBO_QUEUE_MAX = 3`), not a single slot — one
  hit plays out in ~150 ms (frame + 60 ms hitstop), faster than a
  player mashes, so two presses can land inside one hit. Hitstop no
  longer eats a chain press (the scene reads input during the freeze).
  A press during the last hit starts a fresh hit 1. Range still
  governs connection: from a standing start Ember's 5th jab whiffs
  (knockback +22/hit, min separation 56px, reach 134px) — the verify
  script proves the full string lands (30 dmg) with D held. Verified
  headless (see §7). APK v0.4 (versionCode 4).
- **v0.5 (Nov 13):** GROUND RULE (§2.8): fighters were floating — the
  clean builders bottom-aligned cells by the LOWEST opaque pixel, but
  in several cells that pixel is a detached debris fragment, not a
  boot (Ember idle: body ends y=462, a 46×11px sliver sits at y=477, so
  the body floated 7.4 screen px). `plant_feet.py` shifts 29 frames so
  each GROUNDED pose's body bottom (largest component) sits at cell
  y=478; airborne frames (rush launches, shuriken leap, jump tuck)
  exempt by design. Stage grounds fixed to the painted platform tops
  + 8px (Ranger's measurement): Solar 0.641, Neon 0.730 (was 0.645 —
  fighters floated ~9px above the platform), Void 0.639 (was 0.665 —
  fighters were sunk ~22px into the slab); Dojo stays 0.80 (mid-deck).
  Ground shadow strengthened (0.35→0.45 alpha, w64→72) so it anchors
  the feet. CHAIN OPEN HUD prompt removed at the user's direction
  ("don't need the indication of the combo in the hub") — chain
  mechanic UNCHANGED (press-per-hit, 300 ms, queue, hitstop handling);
  FINISHER READY stays. Verified headless (see §7). APK v0.5
  (versionCode 5).
- **v0.6 (Nov 18):** FRAME FIT RULE (§2.9): every frame's full pose
  fits its 512 cell with ~14px margin. `fit_frames.py` dropped bleed
  and fit-scaled 13 Kage combo/special frames (0.945–0.949) whose FX
  ran off the cell edge — the v0.4 SIZE RULE growth had pushed slash
  arcs, cyclone rings and slam bursts past the edges, clipping the
  combos. Ember needed no scaling (1 bleed strip dropped). Two more
  artifacts found and fixed by the same audit (`clean_foreign.py`):
  Kage 02 R1C4 carried a SECOND Kage head-and-shoulders below the
  fighter's feet (top of the R2C4 pose — deleted), and Kage 03 had a
  straight near-black band at y471–475 in six cells (source background
  noise solidified by the v0.3 FILL RULE — cleared column-aware, feet
  re-planted +4–5px). Feet still planted at y=478, frame counts
  unchanged (Ember 71, Kage 67), combo mechanic UNCHANGED. Kage 03
  R4C1 still excluded (cropped at the waist — not recoverable, not
  resurrected). Verified headless (see §7). APK v0.6 (versionCode 6).
- **v0.3 (Nov 12):** Walk is now a variation of the idle stance (§2.4):
  frame 1 IS the idle cell (pixel-identical, verified 0 differing
  pixels), frames 2–4 are small idle-stance steps from newly generated
  strips (Ember facing right, Kage facing left, matching their idles).
  FILL RULE (§2.5): every sprite's body is fully solid — the old
  gray>22 / 18→55 key made dark clothing see-through (Kage walk opaque
  pixels 80,766 → 213,265; Ember walk 95,700 → 185,261); purple smoke
  stays wispy. Paste bug found and fixed: builders now use
  `alpha_composite`, not paste-with-mask (which squared semi-transparent
  alpha). FRAMEWORK.md created (this file). Verified headless (see §7).
  APK v0.3 (versionCode 3).

- **v0.7 (Dec 4):** MECHANICS POLISH PASS + FULL ROSTER GAME — browser
  only, no APK (user redirect). **Mechanics (MECHAINCS.md, new file):**
  frame data for every move (one table per fighter — Ember/Kage
  hand-tuned, stand-ins archetype-generated); 6f input buffer (fires
  during blockstun/recovery/hitstop, incl. reversals); 4f pre-jump; 2f
  landing recovery; hitstop scales with strength (light 8f / medium 10f /
  heavy 14f / special 12f); dash 11f, cancellable at 8f, backdash
  throw-invulnerable only. **Low/mid/high WIRED UP** (§6.1 — the v0.2 stub
  is gone); chip ONLY from specials/projectiles, never a KO. **Wake-up /
  okizeme:** soft 40f / hard 52f knockdowns, one delayed wake-up (+10f),
  quick rise on soft only (−8f), 3f wake-up invulnerability, meaties, safe
  jumps — and NO meterless invincible reversal exists (no meter yet; the
  DP is anti-air invulnerable only, −23/−17 on block). **Mix-ups:** sweep
  (low) / overhead (high, 20–22f) / throw (5f, tech window 8f,
  throw-invulnerable 5f after blockstun/wake-up). **Air:** jump-ins are
  overheads with depth-scaled advantage capped +8 block / +10 hit; Kage
  air kick is a true cross-up; Kage gets ONE air dash (4f/8f/4f), Ember
  gets none. **Anti-airs:** Ember DP (5f, AA invuln 1–14f, −23) + cr.HP
  (9f, +6/−4); Kage 6P slash (6f, upper-body invuln, 0/−4). **Zoning:**
  light blast = slow projectile + fast recovery (total 34f), heavy blast =
  fast projectile + more recovery (total 44f); fireball triangle holds;
  projectiles cancel each other. **Character meta:** Ember shoto HP 100,
  Kage rushdown HP 88 (damage ×0.85). **No new poses** — new moves reuse
  the closest existing frame (MECHAINCS.md §10); throw is flagged as
  needing a drawn frame later. Combo mechanic UNCHANGED (press-per-hit,
  300 ms, no CHAIN OPEN). **Full roster game:** 42 fighters (ROSTER.md),
  mode select (Arcade tournament ladder of 5 across the factions, or VS
  CPU single fight), faction-grouped select screen; Ember/Kage real
  sprites, the other 40 TEMPORARY canvas stand-ins (select screen says
  "SPRITE COMING" — never presented as finished art). **Late fixes found
  during verification (Dec 4, all in main.js unless noted):** frame
  semantics — a hit lands ON the stated startup frame and a move ends at
  total−1 (so the documented advantages hold exactly); invuln windows are
  0-based (DP "1–14f" = moveF 0–13); air attacks only connect near the
  ground (feet within 130 px — a jump kick started at the apex whiffs);
  chip flag added to every special (uppercut/cyclone/slam/blasts), not
  just projectiles; throws resolve ONLY in tryThrowHit — a throw used to
  also fall through tryMeleeHit, deal counter-hit damage, and skip the
  tech window; Kage's cross-up air kick bypasses the facing check (blocking
  still recomputed from the attacker's current side); air-dash cancel into
  an air attack is ENFORCED after frame 6 (startAirMove refuses earlier);
  getting hit mid-air cancels your air attack (takeHit clears airMove) —
  without it, Kage's 6P anti-air traded with the jump-in instead of
  beating it cleanly. Verified headless (see §7): **96 checks pass, 0
  console/page errors**. No APK.

- **v0.7.1 (Dec 4):** XBOX CONTROLLER SUPPORT + STARTUP LOAD BAR —
  browser only, no APK. **Controller (MECHAINCS.md §13):** standard
  Xbox mapping via the Gamepad API — D-pad / left stick (0.30 deadzone,
  D-pad wins) move/duck, A jump, X punch, Y kick, RB special (with
  directions: alone uppercut, ↓ slam, → blast, ← cyclone), LB dash
  (Kage: air dash), B throw, LT (analog, past ~35%) block hold, Start
  pause/resume. The pad feeds the SAME `p.input` fields as keyboard /
  touch (`Pad` in `main.js`, polled once per frame; action buttons are
  one-frame pressed edges from the previous frame's button state, so
  holding X never repeats a punch); the 6f input buffer, press-per-hit
  combos and all frame data apply to the pad exactly as to the keyboard.
  Right stick, RT and Back/View are deliberately unmapped. Menu and HUD
  show a plain status line ("🎮 Controller connected — <name>"); a
  disconnect falls back to keyboard/touch with nothing restarting.
  Player 1 only — no local 2-player versus. **Load bar:** the game now
  shows a startup loading screen (title, bar, percentage, current
  asset) tracking REAL progress — 14 files (10 sprite sheets + 4 stage
  images); the 40 canvas-drawn stand-ins are not loading assets and do
  not count. A failed file is retried once, then the game continues
  without it and names the missing file in plain words on the screen;
  the bar never hangs. At 100% there is a brief "Ready!" beat, then the
  menu opens automatically — no click needed (no music / no audio to
  unlock). Verified headless (see §7): `verify_gamepad.py` (mocked
  Gamepad API — no real controller was available headless) and
  `verify_loadbar.py` (delayed + blocked assets).

- **v0.7.2 (Dec 5):** MEI-LIN JOINS AS A REAL FIGHTER — the proof run for
  all 39 stand-in replacements, and the template for how the rest follow.
  Her 5 sheets (`assets/meilin/`, 68 frames, 20 animations) were drawn
  from her bible (`characters/meilin.md`) and clean-gridded with the
  proven pipeline (`fighting-game-spritesheet/meilin/build_meilin.py`).
  Two pipeline fixes landed with her and are now part of the runbook
  (§8): the fit box is **360px, not 460px** (her source cells are 352px,
  so the shared 460px box made her ~24% taller than Ember/Kage on
  screen), and a post-pass **Stage F2 `clean_foreign_cells`** erases
  foreign fragments by minimum pixel distance (> 5px from the main
  component — her packed source rows/columns bleed adjacent poses into
  every cell, and the fragments are connected to the main component in
  the source mask, so no grouping-time rule can remove them; 137
  fragments erased). **Engine (MEILIN_MOVES, MECHAINCS.md §1.3):**
  rushdown, HP 88, walk 215, dmg ×0.85, 3–5f normals, chip on blocked
  cuts, no projectile, no air dash, cross-up air kick. Her four special
  slots map onto her bible's S1–S4 (rekka rush strikes / Chi Sao parry /
  Kop Cham command grab / Lau Cham scoop) — the parry is a NEW engine
  kind, 'parry', resolved in `tryMeleeHit` (12f catch window, high/mid
  only, attacker stunned 30f, no damage; never vs lows/throws/
  projectiles). Load bar now counts **19 assets** (15 sheets + 4
  stages). Fixed en route: `spriteStyle()` built the select-screen
  sprite path from the roster key, which 404'd for 'mei-lin' (dir is
  `assets/meilin/`, no hyphen) — it now reads `FIGHTERS[k].dir`.
  Known deviations (recorded in the atlas `known_flaws`): B2 hit 2
  reuses 02-1-2 (02-2-2 was drawn with an empty hand — four fix attempts
  failed, the reuse is the honest engine-established solution); S3's
  reverse-grip flip is subtle in the drawn frames; S4 scoop/recovery are
  near-identical; the stand block is an overhead X, not the bible's
  tan+bong roof; the throw uses a chain-punch grab pose (needs a drawn
  throw frame later, MECHAINCS.md §10). Verified headless (see §7):
  `verify_meilin.py` — **49 passed, 0 failed, 0 console/page errors**
  (load bar 19/19, 3 real sprites, every bible move A1–A4/B1–B4/S1–S4
  run and asserted, parry catch, fight to KO as Mei-Lin, magenta +
  ground checks). The v0.7 regression suite was re-run with its stale
  expectations updated (3 real / 39 coming; the stand-in fight now
  uses Renji) and passes 96/96 — which also caught and fixed a test-only
  flake in the v0.7 cross-up check: the 10ms setInterval pin throttled
  in headless and let p1 walk past p2 (holding right then correctly
  blocked), and the 40px jump start put p2 only 1-2px past p1 at the
  connect frame — the pin now runs on requestAnimationFrame and p2
  starts 30px left of p1, so the cross-up lands 5/5 deterministically.
  No game code changed for that fix; the mechanic was already correct.

- **v0.7.3 (Dec 5):** RENJI JOINS AS A REAL FIGHTER — the second real
  fighter after Mei-Lin, following her proof run exactly. His 5 sheets
  (`assets/renji/`, 68 frames, 20 animations, idle robust height 354px
  vs Ember 368 / Kage 358 / Mei-Lin 334) were drawn from his bible
  (`characters/renji-mori.md`) and clean-gridded with the proven
  pipeline (`fighting-game-spritesheet/renji/build_renji.py`). One new
  pipeline fix landed with him and is now part of the runbook (§8): the
  **horizontal split** for a component wider than 1.45× the nominal cell
  width splits at the darkest vertical column in the RIGHT half of the
  bbox — the middle-third window cut sheet 03's thrust blade in half
  (blade tip ~1022, noto body ~1078, gap ~1045). **Engine
  (RENJI_MOVES, MECHAINCS.md §1.4):** shoto, HP 100, walk 175, dmg
  ×1.00, 4–6f draw cuts (+3 hit / −1 block), sweep 10f −12 hard KD,
  overhead 20f reactable, Kiriage DP 6f AA invuln 1–12f −20 block, NO
  projectile anywhere. His four special slots map onto his bible's
  S1–S4 (Nukitsuke rekka rush / Ukenagashi parry / Kiriage scoop /
  Oikakegiri thrust light+heavy) — the parry reuses the 'parry' kind
  from v0.7.2, no new engine kind. **S1/S4 decision:** the blast slots
  take the S4 thrust pair (the only two-form special) and the slam slot
  takes S1 in its single ↓+L form, per the bible's explicit "→+L is the
  advancing Oikakegiri thrust, not a blast" — S1 has one form in-game,
  recorded in MECHAINCS.md §1.4. Load bar now counts **24 assets**
  (20 sheets + 4 stages). Known deviations (recorded in the atlas
  `known_flaws`): B1 finisher reads as the noto end pose and B3 as a
  two-handed thrust (a v2 fix put the thrusts in but broke two other
  cells, so v1 ships); S3 rises on one leg; the dash forward reads as a
  run, not the suri-ashi glide; S2/S3-recovery/S4 blades are pale steel,
  not glowing cyan; the throw uses a Shohatto draw pose (needs a drawn
  throw frame later, MECHAINCS.md §10). Verified headless (see §7):
  `verify_renji.py` — **50 passed, 0 failed, 0 console/page errors**
  (load bar 24/24, 4 real sprites, every bible move A1–A4/B1–B4/S1–S4
  run and asserted, parry catch, fight to KO as Renji, magenta +
  ground checks). The v0.7 regression suite was re-run with its stale
  expectations updated (4 real / 38 coming; the stand-in fight now
  uses Akira) and passes 96/96. Test-only fix en route: the A1/A2 chain
  driver first used fixed 150ms sleeps, which miss the chain window
  once hitstop stretches a hit — it now polls `state==='idle'` and
  `comboWindowUntil > game.time` (the timed-press path); the first
  polling version read `G.time` (undefined — the scene has no `time`,
  only `game.time`), so the window never looked open. No game code
  changed for either fix; the chain mechanic was already correct, and
  the mash/queue path is proven by the KO section's real keyboard mash.

- **v0.7.4 (Dec 5):** AKIRA JOINS AS A REAL FIGHTER — the third real
  fighter after Mei-Lin and Renji, following their proof runs exactly.
  His 5 sheets (`assets/akira/`, 68 frames, 20 animations, idle robust
  height 351px vs Ember 368 / Kage 358 / Mei-Lin 334 / Renji 354) were
  drawn from his bible (`characters/akira-sato.md`) and clean-gridded
  with the proven pipeline
  (`fighting-game-spritesheet/akira/build_akira.py`). One new pipeline
  fix landed with him: **normalize_size never GROWs a wide horizontal
  pose** — if the trimmed width is > 1.15× the height, the pose is left
  alone (FRAMEWORK §2.7: wide poses are left alone by design); the
  first run grew five lunge poses 1.46–1.71× and they towered over the
  rest of the sheet. **Engine (AKIRA_MOVES, MECHAINCS.md §1.5):**
  brawler, HP 105, walk 170, dmg ×1.05, 5f jab class, gyaku zuki 6f
  +2 hit / −2 block, mawashi geri body 9f −4 block, ashi barai sweep
  10f −12 hard KD, overhead (mawashi zuki) 20f reactable, Tsukiage DP
  6f AA invuln 1–12f −20 block, NO projectile anywhere. His four
  special slots map onto his bible's S1–S4 (Gyaku Zuki Cannon rekka
  rush light+heavy / Soto Uke parry / Kumite Grab command grab /
  Tsukiage Cannon) — the parry reuses the 'parry' kind from v0.7.2,
  no new engine kind. **S1/S4 decision:** unlike Renji, where the
  blast slots took S4 and the slam took S1, here the blast slots take
  the S1 rekka pair (the only two-form special — light 12f/−8, heavy
  14f/−15) and the slam slot takes S3, the command grab; the uppercut
  slot takes S4, the DP — recorded in MECHAINCS.md §1.5. Load bar now
  counts **29 assets** (25 sheets + 4 stages). Known deviations
  (recorded in the atlas `known_flaws`): A4 sweep reads as a low lunge
  with a ground sweep effect, not a hooked sweep; A3 tsukiage is shot
  from behind with the arm raised vertically; S2 parry reads as
  open-hand blocks rather than a forearm soto uke; B2 shuto finisher
  reads as a straight gloved punch; B3 stomp reads as a rear-leg kick;
  one cell (02-3-2) shows the tattoo on the upper arm, not the back;
  S1 rekka frame 3 is shot from behind with the gi closed and the
  tattoo not visible; stand block frames are front-on, not side-on
  hanmi; the throw uses a Sanbon Zuki grab pose (needs a drawn throw
  frame later, MECHAINCS.md §10). Verified headless (see §7):
  `verify_akira.py` — **52 passed, 0 failed, 0 console/page errors**
  (load bar 29/29, 5 real sprites, every bible move A1–A4/B1–B4/S1–S4
  run and asserted, parry catch, fight to KO as Akira, magenta +
  ground checks). The v0.7 regression suite was re-run with its stale
  expectations updated (5 real / 37 coming; the stand-in fight now
  uses Yuki) and passes 96/96. Test-only fixes en route: the S4 DP
  check first snapshotted HP at 60ms, before the first active frame
  (frame 7, ~117ms) — it now snapshots at 250ms; the S3 grab check
  first placed p2 at distance 100, outside the grab's 85 reach — it
  now pulls p2 to distance 70. No game code changed for either fix;
  the DP and the grab both hit correctly once the driver gave them a
  real chance.

- **v0.7.5 (Dec 5):** YUKI JOINS AS A REAL FIGHTER — the fourth real
  fighter after Mei-Lin, Renji and Akira, following their proof runs
  exactly. Her 5 sheets (`assets/yuki/`, 68 frames, 20 animations,
  idle robust height 346px vs Ember 368 / Kage 358 / Mei-Lin 334 /
  Renji 354 / Akira 351) were drawn from her bible
  (`characters/yuki-tanaka.md`) and clean-gridded with the proven
  pipeline (`fighting-game-spritesheet/yuki/build_yuki.py`). Two new
  pipeline notes landed with her: **BAND_PAD 120px** (her source rows
  are spaced ~80px apart and sheet 03's R3C2 raised tonfa pokes ~74px
  above its row band) and **vertical split cuts at the FIRST row ≤ thr**
  (top-down), because sheet 03's R3C2 raised tonfa genuinely touches
  R2C2's feet and bridges the row boundary as a thin vertical bar — the
  last-dark-row cut would sever it mid-shaft. `is_fx` returns False
  everywhere for her: her white kimono is as bright as the parry
  shimmer, so any brightness threshold that excludes the shimmer also
  excludes the kimono. Two manual clean-grid fixes (re-apply after any
  rebuild — the builder does not do them): the stray tonfa bar below
  03-2-2's feet and the floating shoe above 02-2-1's tonfa, both
  attached fragments F2 cannot remove. **Engine (YUKI_MOVES,
  MECHAINCS.md §1.6):** grappler, HP 115, walk 145, dmg ×1.15, 6f jab
  class, tonfa strikes 6–8f +2 hit / −2 block, de-ashi-barai sweep 10f
  −12 hard KD, overhead (gyakute-mochi thrust) 20f reactable, command
  grabs 5f / 85px / 14 dmg / hard KD, NO projectile anywhere. Her four
  special slots map onto her bible's S1–S4 — but the blast pair is
  SPLIT (light = advancing irimi step into kotegaeshi rush strike,
  heavy = S1 Kotegaeshi command grab), because the task requires →+L
  to be the rush AND both grabs testable with only five special inputs;
  recorded in MECHAINCS.md §1.6. **S4 DP translation:** the bible
  itself calls the DP role a game translation of a real throw — the DP
  slot is a strike in this engine and `tryThrowHit` cannot hit airborne
  foes, so S4 Koshinage is wired as the DP strike (AA invuln 1–10f vs
  AIRBORNE ONLY, −20 block), reported plainly as the translation, not
  as a grab. **A-string throws are REAL grabs:** A1 hit 4 (iriminage)
  and A2 hit 4 (shihonage) are kind-'throw' chain hits resolving through
  the engine's existing `tryThrowHit` (the player must hold D between
  hits — knockback pushes the foe out of 85px grab range). **B-string
  finisher throws are strikes (anomaly, flagged in §1.6 — FIXED in
  v0.7.6, see below):** the engine's finisher path was strike-based for
  every fighter, so the throw depictions in B1–B4 resolved as finisher
  strikes — flagged explicitly, not presented as grabs. Known deviations (recorded in the atlas
  `known_flaws`): sheet 01's 01-2-4 shihonage finisher shows an empty
  fist on the overhead arm (tonfa not visible); 01-4-4 furi-uchi's
  ~180° weapon flip does not read (both tonfa sit along the forearms —
  the bible's no-body-rotation ban is respected); sheet 02's 02-3-1
  tokushu tonfa is drawn curved like a hook, not straight; 02-3-2's
  handle hook does not read clearly; 02-1-4/02-2-1 and 02-4-1 are
  front-on, not side-on hanmi; sheet 03's kimono has dark navy trim
  the other sheets lack; 03-4-2's hip load reads as a wide-stance lean;
  sheet 04's stand block and hurt frames are front-on and the landing
  is a standing recovery, not a crouch. Two honest reuses (same
  technique, weapon in hand): B3 hit 4 reuses 01-1-4 (iriminage) and
  B4 hit 2 reuses 01-1-1 (irimi step-in); the drawn 02-3-4 and 02-4-2
  cells exist but are unreferenced. Load bar now counts **34 assets**
  (30 sheets + 4 stages). Verified headless (see §7):
  `verify_yuki.py` — **55 passed, 0 failed, 0 console/page errors**
  (load bar 34/34, 6 real sprites, every bible move A1–A4/B1–B4/S1–S4
  run and asserted, S1/S3 grabs, S2 parry catch, S4 anti-air vs a
  jumping opponent, A1/A2 chain throws with D held, fight to KO as
  Yuki, magenta + ground checks). The v0.7 regression suite was re-run
  with its stale expectations updated (6 real / 36 coming; the
  stand-in fight now uses Daichi) and passes 96/96.

- **v0.7.6 (Dec 5):** ENGINE FIX — Yuki's B-string finisher throws are
  REAL GRABS (user's pick over a bible rewrite). The finisher path
  (`startAttack` in `main.js`) was strike-based for every fighter, so
  her B1 hits 2–4, B2 hit 4, B3 hits 3–4 — and B4 hit 3, which the
  v0.7.5 flag missed — played throw animations but resolved as finisher
  strikes. The atlas now carries a per-frame `kinds` array parallel to
  `damage` ("" = strike, "throw" = grab) and an optional per-frame
  `hitstun` array, passed through by `buildAnims`; a throw frame calls
  `tryThrowHit` EVERY tick while displayed (85px reach + 10, 8f tech
  window, hard KD, no damage on whiff), and steps the attacker to the
  85px grab-range edge by the frame's final tick — at least dash speed
  (430 px/s), faster when the gap needs it, never faster than 1.5× dash,
  never past the edge (a flat dash speed is 1.3px short on B2's throw
  frame: two 45px strike pushes put the foe at 168px, 73px to close in
  160ms, dash covers 71.7px). B2's hit-3 strike hitstun is tuned 20f →
  10f in the atlas so the stun ends inside the hit-4 throw frame. Only
  Yuki's B-strings carry kinds — every other fighter's finishers have
  no kinds entry and behave exactly as before; no bible changed, and
  the consistency rule (§2.11) is untouched. `build_yuki.py` emits the
  kinds/hitstun data so rebuilds preserve it. Known interaction (not a
  bug): B1/B2/B3 open with a 0-damage frame while the defender has
  recovered from the jab's hitstun, so a defender mashing throw there
  throws the attacker and cancels the finisher (the finisher move is
  only strike-wins after moveF 8); B4 opens with a damaging strike and
  has no such gap. Verified headless (see §7): `verify_yuki.py` —
  **64 passed, 0 failed, 0 console/page errors** (the 55 v0.7.5 checks
  plus 9 new: B kinds/hitstun data, no kinds on any other fighter's
  atlas, B1–B4 real grabs with atlas-computed HP, B2 tech, B1 whiff).
  Full regression green: v0.7 96/96, Mei-Lin 49/49, Renji 50/50, Akira
  52/52, gamepad 28/28, loadbar 12/12, Yuki 64/64 — 351 checks, 0
  console/page errors. Two detours on the way: the first v0.7 run
  failed its 2 cross-up checks (a documented headless frame-pacing
  flake, v0.7.2 — the same failure did not reproduce in 3 isolated
  runs on pristine v0.7.5 code nor 3 on the fixed code, and the full
  suite passed 96/96 on re-run); the older per-fighter scripts and
  the loadbar script carried frozen roster counts from their join
  versions (Mei-Lin 19 assets, Renji 24, Akira 29, loadbar 14) and
  were updated to the current 34 assets / 6 real / 36 coming — test
  maintenance, same as the v0.7.5 precedent, not a weakening (the
  checks still assert exact counts). Pushed live to GitHub Pages. The
  rendering run resumes with Daichi Ito (#12).

- **v0.7.7 (Dec 5):** ENGINE FIX — a dmg <= 0 hit is a NON-HIT
  (user's pick over a bible rewrite). Daichi A2 Yorikiri hit 1 is the
  mawashi grip — "takes the grip, no hit yet" (bible §A2) — but
  `takeHit` floored damage at `Math.max(1, ...)`, so a connecting
  0-damage chain hit still dealt 1 HP, applied hitstun, and incremented
  the attacker's `comboCount` (proven headless on v0.7.6 code: foe
  88 → 87 HP, `comboCount` → 1). `takeHit` now returns false before any
  damage, stun, pushback, combo count, or chain reset when
  `move.dmg <= 0`; the chain still continues past the link (the combo
  window opens at the end of the move exactly as after any hit). Affects
  zero existing moves — the only dmg:0 move is the parry kind, which
  never reaches `takeHit`, and finisher 0-damage frames are already
  skipped by the finisher path. No bible changed, and the consistency
  rule (§2.11) is untouched. Verified headless (see §7):
  `verify_dmg0.py` — **19 passed, 0 failed, 0 console/page errors**
  (HP/stun/pushback/comboCount unchanged, defender's chain kept, no
  blockstun or chip on block, chain continues to jab2 for real damage,
  control with dmg restored deals 4 HP + stun + pushback + comboCount
  1). Full regression green: v0.7 96/96, Mei-Lin 49/49, Renji 50/50,
  Akira 52/52, gamepad 28/28, loadbar 12/12, Yuki 64/64 — 351 checks,
  0 console/page errors. One detour: the first Mei-Lin run failed a
  single check (48/49); the failing check did not reproduce in two
  isolated re-runs (49/49 twice) — a transient headless frame-pacing
  flake of the documented v0.7.6 class, not a regression. Pushed live
  to GitHub Pages. The rendering run resumes with Daichi Ito (#12),
  pipeline step 2 (draw sheet 01 — step 1 bible check already done).

- **v0.7.8 (Dec 5):** DAICHI JOINS AS A REAL FIGHTER — the fifth real
  fighter after Mei-Lin, Renji, Akira and Yuki. His 5 sheets
  (`assets/daichi/`, 68 frames, 20 animations, idle robust height
  340px at the 460px fit box — the SIZE RULE matters most for him,
  mass never shrinks between frames) were drawn from his bible
  (`characters/daichi-ito.md`) and clean-gridded with the proven
  pipeline (`fighting-game-spritesheet/daichi/build_daichi.py`). Two
  pipeline notes landed with him and are now part of the runbook
  (§8): the fit box is **460px, NOT 360px** (his poses are ~420–460px
  wide; the 360px box would cap width at 360 and shrink his robust
  height ~30% shorter than Ember) and BAND_PAD is 120px (sheet 03
  R2C2 parry flash streaks bridge the row boundary); a post-F2 audit
  fixed 5 fragments that touched the main component (see
  `fix_daichi_fragments.py`) and kept the 1251px dust blob in 03-3-3
  as a legitimate throw-impact dust puff. **Engine (DAICHI_MOVES,
  MECHAINCS.md §1.7):** grappler/tank, HP 120, walk 140, dmg ×1.15,
  6f jab class, command grabs 5f startup, 85px range, 14 dmg, hard KD,
  tech window 8f, NO projectile anywhere (his →+L is the advancing
  tachiai charge into oshidashi, 12f startup, −8 block, soft KD — the
  grappler/brawler rule). His four special slots map onto his bible's
  S1–S4 (Oshidashi rekka rush light+heavy / Hatakikomi parry /
  Uwatenage command grab / Koshinage DP strike — the DP is a strike
  in this engine because the bible itself calls the DP role a game
  translation of a real throw and `tryThrowHit` cannot hit airborne
  foes). A2 hit 1 (yorikiri grip) is dmg 0 — the v0.7.7 non-hit rule.
  B-string finisher throws are REAL grabs (per-frame kinds, v0.7.6):
  B2's hit-2 strike hitstun is tuned 20f → 10f in the atlas (the
  Yuki-B2 pattern) and B4's hit-1 strike hitstun likewise, so the
  stun ends inside the throw frame. **Anomaly found in his build and
  fixed by v0.7.9 (see below):** B1 Tachiai's 4th strike whiffed
  (28 HP observed, 42 atlas-computed) because each strike's 45px
  pushback put the foe at 213px against a 174px finisher reach.
  `verify_daichi.py` asserted the honest 42 and failed on it — the
  failure was the anomaly, not a weakened test. Load bar now counts
  **39 assets** (35 sheets + 4 stages). Known deviations (recorded in
  the atlas `known_flaws`): the throw uses an open-hands reach pose
  (needs a drawn throw frame later, MECHAINCS.md §10); A3's animation
  is entirely unplayed, as with Akira's A3. Verified headless (see
  §7): `verify_daichi.py` — **79 passed, 0 failed, 0 console/page
  errors** (load bar 39/39, 7 real sprites, every bible move A1–A4 /
  B1–B4 / S1–S4 run and asserted, grip non-hit, B-finisher grabs,
  parry catch, fight to KO as Daichi, magenta + ground checks) — after
  the v0.7.9 fix below; before it the suite ran 78/79 with B1 the
  single failure.

- **v0.7.9 (Dec 5):** ENGINE FIX — finisher STRIKE frames step in
  like throw frames (user's pick over accepting 28 HP). Daichi B1
  Tachiai is all strikes (atlas [8, 6, 10, 12]) and its 4th strike
  whiffed: each strike's 45px pushback put the foe at 123, 168, 213,
  but a finisher strike only reaches 140 + 34 = 174px, so B1 dealt 28
  HP, not the atlas-computed 42 (the v0.7.8 anomaly, MECHANICS.md
  §1.7). The fix (`main.js`, finisher branch): a strike frame is spent
  only when the attempt connects (`tryMeleeHit` returns true); on a
  miss it retries on the next tick while the frame is displayed, and
  if the miss is range AND the foe is farther than at finisher start
  (pushback earned inside this finisher), the attacker steps toward
  the foe with the throw frame's speed rules (at least dash 430 px/s,
  at most 1.5× dash, never past the finisher-start distance, never
  through the foe, never toward a downed/KO'd foe). A genuine whiff
  (foe far at finisher start) never steps and stays a whiff; every
  other finisher's strikes already connect on the first tick, before
  any step, so they behave exactly as before. No bible changed, no
  pushback/reach constant changed. The finisher-start distance is
  captured on the first finisher tick and reset in `startAttack`, so
  every finisher re-captures it. Verified headless (see §7):
  `verify_daichi.py` — **79 passed, 0 failed** (B1 lands the full 42
  HP with no knockdown, B1 whiff still 0 HP). Full regression green:
  v0.7 96/96, Mei-Lin 49/49, Renji 50/50, Akira 52/52, gamepad 28/28,
  loadbar 12/12, Yuki 64/64, Daichi 79/79, `verify_dmg0.py` 19/19 —
  **450 checks, 0 console/page errors**. Test maintenance in this
  pass (same as the v0.7.6 precedent — the game was right, the
  scripts were stale): the six older suites still expected Daichi's
  pre-join counts, so their load-bar (34 → 39 assets, 35 sheets + 4
  stages), roster (6 → 7 REAL SPRITES, 36 → 35 SPRITE COMING) and
  stand-in-pick expectations were updated — the first full run after
  the fix showed 22 such failures and zero engine failures, and the
  v0.7 suite's stand-in fight pick moved Daichi → Sora (13th card,
  faction 1 6th card, nth=12; Daichi is real since v0.7.8). Pushed
  live to GitHub Pages. The rendering run resumes with Sora Hayashi
  (#13).

- **v0.7.10 (Dec 5):** SORA HAYASHI JOINS AS A REAL FIGHTER — the
  sixth Mei-Lin-pipeline fighter (eighth real sprite overall, after
  Ember, Kage, Mei-Lin, Renji, Akira, Yuki and Daichi). Her 5 sheets
  (`assets/sora/`, 68 frames, 20 animations, idle robust height
  352px at the **360px** fit box — she is narrow enough that the
  Mei-Lin box fits; the 460px Daichi box would make her ~24% taller
  than Ember/Kage) were drawn from her bible
  (`characters/sora-hayashi.md`) and clean-gridded with the proven
  pipeline (`fighting-game-spritesheet/sora/build_sora.py`, BAND_PAD
  120px). **Anomaly found in her build and fixed, not pushed past:**
  sheet 03's R4C3 (S4 Rising Fang recovery) was a HEADLESS TORSO —
  the two tall front-on poses in column 3 overlapped and merged into
  one connected component, so the vertical split cut head+arms into
  the R3C3 cell and torso+legs into R4C3. `fix_sora_fragments.py`
  stitches the halves back together at the true join and fit-scales
  about the pivot (fit scale 0.872); the R3C3 cell is left as-is,
  unreferenced by every animation. **Engine (SORA_MOVES,
  MECHANICS.md §1.8):** rushdown, Ninjutsu / twin kunai, HP 88,
  walk 215, dmg ×0.85, 3f jab class, one air dash per jump, TRUE
  cross-up air kick (shared with Kage only), NO projectile anywhere
  (her →+L is the advancing Twin Fang double thrust, 12f startup,
  −8 block, soft KD — the grappler/brawler rule). Her four special
  slots map onto her bible's S1–S4 (Twin Fang rekka rush light+heavy
  / Smoke Veil evade / Ring Drag command grab / Rising Fang DP
  strike — the DP is a rising thrust with feet planted, NOT a dragon
  punch, AA invuln 1–10f, −17 or worse on block). **New engine kind
  'evade' (Mei-Lin v0.7.2 'parry' precedent):** S2 Smoke Veil is
  NOT a parry — the bible says so explicitly — so the cyclone slot
  carries kind `'evade'` with `retreat: true`: she steps back during
  the 12f active window and melee hits whiff inside it (return
  false in `tryMeleeHit`, before `takeHit`); the evasion comes from
  the step-back distance, matching the bible's "harder to hit, but
  she is still there" (no invuln granted, dmg 0 → the v0.7.7
  non-hit rule also applies). A3/A4 are atlas-only, as with Akira's
  A3/A4; the A3 chain's knockdown-on-hit-3 is atlas-only too (kick4
  has no KD for Sora, the ↓+K sweep is the real hard KD). **Wiring
  caught by the first verify run:** `chainAnim()` and the
  `trySpecial` finisher branch both key on the fighter and had no
  Sora case — her chains played move data with no sprite animation
  and L while the foe reeled fell through to the stand-in cyclone
  path (Smoke Veil). Fixed in the game, not the test (twin_thrust /
  hook_pull chains; raven_flow / feather_exchange / crow_cross /
  hood_turn finishers); her air dash goes through `startAirDash()`,
  not `tryDash()` (ground dash only) — the test called the wrong
  one. The mode-select help now says "Kage and Sora only" for the
  air dash. Load bar now counts **44 assets** (40 sheets + 4
  stages). Known deviations (recorded in the atlas `known_flaws`):
  the throw uses the S3 ring-drag reach pose (needs a drawn throw
  frame later, as with Daichi); 03-4-3 reads ~13% smaller than its
  neighbours for one 140ms frame (the stitch). Verified headless
  (see §7): `verify_sora.py` — **70 passed, 0 failed, 0 console/page
  errors** (load bar 44/44, 8 real sprites, every bible move A1–A4 /
  B1–B4 / S1–S4 run and asserted, B finishers land the full atlas HP
  16/22/26/26 via the v0.7.9 step-in, evade whiff + step-back 64→112px
  + no damage + post-window jab connects, air dash once per jump,
  fight to KO as Sora, magenta + ground checks) — the first run was
  59/70 with the 11 wiring failures above, all fixed honestly in the
  game. Full regression green: v0.7 96/96, Mei-Lin 49/49, Renji
  50/50, Akira 52/52, Yuki 64/64, Daichi 80/80, gamepad 28/28,
  loadbar 12/12, dmg0 19/19, Sora 70/70 — **520 checks, 0
  console/page errors**. One flake to note honestly: in the
  regression pass `verify_loadbar.py` failed a single mid-load
  sampling check (11/12) and passed 12/12 on an immediate re-run
  with identical code — a timing race in the test's mid-load sample,
  not a game defect. Test maintenance in this pass (same as the
  v0.7.6 precedent): the five older suites still expected Sora's
  pre-join counts, so their load-bar (39 → 44 assets, 40 sheets + 4
  stages), roster (7 → 8 REAL SPRITES, 35 → 34 SPRITE COMING) and
  stand-in-pick expectations were updated, and the v0.7 suite's
  stand-in fight pick moved Sora → Kenji Watanabe (faction 1 7th
  card, nth=13; Sora is real since v0.7.10). Pushed live to GitHub
  Pages (commit 0083eee; index.html, main.js, her atlas and all 5
  sheets return 200).
- **v0.7.11 (Dec 5):** KENJI "WIRE" WATANABE JOINS AS A REAL FIGHTER —
  the seventh Mei-Lin-pipeline fighter (ninth real sprite overall,
  after Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi and Sora).
  His 5 sheets (`assets/kenji/`, 68 frames, 20 animations, idle
  robust height 348px at the **360px** fit box — the Mei-Lin box;
  the 460px Daichi box would make him ~24% taller than Ember/Kage)
  were drawn from his bible (`characters/kenji-watanabe.md`) and
  clean-gridded with the proven pipeline
  (`fighting-game-spritesheet/kenji/build_kenji.py`, BAND_PAD 120px,
  `is_fx` excludes near-white so the silver chain links / white dart
  flashes never inflate the body measurement). **Anomalies found in
  his build and fixed, not pushed past:** sheet 04 v1/v2 drew only 4
  rows (dash-back row missing, dash-forward as a run) — v3 is the
  tall portrait sheet (992×2480, 5 rows) with the dash-forward as
  short walking steps and the dash-back as long gliding steps; the
  vertical split cuts at the FIRST row that STARTS a sustained dark
  run so the row-3 figures' feet survive the 960 boundary; the
  sheet-04 row-5 blob splits at a hard-coded x=555 after both the
  nominal and middle-third cuts severed a head; post-F2 audit found
  the 01 row-3 severed legs (the y~786 split cut the row-2 figures'
  lower legs, which dangled into row 3 touching the row-3 heads by a
  pixel) — erased by rectangle, heads spared — plus the 04-5-2
  dash-back frame REBUILT from source (a split piece had caught half
  of C1's head), 04-5-3 rescaled back to full height, and the S4
  overhead chains pasted above the raised hands (the split had
  severed them at y~920); see `fix_kenji_fragments.py` (idempotent
  for the rebuild/rescale/pastes, and the atlas notes append only
  when missing). **Engine (KENJI_MOVES, MECHANICS.md §1.9):** zoner,
  Chain whip / rope dart, HP 90, walk 165, dmg ×0.90, chain strikes
  +2 hit / −2 block, dash forward the shortest in the game (one short
  step) and dash back the longest (one long gliding step), NO
  projectile anywhere (his →+L is the advancing Nine Sections rekka,
  12f light / 14f heavy, −8 / −10 block, soft KD — the
  grappler/brawler rule). His four special slots map onto his bible's
  S1–S4 (Nine Sections rekka rush light+heavy / Coil Guard parry /
  Long Drag command grab / Rising Dart DP strike — the DP is a rising
  dart strike with feet planted, NOT a dragon punch, AA invuln 1–12f,
  −20 or worse on block). **ENGINE FIX (v0.7.11):** `tryThrowHit`
  hard-coded `KNOCKDOWN_HARD_F` for every throw, so S3 Long Drag's
  bible SOFT knockdown was unreachable — it now reads
  `move.knockdown` ('soft' → `KNOCKDOWN_SOFT_F`, else hard) and
  grants the same quick-rise (−8f on hold-up) the melee path already
  gave soft KDs. Every existing throw declares knockdown 'hard', so
  no existing throw changes behaviour — only Kenji's S3 lands soft.
  S2 Coil Guard reuses the Mei-Lin v0.7.2 'parry' kind (no new engine
  kind): 8–12f catch window, high/mid only, never a projectile
  reflect. A2 hit 1 (wrap arm) is dmg 0 — the v0.7.7 non-hit rule.
  A3/A4 are atlas-only, as with Sora/Akira; the A3 chain's
  knockdown-on-hit-3 is atlas-only too (kick4 has no KD for Kenji,
  the ↓+K sweep is the real hard KD). **Wiring caught by the first
  verify run:** two TEST bugs, no game bug — the A4 check asserted
  the wrong atlas name (`special_combo_4` for a simple-combo anim)
  and the parry check read `p1.anim` after the catch had cleared it
  (the catch itself was proven: attacker stunned 30f, Kenji took no
  damage). Fixed in the test (assert `simple_combo_4_kenji_figure_eight`;
  read the anim before the catch). Load bar now counts **49 assets**
  (45 sheets + 4 stages). Known deviations (recorded in the atlas
  `known_flaws`): the throw uses the S3 long-drag reach pose (needs a
  drawn throw frame later, as with Daichi/Sora); the R5C2 dash-back
  loop reads as a ~320deg arc and R5C3's as a ~300deg arc (both cut at
  two strand points by the x=555 split); the S4 chain links read
  slightly smaller than the body (0.52–0.55 vs 0.716 scale — invisible
  at game scale on a 4px chain). Verified headless (see §7):
  `verify_kenji.py` — **89 passed, 0 failed, 0 console/page errors**
  (load bar 49/49, 9 real sprites, every bible move A1–A4 / B1–B4 /
  S1–S4 run and asserted, B finishers land the full atlas HP
  17/18/18/16 via the v0.7.9 step-in, parry catch + stun 30f + low
  NOT caught + post-window jab connects, wrap dmg-0 non-hit + chain
  continues, Long Drag connects at 190px / whiffs at 220px / soft-KD
  downF 39 vs the throw control's 51, fight to KO as Kenji, magenta
  + ground checks) — the first run was 87/89 with the 2 test bugs
  above, both fixed in the test. Full regression green: v0.7 96/96,
  Mei-Lin 49/49, Renji 50/50, Akira 52/52, Yuki 64/64, Daichi 80/80,
  gamepad 28/28, loadbar 12/12, dmg0 19/19, Sora 70/70, Kenji 89/89
  — **609 checks, 0 console/page errors**. (Daichi is 80 checks, not
  79 — the v0.7.11 brief's "79" was stale; the v0.7.10 entry's 80/80
  was right.) Test maintenance in this pass (same as the v0.7.6
  precedent): the eight older suites still expected Kenji's pre-join
  counts, so their load-bar (44 → 49 assets, 45 sheets + 4 stages),
  roster (8 → 9 REAL SPRITES, 34 → 33 SPRITE COMING) and
  stand-in-pick expectations were updated, and the v0.7 suite's
  stand-in fight pick moved Kenji → Min-jun "Wolf" Park (faction 2
  1st card, nth=14; Kenji is real since v0.7.11). Pushed live to
  GitHub Pages (commit 91f85d1; index.html, main.js, his atlas and all 5
  sheets return 200).
- **v0.7.22 (Dec 13):** TAKESHI "WALL" ONO JOINS AS A REAL
  FIGHTER — the eighteenth Mei-Lin-pipeline fighter
  (twentieth real sprite overall, after Ember, Kage, Mei-Lin,
  Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae,
  Soo-ah, Jae, Eun, Dong-hyuk, Rei, Kazuo and Mika). His 5
  sheets (`assets/takeshi/`, 68 frames, 20 animations, idle
  robust height 347px) were drawn from his bible
  (`characters/takeshi-ono.md`) and clean-gridded with
  `fighting-game-spritesheet/takeshi/build_takeshi.py`. Bible
  and roster #25 agree exactly (Soryu Corporation,
  ex-military, riot baton and staff, heavy armour vest, buzz
  cut, stands still, grappler/tank). NO new engine kind and
  NO engine change at all. **One weapon, honestly:** a long
  riot staff held TWO-HANDED in chudan grip, fixed length,
  both hands on it in every strike frame; the short belt
  baton is holstered gear, never drawn/thrown/used. The
  techniques are real (police baton arrest-and-control +
  Ryukyu kobujutsu/bojutsu: maede/nuki tsuki, yoko/jodan/
  gedan/ura uchi, furiage uchi, harai/soto/uchi uke). Game
  mapping picks the bible's **grappler row** over tank (HP
  115, walk 145, ×1.15, jab 6f, command throw 14/85); roster
  archetype tank → grappler to match. No §1.3 override
  needed: the grappler blast slot IS the advancing rush
  strike (12f/4f/20f, −8, soft KD), exactly S1 Bo Rekka's
  shape — NOT a projectile under any name (zero projectiles
  spawned, probed). K button is a short/low staff strike,
  never a kick; no cross-up, no air dash. Sheets on pure
  BLACK (facing right except the ura uchi back strikes
  01-4-3/02-4-3 turn the back to camera), border medians
  (0,0,0) — nothing keyed. **One uniform scale per sheet**
  anchored to a reference upright pose at 360px (01: 328,
  02: 325, 03: 368, 04: 308 — 02/04 raised so the thrust/
  dash crops fit the 512 cell at full body scale per the
  Extension Rule, 03 raised so the S4 staff tip fits with
  its ext rect; never shrink the body); `is_fx` excludes
  near-white flash/shimmer only (armour trim light blue =
  body). Stage-D SKIP = duck (04-1-1..1-3), S4
  (03-4-1..4-3), jump (04-3-1..3-3). Stage D rescaled 0;
  stage E planted 1 (04-2-3 crouch block +9; airborne
  exceptions jump 04-3-2/3-3, body_bottom 476); stage F
  scaled 0, dropped 2 fragments, emitted **4 ext rects**
  (B1 thrust 02-1-4 {w:518,dx:-3}, B3 thrust 02-3-3
  {w:533,dx:-11}, S4 staff tip 03-4-2 {h:518,dy:-6}, dash
  spearhead 04-4-3 {w:527,dx:-8}; tight margins are exactly
  those 4 frames, neighbour overlap transparent asserted);
  F2 erased 45 foreign fragments. Sheet fixes by targeted
  edits: 03 S1-2 v1 thrust / v2 diagonal crops exceeded the
  512 cell at body scale — v3 compact side swing, hands
  apart; 05 walk staff angle horizontal → diagonal to match
  idle chudan. Known flaws (atlas `known_flaws`): A1-3/
  B1-2/B3-2 side strikes read thrust-like; A3 low poses
  similar; S1-2 hands close; duck 04-1-2/1-3 near-identical;
  dash-forward leans run-ish; jump takeoff reads guard;
  throw uses S3 reach pose. Moves (MECHANICS.md §1.20):
  grappler HP 115, walk 145, ×1.15, jab 6f, long reach
  125–155. Slot mapping: uppercut → S4 Furiage Uchi DP
  strike (feet PLANTED, AA invuln 1–10f vs airborne only,
  −23, soft KD, chip — NOT a dragon punch); cyclone → S2
  Harai Uke PARRY (kind 'parry', 8f/12f/26f, high/mid only,
  never a reflect); slam → S3 Arm-Bar Takedown COMMAND GRAB
  (kind 'throw', 14f, dmg 14, reach 85, hard KD); blast
  pair → S1 Bo Rekka rush strikes light (12f/4f/20f, dmg
  12, −8) + heavy (14f/4f/26f, dmg 14, −10), soft KD, chip
  — not a projectile. **Dmg-0 uke block openers** in the
  atlas (A3-2, A4-1, A4-2, B2-1, B4-1), so B2/B4 finisher
  attIdx is [1,2,3]. B finishers ALL STRIKES — no `kinds`,
  no `knockdowns` (knockdowns still ride ONLY on Soo-ah's
  B2; ext now Soo-ah A1/S4 + Rei B3/S1 + Takeshi B1/B3/S4/
  dash, asserted across all 20 atlases). A3/A4 atlas-only;
  hit-3 bible knockdowns atlas-only, the ↓+K sweep (A3
  gedan nuki frame) is the real hard KD. One game-data fix
  from verify run 1: jab 1 hitstun 13 → 15 (+3 on hit) —
  at 13 the foe recovered before Takeshi did and the
  finisher window never opened; fixed in the game, not the
  test. Verified headless (`verify_takeshi.py`, 99 checks,
  0 errors): load bar 104/104, 20 REAL / 22 COMING, move
  data + advantages, knockdowns/ext additivity across all
  atlases, A1 26 / A2 28 HP, sweep/stepKick/crouch/overhead
  10/9/10/12, S4 14 grounded + 14 anti-air, S2 parry three
  ways (mid jab caught — attacker stunned, no damage,
  'parry' logged; low sweep connects; post-window jab
  connects), S1 light 14 + heavy 16 at 100px, foe down soft
  KD, whiff at 300px, zero projectiles spawned, S3 16 +
  whiff, blocked S1 chips 2 / blocked S4 chips 2 / chip
  never KOs at 2 HP, throw 16, air kick 10, E2 sweep hard
  vs S4 soft KD, E3 B1–B4 32/24/32/24 HP proven from the
  fight log (all kind 'special', attIdx [0,1,2,3]/[1,2,3],
  zero knockdown/tech/throw events, foe never down), E4 ext
  renderer math both facings + plain idle, F fight to KO +
  REMATCH, G zero magenta, walk frame 1 pixel-identical to
  idle, body-scale consistency (all A/B frames 0.86–1.07×
  idle, no exception; ext-frame bodies 0.91–0.93×).
  Test maintenance in this pass: the older suites' counts
  updated (99 → 104 assets, 100 sheets + 4 stages; 19 → 20
  REAL, 23 → 22 COMING), the v0.7 suite's stand-in pick
  moved Takeshi → Aiko "Null" Sato (faction 3 5th card,
  nth=25). Full regression green: v0.7 96, Mei-Lin 49,
  Renji 50, Akira 52, Yuki 64, Daichi 80, Sora 70, Kenji 89,
  Min-jun 76, Hana 80, Tae 84, Soo-ah 96, Jae 95, Eun 96,
  Dong-hyuk 98, Rei 99, Kazuo 98, Mika 98, Takeshi 99, dmg0
  19, gamepad 28, loadbar 12 — **1628 total, 0 console/page
  errors** (verify/regression_v0722.log), no flakes, no
  re-runs.
  Pushed live to GitHub Pages (commit a979fa1; index.html,
  main.js v0.7.22, his atlas and all 5 sheets return 200).
- **v0.7.21 (Dec 13):** MIKA "CIRCUIT" ITO JOINS AS A REAL
  FIGHTER — the seventeenth Mei-Lin-pipeline fighter
  (nineteenth real sprite overall, after Ember, Kage, Mei-Lin,
  Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae,
  Soo-ah, Jae, Eun, Dong-hyuk, Rei and Kazuo). Her 5 sheets
  (`assets/mika/`, 68 frames, 20 animations, idle robust
  height 354px) were drawn from her bible
  (`characters/mika-ito.md`) and clean-gridded with
  `fighting-game-spritesheet/mika/build_mika.py`. Bible and
  roster #24 agree exactly (Soryu Corporation, electric
  gloves, bodysuit with cables, shaved side of the head,
  sparks on her fists, rushdown). NO new engine kind and NO
  engine change at all. **No kicks, no projectile, honestly:**
  the boxing is real (1–6 numbering, slip/roll/parry defence,
  step-drag footwork); the electricity is the flagged GAME
  INVENTION — a spark burst on the connecting glove, active
  frames only, never a ranged shock/stun/aura, no extra
  hitstun. Her K button throws a low body punch (A2 Hook
  Line; ↓+K sweep = A2-3 rear hook to the body, →+K stepKick
  = A3-2 cross to the body; air K = cross-up jab). The
  bible's MECHANICS §1.3 OVERRIDE: the rushdown blast slot
  becomes the advancing Circuit Rekka step (12f/4f/20f, −8
  on block, soft KD — grappler/brawler rush-strike shape),
  NOT a projectile under any name (zero projectiles spawned,
  probed). Sheets on pure BLACK (facing right throughout),
  stage A keys only if the border median is bright (all five
  medians (0,0,0) — nothing keyed). **One uniform scale per
  sheet** anchored to a reference upright pose at 360px (01:
  391, 02: 385, 03: 491, 04: 393); `is_fx` excludes spark
  yellow only (white bodysuit panels / blue gloves are body).
  Stage-D SKIP = duck (04-1-1..1-3), S4 dip/active/recovery
  (03-4-1..4-3), jump (04-3-1..3-3). Stage D rescaled 0;
  stage E planted 0 (airborne exceptions jump 04-3-2/3-3,
  body_bottom 476); stage F scaled 0, dropped 0 fragments,
  emitted **0 ext rects** (every frame fits [14,498];
  tightest margin 24px, S1 spark frame 03-1-2); F2 erased 22
  foreign fragments. Sheet fixes by targeted edits: 02/03 v1
  full-length leggings vs 01/04/05 shorts — shorts + shin
  guards; 02 B2 row v1 split the roll/uppercut and dropped
  the cross — redrawn jab / roll+uppercut / body hook /
  cross; 01 stray hip spark removed, A1-3 uppercut fist
  raised, shin guards added; 03 S1-3 bare-looking hand — a
  boxing glove; 05 shin guards added. Known flaws (atlas
  `known_flaws`): hooks read straighter than drawn intent in
  several frames (01-1-4, 01-2-1/2-2, 02-1-3, 02-3-4,
  02-4-4); A1-1/A1-4 lost their spark in the shin-guard
  edit; build more muscular on 02/03 than 04/05; S1-3 far
  glove smaller/darker; S4 recovery glove open-fingered;
  throw uses S3 tie-up pose. Moves (MECHANICS.md §1.19):
  rushdown HP 88, walk 215, ×0.85, jab 3f, short reach
  95–125, cross-up air jab, no air dash. Slot mapping:
  uppercut → S4 Rear Uppercut DP strike (feet PLANTED, AA
  invuln 1–10f vs airborne only, −21, soft KD, chip — NOT a
  dragon punch); cyclone → S2 Slip Counter PARRY (kind
  'parry', 8f/12f/24f, high/mid only, never a reflect);
  slam → S3 Clinch COMMAND GRAB (kind 'throw', 12f, dmg 12,
  reach 80, hard KD); blast pair → S1 Circuit Rekka rush
  strikes light (12f/4f/20f, dmg 12, −8) + heavy (14f/4f/
  26f, dmg 14, −10), soft KD, chip — not a projectile. No
  dmg-0 openers (measuring/pivot jabs are real hits). B
  finishers ALL STRIKES — no `kinds`, no `knockdowns`
  (knockdowns still ride ONLY on Soo-ah's B2; ext still
  Soo-ah A1/S4 + Rei B3/S1, Mika added none, asserted across
  all 19 atlases). A3/A4 atlas-only; A2-3/B2-3 body-hook
  knockdowns atlas-only, the ↓+K sweep (A2 body-hook frame)
  is the real hard KD. Verified headless (`verify_mika.py`,
  98 checks, 0 errors): load bar 99/99, 19 REAL / 23 COMING,
  move data + advantages, knockdowns/ext additivity across
  all atlases, A1 19 / A2 17 HP, sweep/stepKick/crouch/
  overhead 7/6/5/8, S4 10 grounded + 10 anti-air, S2 parry
  three ways (mid jab caught — attacker stunned, no damage,
  'parry' logged; low sweep connects; post-window jab
  connects), S1 light 10 + heavy 12 at 100px, foe down soft
  KD, whiff at 300px, zero projectiles spawned, S3 10 +
  whiff, blocked S1 chips 2 / blocked S4 chips 2 / chip
  never KOs at 2 HP, throw 7, air cross-up jab 7, E2 sweep
  hard vs S4 soft KD, E3 B1–B4 17/20/20/18 HP proven from
  the fight log (all kind 'special', attIdx [0,1,2,3] all
  four, zero knockdown/tech/throw events, foe never down),
  E4 plain-frame renderer math both facings (no ext), F
  fight to KO + REMATCH, G zero magenta, walk frame 1
  pixel-identical to idle, body-scale consistency (S1 spark
  frame robustH 336 vs idle 354; all A/B frames 0.80–1.10×
  idle except B2-3 body hook 264 = 0.75×, torso bent double,
  named exception — Kazuo B3-3 precedent).
  Test maintenance in this pass: the older suites' counts
  updated (94 → 99 assets, 95 sheets + 4 stages; 18 → 19
  REAL, 24 → 23 COMING), the v0.7 suite's stand-in pick
  moved Mika → Takeshi "Wall" Ono (faction 3 4th card,
  nth=24). Full regression green: v0.7 96, Mei-Lin 49,
  Renji 50, Akira 52, Yuki 64, Daichi 80, Sora 70, Kenji 89,
  Min-jun 76, Hana 80, Tae 84, Soo-ah 96, Jae 95, Eun 96,
  Dong-hyuk 98, Rei 99, Kazuo 98, Mika 98, dmg0 19, gamepad
  28, loadbar 12 — **1529 total, 0 console/page errors**
  (verify/regression_v0721.log). Honest note: a runtime
  restart interrupted the regression during verify_kazuo;
  the completed suites' results stand as logged and the
  remaining five (kazuo, mika, dmg0, gamepad, loadbar) were
  resumed to completion — every suite green, no flakes, no
  re-runs of completed suites.
  Pushed live to GitHub Pages (commit ff18977; index.html,
  main.js v0.7.21, her atlas and all 5 sheets return 200).
- **v0.7.20 (Dec 13):** KAZUO "DIRECTOR" SORYU JOINS AS A REAL
  FIGHTER — the sixteenth Mei-Lin-pipeline fighter
  (eighteenth real sprite overall, after Ember, Kage, Mei-Lin,
  Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae,
  Soo-ah, Jae, Eun, Dong-hyuk and Rei). His 5 sheets
  (`assets/kazuo/`, 68 frames, 20 animations, idle robust
  height 356px) were drawn from his bible
  (`characters/kazuo-soryu.md`) and clean-gridded with
  `fighting-game-spritesheet/kazuo/build_kazuo.py`. Bible and
  roster #23 agree exactly (Soryu Corporation, karate and
  pistol, tailored suit, tie loose, pistol holstered at the
  hip, zoner). NO new engine kind and NO engine change at
  all. **The shot, honestly:** the existing projectile code
  spawns at +70px and travels until offscreen with no
  range/lifetime cap, so a traveling projectile cannot be a
  110px point-blank shot — and the bible's game mapping says
  "Do not wire a projectile to him under any name" (blast
  slot becomes the S1 close special; the one shot is the
  flagged GAME INVENTION, user's Dec 4 pistol rule). S1
  Point-Blank is the existing 'special' close strike, reach
  76 (engine range reach+34 = 110px), 14f telegraphed
  draw-and-aim, 2f active, 32f re-holster recovery, dmg 16,
  chip 2 never KOs, −19 on block, no knockdown, ZERO
  projectiles spawned (probed); blast light/heavy are the
  SAME single form (Tae precedent), so every shot pays the
  full re-aim — never twice without it, never mid/full
  screen (whiff probed at 150px). Zoning is karate pokes
  (mae geri / gyaku zuki, reach 130–140); the pistol is a
  melee club (pistol-whip A2-4/B1-4/B3, reversed grip,
  never fires outside S1), holstered during karate strings,
  drawn right hand only. Sheets on pure BLACK (facing right
  throughout), stage A keys only if the border median is
  bright (all five medians (0,0,0) — nothing keyed). **One
  uniform scale per sheet** anchored to a reference upright
  pose at 360px (01: 378, 02: 387, 03: 461, 04: 387);
  `is_fx` excludes muzzle-flash yellow only (white shirt /
  blue suit are body). Stage-D SKIP = duck (04-1-1..1-3),
  S4 dip/active/recovery (03-4-1..4-3), jump (04-3-1..3-3).
  Stage D rescaled 0; stage E planted 0 (airborne exceptions
  jump 04-3-2/3-3, body_bottom 477/476); stage F scaled 0,
  dropped 0 fragments, emitted **0 ext rects** (every frame
  fits [14,498]; tightest margin 30px, S1 flash frame);
  F2 erased 20 foreign fragments. Builder fixes for the dark
  navy suit (it splits limbs into separated components the
  inherited rules severed — B2-4 standing leg, 04-2-3 front
  leg): grouping distance 24→80px, no small-component drop,
  F2 keeps large separated limbs and erases small /
  edge-touching / >40px-distant neighbour bleed (dash
  frames). Sheet fixes by targeted edits: v1 knife-hands
  drew actual metal knives (01/02/04) — empty open hands;
  pistol-whips reading as aiming — reversed-grip butt-first
  club swings; S2 blade — empty knife-hand parry; S3 aiming
  — collar-grab/whip; walk lead fist extended like a punch
  — bent-elbow guard. Known flaws (atlas `known_flaws`):
  empty holster reads dark/filled in some drawn frames
  (03-1-2, 03-3-2, 02-3-2/3-3; no second gun in hand);
  B1-4/B3-1 whip guns somewhat flashlight-like; mawashi/mae
  geri waist-to-rib height, some read as straight kicks;
  A3-2/B3-3 low kicks at body height; A3-3 fumikomi at shin
  height; no kick above ribs/chest; dashes run-like/
  airborne; hurt frame airborne-looking; stand-block
  forearm vertical; lead fist close in guard; throw uses S3
  collar-reach pose. Moves (MECHANICS.md §1.18): zoner HP
  90, walk 165, ×0.90, jab 5f, no air dash, no cross-up.
  Slot mapping: uppercut → S4 Age Zuki DP strike (feet
  PLANTED, AA invuln 1–10f vs airborne only, −21, soft KD,
  chip — NOT a dragon punch); cyclone → S2 Shuto Uke PARRY
  (kind 'parry', 8f/12f/24f, high/mid only, never a
  reflect); slam → S3 Collar Grab COMMAND GRAB (kind
  'throw', 12f, dmg 12, reach 80, hard KD); blast pair →
  S1 Point-Blank identical single form (not split, not a
  projectile). Dmg-0 openers A4/B2/B4 hit 1. B finishers
  ALL STRIKES — no `kinds`, no `knockdowns` (knockdowns
  still ride ONLY on Soo-ah's B2; ext still Soo-ah A1/S4 +
  Rei B3/S1, Kazuo added none, asserted across all 18
  atlases). A3/A4 atlas-only; A1/A3 knockdowns atlas-only,
  the ↓+K sweep (A3 fumikomi frame) is the real hard KD.
  Verified headless (`verify_kazuo.py`, 98 checks, 0
  errors): load bar 94/94, 18 REAL / 24 COMING, move data +
  advantages, knockdowns/ext additivity across all atlases,
  A1 21 / A2 23 HP, sweep/step-kick/crouch/overhead
  8/7/7/8, S4 11 grounded + 11 anti-air, S2 parry three
  ways (mid jab caught — attacker stunned, no damage,
  'parry' logged; low sweep connects; post-window jab
  connects), S1 14 at 100px + 14 heavy + whiff at 150px +
  zero projectiles spawned, S3 11 + whiff, blocked S1 chips
  2 / blocked S4 chips 2 / chip never KOs at 2 HP, throw 7,
  air mae geri 7, E2 sweep hard downF 51 vs S4 soft 39, E3
  B1–B4 24/18/25/18 HP proven from the fight log (all kind
  'special', attIdx [0,1,2,3] / B2,B4 [1,2,3], zero
  knockdown/tech/throw events, foe never down), E4
  plain-frame renderer math both facings (no ext), F fight
  to KO + REMATCH, G zero magenta, walk frame 1
  pixel-identical to idle, body-scale consistency (S1 shot
  frame robustH 357 vs idle 356; all A/B frames
  0.80–1.10× idle, no exceptions).
  Test maintenance in this pass: the older suites' counts
  updated (89 → 94 assets, 90 sheets + 4 stages; 17 → 18
  REAL, 25 → 24 COMING), the v0.7 suite's stand-in pick
  moved Kazuo → Mika "Circuit" Ito (faction 3 3rd card,
  nth=23). Full regression green in ONE uninterrupted run:
  v0.7 96, Mei-Lin 49, Renji 50, Akira 52, Yuki 64, Daichi
  80, Sora 70, Kenji 89, Min-jun 76, Hana 80, Tae 84,
  Soo-ah 96, Jae 95, Eun 96, Dong-hyuk 98, Rei 99, Kazuo
  98, dmg0 19, gamepad 28, loadbar 12 — **1431 total, 0
  console/page errors** (verify/regression_v0720.log). One
  flake to note honestly: in the regression pass Daichi's B2
  finisher probe failed once ('no reeling window', 79/80)
  and passed 80/80 on an immediate isolated re-run with
  identical code — a transient headless frame-pacing flake
  of the documented v0.7.6 class, not a regression (Kazuo's
  changes do not touch Daichi).
  Pushed live to GitHub Pages (commit 8458def; index.html,
  main.js v0.7.20, his atlas and all 5 sheets return 200).
- **v0.7.19 (Dec 13):** REI "UNIT-7" AMAMIYA JOINS AS A REAL
  FIGHTER — the fifteenth Mei-Lin-pipeline fighter
  (seventeenth real sprite overall, after Ember, Kage, Mei-Lin,
  Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae,
  Soo-ah, Jae, Eun and Dong-hyuk). Her 5 sheets (`assets/rei/`,
  68 frames, 20 animations, idle robust height 353px) were
  drawn from her bible (`characters/rei-amamiya.md`) and
  clean-gridded with
  `fighting-game-spritesheet/rei/build_rei.py`. Bible and
  roster agree exactly (Soryu Corporation, corporate cyborg,
  laser sword, white armour suit, glowing seams, no
  expression, shoto). NO new engine kind and NO engine change
  at all: every move is expressible with existing kinds. The
  laser sword is staged as a katana — blade OFF in idle/walk,
  ignites on the draw, BOTH hands on the hilt whenever
  ignited, same katana length every frame, NEVER a projectile
  (the bible's MECHANICS §1.3 OVERRIDE: the shoto blast slot
  becomes an advancing nukitsuke cut, 12f/4f/20f, −8, soft
  KD). Sheets on pure BLACK (facing right throughout), stage
  A keys only if the border median is bright (all five
  medians (0,0,0) — nothing keyed). **One uniform scale per
  sheet** anchored to a reference upright pose at 360px (01
  shomen 365, 02 shomen 370, 03 S2 guard 400, 04 idle 307);
  `is_fx` excludes saturated cyan only (her armour is
  near-white — a near-white rule would erase her body, Yuki
  precedent). Stage-D SKIP = duck (04-1-1..1-3), S4 dip
  (03-4-1), jump (04-3-1..3-3), overhead-blade kiriage
  (02-2-3, 02-3-3, 03-4-2, 03-4-3 — blade + raised arms
  inflate robustH to 1.10–1.16× idle, shrinking would morph
  the body, §2.12). Stage D rescaled 0; stage E planted 0
  (body bottoms 470–477); stage F scaled 0, dropped 2
  fragments, emitted **2 ext rects** (02-3-3 B3 kiriage
  `{w:512,h:526,dx:0,dy:-14}`, 03-1-2 S1 draw cut
  `{w:519,h:512,dx:-3,dy:0}`; rects overlap only transparent
  neighbour margin, asserted at build); F2 erased 17 foreign
  fragments. Sheet 03 v1 drew an elliptical slash ring on S1
  (spin/projectile read) and a one-handed S4 — fixed by one
  targeted edit; sheet 02 B3-1 short ignition blade + B4-3
  stomp foot high fixed likewise; B1-4/B3-4 thrusts drawn
  wider than the 512 cell at sheet scale (551px) and sheet
  03 S4 active too tall (512px, clipped) fixed by compacting
  / lowering the blade angle — never a shrink. Known flaws
  (atlas `known_flaws`): nukitsuke reads somewhat thrust-like;
  parry/block blade angles more up-forward than laid across
  the body; some yokogiri read close to thrusts, A4 hit 2
  partly front-on; blade length/curvature varies somewhat;
  B4 stomp foot at shin height, not ankle; hip housing reads
  long like a saya in several frames; jump takeoff drawn
  tucked/airborne rather than coiling; dash forward reads
  run-like/airborne rather than low sliding steps; dash back
  near-identical small steps; B2 hit 4 drawn two-handed (the
  bible text says one-handed thrust, the absolute both-hands
  sprite rule/Flags win — recorded, bible not edited); throw
  uses the S3 hilt-reach pose (03-3-1, no drawn throw frame
  yet). Moves (MECHANICS.md §1.17): shoto HP 100, walk 175,
  ×1.00, jab 4f, sword-reach normals 115–130, no projectile,
  no air dash, no cross-up; one low fumikomi stomp in the
  whole kit; weak up close, against lows, and after a
  whiffed heavy cut. Chip on blocked laser cuts (S1 pair and
  S4). Slot mapping: uppercut → S4 Kiriage DP strike (rising
  cut, feet PLANTED, AA invuln 1–10f vs airborne only, −21,
  soft KD, chip — NOT a dragon punch); cyclone → S2 Uke
  Nagashi PARRY (kind 'parry', 8f/12f/24f, high/mid only,
  never a projectile reflect); slam → S3 Tsuka Ate COMMAND
  GRAB (kind 'throw', blade OFF, 12f, dmg 12, reach 80, hard
  KD); blast pair → S1 Nukitsuke Rekka RUSH STRIKES (light
  −8 / heavy −10, soft KD, chip, not split, not a
  projectile). Dmg-0 openers A2/A3/B4 hit 1. B finishers ALL
  STRIKES — no `kinds`, no `knockdowns` (knockdowns still
  ride ONLY on Soo-ah's B2; ext now Soo-ah A1/S4 + Rei B3/S1,
  asserted across all 17 atlases). A3/A4 atlas-only; A3
  knockdown atlas-only, the ↓+K sweep (A3 gedan kesagiri
  frame) is the real hard KD. Verified headless
  (`verify_rei.py`, 99 checks, 0 errors): load bar 89/89, 17
  REAL / 25 COMING, move data + advantages, knockdowns/ext
  additivity across all atlases, A1 22 / A2 21 HP (dmg-0
  opener proven), sweep/step-kick/crouch/overhead 9/7/9/9,
  S4 12 grounded + 12 anti-air, S2 parry three ways (mid jab
  caught — attacker stunned, no damage, 'parry' logged; low
  sweep connects outright; post-window jab connects), S1
  12/14 + whiff, S3 12 + whiff, blocked S1 chips 2 / blocked
  S4 chips 2, throw 8, air kesagiri 9, E2 sweep hard downF
  51 vs S4 soft 39, E3 B1–B4 28/27/28/20 HP proven from the
  fight log (all kind 'special', attIdx [0,1,2,3] / B4
  [1,2,3], zero knockdown/tech/throw events, foe never
  down), E4 ext renderer math both facings + up-extension
  pivot + plain idle, F fight to KO + REMATCH, G zero
  magenta/blue (cyan blade excluded), walk frame 1
  pixel-identical to idle, body-scale consistency (S1 ext
  frame robustH 319 vs idle 353; named overhead-blade
  kiriage ≤1.15× and gedan-low ≥0.70× idle, all other A/B
  frames 0.80–1.10×).
  Test maintenance in this pass: the older suites' counts
  updated (84 → 89 assets, 85 sheets + 4 stages; 16 → 17
  REAL, 26 → 25 COMING), the v0.7 suite's stand-in pick moved
  Rei → Kazuo "Director" Soryu (faction 3 2nd card, nth=22).
  Full regression green in ONE uninterrupted run: v0.7 96,
  Mei-Lin 49, Renji 50, Akira 52, Yuki 64, Daichi 80, Sora
  70, Kenji 89, Min-jun 76, Hana 80, Tae 84, Soo-ah 96, Jae
  95, Eun 96, Dong-hyuk 98, Rei 99, dmg0 19, gamepad 28,
  loadbar 12 — **1333 total, 0 failed, 0 console/page
  errors** (verify/regression_v0719.log).
  Pushed live to GitHub Pages (commit 95fd31a; index.html,
  main.js v0.7.19, her atlas and all 5 sheets return 200).
- **v0.7.18 (Dec 13):** DONG-HYUK "PREACHER" BAE JOINS AS A
  REAL FIGHTER — the fourteenth Mei-Lin-pipeline fighter
  (sixteenth real sprite overall, after Ember, Kage, Mei-Lin,
  Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae,
  Soo-ah, Jae and Eun). His 5 sheets (`assets/dong-hyuk/`, 68
  frames, 20 animations, idle robust height 356px) were drawn
  from his bible (`characters/dong-hyuk-bae.md`) and
  clean-gridded with
  `fighting-game-spritesheet/dong-hyuk/build_donghyuk.py`.
  Bible and roster agree exactly (Night Dogs, street boxing,
  bat wrapped in barbed wire, long coat, prayer beads, calm
  voice, brawler). NO new engine kind and NO engine change at
  all: every move is expressible with existing kinds. His S2
  Beads Guard is the existing `kind: 'armour'` with NO
  `advance` field — planted bat-bar block where Tae's Bull
  Guard walks (one high/mid melee hit absorbed, no damage, 7px
  reduced pushback, then spent; lows connect outright; not a
  parry). Sheets on pure BLACK (facing right throughout, no
  mixed-facing flaw), stage A keys only if the border median
  is bright (all five medians (0,0,0) — nothing keyed; keying
  would eat the charcoal coat). **One uniform scale per sheet**
  anchored to a reference upright pose at 360px (01 jab 365,
  02 jab 348, 03 S2 guard recovery 413, 04 idle 347); stage-D
  SKIP = duck (04-1-1..1-3), S4 dip (03-4-1), jump
  takeoff/apex/descent (04-3-1..3-3), B rompida finishers
  (02-1-4, 02-3-4 — overhead bat inflates robustH to ~1.11×
  idle, shrinking would morph the body, §2.7 precedent).
  Stage D rescaled 0; stage E planted 0; stage F scaled 0,
  dropped 0, emitted **0 ext rects** — every frame fits
  [14,498] at full body scale (minimum margin 19px, frame
  03-1-2); F2 erased 7 foreign fragments. Bat in the REAR
  hand in every frame, lead gloved hand (prayer beads on that
  wrist) does all the punching; bat strikes are escrima arcs
  (abanico, banda y banda, rompida, sungkiti), no sinawali.
  Sheet 01 v1 drew the A3 shin kick at hip height (bible
  violation), hooks as straight punches, the A3 uppercut as a
  crouched guard, the A4 banda-low at waist height and
  rompida two-handed — fixed by one targeted edit; sheet 02
  hooks/rompida grips likewise. Known flaws (atlas
  `known_flaws`): lead glove rides close to the bat grip in
  several bat-strike frames (does not grip the bat, hands read
  close at sprite size); generator also drew a glove on the
  rear bat hand in most frames and a bead bracelet on the
  rear wrist in some (lead glove/beads correct every frame);
  shin kick boot at standing-knee height, not ankle; hooks
  compact rather than wide; banda-low/sweep bat at knee
  height, not ankle; 03-1-3 lead arm thrown up behind the
  head rather than guarding; 03-3-3 bat rests behind the
  shoulders rather than pressed across the chest;
  idle/walk/block bat angles down-forward across the legs
  rather than pointing back; dash back near-identical small
  steps; coat length/hair parting vary slightly; throw uses
  the S3 collar-reach pose (03-3-1, no drawn throw frame yet).
  Moves (MECHANICS.md §1.16): brawler HP 105, walk 170, ×1.05,
  jab 5f, bat normals slower with longer reach than his
  punches (125–130 vs 95–105), no projectile, no air dash, no
  cross-up; one low shin kick in the whole kit. Chip on
  blocked BAT strikes only (wire snag, specials only): S1
  chips, S4 (the fist) does NOT — deliberate, per the bible.
  Slot mapping: uppercut → S4 Preacher's Uppercut DP strike
  (real boxing uppercut, feet planted, AA invuln 1–10f vs
  airborne only, −19, soft KD, no chip); cyclone → S2 Beads
  Guard planted armour (8f/12f/24f, dmg 0, no advance); slam
  → S3 Collection COMMAND GRAB (kind 'throw', 12f, dmg 12,
  reach 85, hard KD); blast pair → S1 Rompida Drop RUSH
  STRIKES (light −8 / heavy −10, soft KD, chip). No dmg-0
  frames anywhere. B finishers ALL STRIKES — no `kinds`, no
  `knockdowns` (knockdowns still ride ONLY on Soo-ah's B2, ext
  ONLY on Soo-ah's A1/S4, asserted across all 16 atlases).
  A3/A4 atlas-only; A3 knockdown atlas-only, the ↓+K sweep
  (A4 banda low frame) is the real hard KD. Verified headless
  (`verify_donghyuk.py`, 98 checks, 0 errors): load bar 84/84,
  16 REAL / 26 COMING, move data + advantages,
  knockdowns/ext additivity across all atlases, A1 22 / A2 24
  HP, sweep/step-kick/crouch/overhead 9/7/8/9, S4 14 grounded
  + 14 anti-air, S2 Beads Guard three ways (mid jab absorbed —
  no damage, attacker not stunned, 'armour' logged, exactly
  7px pushback and NO advance, armour spent; low sweep
  connects outright; post-window jab connects), S1 13/15 +
  whiff, S3 13 + whiff, blocked S1 chips 2 / blocked S4
  chips 0, throw 11, air downward rompida 9, E2 sweep hard
  downF 51 vs S4 soft 39, E3 B1–B4 26/27/26/25 HP proven from
  the fight log (all kind 'special', attIdx [0,1,2,3], zero
  knockdown/tech/throw events, foe never down), E4 plain-frame
  renderer math both facings (no ext frames), F fight to KO +
  REMATCH, G zero magenta/blue, walk frame 1 pixel-identical
  to idle, body-scale consistency (abanico frame robustH 362
  vs idle 356; named overhead-bat rompida finishers ≤1.15×
  idle, all other A/B frames 0.80–1.10×).
  Test maintenance in this pass: the older suites' counts
  updated (79 → 84 assets, 80 sheets + 4 stages; 15 → 16
  REAL, 27 → 26 COMING), the v0.7 suite's stand-in pick moved
  Dong-hyuk → Rei "Unit-7" Amamiya (faction 3 1st card,
  nth=21).
  Full regression green: v0.7 96, Mei-Lin 49, Renji 50, Akira
  52, Yuki 64, Daichi 80, Sora 70, Kenji 89, Min-jun 76, Hana
  80, Tae 84, Soo-ah 96, Jae 95, Eun 96, Dong-hyuk 98, dmg0
  19, gamepad 28, loadbar 12 — **1234 total, 0 failed, 0
  console/page errors** (verify/regression_v0718.log; note:
  the first regression process was SIGTERM'd by the runtime
  during verify_jae after 12/18 suites green, and the
  remaining 6 suites were run immediately after on the same
  code and appended to the same log — all 18 green, but not
  one uninterrupted process).
  Pushed live to GitHub Pages (commit f48100b; index.html,
  main.js v0.7.18, his atlas and all 5 sheets return 200).
- **v0.7.17 (Dec 13):** EUN "SPIDER" JUNG JOINS AS A REAL
  FIGHTER + THE HEIGHT-GATED EVADE — the thirteenth
  Mei-Lin-pipeline fighter (fifteenth real sprite overall,
  after Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi,
  Sora, Kenji, Min-jun, Hana, Tae, Soo-ah and Jae). Her 5
  sheets (`assets/eun/`, 68 frames, 20 animations, idle robust
  height 297px — the lowest silhouette in the faction) were
  drawn from her bible (`characters/eun-jung.md`) and
  clean-gridded with
  `fighting-game-spritesheet/eun/build_eun.py`. Bible and
  roster agree (Night Dogs, Silat/Harimau, twin kerambit,
  dark streetwear + hood + low crouch, assassin). ONE additive
  engine change: her S2 Kucing Evade is a height-gated evade —
  `lowProfile: true` on the existing `kind: 'evade'` makes
  high/mid melee whiff over her while LOWS connect outright,
  with no retreat step-back; Sora's Smoke Veil (no flag) is
  unchanged. Sheets on pure BLACK (facing right throughout,
  no mixed-facing flaw), stage A keys only if the border
  median is bright. **One uniform scale per sheet** anchored
  to the reference CROUCH pose at 300px (01: 326, 02: 319, 03:
  352, 04: 297) — she never stands upright, so the usual 360px
  upright anchor would inflate her crouch to standing-fighter
  height; stage-D SKIP = duck (04-1-1..1-3), S2 evade row
  (03-2-1..2-3), S4 row (03-4-1..4-3, the rise), jump
  takeoff/apex/descent (04-3-1..3-3). Stage D rescaled only
  walk frames 2–4 (357/356/356 → 295/296/296, matching idle);
  stage E planted 0; stage F scaled 0, dropped 0, emitted
  **0 ext rects** — every frame fits [14,498] at full body
  scale (minimum margin 34px); F2 erased 6 foreign fragments.
  Kerambit REVERSE grip throughout (the documented exception:
  blade down from the bottom of the fist, finger ring
  visible); sheet 01 v1 and its edit hid the rear kerambit
  (bible violation) and were rejected for a fresh v2 with
  both blades in every frame; sheet 02 edited to add the
  second blade where missing. Known flaws (atlas
  `known_flaws`): 02-1-3 rear blade tip only; striking blade
  reads long/thin in 02-3-1/3-2/4-1/4-2/4-4; 01-3-3 sweep
  partly front-on; 02-4-3 B4 elbow reads as tucked guard; B1
  raking cuts ×2 one drawn frame, one engine hit; S3
  reach/recovery hook arm cocked back; hurt frame 04-2-4 feet
  off ground; dash forward run-like; dash back
  near-identical; walk frames 2–4 taller bent-over crouch,
  face hidden by hood; hood point/sleeve patch varies
  slightly between sheets; throw uses the S3 hook pose
  (03-3-1, no drawn throw frame yet).
  Moves (MECHANICS.md §1.15): assassin HP 85, walk 220, ×0.85,
  jab 3f, shortest reach (80–90 normals), no projectile, no
  air dash (bible override), no cross-up; every kick below
  the knee. Slot mapping: uppercut → S4 Rising Claw DP strike
  (feet planted, AA invuln 1–10f vs airborne only, −19);
  cyclone → S2 Kucing Evade height-gated evade (8f/12f/24f,
  dmg 0, lowProfile, no retreat); slam → S3 Claw Snatch
  COMMAND GRAB (kind 'throw', 12f, dmg 12, reach 80); blast
  pair → S1 Harimau Rake RUSH STRIKES (light −8 / heavy −10,
  soft KD, chip). Dmg-0 opener (v0.7.7): B1 hit 1 pukulan
  parry. B finishers ALL STRIKES — no `kinds`, no
  `knockdowns` (knockdowns still ride ONLY on Soo-ah's B2, ext
  ONLY on Soo-ah's A1/S4, asserted across all 15 atlases).
  A3/A4 atlas-only; A3 knockdown atlas-only, the ↓+K sweep is
  the real hard KD. Verified headless (`verify_eun.py`, 96
  checks, 0 errors): load bar 79/79, 15 REAL / 27 COMING,
  move data + advantages, knockdowns/ext additivity across
  all atlases, A1 15 / A2 18 HP, sweep/step-sweep/crouch/
  overhead 7/6/4/7, S4 10 grounded + 10 anti-air, S2 evade
  three ways (mid jab whiffs over her — no damage, attacker
  not stunned, 'evade' logged, no retreat; low sweep connects
  outright; post-window jab connects), S1 9/11 + whiff, S3 10
  + whiff, throw 7, air downward rake 7, E2 sweep hard downF
  51 vs S4 soft 39, E3 B1–B4 15/19/21/20 HP proven from the
  fight log (all kind 'special', attIdx skipping the dmg-0
  frame, zero knockdown/tech/throw events, foe never down),
  E4 plain-frame renderer math both facings (no ext frames),
  F fight to KO + REMATCH, G zero magenta/blue (4 residue px
  at alpha 13–16 zeroed by the builder cleanup, threshold
  12→20), walk frame 1 pixel-identical to idle, body-scale
  consistency (double-rake frame robustH 281 vs idle 297;
  named low-sweep frames ≥0.70× idle, all other A/B frames
  0.80–1.10×).
  Test maintenance in this pass: the older suites' counts
  updated (74 → 79 assets, 75 sheets + 4 stages; 14 → 15
  REAL, 28 → 27 COMING), the v0.7 suite's stand-in pick moved
  Eun → Dong-hyuk "Preacher" Bae (faction 2 7th card,
  nth=20).
  Full regression green in ONE uninterrupted run: v0.7 96,
  Mei-Lin 49, Renji 50, Akira 52, Yuki 64, Daichi 80, Sora
  70, Kenji 89, Min-jun 76, Hana 80, Tae 84, Soo-ah 96, Jae
  95, Eun 96, dmg0 19, gamepad 28, loadbar 12 — **1136
  total, 0 failed, 0 console/page errors**
  (verify/regression_v0717.log). Pushed live to GitHub Pages
  (commit 6fcf0d1; index.html, main.js v0.7.17, her atlas
  and all 5 sheets return 200).
- **v0.7.16 (Dec 13):** JAE "SHADOW" SHIN JOINS AS A REAL
  FIGHTER — the twelfth Mei-Lin-pipeline fighter (fourteenth real
  sprite overall, after Ember, Kage, Mei-Lin, Renji, Akira, Yuki,
  Daichi, Sora, Kenji, Min-jun, Hana, Tae and Soo-ah). His 5
  sheets (`assets/jae/`, 68 frames, 20 animations, idle robust
  height 355px) were drawn from his bible
  (`characters/jae-shin.md`) and clean-gridded with
  `fighting-game-spritesheet/jae/build_jae.py`. Bible and roster
  agree (Night Dogs, Muay Thai elbows and knees, bare chest, sak
  yant tattoos, shorts, Brawler); every move is expressible with
  existing kinds — **no new engine kind, no engine change at
  all**. Sheets on pure BLACK (facing right throughout, no
  mixed-facing flaw), so stage A keys the background ONLY if the
  border median is bright (mean > 30) — keying black would eat
  his black shorts and hair. **One uniform scale per sheet**
  anchored to a reference upright pose at 360px (01 jab 321, 02
  jab 312, 03 guard recovery 432, 04 idle 348) per the EXTENSION
  RULE (§2.12); stage-D SKIP = duck (04-1-1..1-3), S1 dip
  (03-1-1), takeoff (04-3-1), jump (04-3-2/3-3); AIRBORNE =
  04-3-2, 04-3-3. 0 frames rescaled in stage D; stage E planted
  11; stage F scaled 0, dropped 0, emitted **0 ext rects** —
  every frame fits [14,498] at full body scale (minimum margin
  33px), so Jae needed no extension; F2 erased 100 foreign
  fragments. One pipeline anomaly caught in audit and fixed: the
  first build dropped 03-3-1's teep support leg as "foreign"
  (8.2px gap through the black shorts vs the 8px RULE-2
  threshold; robustH 180 vs idle 355, a severed figure) — RULE-2
  threshold 8→12px with an explanatory comment (the only
  component that rule dropped on his sheets; F2 still cleans true
  foreign bits); rebuilt, leg kept. Art fixes: elbows the
  generator kept drawing as punches (01 R1C2/R3C4, 02 R2C1/R2C2,
  03 R3C3) spliced from a dedicated 2-pose elbow sheet, and
  02-4-1's uppercut elbow spliced into 03-1-2 (pure-black
  backgrounds, seamless); 01 R2C1's second clinching figure
  edited to a single figure (bible violation); 01 R4C1 low
  roundhouse lowered by edit. Known flaws (atlas
  `known_flaws`): spliced elbows' tattoo pattern differs
  slightly; 03-1-3 S1 recovery elbow cocked behind the head;
  01-3-2 low roundhouse at body height (01-4-1 lower, angled);
  clinch grips grip empty air (01-2-1, 01-2-2, 03-2-2); 02-4-1
  pivot reads arm-across-face; 02-2-3 hands reach to the knee;
  B1 clinch knees ×2 one drawn frame, one engine hit; 03-4-1
  step-back foot off the ground; 04-3-2 flying knee tucked/soft
  read; dash forward run-like; dash back near-identical;
  tattoo/shorts pattern varies slightly, tattoos never
  disappear; throw uses the S2 open-arms pose (03-2-1, no drawn
  throw frame yet).
  Moves (MECHANICS.md §1.14): brawler HP 105, walk 170, ×1.05,
  jab 5f class, no air dash, no cross-up, no projectile (no
  Tiger Shot); every kick body height or below (no high
  roundhouse, no spinning elbow sok klap — Min-jun keeps the
  high kicks); his uppercut is an ELBOW (sok ngat). Slot mapping:
  uppercut → S1 Sok Ngat Rising DP strike (feet planted, AA
  invuln 1–10f vs airborne only, −19); cyclone → S4 Khao Yiap
  advancing STRIKE (kind 'special', rush, −11 — the Min-jun
  cyclone-strike precedent; no parry special); slam → S2 Chap
  Kho Clinch COMMAND GRAB (kind 'throw', 12f, dmg 12, reach 85);
  blast pair → S3 Teep Rekka RUSH STRIKES (light −8 / heavy
  −10, soft KD, chip). Dmg-0 openers (v0.7.7): A2 hit 1 collar
  tie, B1 hits 1–2 parry+tie, B4 hit 1 pivot+tie. B finishers
  ALL STRIKES — no `kinds`, no `knockdowns` (knockdowns still
  ride ONLY on Soo-ah's B2, ext ONLY on Soo-ah's A1/S4, asserted
  across all 14 atlases). A3/A4 atlas-only; A3 knockdown
  atlas-only, the ↓+K sweep is the real hard KD. Verified
  headless (`verify_jae.py`, 95 checks, 0 errors): load bar
  74/74, 14 REAL / 28 COMING, move data + advantages,
  knockdowns/ext additivity across all atlases, A1 23 / A2 21
  HP, sweep/teep/crouch/overhead 9/8/8/9, S1 14 grounded + 14
  anti-air, S4 13 + advance + whiff, S3 13/15 + whiff, S2 13 +
  whiff, throw 11, air flying knee 9, E2 sweep hard downF 51 vs
  S1 soft 39, E3 B1–B4 15/28/27/21 HP proven from the fight log
  (all kind 'special', attIdx skipping dmg-0 frames, zero
  knockdown/tech/throw events, foe never down), E4 plain-frame
  renderer math both facings (no ext frames), F fight to KO +
  REMATCH, G zero magenta/blue, walk frame 1 pixel-identical to
  idle, body-scale consistency (teep frame robustH 344 vs idle
  355). One verify failure caught and fixed in the data, not
  the check: atlas A1 damage [4,5,6,7] disagreed with the move
  table (jab3 straight knee dmg 7) — atlas corrected to
  [4,5,7,7], A1 deals 23.
  Test maintenance in this pass: the older suites' counts
  updated (69 → 74 assets, 70 sheets + 4 stages; 13 → 14 REAL,
  29 → 28 COMING), the v0.7 suite's stand-in pick moved Jae →
  Eun "Spider" Jung (faction 2 6th card, nth=19).
  Full regression green in ONE uninterrupted run: v0.7 96,
  Mei-Lin 49, Renji 50, Akira 52, Yuki
  64, Daichi 80, Sora 70, Kenji 89,
  Min-jun 76, Hana 80, Tae 84, Soo-ah
  96, Jae 95, dmg0 19, gamepad 28, loadbar
  12 — **1040 total, 0 failed, 0 console/page
  errors** (verify/regression_v0716.log). Pushed live to GitHub
  Pages (commit 4e08398; index.html, main.js v0.7.16, his
  atlas and all 5 sheets return 200).
- **v0.7.15 (Dec 13):** SOO-AH "MUTE" CHOI JOINS AS A REAL
  FIGHTER + KNOCKDOWN FINISHER STRIKES + THE EXTENSION RULE
  (§2.12) — the eleventh Mei-Lin-pipeline fighter (thirteenth real
  sprite overall, after Ember, Kage, Mei-Lin, Renji, Akira, Yuki,
  Daichi, Sora, Kenji, Min-jun, Hana and Tae). Her 5 sheets
  (`assets/soo-ah/`, 68 frames, 20 animations, idle robust height
  352px) were drawn from her bible (`characters/soo-ah-choi.md`)
  and clean-gridded with `fighting-game-spritesheet/soo-ah/
  build_sooah.py`. Two pipeline firsts: (1) her sheets were drawn
  on flat BLUE (~(76,122,180)), not black — stage A keys pixels
  within distance 40 of the border-median background to pure black
  (plus blue despill) before the proven black-background stages
  run; at threshold 35–55 every sheet gives exactly the expected
  component count (16/16/12/20/4) and nothing on her body is blue.
  (2) **One uniform scale per sheet** anchored to a reference
  upright pose at 360px (01-1-1 303, 02-1-1 320, 03-2-2 399, 04
  idle 359) replaces the per-pose fit box, per the EXTENSION RULE
  (below). BAND_PAD 120px; `is_fx` excludes ALL near-white;
  stage-D SKIP = duck (04-1-1..1-3), S1 crouch (03-1-1), S4 dip +
  scoop + recovery (03-4-1..4-3 — the raised stick makes robustH
  measure the weapon arc, and stage D's shrink would morph her
  ~24% small), takeoff (04-3-1), tucked jump (04-3-2/3-3);
  AIRBORNE = 04-3-2, 04-3-3. 0 frames rescaled in stage D; stage
  E planted 9; stage F scaled 0, dropped 1 fragment, emitted 3
  ext rects; F2 erased 85 foreign fragments; final alpha cleanup
  zeroed 47px of ≤12-alpha blue keying residue. Post-F2 audit
  found no severed figure. Known flaws (atlas `known_flaws`):
  mixed facing (01/04/05 left, 02/03 mostly right — recorded, not
  mirrored, the Kage precedent); 01-2-1 pak sao nunchaku dangles
  from the waist, both hands open (splice keeper); chain length
  varies, several strikes staff-like (02-1-3, 02-3-1, 03-1-2,
  03-3-1); B4 stop kick at knee height; stand-block bar extends
  both sides like a staff; S4 recovery front-on; dash forward
  reads run-like; dash back near-identical; throw uses the S3
  chain-reach pose (03-3-1, no drawn throw frame yet).
  **KNOCKDOWN FINISHER STRIKES (engine, additive):** her B2
  "Attack by Drawing" hit 4 is a low sweep that knocks them down
  — a knockdown STRIKE, which the finisher path could not express
  (only kind-'throw' frames via per-frame `kinds`, v0.7.6,
  knocked down). The atlas now carries a per-frame `knockdowns`
  array parallel to `damage`, same shape as `kinds` ('' = none,
  'hard'/'soft'); `buildAnims()` passes it through and the
  finisher strike branch sets `fm.knockdown` from it, resolving
  through `tryMeleeHit` at finisher strike reach — no grab range,
  no tech window. Only Soo-ah's B2 carries knockdowns
  (['', '', '', 'hard']); her B strings carry NO `kinds` (all
  strikes). No other fighter's finisher changes (asserted across
  all 13 atlases in verify_sooah §C + the full regression).
  **EXTENSION RULE (§2.12, user direction Dec 13):** an extended
  limb extends the sprite frame, never shrinks/morphs the body.
  Atlas entries may carry a per-frame `ext` array parallel to
  `frames` (`null`, or `{w, h, dx, dy}` source rect + offset from
  the nominal cell origin); the renderer draws it at the same
  SCALE with pivot (256,478) on the same screen point in both
  facings, visual only. Atlases without `ext` draw exactly as
  before. Stage F no longer fit-scales: content past [14,498] at
  full body scale emits an ext rect instead. Measured cause: the
  per-pose fit box had morphed her wide strikes small (01-1-2
  robustH 247 vs idle 348); at uniform sheet scale 353 vs 352,
  every A/B strike frame within 0.80–1.10× idle. Three frames
  carry ext: 01-1-2 (A1 hit 2, {w:529,h:512,dx:−9,dy:0}),
  03-4-2/4-3 (S4 scoop/recovery, h:519/521, dy:−7/−9); rects
  overlap only transparent neighbour margin (asserted at build).
  Already-live fighters were NOT rebuilt/refit.
  Moves (MECHANICS.md §1.13): rushdown HP 88, walk 215, ×0.85,
  jab 3f class, no air dash, no cross-up, no projectile. Slot
  mapping: uppercut → S4 Rising Scoop DP strike (feet planted,
  −17); cyclone → S2 Stop-Hit PARRY (kind 'parry', 12f window,
  high/mid only); slam → S3 Chain Trap COMMAND GRAB (kind
  'throw', 14f, dmg 10, reach 85); blast pair → S1 Intercept
  Rekka RUSH STRIKES (light −8 / heavy −10, soft KD, chip). Dmg-0
  openers (v0.7.7): A2 hit 1 pak sao, A4 hit 1 feint, B1 hits
  1–2, B2 hit 1 bait, B3 hit 2 wrist roll, B4 hit 1 pivot+feint.
  A3/A4 atlas-only; A3 knockdown atlas-only, the ↓+K sweep is the
  real hard KD. Verified headless (`verify_sooah.py`, 96 checks,
  0 errors): load bar 69/69, 13 REAL / 29 COMING, move data +
  advantages, knockdowns/ext additivity across all atlases,
  A1 18 / A2 15 HP, sweep/step/crouch/overhead 7/7/4/8, S4 10
  grounded + 10 anti-air, S2 parry catches mid / not low /
  post-window connects, S1 10/12 + whiff, S3 9 + whiff, throw 7,
  air kick 7, E2 sweep hard downF 51 vs S4 soft 39, E3 B1–B4
  13/18/16/18 HP with B2 hit 4 proven from the fight log (kind
  'special', knockdown 'hard', one knockdown event downF 52, zero
  tech/throw events), E4 ext renderer math both facings + plain
  frame unchanged, F fight to KO + REMATCH, G zero magenta/blue,
  walk frame 1 pixel-identical to idle, body-scale consistency.
  Test maintenance in this pass: the eleven older suites' counts
  updated (64 → 69 assets, 65 sheets + 4 stages; 12 → 13 REAL,
  30 → 29 COMING), the v0.7 suite's stand-in pick moved Soo-ah →
  Jae "Shadow" Shin (faction 2 5th card, nth=18). **Probe
  infrastructure (not game checks):** at 65 sheets, reloading in
  the same headless-Chromium renderer exhausts memory (page
  crash / ERR_FAILED asset loads) — section F of the ten older
  fighter suites, every load in verify_v07, and verify_gamepad
  now open a FRESH PAGE per load; checks unchanged.
  Full regression green in ONE uninterrupted run: v0.7 96,
  Mei-Lin 49, Renji 50, Akira 52, Yuki 64, Daichi 80, Sora 70,
  Kenji 89, Min-jun 76, Hana 80, Tae 84, Soo-ah 96, dmg0 19,
  gamepad 28, loadbar 12 — **945 total, 0 failed, 0 console/page
  errors** (verify/regression_v0715.log). Pushed live to GitHub Pages
  (commit 72de310; index.html, main.js with knockdowns + v0.7.15,
  her atlas and all 5 sheets return 200).
- **v0.7.14 (Dec 5):** TAE "BULL" KIM JOINS AS A REAL FIGHTER —
  the tenth Mei-Lin-pipeline fighter (twelfth real sprite overall,
  after Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji,
  Min-jun and Hana). His 5 sheets (`assets/tae/`, 68 frames, 20
  animations, idle robust height 350px at the **360px** fit box — the
  Mei-Lin box; the 460px Daichi box would oversize him) were drawn
  from his bible (`characters/tae-kim.md`) and clean-gridded with the
  proven pipeline (`fighting-game-spritesheet/tae/build_tae.py`,
  BAND_PAD 120px, `is_fx` excludes ALL near-white — R>200 & G>200 &
  B>200, the Hana rule; the vertical split cuts at the FIRST row
  starting a sustained dark run, the Min-jun rule; stage-D SKIP =
  the duck (04-1-1..1-3), the S4 deep knee dip (03-4-1), the S3 low
  wind-up crouch (03-3-1), the takeoff crouch (04-3-1) and the
  tucked jump (04-3-2/3-3); AIRBORNE = 04-3-2, 04-3-3). The B
  grouped 16/16/12/20 poses correctly; 0 frames rescaled in stage
  D; stage E planted 2 frames; stage F scaled 0, dropped 0; F2
  erased 46 foreign fragments. **Anomalies found in his build and
  fixed, not pushed past:** sheet 01's targeted edit (remove the
  curved gray hook-shaped object from R1C3's lead hand) also changed
  R2C1's open grip hand into a gloved reaching fist — accepted, the
  whole sheet re-checked after the edit; sheet 03 v1 drew bare feet,
  an open jacket / bare chest, bare hands in R1C3, ground shadow
  lines and a misaligned R4C3 — v2 fixed all of those; sheet 04 v1
  was landscape (2240×1120) and staggered/unusable for clean-grid —
  v2 is the keeper. Post-F2 audit found one more fragment (a 37×5px
  dark sliver floating 2px above the raised glove in
  02-special-combos-3-3, the B3 hit-3 uppercut; F2's 5px rule kept it
  because the gap is only 2px) — `fix_tae_fragments.py` erased
  exactly those 146px and recomputed the trimmed box. **Engine
  (TAE_MOVES, MECHANICS.md §1.12):** the Grappler archetype (§9),
  Ssireum / boxing, HP 115, walk 145 px/s (the slowest walk in the
  faction by design), dmg ×1.15, jab 6f class, NO projectile anywhere
  (his →+L and ↓→+L are both the S1 Deulbaejigi command grab — the
  grappler/brawler rule). His four special slots map onto his
  bible's S1–S4 (S1 Deulbaejigi as a COMMAND GRAB, 14f, dmg 14,
  reach 85, hard KD — and the SAME single-form grab on BOTH blast
  slots, no light/heavy distinction, recorded plainly; S2 Bull Guard
  as an ARMOURED WALK, the NEW kind 'armour' — 8f startup, 12f
  active, 24f recovery, 0 damage, advances at walk speed 145 px/s
  via a numeric `advance` field on the move, absorbs ONE high/mid
  melee hit (no damage, no hitstun, 7px pushback, then spent), lows
  connect fully, the attacker is NOT stunned and their chain
  continues — the Mei-Lin parry / Sora evade precedent for a new
  defensive kind; S3 Andari Sweep as a LOW STRIKE, 13f, dmg 12,
  hard KD, −13 block — NOT a command grab, the Min-jun S3 low-strike
  precedent; S4 Bull Uppercut as the DP STRIKE, 6f, AA invuln 1–10f
  vs AIRBORNE ONLY, −20 block, soft KD, feet planted). Damage-0
  chain/finisher openers (A2 hit 1, B1 hits 1–2) are the v0.7.7
  non-hit rule. B-string finishers use per-frame `kinds` (v0.7.6):
  B1 ["", "", "throw", "throw"] (hit-3 throw connects, hit-4 whiffs,
  16 HP), B2/B3 ["", "", "", "throw"] (37 HP each), B4 no kinds (all
  strikes — the bible's hit-3 baedjigi is a stagger, not a
  knockdown, 22 HP); the A2 hit-3 baedjigi is a REAL kind-'throw'
  chain hit (the Yuki A-string precedent, hold D between hits).
  A3/A4 are atlas-only, as with Sora/Akira/Kenji/Min-jun/Hana; the
  A3 chain's knockdown is atlas-only too (the ↓+K sweep is the real
  hard KD). **The B2 throw frame is 200ms, not 160ms** (an atlas
  tuning, not a bible change — the bible does not specify ms
  durations): all three strikes push (45px each), so the throw
  frame starts at dist 213 and must close 118px, and the v0.7.6
  step-in (max 645 px/s) covers only ~107px in a 160ms frame — the
  first verify run failed B2 at 21 HP, the throw whiffing at dist
  106. Lengthening the throw frame to 200ms — matching B3's throw
  frame, which lands — let the step-in close the gap; the bible's
  damage array is unchanged. (Yuki's and Daichi's B2 have a 0-damage
  opener, so only two strikes push and the throw starts at 168.)
  The A2 knockdown is asserted from the fight log in `verify_tae.py`,
  not from a snapshot: the hard KD lasts 52f (~867ms) but the
  snapshot is taken 600ms after the kick4 press, so the foe has
  legitimately woken up by then (the v0.7.13 log-over-polling rule).
  Load bar now counts **64 assets** (60 sheets + 4 stages). Known
  deviations (recorded in the atlas `known_flaws`): sheet 01 R4C2
  shows an open bare grip hand (a single component, part of the
  pose); sheet 03 R3C3 reads as a kneeling guard rather than a
  leg-hook lift; the duck hands are fingerless/open gloves (the
  bible's duck description says "hands open for a grip"); the dash
  forward reads run-ish (the same class as Renji's/Min-jun's
  dash-forward read); sheet 02 R2C4's shoulder throw reads as
  crossed arms and R2C3's homigeori reads as a lunge; the throw
  uses the S1 grip pose (needs a drawn throw frame later, as with
  Daichi/Sora/Kenji/Min-jun/Hana). Verified headless (see §7):
  `verify_tae.py` — 84 checks, all passed, 0 console/page errors
  (88.4s): A load bar 64/64, B roster 42 cards / 12 REAL / 30
  COMING, C data (jab1 6f +2/−2, kick3 real throw, cyclone kind
  'armour' with advance 145, slam low strike NOT a grab, blastLight
  == blastHeavy, stats HP 115 / walk 145 / x1.15, atlas 68f/20a,
  margins ≥10px with NO exception, B-kinds exactly B1 ["", "",
  "throw", "throw"] / B2,B3 ["", "", "", "throw"] / B4 none), D fight
  start as Tae, E every bible move (A1 26 HP, A2 22 HP with the
  dmg-0 grip + hit-3 throw + hit-4 whiff, A3 sweep 10 HP foe down,
  A4 step kick 9 HP, crouch 10 HP, overhead 10 HP, S4 DP 14 grounded
  + 14 anti-air, S2 armour absorbs the mid jab / does NOT absorb a
  low sweep / post-window jab connects, S1 grab 16 both slots + whiff
  0, S3 low strike 14 + whiff 0, throw 16, air kick 10, B1-B4 16/37/37/22),
  E2 S3 hard KD downF 51 vs S4 soft KD downF 39, E3 B1 finisher 16 HP,
  F fight to KO + REMATCH, G zero magenta + idle sole y=476.
  Test maintenance in this pass (same as the v0.7.6 precedent): the
  ten older suites still expected Tae's pre-join counts, so their
  load-bar (59 → 64 assets, 60 sheets + 4 stages), roster (11 → 12
  REAL SPRITES, 31 → 30 SPRITE COMING) and stand-in-pick
  expectations were updated, and the v0.7 suite's stand-in fight
  pick moved Tae → Soo-ah "Mute" Choi (faction 2 4th card, nth=17;
  Tae is real since v0.7.14). Full regression green in ONE
  uninterrupted run: v0.7 96, Mei-Lin 49, Renji 50, Akira 52, Yuki
  64, Daichi 80, Sora 70, Kenji 89, Min-jun 76, Hana 80, Tae 84,
  dmg0 19, gamepad 28, loadbar 12 — **849 total, 0 failed, 0
  console/page errors** (verify/regression_v0714.log). Pushed live
  to GitHub Pages (commit 5b5e684; index.html, main.js, his atlas
  and all 5 sheets return 200).
- **v0.7.13 (Dec 5):** HANA "VIPER" LEE JOINS AS A REAL FIGHTER —
  the ninth Mei-Lin-pipeline fighter (eleventh real sprite overall,
  after Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji
  and Min-jun). Her 5 sheets (`assets/hana/`, 68 frames, 20
  animations, idle robust height 350px at the **360px** fit box — the
  Mei-Lin box; the 460px Daichi box would make her ~24% taller than
  Ember/Kage) were drawn from her bible (`characters/hana-lee.md`)
  and clean-gridded with the proven pipeline
  (`fighting-game-spritesheet/hana/build_hana.py`, BAND_PAD 120px,
  `is_fx` excludes ALL near-white — R>200 & G>200 & B>200 — because
  her S1 slash arcs are NEUTRAL white (median 253,253,253), so
  Min-jun's green-tinted-only exclusion would not have caught them;
  the thin silver knife blades are excluded the same way,
  harmlessly). **Anomalies found in her build and fixed, not pushed
  past:** sheet 01 v1 drew the A4 hit 1 low spin with both hands
  empty (a bible violation — no knives) and v3 drew white ground
  lines, a long sword and a high back kick — v2 is the keeper;
  sheet 02 v2 drifted the outfit (green collar, ankle cuffs, longer
  blades) and still read the locks as guards — v1 is the keeper;
  sheet 03 v1 drew the S4 active frame as a high back kick (a banned
  move) — v2's low sweep is the keeper; sheet 04 v2 kept the idle
  front-on and turned the stand block into a front-on X guard — v1
  is the keeper. Post-F2 audit found the dash-forward row drawn
  overlapping (the left figure's outstretched knife crosses the
  right figure's hand), so the h-split cut through R4C1's and
  R4C3's hands — `fix_hana_fragments.py` surgically moved each
  hand+blade back onto its own arm stub (scale-corrected: R4C1
  1.41x, R4C3 1.04x), erased the foreign hand from the donor, and
  inpainted the donor's vertical knife where the blade had crossed
  it; it also erased two sheet-01 foreign fragments (a dark dome at
  the ground in 01-3-3, a boot-sole bar above the head in 01-4-3).
  The restored dash frames are 434px wide in the 512 cell (2px right
  margin) — a FRAME FIT RULE exception, recorded in the atlas
  `known_flaws`. **Engine (HANA_MOVES, MECHANICS.md §1.11):** the
  NEW Mix-up archetype (MECHANICS.md §9 gains the row: HP 92, walk
  190, dmg ×0.90, jab 4f — the bible's proposal, recorded plainly;
  it changes no existing fighter; main.js gains a matching
  `ARCHETYPES.mixup` entry), Hapkido / knives and joint locks, HP
  92, walk 190, dmg ×0.90, jab 4f class, high/low + strike/throw
  gates, parry into a command grab, NO projectile anywhere (her →+L
  is the advancing Dan Do Rekka, 12f light / 14f heavy, −8 / −10
  block, soft KD — the grappler/brawler rule). Her four special
  slots map onto her bible's S1–S4 (S1 Dan Do Rekka as rush
  light+heavy; S2 Won Parry as a PARRY, 8f startup, 12f catch
  window, high/mid only, success stuns the attacker 30f, deals NO
  damage — the Mei-Lin Chi Sao precedent; S3 Viper Lock as a COMMAND
  GRAB, 14f, dmg 12, reach 85, hard KD — the 12 is a judgment call,
  her damage engine, between Mei-Lin's 10 and Yuki's 14; S4 Low
  Heel Spin as the DP STRIKE — a rising low spin with feet planted,
  NOT a dragon punch, AA invuln 1–10f vs AIRBORNE ONLY, −20 block,
  soft KD). **No new engine kind was needed** for Hana: S2 is a
  parry, S3 is a command grab, S4 is a DP strike, S1 is a rush
  strike — all existing kinds. Damage-0 chain/finisher openers
  (A2 hit 1, B1 hit 1, B2 hits 1–2, B4 hit 1) are the v0.7.7
  non-hit rule. A3/A4 are atlas-only, as with Sora/Akira/Kenji/
  Min-jun; the A3 chain's knockdown-on-hit-3 is atlas-only too
  (the ↓+K sweep is the real hard KD). Load bar now counts **59
  assets** (55 sheets + 4 stages). Known deviations (recorded in the
  atlas `known_flaws`): five lock frames draw the lock hand open
  without a visible knife (the bible's 'free hand' read); the B2 hit
  3 shoulder lock and B4 hit 3 elbow strike read as guards; the B1
  hit 4 double thrust points upward; the S1 arc is very large; the
  S4 recovery is front-on; the idle is front-on (two generations
  both drew it front-on) and the walk is front-on to match; the dash
  forward reads as a run (the same class as Renji's/Min-jun's
  dash-forward read); the dash-back frames are near-identical; the
  throw uses the S3 reach pose (needs a drawn throw frame later, as
  with Daichi/Sora/Kenji/Min-jun). Verified headless (see §7):
  `verify_hana.py` — 80 checks, all passed, 0 console/page errors (97.6s): A load bar 59/59, B roster 42 cards / 11 REAL / 31 COMING, C data (jab1 4f, S2 parry kind, S3 grab 12, S1 rekka rush pair, stats HP 92 / walk 190 / x0.90, atlas 68f/20a, frame-fit exception exactly the two repaired dash frames at 2px), D fight start as Hana, E every bible move (A1 20 HP, A2 16 HP with the dmg-0 deflect, S4 DP 11 grounded + 11 AA, S2 parry catch / low NOT caught / post-window jab connects, S1 light 11 + heavy 13, S3 grab 11 + whiff 0, throw 7, air kick 7, B1-B4 18/13/23/18), E2 S3 hard KD downF 51 vs S4 soft KD downF 39, E3 B2 double-0 finisher 13 HP, F fight to KO + REMATCH, G zero magenta + idle sole y=476.
  Test maintenance in this pass (same as the v0.7.6 precedent): the
  ten older suites still expected Hana's pre-join counts, so their
  load-bar (54 → 59 assets, 55 sheets + 4 stages), roster (10 → 11
  REAL SPRITES, 32 → 31 SPRITE COMING) and stand-in-pick
  expectations were updated, and the v0.7 suite's stand-in fight
  pick moved Hana → Tae "Bull" Kim (faction 2 3rd card, nth=16;
  Hana is real since v0.7.13).
  **FIGHT LOG (v0.7.13, the user's design, Dec 5):** a structured,
  frame-numbered event log on the FightScene (`window.__FG.fightLog`,
  JSON-serializable, capped at the last 2000 events). It records
  animation starts/ends (anim name, fighter, frame index), hit
  connects (attacker, move, kind, damage, defender HP before/after,
  hitstun, combo), blocks (chip, blockstun), whiffs, dmg-0 non-hits,
  techs (positions before/after the push-apart), parry catches,
  evades, throw/grab connects, knockdowns + wake-ups (actual frames
  down), dashes, jumps, air dashes, walk direction changes, per-loop
  frame timing (frames, elapsed, min/avg/max delta, hitches over
  33ms — a summary entry at each round end), round end / KO / match
  end markers, and running damage totals per fighter. OBSERVATION
  ONLY: it reads state and appends to an array, never writes game
  state — no timing, damage, reach or outcome changes, proven by the
  regression below staying green with identical check counts. The
  results screen shows a readable "Fight Log" section (scrollable,
  plain words; last 500 events); nothing shows during play. The
  flaky probes were reworked to assert from the log instead of
  polling short-lived state, with the same evidence and no check
  weakened: Mei-Lin A1/A2 now use timed-press polling (press only
  when idle and the window is open) plus log assertions (4 anim
  starts on the chain anim, log damage == HP lost — A1 7 HP, A2
  15 HP, only the in-range hits connecting); Yuki B2 tech and B4
  finisher frames and Daichi B2 tech / B1-B4 throw frames now read
  `downIdx` off the log's `throw` event (`attIdx`) and `techHappened`
  off its `tech` event (B2 tech: 2 techs, 80px push-apart; whiff
  cases assert the log shows the frames whiffing). Full regression
  green in ONE uninterrupted run: v0.7 96, Mei-Lin 49, Renji 50,
  Akira 52, Yuki 64, Daichi 80, gamepad 28, loadbar 12, dmg0 19,
  Sora 70, Kenji 89, Min-jun 76, Hana 80 — **765 total, 0 failed, 0
  console/page errors** (verify/regression_v0713_fightlog.log). See
  MECHANICS.md §14. Pushed live to GitHub Pages (commit
  4811944; index.html, main.js, her atlas and all 5 sheets
  return 200).
- **v0.7.12 (Dec 5):** MIN-JUN "WOLF" PARK JOINS AS A REAL FIGHTER —
  the eighth Mei-Lin-pipeline fighter (tenth real sprite overall,
  after Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora and
  Kenji). His 5 sheets (`assets/min-jun/`, 68 frames, 20 animations,
  idle robust height 354px at the **360px** fit box — the Mei-Lin box;
  the 460px Daichi box would make him ~24% taller than Ember/Kage)
  were drawn from his bible (`characters/min-jun-park.md`) and
  clean-gridded with the proven pipeline
  (`fighting-game-spritesheet/min-jun/build_minjun.py`, BAND_PAD
  120px, `is_fx` excludes green-tinted near-white ONLY — R>200 &
  G>200 & B>200 & G−R>15 — so the white sneakers (neutral
  near-white), the jacket green (R<120) and the blond hair (B<200)
  never inflate the body measurement). **Anomalies found in his build
  and fixed, not pushed past:** sheet 04 v1 drew kicks into the
  block/hurt/jump rows (back-turned idle) and v3 fixed the
  dash-forward run but broke the crouch block, hurt frame and jump
  apex — v2 is the keeper (1408×1760 portrait); sheet 05 v1 faced
  left, opposite the idle — v2 is the keeper (2736×912). Post-F2
  audit found THREE severed figures (01-3-2, 02-3-2, 04-4-4 —
  leaning-back figures taller than their row band, sliced at the row
  boundary) rebuilt from source with no-close components, the 01-4-4
  kicking foot stitched back at its own scale, and 11 foreign
  fragments erased by rect/color mask (fused to the main component by
  the solidify/blur, so F2 kept them) plus the neighbour head's blond
  hair / dark outline / hand below the standing foot (warm exclusion
  + remnant mask); see `fix_minjun_fragments.py`. Two
  pipeline-behavior fixes landed in the fix script: solidify's
  blanket alpha rule (it forced alpha 255 on neighbour pixels inside
  a loose crop) and the RULE 2 centroid guard (a near component is
  included only if its centroid y is inside the piece's y-range).
  **Engine (MINJUN_MOVES, MECHANICS.md §1.10):** rushdown,
  Taekwondo / spinning kicks, HP 88, walk 215, dmg ×0.85, jab 3f
  class, bandal kicks fast/safe, spins slow start-up (12–16f) with
  big damage/recovery, NO projectile anywhere (his →+L is the
  advancing Hunting Hawk double kick, 12f light / 14f heavy, −8 /
  −10 block, soft KD — the grappler/brawler rule). His four special
  slots map onto his bible's S1–S4 (S1 Dwi Huryeo Chagi as a STRIKE,
  14f, −13 block; S2 Sky Rocket as the DP STRIKE — a rising
  knee-to-kick with feet planted, NOT a dragon punch, AA invuln
  1–12f, −20 block, soft KD; S3 Tornado Sweep as a LOW STRIKE,
  13f, hard KD — NOT a command grab; S4 Hunting Hawk rush
  light+heavy). **No new engine kind was needed** for Min-jun: S1 is
  a strike, S3 is a low strike, S4 is a rush strike — all existing
  kinds. High kicks are allowed in exactly TWO named places (A4 hit
  4, S1); the overhead →+J does NOT use the head kick (01-4-4) — it
  uses 01-2-2 (ap chagi, body height, tagged high). B4 hit 1
  (chamber feint) is dmg 0 — the v0.7.7 non-hit rule. A3/A4 are
  atlas-only, as with Sora/Akira/Kenji; the A3 chain's
  knockdown-on-hit-3 is atlas-only too (kick4 has no KD for Min-jun,
  the ↓+K sweep is the real hard KD). Load bar now counts **54
  assets** (50 sheets + 4 stages). Known deviations (recorded in the
  atlas `known_flaws`): the throw uses the A1 bandal opener pose
  (needs a drawn throw frame later, as with Daichi/Sora/Kenji); the
  R1C4 finisher reads as a chambered knee rather than the extended
  roundhouse; B2 hit 4 reads as a back kick rather than a roundhouse;
  B2 hit 3's knee reads very high (it is a knee, not a kick); the S4
  wind-up feet lift a few pixels (a bounce, not a jump); the duck
  reads as a kneel; the dash forward reads as a run (the same class
  as Renji's dash-forward read); the dash-back frames are
  near-identical. Verified headless (see §7): `verify_minjun.py` —
  **76 passed, 0 failed, 0 console/page errors** (load bar 54/54,
  42 cards / 10 REAL / 32 COMING, every bible move asserted on real
  moveName + atlas anim + HP, S3 hard KD vs S4 soft KD, B4 feint
  dmg 0, fight to KO, pixels). Full regression suite all green:
  v0.7 96, Mei-Lin 49, Renji 50, Akira 52, Yuki 64, Daichi 80,
  gamepad 28, loadbar 12, dmg0 19, Sora 70, Kenji 89. (One Yuki
  check failed once during the regression run — a timing flake in
  the keyboard-driven chain walk; it passed clean on re-run with
  no code change.) Test maintenance in this pass (same as the
  v0.7.6 precedent): the nine older suites still expected Min-jun's
  pre-join counts, so their load-bar (49 → 54 assets, 50 sheets + 4
  stages), roster (9 → 10 REAL SPRITES, 33 → 32 SPRITE COMING) and
  stand-in-pick expectations were updated, and the v0.7 suite's
  stand-in fight pick moved Min-jun → Hana "Viper" Lee (faction 2
  2nd card, nth=15; Min-jun is real since v0.7.12). Pushed live to
  GitHub Pages (commit 437df4d; index.html, main.js, his
  atlas and all 5 sheets return 200).

---

## 6. Not yet wired / open items — be honest

### 6.1 Low / mid / high attack heights — WIRED UP in v0.7

`main.js`: every move in the `MOVES` tables carries its height, and
`takeHit()` resolves blocking against it (MECHAINCS.md §3). The old
`ATTACK_HEIGHT_TAGS` table and the `NOT WIRED UP YET` stub are gone —
deleted in v0.7, replaced by the move tables. The dormant tags'
deliberate differences from the live heights are resolved as: jab/blade
rush are now **mid** (were live high), cyclone kick/slash are now **high**
(were live mid), ground slam is now **low** (was live mid). One behaviour
change from the old table: a high attack no longer whiffs a ducking foe —
overheads and jump-ins are *supposed* to hit crouchers (that is the
high/low mix-up); the old whiff rule was a v0.1 quirk of the unwired table.

### 6.2 Not built at all

- No super meter (so NO meterless invincible reversal exists — see
  MECHAINCS.md §4; the DP is anti-air invulnerable only), no 2-player
  local versus.
- No walk-backwards distinct animation (walk plays the same frames
  flipped; dash_back covers the fast retreat).
- Ember has no drawn idle animation in his atlas (§2.10) — synthesized
  from 04-1-1 in code.
- Airborne poses float by design (rush launches, shuriken leap, jump
  tuck — §2.8 GROUND RULE exceptions); no y-offset in code for
  jump/uppercut/dive frames.
- Stand-in fighters have no special-combo finisher (L while the foe reels
  plays their cyclone special instead) and no drawn throw frame — see
  MECHAINCS.md §10. Both come with their real sheets.

### 6.3 Known inconsistencies to decide on (not fixed in v0.3)

- **Kage's facing is mixed across his own sheets.** His attack sheets
  (01–03) face RIGHT; his movement sheet (04) faces LEFT in the
  duck/idle rows (idle 04 R1C4 faces left, block 04 R2C1 faces right).
  The game flips by `facing`, so as P2 (CPU) Kage's idle/walk face the
  foe correctly, but as P1 his idle and walk face AWAY from the foe
  while his attacks face toward them. Fix options (needs the user's
  call): mirror the movement sheet to face right, or redraw it facing
  right. The v0.3 walk matches the idle as it stands (faces left) —
  do not "fix" the walk alone, it would then contradict the idle.
- Kage 01 R4C2 dual-katana X-slash (reads as a double-blade flourish).
- Kage 03 R4C1 shuriken charge excluded (cropped at the waist); R4C3
  stands in as the charge pose.
- Ember movement R2C4 is a falling pose repurposed as `hurt`, not a
  block. Ember's `block` uses only 3 frames (R2C1–C3).

### 6.4 Verification limits

- All verification is headless (Playwright/Chromium, `file://`).
  **Phone testing is still the verdict** — touch-button feel, the ▼
  button's thumb reach, and real-device performance are unproven.
- Touch buttons were tapped headlessly with synthetic pointer events
  (two-pointerId dispatch for ▼+BLK); a real thumb multi-touch hold
  has not been tested.

---

## 7. How to verify (v0.7 runbook)

1. `python3 fighting-game/verify/verify_v07.py` (Playwright/Chromium,
   `file://`): frame-data spot checks (jab advantage, sweep −12 or worse,
   DP −23/−17, throw tech window 8f); buffer test (press during blockstun
   fires on the first valid frame); wake-up tests (meaty beats mash, safe
   jump blocks DP, delayed wake-up breaks meaty timing); mix-up tests
   (sweep beats stand block / loses to crouch block, overhead beats crouch
   block, throw beats block / loses to jump); air tests (deep jump-in
   advantage, cross-up flips block direction, Kage air dash works, Ember
   has none); anti-air tests (DP beats jump-in, whiffed DP is punishable);
   zoning tests (fireball vs jump vs anti-air triangle); roster checks
   (all 42 fighters load and are selectable, a tournament ladder runs to
   a winner, a stand-in fight runs to KO); combo mechanic UNCHANGED
   (press-per-hit, 300 ms, no CHAIN OPEN); full fight to KO. Expect
   **zero console errors, zero page errors**. Screenshots in `verify/`.
2. Ground + frame-fit checks as in v0.5/v0.6 (kept in verify_v07.py for
   Ember/Kage: feet at y=478, no edge-touching cells).
3. `python3 fighting-game/verify/verify_gamepad.py` (v0.7.1): injects a
   mocked `navigator.getGamepads` (fake Xbox pad, driven from the test)
   — menu/HUD status line, D-pad + stick walk/duck, A jump, X punch
   (one press = one hit, holding X does NOT repeat), Y kick, RB + direction
   specials, LB dash + Kage air dash, B throw, LT block (normal = 0 chip,
   blast = 2 chip), disconnect → keyboard still works, pad-driven fight
   to KO. Zero console errors. No real controller was available headless
   — a real Xbox pad on a real browser is still the verdict for feel.
4. `python3 fighting-game/verify/verify_loadbar.py` (v0.7.1): fresh load
   shows the loading screen first, the bar advances on real asset loads
   (delayed images) and hits 100%, the percentage matches loaded/total,
   the menu appears after load with zero console errors; a blocked asset
   shows its name on the screen and the bar still reaches 100%.
5. Magenta check: `python3 fighting-game/verify/magenta_check.py` —
   composite the atlas frames onto magenta; body must show no magenta.
6. No APK step in v0.7 — browser delivery only. The old
   `apk/sync_apk_v06.py` + `build_apk.sh` are NOT run for v0.7.

## 8. How to rebuild the sprites (runbook)

1. Edit/generate a raw sheet (pure black background, no text).
2. Ember 01–04: `python3 fighting-game-spritesheet/v2/build_clean.py`
   Kage 01–04: `python3 fighting-game-spritesheet/ninja/clean/build_clean_kage.py`
   Walk: `python3 fighting-game-spritesheet/build_walk.py`
   (walk needs the rebuilt 04 sheets first — frame 1 comes from them).
3. **Size-normalize (required — do not skip):**
   `python3 fighting-game-spritesheet/normalize_size.py` — rescales
   every pose to the idle body height (SIZE RULE, §2.7). Re-running the
   clean builders alone reintroduces the per-pose fit-to-460 drift.
4. **Plant the feet (required — do not skip):**
   `python3 fighting-game-spritesheet/plant_feet.py` — shifts every
   grounded pose so its BODY bottom sits at cell y=478 (GROUND RULE,
   §2.8). The builders bottom-align by lowest pixel, which keys off
   stray fragments instead of boots — skipping this step reintroduces
   the floating bug.
5. `python3 fighting-game-spritesheet/merge_atlas.py` — regenerates
   both atlas JSONs and syncs the game asset copies + atlas JS.
6. Check the `*-clean-labeled.png` previews (checker, R/C labels, red
   ground line) and run the magenta check (§7 step 2).
   **EXTENSION RULE (§2.12) for every new fighter builder:** one
   uniform scale per sheet anchored to a reference upright pose at
   360px — never the per-pose fit box that shrinks wide strikes
   small. Stage F emits atlas `ext` rects for content past [14,498]
   at full body scale and fails loudly past the 512 cell; it never
   fit-scales the body down. `build_sooah.py` is the reference
   implementation (it also keys her blue-background sheets to black
   in stage A before the proven black-background stages run).
5. Update the atlas `known_flaws` if a flaw was fixed or introduced.
6. Bump the version in `main.js` (header comment + menu footer) and in
   `README.md`; add a history entry in §5 above.
