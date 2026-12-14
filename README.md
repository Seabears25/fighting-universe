# FIGHTING UNIVERSE — 2D Fighting Game v0.7.22

> **Play it:** https://seabears25.github.io/fighting-universe/ — browser only, keyboard / touch / Xbox controller.
>
> **Framework log:** `FRAMEWORK.md` is the canonical fallback document —
> sprite requirements, the full fighter inventory, how the game works,
> version history, and what is not yet wired up. Read it before changing
> sprites or rules. **Mechanics framework:** `MECHAINCS.md` — frame data,
> wake-up, mix-ups, air game, anti-air, zoning, character meta.
> **Roster:** `ROSTER.md` — 42 fighters, 6 factions.

A traditional 2D fighting game in an eastern urban world (Hong Kong /
Tokyo / Seoul neon city): **42 fighters in 6 factions** — Crimson Lotus
Triad, Kurogane-kai, Night Dogs, Soryu Corporation, Baekdu Group, and the
Special Combat Unit. Ember (red-fire brawler), Kage (masked ninja),
Mei-Lin (Wing Chun, butterfly knives), Renji (Kendo/Iaido, laser
sword) and Akira (Karate, bare fists and MMA gloves) use their real
sprite sheets; Yuki (Aikido/Judo, tonfa, white kimono over dark hakama)
uses her real sprite sheet; Daichi (Sumo/Judo, bare hands, massive, street
clothes, topknot) uses his real sprite sheet; Sora (Ninjutsu, twin kunai,
hooded, crow-feather trim, purple-grey) uses her real sprite sheet; Kenji
(Chain whip / rope dart, long coat, sunglasses at night, cigarette never
lit) uses his real sprite sheet; Min-jun (Taekwondo / spinning kicks,
neon-green/black tracksuit, white sneakers, bleached hair) uses his real
sprite sheet; Hana (Hapkido / knives and joint locks, black crop top with
neon green trim, dark cargo pants, snake tattoo on the arm) uses her real
sprite sheet; Tae (Ssireum / boxing, weighted gloves, bomber jacket) uses
his real sprite sheet; Soo-ah (Jeet Kune Do / nunchaku, hoodie up, quiet,
fast hands) uses her real sprite sheet; Jae (Muay Thai / elbows and knees,
bare chest, sak yant tattoos, shorts) uses his real sprite sheet; Eun (Silat / twin kerambit, hood, deep low crouch) uses her real sprite sheet; Dong-hyuk "Preacher" Bae (street boxing, barbed-wire bat in the rear hand, long coat, prayer beads) uses his real sprite sheet; Rei "Unit-7" Amamiya (kenjutsu/iaido, laser sword staged as a katana, white armour suit, glowing cyan seams, expressionless) uses her real sprite sheet; Kazuo "Director" Soryu (karate and pistol, tailored navy suit, loose blue tie, pistol holstered at the hip — zoning by karate pokes, one point-blank shot) uses his real sprite sheet; Mika "Circuit" Ito (boxing with electric gloves, bodysuit with cables, shaved side of the head, sparks on contact only — no kicks, no projectile) uses her real sprite sheet; Takeshi "Wall" Ono (ex-military riot staff held two-handed, heavy armour vest, buzz cut, stands still — grappler, no projectile, belt baton never drawn) uses his real sprite sheet; the other 22 are temporary canvas-drawn stand-ins
(the select screen says "SPRITE COMING") — real art comes one fighter at a
time. Flat ground, no platforms, no stocks, no launch-KO. Best of 3 rounds,
99-second timer. Browser only from v0.7 — no APK.

## How to run

Open `index.html` in a browser — no server needed, `file://` works.
Best on a landscape screen (phone sideways or desktop).

## How to play

1. **Pick a mode.** ARCADE — TOURNAMENT (a 5-opponent ladder across the
   factions) or VS CPU — SINGLE FIGHT.
2. **Pick your fighter.** All 42, grouped by faction, with style, weapon
   and archetype shown. Tap ⚙ to set CPU difficulty (Easy / Normal /
   Hard / Training), then APPLY.
3. **Pick a stage.** Neon Dojo Rooftop is the home stage; Solar
   Foundry, Neon District and Void Engine are from RANGER CLASH.
4. **Fight.** First to 2 rounds wins the match. In Arcade, win the match
   to advance the ladder; win all five and you are Champion of the City.

### Controls

| Action | Keyboard | Touch | Xbox controller |
|---|---|---|---|
| Walk | A / D or ← / → | ◀ ▶ buttons (now a real drawn walk cycle, not the dash frames) | D-pad or left stick (0.30 deadzone; D-pad wins if both held) |
| Jump | W / ↑ / Space | JMP | A |
| Duck | S / ↓ | ▼ button, under the ◀ ▶ pair | D-pad ↓ or left stick ↓ |
| Low block | S / ↓ + BLK (or hold Back + ↓) | ▼ + BLK (or hold ◀/▶ away + ▼) — crouching while blocking blocks low | ↓ + LT (or hold Back + ↓) |
| Block | Hold Back (away from foe) or BLK button | BLK (hold) | Hold Back, or hold LT |
| Dash | Shift | DSH | LB |
| Punch (jab-rush string) | J — one press = ONE hit | P — one press = ONE hit | X — one press = ONE hit |
| Kick (kick string) | K — one press = ONE hit | K — one press = ONE hit | Y — one press = ONE hit |
| Crouch attack | ↓ + J (Ember's anti-air heavy / Kage's 6P slash) | ▼ + P | ↓ + X |
| Sweep (low) | ↓ + K | ▼ + K | ↓ + Y |
| Overhead (beats crouch block) | → + J | ▶ + P while facing the foe | → + X while facing the foe |
| Step kick | → + K | ▶ + K while facing the foe | → + Y while facing the foe |
| Throw (tech with your own throw) | J + K together, or T | THR | B |
| Air dash (Kage only) | Shift in the air | DSH in the air | LB in the air |
| Special | L | S | RB |
| Pause | P or Esc | II PAUSE button | Start |

The controller drives player 1 (this is 1P vs CPU — there is no local
2-player versus). Plug it in and it just works: the menu and HUD show
"🎮 Controller connected", and pulling it out falls back to keyboard /
touch with nothing to restart. Right stick, RT and Back/View do nothing.
Keyboard, touch and controller all feed the same inputs, so the 6-frame
input buffer, the press-per-hit combo window and the wake-up rules apply
to the pad exactly as they do to the keyboard.

**Startup:** before the menu appears, a loading screen shows the real
asset load — a bar, a percentage and the asset currently loading (90
sprite sheets + 4 stage images = 94 files). If a file fails to load it
is retried once, then the game continues without it and says which file
is missing in plain words on the loading screen. The bar never hangs.

Specials on L, with a direction held:
- **L alone** — Uppercut (anti-air; Ember 5f, −23 on block)
- **↓ + L** — Ground Slam (low, knocks down)
- **→ + L** — Blast / Shuriken, light version (slow projectile, fast recovery)
- **↓→ + L** — Blast / Shuriken, heavy version (fast projectile, more recovery)
- **← + L** — Cyclone Kick / Cyclone Slash

**Finisher:** land a punch/kick chain, and while the foe is still reeling
press L — a special-combo finisher (Shadow/Ember Rush, Cyclone, Slam, Flurry,
cycling in order). The HUD shows "FINISHER READY — L" when it is available.
(Stand-in fighters have no finisher sheets yet — L while the foe reels plays
their cyclone special instead.)

### Combos — press-per-hit (v0.4)

One press of J or K plays **one hit** of the punch/kick string — not the
whole string. To keep the combo going, **press the same button again
quickly, within 0.3 seconds** of the last hit landing: the next hit in the
string plays. A 3-hit string takes 3 presses; a 5-hit string takes 5.
**Wait too long and the chain drops** — the next press starts over at hit 1.
There is no on-screen prompt for the window (the "CHAIN OPEN" HUD text was
removed in v0.5) — you feel the timing. Mashing fast still only advances one
hit per press (no auto-play), and the
chain never goes past the string's last hit. Getting hit, blocking a hit,
jumping, dashing, or throwing a special all drop the chain. The CPU plays
by the same rule — its combo presses go through the same 0.3s window.
Specials and the finisher are unchanged: one press = one special.

### Rules (v0.7 — see MECHAINCS.md for the full framework)

- **Frame data for every move** (startup / active / recovery, hitstun >
  blockstun). Jab 3–5f, sweep −12 or worse with knockdown, DP −23 or worse
  on block. −3 or worse is punishable.
- **Low / mid / high is WIRED UP.** Stand block beats mid and high, loses
  to low. Crouch block beats low and mid, loses to high (overheads and
  jump-ins). A sweep beats a standing block; an overhead beats a crouch
  block. Cross-ups flip the block direction.
- **Chip damage only from specials and projectiles — and chip can never KO.**
  Normals chip nothing.
- **Throws** (J+K together, T, or THR) are unblockable, 5f startup, short
  range, techable in an 8f window. Throw beats block, loses to jump,
  backdash, and a strike that is active when it connects.
- **Wake-up:** soft knockdown 40f, hard 52f, one delayed wake-up (+10f),
  3f wake-up invulnerability. There is NO meterless invincible reversal —
  the DP is anti-air invulnerable only, so a grounded meaty beats a
  wake-up DP.
- **Air game:** jump-ins are overheads, advantage scales with depth and is
  capped (+8 on block). Kage's air kick is a true cross-up and he has an
  air dash; Ember has neither.
- **Tight controls:** 6f input buffer (presses during blockstun and
  hitstop are remembered), 4f pre-jump, 2f landing recovery, walk starts
  frame 1, dash cancels into block/attack at 8f.
- Hitstun, blockstun and knockback scale with the hit. HP 0 = K.O., round
  to the other fighter. Timer at 0 = higher HP takes the round.
- Pause with P or Esc (resume from the panel button), or the II PAUSE button.

## Fighters

- **Ember** — red-fire brawler. 71 frames, 19 animations. Heavy damage up
  close, slower walk. Specials: Ember Uppercut, Ember Cyclone Kick,
  Ember Ground Slam, Ember Blast.
- **Kage** — masked ninja, katana, purple shadow smoke. 67 frames,
  20 animations. Faster, longer reach, shuriken projectile. Specials:
  Shadow Uppercut, Shadow Cyclone Slash, Shadow Ground Slam,
  Shadow Shuriken Blast. Note: the shuriken charge pose in the source sheet
  was cropped at the waist, so the recovery-guard pose stands in as the
  charge (see the Kage atlas notes).
- **Renji** — Kendo / Iaido, laser sword, tailored black suit. 68 frames,
  20 animations. Shoto with 4–6f draw cuts, sweep, overhead, Kiriage
  rising cut, Ukenagashi parry, Nukitsuke rekka and the long-reach
  Oikakegiri thrust. Specials: Kiriage, Ukenagashi Parry, Nukitsuke
  Rekka, Oikakegiri Thrust. No projectile — his →+L is the advancing
  thrust, not a blast.
- **Akira** — Karate, bare fists and MMA gloves, open gi top, full-back
  irezumi. 68 frames, 20 animations. Brawler with 5f jab class, gyaku
  zuki 5–7f +2/−2, mawashi geri body 9f −4, ashi barai sweep 10f −12
  hard KD, Tsukiage DP 6f AA invuln 1–12f. Specials: Tsukiage Cannon,
  Soto Uke Parry, Kumite Grab, Gyaku Zuki Cannon. No projectile — his
  →+L is the advancing rush, not a blast.
- **Yuki** — Aikido / Judo, tonfa in each hand, white kimono over dark
  hakama, calm. 68 frames, 20 animations. Grappler with 6f jab class,
  tonfa strikes 6–8f +2/−2, de-ashi-barai sweep 10f −12 hard KD,
  overhead (gyakute-mochi thrust) 20f reactable, command grabs 5f /
  85px / 14 dmg / hard KD. Specials: Kotegaeshi Grab, Ukenagashi Parry,
  Shihonage Grab, Koshinage (DP). No projectile — her →+L is the
  advancing irimi step into kotegaeshi, not a blast.
- **Kenji** — Zoner, chain whip / rope dart, long coat, sunglasses at
  night, cigarette never lit. 68 frames, 20 animations. Zoner with 5f
  jab class, chain strikes 5–9f +2/−2, chain sweep 10f −12 hard KD,
  overhead (high thrust) 20f reactable, dash forward the shortest in
  the game and dash back the longest. Specials: Nine Sections Rekka,
  Coil Guard Parry, Long Drag Grab (200px reach, soft KD), Rising Dart
  (DP). No projectile — his →+L is the advancing rekka, not a blast.
- **Min-jun** — Rushdown, Taekwondo / spinning kicks, neon-green/black
  tracksuit, white sneakers, bleached hair. 68 frames, 20 animations.
  Rushdown with 3f jab class, bandal kicks fast/safe, spins slow
  start-up (12–16f) with big damage/recovery. Specials: Dwi Huryeo
  Chagi (spinning hook kick, head height), Sky Rocket (DP, rising
  knee-to-kick, feet planted), Tornado Sweep (spinning low sweep, hard
  KD), Hunting Hawk (advancing double kick). No projectile — his →+L
  is the advancing double kick, not a blast. High kicks in exactly two
  named places only (A4 hit 4, S1); every other kick is body height or
  below.

All fifteen real fighters use their real drawn frames from the clean-grid sheets in
`assets/ember/`, `assets/kage/`, `assets/meilin/`, `assets/renji/`, `assets/akira/`, `assets/yuki/`, `assets/daichi/`, `assets/sora/`, `assets/kenji/`, `assets/min-jun/`, `assets/hana/`, `assets/tae/` and `assets/soo-ah/` — no poses were invented for the game.
**Walk is a variation of the idle stance (v0.3):** walk frame 1 IS the idle
cell, frames 2–4 are small idle-stance steps, guard up, loops back to idle.
Dash still uses the dash frames as a quick burst. Idle is the ready stance
from the movement sheet (Kage 04 R1C4; Ember's is synthesized from 04 R1C1
in code — see `FRAMEWORK.md` §2.9).
**Every sprite's body is fully solid (v0.3 FILL RULE):** the old key made
dark clothing see-through — Kage's navy gi was full of pinholes and the
v0.2 walk sheets were nearly transparent. Fixed: body pixels are opaque,
purple shadow-smoke stays wispy by design.
**Sprites stay the same size in every animation (v0.4 SIZE RULE):** every
pose is rescaled in its cell so its body height equals the idle body height
— walk steps no longer grow 23% over idle, Kage's special moves no longer
shrink to half size. Wide horizontal poses (a lunge, a spin) and the deep
crouch are left alone by design: their bodies are already the right size,
just lying sideways / crouched.
**Fighters stand planted on the floor (v0.5 GROUND RULE):** every grounded
pose's body bottom sits at cell y=478, so boots touch the stage floor —
Ember's idle used to float ~7px because the old bottom-align keyed off a
stray debris fragment instead of the boot. Stage floors are the painted
platform tops + 8px (Ranger's own measurement): Dojo 0.80, Solar 0.641,
Neon 0.730, Void 0.639. A soft ground shadow sits under each fighter.
**Every combo frame fits its cell (v0.6 FRAME FIT RULE):** the full pose —
body, weapon and FX — sits inside its 512px cell with ~14px clear margin,
so slash arcs, cyclone rings and slam bursts no longer clip at the cell
edge mid-combo. Kage's 13 widest special frames were fit-scaled ~5%
(0.945–0.949) to fit; Ember needed no scaling. The fit also removed a
second Kage head that flashed at the fighter's feet in the Shadow Rush
launch frame, and a straight dark band under the feet in Kage's special
moves. Feet stay planted, frame counts unchanged (Ember 71, Kage 67),
combo timing unchanged.

## Stages

- **Neon Dojo Rooftop** — new stage for this game, generated for it: a flat
  wooden rooftop at dusk, torii gate, lanterns, neon city behind. No
  platforms, one clear ground line.
- **Solar Foundry, Neon District, Void Engine** — from RANGER CLASH. Their
  floating platforms are background only; the fight happens on the main
  platform's flat top.

## Tech

- Pocket 1.0.0 (`pocket.js`) + the game-shipped VDom (`vdom.js`), same
  patterns as RANGER CLASH: two-step menu, gear popup with APPLY/CANCEL,
  on-screen touch buttons via Pocket `Button` (pointer-driven — VDom
  `onClick` never fires inside a Pocket game, so menus use `onPointerDown`).
- `file://` forces the Canvas2D renderer (WebGL textures taint on file://);
  served over http(s) it uses WebGL. Same game either way.
- Atlases are embedded as JS (`assets/ember-atlas.js`, `assets/kage-atlas.js`,
  `assets/meilin-atlas.js`, `assets/renji-atlas.js`, `assets/akira-atlas.js`, `assets/yuki-atlas.js`, `assets/daichi-atlas.js`, `assets/sora-atlas.js`, `assets/kenji-atlas.js`, `assets/minjun-atlas.js`)
  so no fetch is needed on `file://`.
- Test hook: open `index.html?test=1` to jump straight into a fight
  (Ember vs Kage CPU, Normal, Dojo). The fight scene is exposed as
  `window.__FG` for automation.

## Files

- `index.html` — menu/HUD CSS + script tags
- `main.js` — the whole game (menu, fighters, fight, CPU, HUD)
- `pocket.js`, `vdom.js` — engine + VDom (copied from RANGER CLASH)
- `assets/ember/`, `assets/kage/`, `assets/meilin/`, `assets/renji/`, `assets/akira/`, `assets/yuki/`, `assets/daichi/`, `assets/sora/`, `assets/kenji/`, `assets/min-jun/`, `assets/hana/`, `assets/tae/`, `assets/soo-ah/`, `assets/jae/`, `assets/eun/`, `assets/dong-hyuk/`, `assets/rei/`, `assets/kazuo/`, `assets/mika/`, `assets/takeshi/` — clean-grid sprite sheets
- `assets/ember-atlas.js`, `assets/kage-atlas.js`, `assets/meilin-atlas.js`, `assets/renji-atlas.js`, `assets/akira-atlas.js`, `assets/yuki-atlas.js`, `assets/daichi-atlas.js`, `assets/sora-atlas.js`, `assets/kenji-atlas.js`, `assets/minjun-atlas.js`, `assets/hana-atlas.js`, `assets/tae-atlas.js`, `assets/sooah-atlas.js`, `assets/jae-atlas.js`, `assets/eun-atlas.js`, `assets/dong-hyuk-atlas.js`, `assets/rei-atlas.js`, `assets/kazuo-atlas.js`, `assets/mika-atlas.js`, `assets/takeshi-atlas.js` — frame/animation data
- `assets/stages/` — 4 stage backgrounds

## Known limits (v0.7.22)

- No super meter (so no metered invincible reversal), no 2-player local versus.
- The other 22 fighters are temporary canvas-drawn stand-ins — real sprite
  sheets get drawn one fighter at a time (Mei-Lin was the first, v0.7.2;
  Renji the second, v0.7.3; Akira the third, v0.7.4; Yuki the fourth, v0.7.5; Daichi the fifth, v0.7.8; Sora the sixth, v0.7.10; Kenji the seventh, v0.7.11; Min-jun the eighth, v0.7.12; Hana the ninth, v0.7.13; Tae the tenth, v0.7.14; Soo-ah the eleventh, v0.7.15; Jae the twelfth, v0.7.16; Eun the thirteenth, v0.7.17; Dong-hyuk the fourteenth, v0.7.18; Rei the fifteenth, v0.7.19; Kazuo the sixteenth, v0.7.20; Mika the seventeenth, v0.7.21; Takeshi the eighteenth, v0.7.22).
  Stand-ins have no special-combo finisher and no drawn throw frame yet
  (see MECHAINCS.md §10).
- The CPU is a fair sparring partner, not a combo master — it walks in,
  attacks, blocks and dashes, and whiffs decisions on Easy.
- Sprite sheets are full-resolution 512px cells (~70 MB of PNGs) for the
  twenty real fighters.
