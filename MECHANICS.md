# FIGHTING UNIVERSE — Mechanics Framework (MECHAINCS.md)

The per-game mechanics framework for this game (v0.7). The user's standing
rule (Oct 28 2026): game mechanics live in their OWN per-game mechanics
framework, not in the progression framework — this file is that framework.
FRAMEWORK.md is the fallback log (sprites, game structure, version history);
this file is the rules of fighting. If the code and this file disagree, the
code wins — then fix this file.

Sources: the research report
`~/workspace/research_notes/fighting-game-core-mechanics-20261204-2031/report.md`
(Street Fighter 6 / Guilty Gear Strive / KOF XV / MK1 standard rules, read
Dec 4 2026). Numbers below are applications of those standard rules to
Ember and Kage, not quotes from any one game.

Notation: 1 frame (1f) = 1/60 s. The Pocket loop is a fixed 60 Hz step, so
one `Fighter.update()` call is exactly one frame. "5f startup" means the
hitbox appears on frame 5. All timings are whole frames.

---

## 1. Frame data — one table per fighter

Every move: startup / active / recovery, hitstun / blockstun (frames),
damage, height, reach. Hitstun is ALWAYS longer than blockstun for the same
move — that gap is what makes combos possible on hit but only pressure on
block. Frame advantage on the first active frame:
`adv = stun − (recovery + active − 1)`. Later active frames add +1 advantage
per frame (meaty). **−3 or worse is punishable** (fastest attack is 3f).

In code: `MOVES` per fighter in `main.js` (`EMBER_MOVES`, `KAGE_MOVES`,
`MEILIN_MOVES`, `RENJI_MOVES`,
`buildArchetypeMoves()` for the 26 stand-ins). `adv(move, onHit)` is exposed
as `window.FG_ADV` for the tests.

### 1.1 Ember — shoto (HP 100, walk 165 px/s, damage ×1.00)

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 4 | 2 | 9 | 13 | 9 | 4 | mid | 100 | +3 | −1 | chain hit 1 |
| Jab 2 | J | 4 | 2 | 10 | 14 | 10 | 5 | mid | 100 | +3 | −1 | chain hit 2 |
| Jab 3 | J | 5 | 2 | 10 | 15 | 10 | 6 | mid | 100 | +4 | −1 | chain hit 3 |
| Jab 4 | J | 5 | 3 | 11 | 16 | 11 | 7 | mid | 105 | +3 | −1 | chain hit 4 |
| Jab 5 | J | 6 | 3 | 12 | 17 | 11 | 8 | mid | 105 | +3 | −2 | chain hit 5 (last) |
| Kick 1 | K | 7 | 3 | 12 | 16 | 11 | 5 | mid | 115 | +2 | −2 | chain hit 1 |
| Kick 2 | K | 8 | 3 | 13 | 17 | 12 | 6 | mid | 115 | +2 | −2 | chain hit 2 |
| Kick 3 | K | 8 | 3 | 14 | 18 | 12 | 7 | mid | 115 | +2 | −3 | chain hit 3 |
| Kick 4 | K | 9 | 3 | 15 | 19 | 12 | 5 | mid | 120 | +2 | −4 | chain hit 4 |
| Kick 5 | K | 10 | 4 | 16 | 20 | 13 | 10 | mid | 120 | +1 | −4 | chain hit 5 (last) |
| Crouch HP | ↓+J | 9 | 4 | 14 | 23 | 13 | 9 | mid | 110 | +6 | −4 | anti-air, tall hitbox |
| Sweep | ↓+K | 10 | 3 | 22 | — | 12 | 9 | low | 115 | KD | −12 | hard knockdown |
| Overhead | →+J | 22 | 3 | 16 | 20 | 14 | 10 | high | 100 | +2 | −4 | reactable (22f) |
| Step kick | →+K | 9 | 3 | 12 | 16 | 10 | 8 | mid | 125 | +2 | −4 | advancing mid |
| Uppercut (DP) | L | 5 | 4 | 32 | 30 | 12 | 14 | high | 115 | KD | −23 | AA invuln 1–14f, soft KD |
| Cyclone kick | ←+L | 12 | 6 | 20 | 22 | 14 | 12 | high | 140 | −3 | −11 | |
| Ground slam | ↓+L | 14 | 4 | 24 | 24 | 14 | 18 | low | 150 | −3 | −13 | soft KD |
| Blast (light) | →+L | 14 | — | 20 | 16 | 14 | 10 | mid | — | — | — | slow projectile 300 px/s, total 34f |
| Blast (heavy) | ↓→+L | 12 | — | 32 | 18 | 14 | 12 | mid | — | — | — | fast projectile 480 px/s, total 44f |
| Air jab | air J | 5 | 6 | — | 14 | 10 | 5 | high | 105 | — | — | air-to-air capable |
| Air kick (jump-in) | air K | 7 | until landing | — | 18 | 14 | 9 | high | 115 | — | — | deep = more advantage, capped +8 block / +10 hit |
| Throw | J+K / T / THR | 5 | 3 | 20 | — | — | 8 | throw | 70 | KD | — | hard KD, tech window 8f |

### 1.2 Kage — rushdown assassin (HP 88, walk 215 px/s, damage ×0.85)

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Blade 1 | J | 3 | 2 | 8 | 12 | 8 | 4 | mid | 100 | +3 | −1 | chain hit 1 (3f jab) |
| Blade 2 | J | 4 | 2 | 9 | 13 | 9 | 5 | mid | 100 | +3 | −1 | chain hit 2 |
| Blade 3 | J | 4 | 2 | 10 | 14 | 9 | 6 | mid | 100 | +3 | −2 | chain hit 3 |
| Blade 4 | J | 5 | 3 | 11 | 15 | 10 | 7 | mid | 105 | +2 | −2 | chain hit 4 (last) |
| Kick 1 | K | 6 | 3 | 11 | 15 | 10 | 5 | mid | 120 | +2 | −2 | chain hit 1 |
| Kick 2 | K | 7 | 3 | 12 | 16 | 11 | 6 | mid | 120 | +2 | −2 | chain hit 2 |
| Kick 3 | K | 7 | 3 | 13 | 17 | 11 | 7 | mid | 120 | +2 | −3 | chain hit 3 |
| Kick 4 | K | 9 | 4 | 15 | 19 | 12 | 10 | mid | 125 | +1 | −4 | chain hit 4 (last) |
| Crouch slash (6P) | ↓+J | 6 | 3 | 12 | 14 | 10 | 5 | mid | 105 | 0 | −4 | upper-body invuln 1–6f vs air, no KD |
| Sweep | ↓+K | 9 | 3 | 21 | — | 11 | 8 | low | 120 | KD | −13 | hard knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 105 | +2 | −4 | reactable (20f) |
| Step slash | →+K | 8 | 3 | 12 | 17 | 11 | 8 | mid | 130 | +3 | −3 | advancing mid |
| Shadow uppercut | L | 6 | 3 | 26 | 28 | 11 | 12 | high | 120 | KD | −17 | AA invuln 1–10f, soft KD — weaker DP |
| Cyclone slash | ←+L | 11 | 6 | 19 | 21 | 13 | 12 | high | 145 | −3 | −11 | |
| Ground slam | ↓+L | 13 | 4 | 23 | 23 | 13 | 18 | low | 155 | −3 | −13 | soft KD |
| Shuriken (light) | →+L | 14 | — | 20 | 16 | 14 | 10 | mid | — | — | — | slow projectile 320 px/s, total 34f |
| Shuriken (heavy) | ↓→+L | 12 | — | 32 | 18 | 14 | 12 | mid | — | — | — | fast projectile 500 px/s, total 44f |
| Air jab | air J | 4 | 6 | — | 13 | 9 | 4 | high | 105 | — | — | air-to-air capable |
| Air kick (cross-up) | air K | 6 | until landing | — | 17 | 13 | 8 | high | 120 | — | — | TRUE cross-up; capped +8 block / +10 hit |
| Throw | J+K / T / THR | 5 | 3 | 20 | — | — | 8 | throw | 70 | KD | — | hard KD, tech window 8f |

### 1.3 Mei-Lin — rushdown, Wing Chun / Baat Jaam Dao (HP 88, walk 215 px/s, damage ×0.85)

First fully real fighter after Ember/Kage (v0.7.2) — the template for
all 37 stand-in replacements. Bible: `characters/meilin.md`. Fastest
normals in the 3–5f class, chip on blocked cuts, **no projectile**,
dash-in + parry approach. No air dash; true cross-up air kick.

| Move | Startup | Active | Recovery | On block | Damage | Notes |
|---|---|---|---|---|---|---|
| jab1–5 (chain) | 3/4/4/5/5 | 2/2/2/3/3 | 8–12 | +3…−1 | 4–8 | A1 Lin Wan Kuen, mid |
| kick1–5 (chain) | 6/7/7/9/10 | 3/3/3/4/4 | 11–16 | +?/−? | 5–10 | A2 Pak Sao Trap, mid |
| Crouch attack ↓+J | 6 | 3 | 12 | +0/−4 | 5 | 6P-style, upper-body invuln 1–6f vs air, mid |
| Sweep ↓+K | 9 | 3 | 21 | −13 | 8 | low, hard knockdown (A3 frame 2) |
| Overhead →+J | 20 | 3 | 15 | −? | 9 | high, reactable 20f (A1 frame 2) |
| Step kick →+K | 8 | 3 | 12 | +3/−3 | 8 | mid, reach 130 (A4 frame 3) |
| S4 Lau Cham (L) | 6 | 3 | 26 | −17 | 12 | high, AA invuln 1–10f, soft KD, chip. Feet stay planted — NOT a Shoryuken |
| S2 Chi Sao parry (←+L) | 8 | 12 | 24 | — | 0 | **NEW kind 'parry'** — see below |
| S3 Kop Cham grab (↓+L) | 14 | 3 | 24 | — | 10 | command grab (kind 'throw'), reach 85, hard KD, tech window applies |
| S1 rekka light (→+L) | 12 | 4 | 20 | −8 | 12 | RUSH strike (advances 260 px/s), NOT a projectile, chip, soft KD |
| S1 rekka heavy (↓→+L) | 14 | 4 | 26 | −10 | 14 | same animation, more damage/recovery |
| Air jab (air J) | 4 | 6 | — | — | 4 | high, anti-air |
| Air kick (air K) | 6 | 99 | — | — | 8 | high, **true cross-up** |
| Throw (J+K / T) | 5 | 3 | 20 | — | 8 | range 70, hard KD, techable |

**Slot mapping (her bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S4 Lau Cham scoop; cyclone slot (←+L) → S2 Chi Sao
parry; slam slot (↓+L) → S3 Kop Cham command grab; blast slots (→+L /
↓→+L) → S1 Baat Cham Dao rekka as RUSH strikes. The engine's generic
blast slot is a projectile for other fighters — for Mei-Lin it is an
advancing strike by bible override (MECHANICS.md §1.3 vs consistency
bans, resolved per-fighter; code still has the old projectile slot for
everyone else).

**Chi Sao parry (S2) — the first parry in the game.** While Mei-Lin is
inside the parry move's 12f active window, a high/mid melee strike that
WOULD have connected is caught: the attacker is stunned 30f (no damage,
no combo, chain reset), Mei-Lin cancels to neutral with advantage (gold
spark + beep). Never vs lows, never vs throws, never vs projectiles
(projectiles call `takeHit` directly and never pass through the parry
check). A jump-in IS catchable (height 'high') — the attacker is grounded
first so nobody hangs frozen in the air. Whiffed parry: 24f recovery,
fully punishable. The parry has no hitbox of its own — the attack update
excludes kind 'parry' from `tryMeleeHit`, and the catch is resolved in
`tryMeleeHit` after the range/facing/air checks, before `takeHit`.

### 1.4 Renji — shoto, Kendo / Iaido (HP 100, walk 175 px/s, damage ×1.00)

Second real fighter after Mei-Lin (v0.7.3). Bible:
`characters/renji-mori.md`. Draw cuts 4–6f startup, +3 hit / −1 block;
**no projectile anywhere** — his →+L is the advancing Oikakegiri thrust,
not a blast. No air dash; no cross-up air kick.

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 4 | 2 | 9 | 13 | 9 | 4 | mid | 100 | +3 | −1 | chain hit 1 (A1 Shohatto) |
| Jab 2 | J | 4 | 2 | 10 | 14 | 10 | 5 | mid | 100 | +3 | −1 | chain hit 2 |
| Jab 3 | J | 5 | 2 | 10 | 15 | 10 | 6 | mid | 100 | +4 | −1 | chain hit 3 |
| Jab 4 | J | 5 | 3 | 11 | 16 | 11 | 7 | mid | 105 | +3 | −2 | chain hit 4 |
| Jab 5 | J | 6 | 3 | 12 | 17 | 11 | 8 | mid | 105 | +3 | −3 | chain hit 5 (last) |
| Kick 1 | K | 7 | 3 | 12 | 16 | 11 | 5 | mid | 115 | +2 | −3 | chain hit 1 (A2 Men Kote Do) |
| Kick 2 | K | 8 | 3 | 13 | 17 | 12 | 6 | mid | 115 | +2 | −3 | chain hit 2 |
| Kick 3 | K | 8 | 3 | 14 | 18 | 12 | 7 | mid | 115 | +2 | −4 | chain hit 3 |
| Kick 4 | K | 9 | 3 | 15 | 19 | 12 | 5 | mid | 120 | +2 | −5 | chain hit 4 |
| Kick 5 | K | 10 | 4 | 16 | 20 | 13 | 10 | mid | 120 | +1 | −6 | chain hit 5 (last) |
| Crouch HP | ↓+J | 9 | 4 | 14 | 23 | 13 | 9 | mid | 110 | +6 | −4 | anti-air (Kiriage dip frame 03-3-1) |
| Sweep | ↓+K | 10 | 3 | 22 | — | 12 | 9 | low | 115 | KD | −12 | hard knockdown (A3 frame 3, ashi-barai) |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 105 | +2 | −4 | reactable (20f), men cut (A2 frame 1) |
| Step kick | →+K | 9 | 3 | 12 | 16 | 10 | 8 | mid | 125 | +2 | −4 | advancing mid, morote-tsuki (A4 frame 3) |
| Kiriage (DP) | L | 6 | 3 | 29 | 28 | 11 | 12 | high | 120 | KD | −20 | S3, AA invuln 1–12f, soft KD, chip. Feet stay planted — NOT a Shoryuken |
| Ukenagashi parry | ←+L | 8 | 12 | 24 | — | — | 0 | mid | 0 | — | — | S2, **kind 'parry'** — see below |
| Nukitsuke rekka | ↓+L | 12 | 4 | 20 | 22 | 14 | 12 | mid | 130 | −1 | −9 | S1, RUSH strike, NOT a projectile, chip, soft KD |
| Oikakegiri (light) | →+L | 14 | 4 | 24 | 22 | 14 | 12 | mid | 160 | −5 | −13 | S4, RUSH thrust, longest reach, chip, soft KD |
| Oikakegiri (heavy) | ↓→+L | 12 | 4 | 30 | 24 | 14 | 14 | mid | 165 | −9 | −19 | S4, same thrust, more damage/recovery |
| Air jab | air J | 5 | 6 | — | 14 | 10 | 5 | high | 105 | — | — | air-to-air capable |
| Air kick (jump-in) | air K | 7 | until landing | — | 18 | 14 | 9 | high | 115 | — | — | deep = more advantage, capped +8 block / +10 hit |
| Throw | J+K / T / THR | 5 | 3 | 20 | — | — | 8 | throw | 70 | KD | — | hard KD, tech window 8f |

**Slot mapping (his bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S3 Kiriage rising cut; cyclone slot (←+L) → S2
Ukenagashi parry; slam slot (↓+L) → S1 Nukitsuke rekka as a RUSH strike;
blast slots (→+L / ↓→+L) → S4 Oikakegiri thrust as RUSH strikes (light +
heavy). **S1/S4 decision:** the bible gives S1 as "(QCF, rekka ×3)" and
S4 as "(→+L — pursuing cut)", and states twice that →+L is the advancing
Oikakegiri thrust, not a blast. The engine's four special slots are
uppercut / cyclone / slam / blast-light / blast-heavy; the blast slots
take the S4 thrust pair (the only two-form special), and the slam slot
takes S1 in its single ↓+L form. S1 therefore has ONE form in-game, not
a light+heavy pair — the light+heavy pair belongs to S4. If the parent
redirects, S1 could move to the blast slots and S4 to the slam slot
instead; the atlas has all four S1–S4 animations either way.

**Ukenagashi parry (S2) — the second parry in the game.** Same resolution
as Mei-Lin's Chi Sao parry (§1.3): while Renji is inside the parry move's
12f active window, a high/mid melee strike that WOULD have connected is
caught — the attacker is stunned 30f (no damage, no combo, chain reset),
Renji cancels to neutral with advantage (gold spark + beep). Never vs
lows, never vs throws, never vs projectiles. Whiffed parry: 24f recovery,
fully punishable. Kind 'parry', resolved in `tryMeleeHit` (see §1.3).

### 1.5 Akira — brawler, Karate (HP 105, walk 170 px/s, damage ×1.05)

Third real fighter after Renji (v0.7.4). Bible:
`characters/akira-sato.md`. Honest fundamentals: hardest-hitting normals
(damage ×1.05) to pay for the shortest reach in the game. Jab class 5f;
gyaku zuki 5–7f startup, +2 hit / −2 block; mawashi geri body 9f, −4
block; sweep (ashi barai) 10f, −12, hard knockdown; overhead (mawashi
zuki) 20f, reactable; Tsukiage DP 6f, AA invuln 1–12f, −20 block.
**No projectile anywhere** — his →+L is the Gyaku Zuki Cannon advancing
rush (12f startup, 4f active, 19f recovery, −8 block, soft KD — the
grappler/brawler rule, §1.3). No air dash; no cross-up air kick.

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 5 | 2 | 9 | 13 | 9 | 4 | mid | 100 | +3 | −1 | chain hit 1 (A1 Sanbon Zuki, kizami) |
| Jab 2 | J | 5 | 2 | 10 | 14 | 10 | 5 | mid | 100 | +3 | −1 | chain hit 2 (oi zuki) |
| Jab 3 | J | 6 | 2 | 10 | 13 | 9 | 6 | mid | 100 | +2 | −2 | chain hit 3 (gyaku zuki, per the bible) |
| Jab 4 | J | 6 | 3 | 11 | 16 | 11 | 7 | mid | 105 | +3 | −2 | chain hit 4 (mawashi zuki) |
| Jab 5 | J | 7 | 3 | 12 | 17 | 11 | 8 | mid | 105 | +3 | −3 | chain hit 5 (last) |
| Kick 1 | K | 7 | 3 | 12 | 16 | 11 | 5 | mid | 115 | +2 | −3 | chain hit 1 (A2 Gedan Barai, gedan barai) |
| Kick 2 | K | 8 | 3 | 13 | 17 | 12 | 6 | mid | 115 | +2 | −3 | chain hit 2 (gyaku zuki) |
| Kick 3 | K | 8 | 3 | 14 | 18 | 12 | 7 | mid | 115 | +2 | −4 | chain hit 3 (mae geri body) |
| Kick 4 | K | 9 | 3 | 14 | 19 | 12 | 5 | mid | 120 | +3 | −4 | chain hit 4 (mawashi geri body, 9f −4 per the bible) |
| Kick 5 | K | 10 | 4 | 16 | 20 | 13 | 10 | mid | 120 | +1 | −6 | chain hit 5 (last) |
| Crouch HP | ↓+J | 9 | 4 | 14 | 23 | 13 | 9 | mid | 110 | +6 | −4 | anti-air (Tsukiage dip frame 03-4-1) |
| Sweep | ↓+K | 10 | 3 | 22 | — | 12 | 9 | low | 115 | KD | −12 | hard knockdown (A4 frame 1, ashi barai) |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 105 | +2 | −4 | reactable (20f), mawashi zuki (A1 frame 4) |
| Step kick | →+K | 9 | 3 | 12 | 16 | 10 | 8 | mid | 125 | +2 | −4 | advancing mid, mae geri (A2 frame 3) |
| Tsukiage (DP) | L | 6 | 3 | 29 | 28 | 11 | 12 | high | 120 | KD | −20 | S4, AA invuln 1–12f, soft KD, chip. Feet stay planted — NOT a Shoryuken |
| Soto Uke parry | ←+L | 8 | 12 | 24 | — | — | 0 | mid | 0 | — | — | S2, **kind 'parry'** — see below |
| Kumite Grab | ↓+L | 14 | 3 | 24 | — | — | 10 | throw | 85 | KD | — | S3, command grab, hard KD, tech window applies |
| Gyaku Zuki Cannon (light) | →+L | 12 | 4 | 19 | 22 | 14 | 12 | mid | 130 | 0 | −8 | S1, RUSH strike, NOT a projectile, chip, soft KD |
| Gyaku Zuki Cannon (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 14 | 14 | mid | 135 | −5 | −15 | S1, same rekka, more damage/recovery |
| Air jab | air J | 5 | 6 | — | 14 | 10 | 5 | high | 105 | — | — | air-to-air capable |
| Air kick (jump-in) | air K | 7 | until landing | — | 18 | 14 | 9 | high | 115 | — | — | deep = more advantage, capped +8 block / +10 hit |
| Throw | J+K / T / THR | 5 | 3 | 20 | — | — | 10 | throw | 75 | KD | — | hard KD, tech window 8f |

**Slot mapping (his bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S4 Tsukiage Cannon; cyclone slot (←+L) → S2 Soto
Uke parry; slam slot (↓+L) → S3 Kumite Grab as a COMMAND GRAB (kind
'throw'); blast slots (→+L / ↓→+L) → S1 Gyaku Zuki Cannon rekka as RUSH
strikes (light + heavy). **S1/S4 decision:** the bible gives S1 as the
rekka (Oi zuki → Gyaku zuki → Mawashi zuki) and S4 as the rising
Tsukiage Cannon, and states →+L is the Gyaku Zuki Cannon advancing
rush, not a blast. The blast slots take the S1 rekka pair (the only
two-form special — light 12f/−8, heavy 14f/−15), and the slam slot
takes S3, the command grab. The uppercut slot takes S4, the DP — so
unlike Renji, where the blast slots took S4 and the slam took S1, here
the blast slots take S1 and the slam takes S3; the atlas has all four
S1–S4 animations either way.

**Soto Uke parry (S2) — the third parry in the game.** Same resolution
as Mei-Lin's Chi Sao parry (§1.3) and Renji's Ukenagashi (§1.4): while
Akira is inside the parry move's 12f active window, a high/mid melee
strike that WOULD have connected is caught — the attacker is stunned
30f (no damage, no combo, chain reset), Akira cancels to neutral with
advantage (gold spark + beep). Never vs lows, never vs throws, never
vs projectiles. Whiffed parry: 24f recovery, fully punishable. Kind
'parry', resolved in `tryMeleeHit` (see §1.3).

### 1.6 Yuki — grappler, Aikido / Judo (HP 115, walk 145 px/s, damage ×1.15)

Fourth real fighter after Akira (v0.7.5). Bible:
`characters/yuki-tanaka.md`. Calm, throws everything: white kimono over
dark hakama, one tonfa in each hand, hanmi always. Jab class 6f; tonfa
strikes 6–8f startup, +2 hit / −2 block; de-ashi-barai sweep 10f, −12,
hard knockdown; overhead (gyakute-mochi thrust) 20f, reactable; command
grabs 5f startup, 85px range, 14 damage, hard knockdown, tech window 8f.
**No projectile anywhere** — her →+L is an advancing irimi step into
kotegaeshi (12f startup, 4f active, 20f recovery, −8 block, soft KD —
the grappler/brawler rule, §1.3). No air dash; no cross-up air kick.

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 6 | 2 | 9 | 12 | 8 | 4 | mid | 100 | +2 | −2 | chain hit 1 (A1 Irimi, irimi step-in) |
| Jab 2 | J | 6 | 2 | 10 | 13 | 9 | 5 | mid | 100 | +2 | −2 | chain hit 2 (atemi palm strike) |
| Jab 3 | J | 7 | 2 | 10 | 13 | 9 | 6 | mid | 100 | +2 | −2 | chain hit 3 (kotegaeshi wrist turn) |
| Jab 4 | J | 5 | 3 | 20 | — | — | 14 | throw | 85 | KD | — | chain hit 4 (iriminage): **REAL kind-'throw' grab** — hold D between hits to stay in range (see below) |
| Jab 5 | J | 7 | 3 | 12 | 14 | 10 | 8 | mid | 100 | 0 | −4 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 7 | 3 | 12 | 16 | 12 | 5 | mid | 115 | +2 | −2 | chain hit 1 (A2 Kotegaeshi, honte-mochi block) |
| Kick 2 | K | 8 | 3 | 13 | 17 | 13 | 6 | mid | 115 | +2 | −2 | chain hit 2 (gyakute-mochi thrust) |
| Kick 3 | K | 8 | 3 | 14 | 18 | 14 | 7 | mid | 115 | +2 | −2 | chain hit 3 (kotegaeshi wrist turn) |
| Kick 4 | K | 5 | 3 | 20 | — | — | 14 | throw | 85 | KD | — | chain hit 4 (shihonage): **REAL kind-'throw' grab** — hold D between hits to stay in range (see below) |
| Kick 5 | K | 10 | 4 | 16 | 20 | 13 | 10 | mid | 115 | +1 | −6 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 9 | 4 | 14 | 23 | 13 | 9 | mid | 110 | +6 | −4 | anti-air (Koshinage dip frame 03-4-1) |
| Sweep | ↓+K | 10 | 3 | 22 | — | 12 | 9 | low | 115 | KD | −12 | hard knockdown (A4 frame 1, de-ashi-barai) |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 105 | +2 | −4 | reactable (20f), gyakute-mochi thrust (A2 frame 2) |
| Step kick | →+K | 9 | 3 | 12 | 16 | 10 | 8 | mid | 125 | +2 | −4 | advancing mid, irimi step-in (A1 frame 1) |
| Koshinage (DP) | L | 6 | 3 | 29 | 28 | 11 | 12 | high | 120 | KD | −20 | S4 as the DP **STRIKE**, AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip. Feet stay planted |
| Ukenagashi parry | ←+L | 8 | 12 | 24 | — | — | 0 | mid | 0 | — | — | S2, **kind 'parry'** — see below |
| Shihonage grab | ↓+L | 5 | 3 | 24 | — | — | 14 | throw | 85 | KD | — | S3, command grab, hard KD, tech window applies |
| Irimi Kotegaeshi (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 130 | 0 | −8 | advancing irimi step into kotegaeshi, RUSH strike, NOT a projectile, chip, soft KD |
| Kotegaeshi grab (heavy) | ↓→+L | 5 | 3 | 24 | — | — | 14 | throw | 85 | KD | — | S1, command grab, hard KD, tech window applies |
| Air jab | air J | 5 | 6 | — | 14 | 10 | 5 | high | 105 | — | — | air-to-air capable |
| Air kick (jump-in) | air K | 7 | until landing | — | 18 | 14 | 9 | high | 115 | — | — | deep = more advantage, capped +8 block / +10 hit |
| Throw | J+K / T / THR | 5 | 3 | 20 | — | — | 12 | throw | 80 | KD | — | hard KD, tech window 8f |

**Slot mapping (her bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S4 Koshinage as the DP **strike**; cyclone slot (←+L)
→ S2 Ukenagashi parry; slam slot (↓+L) → S3 Shihonage as a COMMAND GRAB
(kind 'throw'); blastLight (→+L) → advancing irimi step into kotegaeshi
as a RUSH strike (kind 'special', rush: true); blastHeavy (↓→+L) → S1
Kotegaeshi as a COMMAND GRAB (kind 'throw'). **S1/S3 decision:** the
bible's S1 is the Kotegaeshi command grab and S3 is the Shihonage command
grab, and the task requires →+L to be the advancing rush AND both grabs
testable — but there are only five special inputs (L, ←+L, ↓+L, →+L,
↓→+L). The blast pair is therefore SPLIT (light = rush, heavy = grab),
unlike Renji/Akira where the blast slots take one two-form special. Both
blast slots use the special_1 (S1 Kotegaeshi) animation. The atlas has
all four S1–S4 animations either way.

**S4 DP translation — a strike, not a grab.** The bible itself says "The
DP role is a game translation of a real throw": the DP slot is a strike
in this engine, and `tryThrowHit` rejects airborne defenders outright, so
a kind-'throw' S4 could never hit a jumping opponent and would fail its
own anti-air job. S4 is therefore wired as the DP-slot strike (6f startup,
3f active, 29f recovery, 12 damage, high, 120 reach, chip, soft KD, AA
invuln 1–10f vs AIRBORNE ONLY, −20 on block). It is reported plainly as
the bible's DP translation, not as a grab.

**A-string throws are REAL grabs.** A1 hit 4 (iriminage) and A2 hit 4
(shihonage) are wired as kind-'throw' chain hits (jab4/kick4: 5f startup,
3f active, 20f recovery, 14 damage, 85px reach, hard KD, unblockable) and
resolve through the engine's existing `tryThrowHit` (tech window 8f) —
no strike-damage fake. Two honest conditions the player must meet: (1)
the foe's hitstun from hit 3 must expire before the throw's active frames
(jab3 hitstun 13f ≤ 17f; kick3 hitstun 18f ≤ 22f), and (2) knockback pushes
the foe out of 85px grab range, so the player must walk forward between
hits (hold D, as with Ember's 5th-jab precedent). The verify driver holds
D during the A1/A2 chains.

**B-string finisher throws are REAL grabs (v0.7.6 engine fix).** The
anomaly flagged here in v0.7.5 is fixed: the finisher path
(`startAttack`) now carries a per-frame `kinds` array parallel to
`damage` ("" = strike, "throw" = grab), passed through by `buildAnims`
from the atlas, plus an optional per-frame `hitstun` array. A throw
frame resolves through the honest grab path (`tryThrowHit` semantics:
85px reach + 10, 8f tech window, hard knockdown, no damage on whiff) —
never as strike damage. Yuki's B-strings are the only finishers with
kinds entries: B1 hits 2–4 (kaitennage/tenchinage), B2 hit 4 (koshinage),
B3 hits 3–4 (osoto gari/iriminage), B4 hit 3 (seoi nage — the v0.7.5
flag missed this one). Every other fighter's finishers have no kinds
entry and resolve as strikes, exactly as before. No bible changed.

A throw frame works like this: the grab is attempted on EVERY tick
while the frame is displayed (same per-active-frame attempts as a chain
throw), so it connects the moment the foe's hitstun expires inside the
frame; a success or a tech spends the frame, a whiff retries next tick
and deals nothing. The frame also steps the attacker toward the foe,
delivering them to the 85px grab-range edge by the frame's final tick —
at least dash speed (430 px/s), faster when the gap needs it, never
faster than 1.5× dash, never past the edge or through the foe. A flat
dash speed is 1.3px short on B2's throw frame (two 45px finisher-strike
pushes put the foe at 168px; 73px to close in a 160ms frame; dash speed
covers 71.7px). A far foe is never magnet-dashed into range — a whiff
stays a whiff. B2's hit-3 strike hitstun is tuned 20f → 10f in the
atlas so the hitstun ends inside the hit-4 throw frame (the same
pattern as the A-string throws: the prior hit's stun must expire inside
the throw's window). Verified in `verify_yuki.py` §E (expected HP
computed from the atlas, not hardcoded): B1 7 HP (throw 6×1.15), B2 40
HP (strikes 14+12, throw 14), B3 35 HP (strike 14, throw 21), B4 43 HP
(strikes 8+14, throw 21) — the foe goes down on the first throw frame
of each string; B2 tech (press inside the 8f window: strikes-only 26
HP, no knockdown, tech push-apart seen); B1 whiff (out of range: 0 HP,
no knockdown).

Known interaction (not a bug): the finisher's opening frame is a real
gap. B1/B2/B3 open with a 0-damage frame (~9 ticks) while the defender
has recovered from the jab's hitstun — a defender mashing throw there
throws the attacker and cancels the finisher (the finisher move is only
strike-wins after moveF 8). B4 opens with a damaging strike, so it has
no such gap. A3/A4 throw frames are unplayed single-move frames (A3's
animation is entirely unplayed, as with Akira's A3; A4 frame 0 is the
sweep), same as the proof runs.

**Ukenagashi parry (S2) — the fourth parry in the game.** Same resolution
as Mei-Lin's Chi Sao parry (§1.3), Renji's Ukenagashi (§1.4) and Akira's
Soto Uke (§1.5): while Yuki is inside the parry move's 12f active window,
a high/mid melee strike that WOULD have connected is caught — the
attacker is stunned 30f (no damage, no combo, chain reset), Yuki cancels
to neutral with advantage (gold spark + beep). Never vs lows, never vs
throws, never vs projectiles. Whiffed parry: 24f recovery, fully
punishable. Kind 'parry', resolved in `tryMeleeHit` (see §1.3).

### 1.7 Daichi — grappler/tank, Sumo / Judo (HP 120, walk 140 px/s, damage ×1.15)

Fifth real fighter after Yuki (v0.7.8). Bible:
`characters/daichi-ito.md`. Massive, street clothes stretched tight,
topknot, bare hands, always open palms — a wall that walks. Jab class
6f; tsuppari thrusts 6–7f startup, +2 hit / −2 block; kekaeshi sweep 10f,
−12, hard knockdown; overhead (oshidashi double-palm) 20f, reactable;
command grabs 5f startup, 85px range, 14 damage, hard knockdown, tech
window 8f. **No projectile anywhere** — his →+L is the advancing tachiai
charge into oshidashi (12f startup, 4f active, 20f recovery, −8 block,
soft KD — the grappler/brawler rule, §1.3). No air dash; no cross-up air
kick.

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 6 | 2 | 9 | 12 | 8 | 4 | mid | 100 | +2 | −2 | chain hit 1 (A1 Tsuppari, alternating palm thrust) |
| Jab 2 | J | 6 | 2 | 10 | 13 | 9 | 5 | mid | 100 | +2 | −2 | chain hit 2 (tsuppari thrust) |
| Jab 3 | J | 7 | 2 | 10 | 13 | 9 | 6 | mid | 100 | +2 | −2 | chain hit 3 (tsuppari thrust) |
| Jab 4 | J | 7 | 3 | 11 | 16 | 11 | 8 | mid | 105 | +3 | −2 | chain hit 4 (oshidashi double-palm push finisher) |
| Jab 5 | J | 7 | 3 | 12 | 14 | 10 | 8 | mid | 100 | 0 | −4 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 7 | 3 | 12 | 16 | 12 | 0 | mid | 115 | +2 | −2 | chain hit 1 (A2 Yorikiri, mawashi grip): **dmg 0 — the v0.7.7 non-hit rule, see below** |
| Kick 2 | K | 8 | 3 | 13 | 17 | 13 | 6 | mid | 115 | +2 | −2 | chain hit 2 (yorikiri drive) |
| Kick 3 | K | 8 | 3 | 14 | 18 | 14 | 7 | mid | 115 | +2 | −2 | chain hit 3 (yorikiri drive) |
| Kick 4 | K | 9 | 3 | 15 | 19 | 12 | 10 | mid | 120 | +2 | −5 | chain hit 4 (yoritaoshi crush-out finisher): hard KD |
| Kick 5 | K | 10 | 4 | 16 | 20 | 13 | 10 | mid | 115 | +1 | −6 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 9 | 4 | 14 | 23 | 13 | 9 | mid | 110 | +6 | −4 | anti-air (Koshinage dip frame 03-4-1) |
| Sweep | ↓+K | 10 | 3 | 22 | — | 12 | 9 | low | 115 | KD | −12 | hard knockdown (A4 frame 1, kekaeshi foot sweep) |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 105 | +2 | −4 | reactable (20f), oshidashi double-palm (A1 frame 4) |
| Step kick | →+K | 9 | 3 | 12 | 16 | 10 | 8 | mid | 125 | +2 | −4 | advancing mid, tachiai charge step-in (B1 frame 1) |
| Koshinage (DP) | L | 6 | 3 | 29 | 28 | 11 | 12 | high | 120 | KD | −20 | S4 as the DP **STRIKE**, AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip. Feet stay planted |
| Hatakikomi parry | ←+L | 8 | 12 | 24 | — | — | 0 | mid | 0 | — | — | S2, **kind 'parry'** — see below |
| Uwatenage grab | ↓+L | 5 | 3 | 24 | — | — | 14 | throw | 85 | KD | — | S3, command grab, hard KD, tech window applies |
| Oshidashi (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 130 | 0 | −8 | S1 rekka stage 1, RUSH strike, NOT a projectile, chip, soft KD |
| Oshidashi (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 19 | 14 | mid | 135 | −5 | −10 | S1 rekka stage 2, RUSH strike, NOT a projectile, chip, soft KD (blockstun 19, not the archetype 14, so adv() reports the bible's −10) |
| Air jab | air J | 5 | 6 | — | 14 | 10 | 5 | high | 105 | — | — | air-to-air capable |
| Air kick (jump-in) | air K | 7 | until landing | — | 18 | 14 | 9 | high | 115 | — | — | deep = more advantage, capped +8 block / +10 hit |
| Throw | J+K / T / THR | 5 | 3 | 20 | — | — | 14 | throw | 85 | KD | — | hard KD, tech window 8f |

**Slot mapping (his bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S4 Koshinage as the DP **strike**; cyclone slot (←+L)
→ S2 Hatakikomi parry; slam slot (↓+L) → S3 Uwatenage as a COMMAND GRAB
(kind 'throw'); blastLight (→+L) → S1 Oshidashi rekka light as a RUSH
strike (kind 'special', rush: true); blastHeavy (↓→+L) → S1 Oshidashi
rekka heavy as a RUSH strike (kind 'special', rush: true). **The blast
pair is NOT split** (unlike Yuki §1.6): both blast slots are S1 rush
strikes, light and heavy — the bible's S1 is a rekka, and both grabs
(S3 Uwatenage here, plus the B-string throws) are testable without
splitting. Both blast slots use the special_1 (S1 Oshidashi) animation.
The atlas has all four S1–S4 animations either way.

**S4 DP translation — a strike, not a grab.** The bible itself says "The
DP role is a game translation of a real throw": the DP slot is a strike
in this engine, and `tryThrowHit` rejects airborne defenders outright, so
a kind-'throw' S4 could never hit a jumping opponent and would fail its
own anti-air job. S4 is therefore wired as the DP-slot strike (6f startup,
3f active, 29f recovery, 12 damage, high, 120 reach, chip, soft KD, AA
invuln 1–10f vs AIRBORNE ONLY, −20 on block). It is reported plainly as
the bible's DP translation, not as a grab.

**A2 hit 1 (yorikiri grip) is dmg 0 — the v0.7.7 non-hit rule.** The bible
says the mawashi grip "takes the grip, no hit yet" (§A2). The move is
wired with dmg 0 and `takeHit` returns false before any damage, stun,
pushback, combo count, or chain reset when `move.dmg <= 0` (v0.7.7
engine fix, `verify_dmg0.py`): the grip connects, deals nothing, applies
no stun or pushback, and the chain continues to hit 2 for real damage.
Unlike Yuki's A-string throws (§1.6), Daichi's jab4/kick4 are strikes —
his throws live in S3, the B-string finisher frames, and the plain throw.

**B-string finisher throws are REAL grabs (v0.7.6 engine fix).** The
finisher path (`startAttack`) carries a per-frame `kinds` array parallel
to `damage` ("" = strike, "throw" = grab), passed through by `buildAnims`
from the atlas, plus an optional per-frame `hitstun` array. A throw
frame resolves through the honest grab path (`tryThrowHit` semantics:
85px reach + 10, 8f tech window, hard knockdown, no damage on whiff) —
never as strike damage. Daichi's B-strings carry kinds: B1 all strikes
(tachiai charge into oshidashi); B2 hits 3–4 (shitatenage, kotenage);
B3 hit 2 (sukuinage); B4 hit 2 (kubinage). B2's hit-2 strike hitstun is
tuned 20f → 10f in the atlas so the stun ends inside the hit-3 throw
frame (the Yuki-B2 pattern). Every other fighter's finishers have no
kinds entry except Yuki's, and resolve as strikes, exactly as before.
No bible changed.

A throw frame works like this: the grab is attempted on EVERY tick
while the frame is displayed (same per-active-frame attempts as a chain
throw), so it connects the moment the foe's hitstun expires inside the
frame; a success or a tech spends the frame, a whiff retries next tick
and deals nothing. The frame also steps the attacker toward the foe,
delivering them to the 85px grab-range edge by the frame's final tick —
at least dash speed (430 px/s), faster when the gap needs it, never
faster than 1.5× dash, never past the edge or through the foe. A far foe
is never magnet-dashed into range — a whiff stays a whiff. B4's hit-1
strike hitstun is tuned 20f → 10f in the atlas (the Yuki-B2 pattern):
without it the 20f stun outlasts the 160ms hit-2 throw frame and the
throw can never connect — the probe showed 29 HP with no knockdown
before the tuning, 24 HP with the foe down on frame 1 after it.
Verified in `verify_daichi.py` §E (expected HP computed from the atlas,
not hardcoded): B2 30 HP (strike 14, throw 16), B3 16 HP (throw 16),
B4 24 HP (strike 8, throw 16) — the foe goes down on the first throw
frame of each string; B2 tech (press inside the 8f window: strikes-only
14 HP, no knockdown, tech push-apart seen); B1 whiff (out of range:
0 HP, no knockdown). The B2 tech press is range-gated (press throw
only while a throw frame is showing and the foe is within 120px, and
the defender is idle) — a blind mash cannot tech B2's second throw:
after teching the first throw the defender's press starts a 28f throw
that locks them out, and the second throw frame's step-in (~13f after
the tech, counting the +80px tech push-apart) lands after that press's
8f tech window expires. The range-gated press refreshes the window at
the moment each throw frame closes in, so both throws tech — the same
press a real player makes when they see the grab coming.

**v0.7.9 — finisher STRIKE frames step in like throw frames (user's
pick).** B1 Tachiai is all strikes (atlas [8, 6, 10, 12]) and its 4th
strike used to whiff: each strike's 45px pushback put the foe at 123,
168, 213, but a finisher strike only reaches 140 + 34 = 174px, so B1
dealt 28 HP, not the atlas-computed 42 (the v0.7.8 anomaly, now
fixed). A finisher strike frame now steps the attacker toward the foe
the way throw frames already do (same speed rules: at least dash
430 px/s, at most 1.5× dash, never past the step-in bound) — but ONLY
while the foe is farther than at finisher start, so the step only ever
follows pushback earned inside this finisher and never closes past the
finisher-start distance: a genuine whiff (foe far at finisher start)
stays a whiff, and no existing finisher changes behaviour — their
strikes already connect on the first tick, before any step. The frame
is spent only when the strike attempt connects (`tryMeleeHit` returns
true); a miss retries on the next tick while the frame is displayed.
No bible changed, no pushback/reach constant changed. B1 now lands
42 HP (9+7+12+14), no knockdown — verified in `verify_daichi.py` §E,
which asserts the atlas-computed 42 and passes on it. B1's whiff case
(out of range: 0 HP) still passes.

Known interaction (not a bug): the finisher's opening frame is a real
gap. B1 opens with a damaging strike and has no such gap; B2/B3/B4 open
with a 0-damage frame (~9 ticks) while the defender has recovered from
the jab's hitstun — a defender mashing throw there throws the attacker
and cancels the finisher (the finisher move is only strike-wins after
moveF 8). A3/A4 throw frames are unplayed single-move frames (A3's
animation is entirely unplayed, as with Akira's A3; A4 frame 0 is the
sweep), same as the proof runs.

**Hatakikomi parry (S2) — the fifth parry in the game.** Same resolution
as Mei-Lin's Chi Sao parry (§1.3), Renji's Ukenagashi (§1.4), Akira's
Soto Uke (§1.5) and Yuki's Ukenagashi (§1.6): while Daichi is inside the
parry move's 12f active window, a high/mid melee strike that WOULD have
connected is caught — the attacker is stunned 30f (no damage, no combo,
chain reset), Daichi cancels to neutral with advantage (gold spark +
beep). Never vs lows, never vs throws, never vs projectiles. Whiffed
parry: 24f recovery, fully punishable. Kind 'parry', resolved in
`tryMeleeHit` (see §1.3).

### 1.8 Sora — rushdown, Ninjutsu / twin kunai (HP 88, walk 215 px/s, damage ×0.85)

Sixth real fighter after Daichi (v0.7.10). Bible:
`characters/sora-hayashi.md`. Hooded, crow-feather trim, purple-grey,
twin short kunai with ring pommels and short ropes — held, NEVER thrown.
Jab class 3f; twin thrusts 3–5f startup, +3 hit / −1 block; low sweep 9f,
−13, hard knockdown; overhead (high tsuki) 20f, reactable; one air dash
per jump; TRUE cross-up air kick (shared with Kage only). **No projectile
anywhere** — her →+L is the advancing Twin Fang double thrust (12f
startup, 4f active, 20f recovery, −8 block, soft KD — the
grappler/brawler rule, §1.3). The smoke is a GAME INVENTION (brief
visual puff at her feet only, never teleport / invisibility /
reposition); the rope is short and fixed, and is only ever used at full
length in S3 Ring Drag.

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 3 | 2 | 8 | 12 | 8 | 4 | mid | 100 | +3 | −1 | chain hit 1 (A1 Twin Thrust) |
| Jab 2 | J | 4 | 2 | 9 | 13 | 9 | 5 | mid | 100 | +3 | −1 | chain hit 2 (twin thrust) |
| Jab 3 | J | 4 | 2 | 10 | 14 | 10 | 6 | mid | 100 | +3 | −1 | chain hit 3 (twin thrust) |
| Jab 4 | J | 5 | 3 | 11 | 16 | 12 | 7 | mid | 100 | +3 | −1 | chain hit 4 (twin thrust finisher) |
| Jab 5 | J | 5 | 3 | 12 | 17 | 11 | 8 | mid | 100 | +3 | −3 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 6 | 3 | 11 | 15 | 10 | 5 | mid | 120 | +2 | −3 | chain hit 1 (A2 Hook and Pull) |
| Kick 2 | K | 7 | 3 | 12 | 16 | 11 | 6 | mid | 120 | +2 | −3 | chain hit 2 (hook and pull) |
| Kick 3 | K | 7 | 3 | 13 | 17 | 11 | 7 | mid | 120 | +2 | −4 | chain hit 3 (hook and pull) |
| Kick 4 | K | 9 | 4 | 15 | 19 | 12 | 10 | mid | 120 | +1 | −6 | chain hit 4 (A2 / A4 Crow Line double slash finisher): **NO knockdown** — see below |
| Kick 5 | K | 10 | 4 | 16 | 20 | 13 | 10 | mid | 120 | +1 | −6 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 6 | 3 | 12 | 14 | 10 | 5 | mid | 105 | 0 | −4 | anti-air (Rising Fang dip frame 03-4-1), upper-body invuln 1–6f vs air |
| Sweep | ↓+K | 9 | 3 | 22 | — | 11 | 8 | low | 120 | KD | −13 | hard knockdown (A3 frame 0, low sweep) — the real knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 105 | +2 | −4 | reactable (20f), high tsuki (A1 frame 4) |
| Step kick | →+K | 8 | 3 | 12 | 17 | 11 | 8 | mid | 130 | +3 | −3 | advancing mid, raven flow dash-in (B1 frame 0) |
| Rising Fang (DP) | L | 6 | 3 | 26 | 28 | 11 | 12 | high | 120 | KD | −17 | S4 as the DP **STRIKE**, AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip. Feet stay planted — a rising thrust, NOT a dragon punch |
| Smoke Veil evade | ←+L | 8 | 12 | 24 | — | — | 0 | mid | 0 | — | — | S2, **kind 'evade'** — see below |
| Ring Drag grab | ↓+L | 5 | 3 | 24 | — | — | 14 | throw | 85 | KD | — | S3, command grab, hard KD, tech window applies; close range only |
| Twin Fang (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 130 | 0 | −8 | S1 rekka stage 1, RUSH strike, NOT a projectile, chip, soft KD |
| Twin Fang (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 19 | 14 | mid | 135 | −5 | −10 | S1 rekka stage 2, RUSH strike, NOT a projectile, chip, soft KD (blockstun 19, not the archetype 14, so adv() reports the bible's −10) |
| Air jab | air J | 4 | 6 | — | 13 | 9 | 4 | high | 105 | — | — | air-to-air capable |
| Air kick (jump-in) | air K | 6 | until landing | — | 17 | 13 | 8 | high | 120 | — | — | deep = more advantage, capped +8 block / +10 hit; TRUE cross-up (shared with Kage only) |
| Throw | J+K / T / THR | 5 | 3 | 20 | — | — | 8 | throw | 70 | KD | — | hard KD, tech window 8f |

**Slot mapping (her bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S4 Rising Fang as the DP **strike**; cyclone slot
(←+L) → S2 Smoke Veil as an EVADE (kind 'evade'); slam slot (↓+L) →
S3 Ring Drag as a COMMAND GRAB (kind 'throw'); blastLight (→+L) → S1
Twin Fang rekka light as a RUSH strike (kind 'special', rush: true);
blastHeavy (↓→+L) → S1 Twin Fang rekka heavy as a RUSH strike (kind
'special', rush: true). **The blast pair is NOT split** (unlike Yuki
§1.6): both blast slots are S1 rush strikes, light and heavy — the
bible's S1 is a rekka, and the grab (S3 Ring Drag) is testable without
splitting. Both blast slots use the special_1 (S1 Twin Fang) animation.
The atlas has all four S1–S4 animations either way.

**S4 DP translation — a rising thrust, not a dragon punch.** The bible
calls S4 Rising Fang a rising thrust and says the feet STAY PLANTED; it
is wired as the DP-slot strike (6f startup, 3f active, 26f recovery, 12
damage, high, 120 reach, chip, soft KD, AA invuln 1–10f vs AIRBORNE
ONLY, −17 on block). It is reported plainly as the bible's DP
translation, not as a dragon punch and not as a grab.

**S2 Smoke Veil — the evade kind (NEW in v0.7.10, NOT a parry).** The
bible says Smoke Veil is an evade, not a block, parry, or teleport, and
that she is "harder to hit, but she is still there". The honest
translation is a new move kind, `'evade'` (the Mei-Lin v0.7.2 'parry'
precedent), resolved in `tryMeleeHit`: while Sora is inside the evade
move's 12f active window, a melee strike that WOULD have connected
whiffs instead — the step-back does the work (the move carries
`retreat: true`, and the attack update steps her back 260 px/s through
the active frames, the mirror of `rush`). There is no catch, no stun on
the attacker, no cancel to neutral: the attacker just misses and their
move keeps going, so a strike whose active frames outlast the window
can still connect after it ends. There is NO invulnerability granted:
she is still there and still hittable outside the window, and the whiff
applies to melee only — throws and projectiles resolve on their own
paths and are unaffected. The move is dmg 0, so the v0.7.7 non-hit rule
also applies (it never reaches `takeHit` as an attack — the hit-attempt
line excludes kind 'evade' the way it excludes 'parry'). Whiffed evade:
24f recovery, fully punishable. Verified in `verify_sora.py` §E:
in-window jab whiffs (HP unchanged, step-back distance grows), the same
jab after the window connects, and the evade itself deals no damage.

**The A3 chain's knockdown is atlas-only.** The bible gives A3 (Low
Sweep) a knockdown on hit 3, but the A-string finishers are slashes, not
knockdowns: kick4 is wired with NO knockdown for Sora (unlike Daichi's
kick4, which has the hard KD). The ↓+K sweep (9f, −13, hard KD) is the
real knockdown; the A3 chain's KD exists only in the atlas damage array
([5, 6, 7, 8], no kinds entry), the same way Akira's A3 is atlas-only.

**B-string finishers are all strikes (no kinds arrays).** Every B-string
finisher frame is a slash — no finisher throws, so no per-frame `kinds`
entry, and the v0.7.9 finisher-strike step-in applies (a finisher strike
steps toward the foe the way throw frames do, but only while the foe is
farther than at finisher start). Expected HP (atlas damage ×0.85,
rounded per hit): A1 18, A2 24, B1 16, B2 22, B3 26, B4 26 — verified in
`verify_sora.py` §D. A3/A4 are atlas-only, as with Akira's A3/A4. The
throw uses the S3 ring-drag reach as its grab pose (no drawn throw
frame yet, like Daichi).

Pipeline note (build_sora.py): the fit box is 360px (the Mei-Lin box —
460px would make her ~24% taller than Ember/Kage); BAND_PAD is 120px;
is_fx excludes near-white (pale slash arcs / kunai glints). Post-F2
audit found ONE severed figure: the two tall front-on poses in sheet 03
column 3 merged into one component and the row-split cut the S4 recovery
in half (head+arms in the R3C3 cell, torso+legs in R4C3) — stitched back
together at the true join and fit-scaled 0.872, so the recovery reads
~13% smaller than the other S4 frames; see fix_sora_fragments.py. The
R3C3 cell keeps the severed head+arms half and is unreferenced.

### 1.9 Kenji — zoner, Chain whip / rope dart (HP 90, walk 165 px/s, damage ×0.90)

Seventh real fighter after Sora (v0.7.11). Bible:
`characters/kenji-watanabe.md`. Long black coat, sunglasses at night,
unlit cigarette, slicked hair, one weapon — a nine-section chain whip
with a rope-dart tip, fixed length, nine sections always, retrieval
hand-over-hand, never teleports / stretches / disappears. Stance
upright, relaxed, bored; one hand on the handle, the other managing
the slack. Chain strikes +2 hit / −2 block; dash forward the shortest
in the game (one short step) and dash back the longest (one long
gliding step). Weak up close by design; no reversal, no cross-up.
**No projectile anywhere** — his →+L is the advancing Nine Sections
rekka (12f light / 14f heavy, rush strikes, soft KD — the
grappler/brawler rule, §1.3). WEAPON circles (overhead / figure-eight)
are the documented real technique, with a narrow Flags exception —
BODY never spins, feet never leave the floor, head never turns away.
The jump is a GAME INVENTION (one small tight hop with ONE downward
dart strike at apex — the rope dart has no jumping attack); the S3
command grab is a GAME INVENTION (the wrap-and-drag is real, the grab
itself is not).

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 5 | 2 | 9 | 12 | 8 | 4 | mid | 180 | +2 | −2 | chain hit 1 (A1 Long Line, dart thrust) |
| Jab 2 | J | 5 | 2 | 10 | 13 | 9 | 5 | mid | 180 | +2 | −2 | chain hit 2 (dart slash low) |
| Jab 3 | J | 6 | 2 | 10 | 13 | 9 | 6 | mid | 180 | +2 | −2 | chain hit 3 (dart thrust high) |
| Jab 4 | J | 6 | 3 | 11 | 15 | 11 | 7 | mid | 180 | +2 | −2 | chain hit 4 (retrieval pull finisher) |
| Jab 5 | J | 7 | 3 | 12 | 16 | 12 | 8 | mid | 180 | +2 | −2 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 8 | 3 | 12 | 0 | 0 | 0 | mid | 170 | — | — | chain hit 1 (A2 Wrap and Pull, wrap arm): **NO HIT YET** — dmg 0, the v0.7.7 non-hit rule, see below |
| Kick 2 | K | 8 | 3 | 13 | 17 | 13 | 6 | mid | 170 | +2 | −2 | chain hit 2 (pull) |
| Kick 3 | K | 8 | 3 | 14 | 18 | 14 | 7 | mid | 170 | +2 | −2 | chain hit 3 (thrust) |
| Kick 4 | K | 9 | 4 | 15 | 20 | 16 | 10 | mid | 170 | +2 | −2 | chain hit 4 (release + retrieval): **NO knockdown** — see below |
| Kick 5 | K | 10 | 4 | 16 | 21 | 17 | 10 | mid | 170 | +2 | −2 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 9 | 4 | 14 | 23 | 13 | 9 | mid | 150 | +6 | −4 | anti-air (Rising Dart dip frame 03-4-1) |
| Sweep | ↓+K | 10 | 3 | 22 | — | 12 | 9 | low | 170 | KD | −12 | hard knockdown (A3 frame 0, chain sweep low) — the real knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 150 | +2 | −4 | reactable (20f), high thrust (A1 frame 2) |
| Step kick | →+K | 9 | 3 | 12 | 16 | 10 | 8 | mid | 160 | +2 | −4 | slash from the circle (A4 frame 1) |
| Rising Dart (DP) | L | 6 | 3 | 29 | 28 | 11 | 12 | high | 120 | KD | −20 | S4 as the DP **STRIKE**, AA invuln 1–12f vs AIRBORNE ONLY, soft KD, chip. Feet stay planted — a rising dart strike, NOT a dragon punch |
| Coil Guard parry | ←+L | 8 | 12 | 24 | — | — | 0 | mid | 0 | — | — | S2, **kind 'parry'** — see below |
| Long Drag grab | ↓+L | 14 | 3 | 24 | — | — | 10 | throw | 200 | KD | — | S3, command grab, **SOFT KD**, tech window applies; 200px reach — see below |
| Nine Sections (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 130 | 0 | −8 | S1 rekka stage 1, RUSH strike, NOT a projectile, chip, soft KD |
| Nine Sections (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 19 | 14 | mid | 135 | −5 | −10 | S1 rekka stage 2, RUSH strike, NOT a projectile, chip, soft KD (blockstun 19, not the archetype 14, so adv() reports the bible's −10) |
| Air jab | air J | 5 | 6 | — | 14 | 10 | 5 | high | 105 | — | — | air-to-air capable |
| Air kick (jump-in) | air K | 7 | until landing | — | 18 | 14 | 9 | high | 115 | — | — | deep = more advantage, capped +8 block / +10 hit; NO cross-up |
| Throw | J+K / T / THR | 5 | 3 | 20 | — | — | 8 | throw | 70 | KD | — | hard KD, tech window 8f |

**Slot mapping (his bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S4 Rising Dart as the DP **strike**; cyclone slot
(←+L) → S2 Coil Guard as a PARRY (kind 'parry'); slam slot (↓+L) →
S3 Long Drag as a COMMAND GRAB (kind 'throw'); blastLight (→+L) → S1
Nine Sections rekka light as a RUSH strike (kind 'special', rush:
true); blastHeavy (↓→+L) → S1 Nine Sections rekka heavy as a RUSH
strike (kind 'special', rush: true). **The blast pair is NOT split**
(unlike Yuki §1.6): both blast slots are S1 rush strikes, light and
heavy — the bible's S1 is a rekka, and the grab (S3 Long Drag) is
testable without splitting. Both blast slots use the special_1 (S1
Nine Sections) animation. The atlas has all four S1–S4 animations
either way.

**S4 DP translation — a rising dart strike, not a dragon punch.** The
bible calls S4 Rising Dart a rising dart strike from a deep knee dip
with the chain circling low, and says the feet STAY PLANTED; it is
wired as the DP-slot strike (6f startup, 3f active, 29f recovery, 12
damage, high, 120 reach, chip, soft KD, AA invuln 1–12f vs AIRBORNE
ONLY, −20 on block). It is reported plainly as the bible's DP
translation, not as a dragon punch and not as a grab.

**S2 Coil Guard — the parry kind (Mei-Lin v0.7.2 precedent, reused,
no new engine kind).** The bible says Coil Guard is a hold parry:
the coiled chain held across the body to meet the attack, active
8–12f, high/mid only, never a projectile reflect. It reuses kind
`'parry'` — `tryMeleeHit` already resolves a parry defender
generically (the attacker's strike is caught, the attacker is stunned
30f, Kenji is already thrusting). On whiff: 24f recovery, fully
punishable. The move is dmg 0, so the v0.7.7 non-hit rule also applies
(it never reaches `takeHit` as an attack — the hit-attempt line
excludes kind 'parry'). Verified in `verify_kenji.py` §E: a jab into
the parry window is caught (Kenji takes no damage, the attacker is
stunned), the same jab after the window connects, and the parry
itself deals no damage.

**S3 Long Drag — the long-range command grab, SOFT knockdown (engine
fix in v0.7.11).** The bible gives S3 a 14f startup, 200px range (the
chain's reach, not arm's length), 10 damage, and a SOFT knockdown —
"not hard — the drag does not slam them" — with the longest recovery
in the game on miss. The range works with no engine change
(`tryThrowHit`'s range check is generic, `dist > move.reach + 10`),
but the knockdown did not: `tryThrowHit` hard-coded
`KNOCKDOWN_HARD_F` for every throw, so the bible's soft KD was
unreachable. v0.7.11 reads `move.knockdown` there ('soft' →
`KNOCKDOWN_SOFT_F`, else hard) and grants the same quick-rise (−8f
on hold-up) the melee path already gave soft KDs. Every existing
throw declares knockdown 'hard' (Mei-Lin/Yuki/Daichi/Sora slams,
Ember/Kage/archetype throws, Yuki chain throws, finisher throw frames
hard-code 'hard' in their local `tm` object), so no existing throw
changes behaviour — only Kenji's S3 lands soft. Verified in
`verify_kenji.py` §E: the grab connects at ~190px and whiffs past
~210px, and the downed foe rises in soft-KD time, not hard.

**A2 hit 1 (wrap arm) is dmg 0 — the v0.7.7 non-hit rule.** The bible
says the A2 opener wraps the arm with "no hit yet" — the wrap
connects, deals nothing, no stun, and the chain continues to hit 2.
kick1 is wired dmg 0 with hitstun/blockstun 0, so the chain plays
through it exactly like Daichi's A2 grip and Sora's A2 (whose hit 1
deals damage — Kenji's is the first dmg-0 chain opener since Daichi).
Verified in `verify_kenji.py` §E: the wrap leaves the foe's HP and
stun unchanged and the chain continues to hit 2.

**The A3 chain's knockdown is atlas-only.** The bible gives A3 (Low
Sweep) a knockdown on hit 3 (wrap leg + pull), but the A-string
finishers are strikes, not knockdowns: kick4 is wired with NO
knockdown for Kenji (unlike Daichi's kick4, which has the hard KD).
The ↓+K sweep (10f, −12, hard KD) is the real knockdown; the A3
chain's KD exists only in the atlas damage array ([5, 6, 7, 8], no
kinds entry), the same way Sora's and Akira's A3 are atlas-only.

**B-string finishers are all strikes (no kinds arrays).** Every B-string
finisher frame is a chain strike — no finisher throws, so no per-frame
`kinds` entry, and the v0.7.9 finisher-strike step-in applies (a
finisher strike steps toward the foe the way throw frames do, but only
while the foe is farther than at finisher start). Expected HP (atlas
damage ×0.90, rounded per hit): A1 20, A2 20, B1 17, B2 18, B3 18,
B4 16 — verified in `verify_kenji.py` §D. A3/A4 are atlas-only, as
with Sora/Akira. The throw uses the S3 long-drag reach as its grab
pose (no drawn throw frame yet, like Daichi/Sora).

Pipeline note (build_kenji.py): the fit box is 360px (the
Mei-Lin/Akira/Yuki/Sora box); BAND_PAD is 120px; is_fx excludes
near-white (silver chain links / white dart flashes never inflate the
body measurement). Sheet 04 v3 is the tall portrait sheet (992×2480,
5 rows) — v1/v2 drew only 4 rows (dash-back row missing, dash-forward
as a run). Two split-rule fixes, Kenji-only: the vertical split cuts at
the FIRST row that STARTS a sustained dark run (next 8 rows all dark)
so the row-3 figures' feet survive the 960 boundary, and the sheet-04
row-5 blob splits at a hard-coded x=555 (the gap between C2's
outstretched arm and C3's torso) after both the nominal and
middle-third cuts severed a head. Post-F2 audit found the 01 row-3
severed legs (the y~786 split cut the row-2 figures' lower legs,
which dangled into row 3 touching the row-3 heads by a pixel) —
erased by rectangle, heads spared; the 04-5-2 dash-back frame was
REBUILT from source (a split piece had caught half of C1's head),
04-5-3 rescaled back to full height, and the S4 overhead chains were
pasted above the raised hands (the split had severed them at y~920);
see fix_kenji_fragments.py. The R5C2 rebuild reads as a ~320deg loop
arc and the R5C3 loop as a ~300deg arc (both cut at two strand points
by the x=555 split), recorded in the atlas `known_flaws`.

### 1.10 Min-jun — rushdown, Taekwondo / spinning kicks (HP 88, walk 215 px/s, damage ×0.85)

Eighth real fighter after Kenji (v0.7.12). Bible:
`characters/min-jun-park.md`. Neon-green/black tracksuit, white
sneakers, bleached hair. His fastest normals are KICKS (bandal chagi,
3–4f class); whiffed spins very punishable; dash-in + chamber feint
are his approach. Beats zoners once inside (fastest legs, spin
punishes whiffed pokes); loses to grapplers who get inside his
kicking range and to brawlers who out-trade his thin hands up close.
**No projectile anywhere** — his →+L is the advancing Hunting Hawk
double kick (12f light / 14f heavy, rush strikes, soft KD — the
grappler/brawler rule, §1.3). **High kicks are allowed in exactly TWO
named places** (the bible's Flags exception): A4 hit 4 (dollyo head
kick) and S1 (spinning hook kick at head height). Every other kick is
body height or below. Spinning kicks are a real-world Flags exception
(grounded 180°/360° turns on one support foot, knee chambers BEFORE
the turn, never a weapon spin/tornado/flip; the jumping tornado kick
is banned). No teleport, no thrown weapon, no uppercut launcher.
S3 Tornado Sweep is a GAME INVENTION (spinning low sweep, grounded,
hard KD); S4 Hunting Hawk is a real sparring combination (advancing
double kick); B4 hit 1 (chamber feint) is a GAME INVENTION. The jump
is the bible's one jump attack (tucked, air jab + air kick only — no
air dash, no cross-up air kick).

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 3 | 2 | 8 | 12 | 8 | 4 | mid | 120 | +3 | −1 | bandal chagi (A1 hit 1): 3f class — J plays kicks, his fastest normals are kicks |
| Jab 2 | J | 4 | 2 | 9 | 13 | 9 | 5 | mid | 120 | +3 | −1 | bandal chagi (A1 hit 2) |
| Jab 3 | J | 4 | 2 | 10 | 14 | 10 | 6 | mid | 120 | +3 | −1 | bandal chagi (A1 hit 3) |
| Jab 4 | J | 5 | 3 | 11 | 16 | 12 | 7 | mid | 120 | +3 | −1 | dollyo chagi finisher (A1 hit 4) |
| Jab 5 | J | 5 | 3 | 12 | 17 | 11 | 8 | mid | 120 | +3 | −3 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 6 | 3 | 11 | 15 | 10 | 5 | mid | 125 | +2 | −3 | mireo chagi push (A2 hit 1) |
| Kick 2 | K | 7 | 3 | 12 | 16 | 11 | 6 | mid | 125 | +2 | −3 | mireo chagi push (A2 hit 2) |
| Kick 3 | K | 7 | 3 | 13 | 17 | 11 | 7 | mid | 125 | +2 | −4 | mireo chagi push (A2 hit 3) |
| Kick 4 | K | 9 | 4 | 15 | 19 | 12 | 10 | mid | 125 | +1 | −6 | dollyo finisher (A2 hit 4): **NO knockdown** — see below |
| Kick 5 | K | 10 | 4 | 16 | 20 | 13 | 10 | mid | 125 | +1 | −6 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 6 | 3 | 12 | 14 | 10 | 5 | mid | 105 | 0 | −4 | anti-air (Sky Rocket dip frame 03-2-1), a rising-knee dip |
| Sweep | ↓+K | 9 | 3 | 22 | — | 11 | 8 | low | 120 | KD | −13 | hard knockdown (A3 frame 0, low dollyo to the thigh) — the real knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 120 | +2 | −4 | reactable (20f), ap chagi (A2 frame 1), body height, TAGGED high — **NOT** the head kick (01-4-4); see below |
| Step kick | →+K | 8 | 3 | 12 | 17 | 11 | 8 | mid | 130 | +3 | −3 | ap chagi advancing (S4 frame 1), dash-in kick |
| Sky Rocket (DP) | L | 6 | 3 | 29 | 28 | 11 | 12 | high | 120 | KD | −20 | S2 as the DP **STRIKE**, AA invuln 1–12f vs AIRBORNE ONLY, soft KD, chip. Feet stay planted — a rising knee-to-kick, NOT a dragon punch |
| Dwi Huryeo Chagi | ←+L | 14 | 4 | 24 | 24 | 14 | 12 | high | 140 | −3 | −13 | S1 as a **STRIKE** (kind 'special') — spinning hook kick at head height, the bible's justified high-kick exception; slow, punishable on block; NOT a parry, NOT an evade, NOT a grab |
| Tornado Sweep | ↓+L | 13 | 4 | 24 | 24 | 14 | 12 | low | 150 | KD | −13 | S3 as a **LOW STRIKE** (kind 'special') — spinning low sweep, grounded, HARD KD; NOT a command grab, NOT a slam |
| Hunting Hawk (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 130 | 0 | −8 | S4, RUSH strike, NOT a projectile, chip, soft KD |
| Hunting Hawk (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 19 | 14 | mid | 135 | −5 | −10 | S4, RUSH strike, NOT a projectile, chip, soft KD (blockstun 19, not the archetype 14, so adv() reports the bible's −10) |
| Air jab | air J | 4 | 6 | — | 13 | 9 | 4 | high | 105 | — | — | air-to-air capable |
| Air kick (jump-in) | air K | 6 | until landing | — | 17 | 13 | 8 | high | 120 | — | — | deep = more advantage, capped +8 block / +10 hit; NO cross-up |
| Throw | J+K / T / THR | 5 | 3 | 20 | — | — | 8 | throw | 70 | KD | — | hard KD, tech window 8f |

**Slot mapping (his bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S2 Sky Rocket as the DP **strike**; cyclone slot
(←+L) → S1 Dwi Huryeo Chagi as a **STRIKE** (kind 'special'); slam
slot (↓+L) → S3 Tornado Sweep as a **LOW STRIKE** (kind 'special');
blastLight (→+L) → S4 Hunting Hawk light as a RUSH strike (kind
'special', rush: true); blastHeavy (↓→+L) → S4 Hunting Hawk heavy as
a RUSH strike (kind 'special', rush: true). **The blast pair is NOT
split** (unlike Yuki §1.6): both blast slots are S4 rush strikes,
light and heavy — the bible's S4 is an advancing double kick, and
the low strike (S3 Tornado Sweep) is testable without splitting.
Both blast slots use the special_4 (S4 Hunting Hawk) animation. The
atlas has all four S1–S4 animations either way. **No new engine kind
was needed** for Min-jun: S1 is a strike, S3 is a low strike, S4 is a
rush strike — all existing kinds.

**S2 Sky Rocket — a rising knee-to-kick, not a dragon punch.** The
bible calls S2 a rising knee-to-kick DP translation and says the feet
stay planted (not a dragon punch); it is wired as the DP-slot strike
(6f startup, 3f active, 29f recovery, 12 damage, high, 120 reach,
chip, soft KD, AA invuln 1–12f vs AIRBORNE ONLY, −20 on block). It is
reported plainly as the bible's DP translation, not as a dragon punch
and not as a grab.

**S1 Dwi Huryeo Chagi — a strike, not a parry/evade/grab.** The bible
says S1 is a spinning hook kick at head height (one of the TWO
justified high-kick exceptions); it is wired as the cyclone-slot
strike (14f startup, 4f active, 24f recovery, 12 damage, high, 140
reach, chip, −13 on block). It is a strike — the cyclone slot holds
whatever the bible's S1 is, and Min-jun's S1 is a kick, not a
parry/evade/grab. Verified in `verify_minjun.py` §E: the move deals
12 (×0.85 → 10) on hit and is −13 on block.

**S3 Tornado Sweep — a low strike with a hard KD, not a grab.** The
bible says S3 is a spinning low sweep (a GAME INVENTION, grounded,
hard KD); it is wired as the slam-slot low strike (13f startup, 4f
active, 24f recovery, 12 damage, low, 150 reach, chip, HARD KD,
−13 on block). It is a strike — the slam slot holds whatever the
bible's S3 is, and Min-jun's S3 is a sweep, not a grab. Verified in
`verify_minjun.py` §E: the move hard-knockdowns on hit (the foe is
down in hard-KD time, not soft).

**The overhead →+J does NOT use the head kick.** The bible bans high
kicks as normals (the high-kick rule); the only justified high kicks
are A4 hit 4 and S1. The overhead uses 01-2-2 (ap chagi, A2 frame 1),
body height, tagged high in the move table. It is documented plainly
here and in `main.js` (atlasForMove) — the head kick (01-4-4) is never
used as a normal.

**B4 hit 1 (chamber feint) is dmg 0 — the v0.7.7 non-hit rule.** The
bible says B4 hit 1 is a chamber feint (a GAME INVENTION) — the feint
connects, deals nothing, no stun, and the chain continues to hit 2.
The atlas damage array is [0, 6, 7, 8] and the finisher path already
skips 0-damage frames (the Kenji B1 precedent), so the feint plays
through exactly like Daichi's A2 grip and Kenji's A2 wrap. Verified
in `verify_minjun.py` §E: the feint leaves the foe's HP and stun
unchanged and the chain continues to hit 2.

**The A3 chain's knockdown is atlas-only.** The bible gives A3 (Huryeo
Hook) a knockdown on hit 3, but the A-string finishers are kicks, not
knockdowns: kick4 is wired with NO knockdown for Min-jun (unlike
Daichi's kick4, which has the hard KD). The ↓+K sweep (9f, −13, hard
KD) is the real knockdown; the A3 chain's KD exists only in the atlas
damage array ([5, 6, 7, 8], no kinds entry), the same way Sora's,
Akira's and Kenji's A3 are atlas-only.

**B-string finishers are all strikes (no kinds arrays).** Every B-string
finisher frame is a kick — no finisher throws, so no per-frame `kinds`
entry, and the v0.7.9 finisher-strike step-in applies (a finisher
strike steps toward the foe the way throw frames do, but only while
the foe is farther than at finisher start). Expected HP (atlas damage
×0.85, rounded per hit): A1 18, A2 24, B1 22, B2 22, B3 24, B4 18 —
verified in `verify_minjun.py` §D. A3/A4 are atlas-only, as with
Sora/Akira/Kenji. The throw uses the A1 bandal opener pose (01-1-1,
no drawn throw frame yet, like Daichi/Sora/Kenji).

Pipeline note (build_minjun.py): the fit box is 360px (the
Mei-Lin/Akira/Yuki/Sora/Kenji box); BAND_PAD is 120px; is_fx excludes
green-tinted near-white ONLY (R>200 & G>200 & B>200 & G−R>15) — the
white sneakers are neutral near-white, the jacket green is R<120,
the hair blond is B<200, so neither is near-white. Sheet 04 v2 is
the keeper (1408×1760 portrait) — v1 drew kicks into the
block/hurt/jump rows (back-turned idle); v3 fixed the dash-forward
run but broke the crouch block, hurt frame and jump apex. Sheet 05
v2 is the keeper (2736×912) — v1 faced left, opposite the idle.
Post-F2 audit found THREE severed figures (01-3-2, 02-3-2, 04-4-4 —
leaning-back figures taller than their row band, sliced at the row
boundary) rebuilt from source with no-close components, the 01-4-4
kicking foot stitched back at its own scale, and 11 foreign fragments
erased by rect/color mask (fused to the main component by the
solidify/blur, so F2 kept them) plus the neighbour head's blond hair
/ dark outline / hand below the standing foot (warm exclusion +
remnant mask); see fix_minjun_fragments.py. Two pipeline-behavior
fixes landed in the fix script: solidify's blanket alpha rule (it
forced alpha 255 on neighbour pixels inside a loose crop) and the
RULE 2 centroid guard (a near component is included only if its
centroid y is inside the piece's y-range). The R1C4 finisher reads
as a chambered knee rather than the extended roundhouse, the B2 hit
4 reads as a back kick rather than a roundhouse, the B2 hit 3 knee
reads very high (it is a knee, not a kick), the S4 wind-up feet lift
a few pixels (a bounce, not a jump), the duck reads as a kneel, the
dash forward reads as a run (the same class as Renji's dash-forward
read), and the dash-back frames are near-identical — all recorded in
the atlas `known_flaws`.

### 1.11 Hana — mix-up, Hapkido / knives and joint locks (HP 92, walk 190 px/s, damage ×0.90)

Ninth real fighter after Min-jun (v0.7.13). Bible:
`characters/hana-lee.md`. Black crop top with neon green trim, dark
cargo pants, dark boots, green-and-black snake tattoo winding around
her left forearm, twin short plain-edged street knives, one in each
hand, same short length in every frame. Her game is high/low +
strike/throw gates: parry into a lock, deflect into a cut, never the
same door twice. Beats rushdown once she reads the pattern (parry
into Viper Lock); loses to zoners who never come to her and to
grapplers who out-throw her at her own game. **No projectile
anywhere** — her →+L is the advancing Dan Do Rekka (12f light / 14f
heavy, rush strikes, soft KD — the grappler/brawler rule, §1.3).
**No spins, no high kicks, no teleports, no thrown weapons, no
empty-hand strikes while holding a weapon** (the bible's shared bans);
the knives never change hands, never disappear, never change length.
S4 Low Heel Spin is a rising LOW spin with the feet STAYING PLANTED
(a DP translation, not a dragon punch and not a jump). S3 Viper Lock
is a command grab (the bible's joint-lock throw). The jump is the
bible's one jump attack (small tight hop, ONE diagonal cut at apex,
a GAME INVENTION flagged in the bible — no air dash, no cross-up air
kick).

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 4 | 2 | 8 | 12 | 8 | 4 | mid | 100 | +3 | −1 | Viper Bite hit 1 (A1): 4f class — knife thrust, fast/safe |
| Jab 2 | J | 4 | 2 | 9 | 13 | 9 | 5 | mid | 100 | +3 | −1 | Viper Bite hit 2 (A1) |
| Jab 3 | J | 5 | 2 | 10 | 14 | 10 | 6 | mid | 100 | +3 | −1 | Viper Bite hit 3 (A1, palm-heel — open lock hand, see below) |
| Jab 4 | J | 5 | 3 | 11 | 16 | 12 | 7 | mid | 105 | +3 | −1 | Viper Bite hit 4 (A1, diagonal cut) |
| Jab 5 | J | 5 | 3 | 12 | 17 | 11 | 8 | mid | 105 | +3 | −3 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 7 | 3 | 11 | 15 | 10 | 0 | mid | 100 | +2 | −3 | Kul Nut Key hit 1 (A2): circular parry deflect, **dmg 0** — see below |
| Kick 2 | K | 8 | 3 | 12 | 16 | 11 | 5 | mid | 100 | +2 | −3 | Kul Nut Key hit 2 (A2, wrist press) |
| Kick 3 | K | 8 | 3 | 13 | 17 | 11 | 6 | mid | 100 | +2 | −4 | Kul Nut Key hit 3 (A2) |
| Kick 4 | K | 9 | 4 | 15 | 19 | 12 | 7 | mid | 100 | +1 | −6 | Kul Nut Key hit 4 (A2): **NO knockdown** — see below |
| Kick 5 | K | 10 | 4 | 16 | 20 | 13 | 8 | mid | 100 | +1 | −6 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 6 | 3 | 12 | 14 | 10 | 5 | mid | 105 | 0 | −4 | anti-air (S4 dip frame 03-4-1), a deep knee dip |
| Sweep | ↓+K | 9 | 3 | 22 | — | 11 | 8 | low | 115 | KD | −13 | hard knockdown (A3 frame 2, 01-3-3, low sweep to the ankle) — the real knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 105 | +2 | −4 | reactable (20f), diagonal cut (A1 hit 4, 01-1-4), TAGGED high |
| Step kick | →+K | 8 | 3 | 12 | 17 | 11 | 8 | mid | 130 | +3 | −3 | thrust half-step (A1 hit 1, 01-1-1), the longest normal |
| Low Heel Spin (DP) | L | 6 | 3 | 29 | 28 | 11 | 12 | high | 120 | KD | −20 | S4 as the DP **STRIKE**, AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip. Feet stay planted — a rising low spin, NOT a dragon punch |
| Won Parry | ←+L | 8 | 12 | 24 | — | — | 0 | mid | 0 | — | — | S2 as a **PARRY** (kind 'parry') — 12f catch window, high/mid only, never vs lows/throws/projectiles; success stuns the attacker 30f; deals NO damage |
| Viper Lock | ↓+L | 14 | 3 | 20 | — | — | 12 | throw | 85 | KD | — | S3 as a **COMMAND GRAB** (kind 'throw') — 14f startup, dmg 12, reach 85, hard KD, 8f tech window, unblockable |
| Dan Do Rekka (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 130 | 0 | −8 | S1, RUSH strike, NOT a projectile, chip, soft KD |
| Dan Do Rekka (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 19 | 14 | mid | 135 | −5 | −10 | S1, RUSH strike, NOT a projectile, chip, soft KD (blockstun 19, not the archetype 14, so adv() reports the bible's −10) |
| Air jab | air J | 4 | 6 | — | 13 | 9 | 4 | high | 105 | — | — | air-to-air capable |
| Air kick (jump-in) | air K | 6 | until landing | — | 17 | 13 | 8 | high | 120 | — | — | deep = more advantage, capped +8 block / +10 hit; NO cross-up |
| Throw | J+K / T / THR | 5 | 3 | 20 | — | — | 8 | throw | 70 | KD | — | hard KD, tech window 8f (uses the S3 reach pose, 03-3-1) |

**Slot mapping (her bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S4 Low Heel Spin as the DP **strike**; cyclone slot
(←+L) → S2 Won Parry as a **PARRY** (kind 'parry'); slam slot (↓+L)
→ S3 Viper Lock as a **COMMAND GRAB** (kind 'throw'); blastLight
(→+L) → S1 Dan Do Rekka light as a RUSH strike (kind 'special',
rush: true); blastHeavy (↓→+L) → S1 Dan Do Rekka heavy as a RUSH
strike (kind 'special', rush: true). **The blast pair is NOT split**
(unlike Yuki §1.6): both blast slots are S1 rush strikes, light and
heavy — the bible's S1 is a three-hit rekka, and the command grab (S3
Viper Lock) is testable without splitting. Both blast slots use the
special_1 (S1 Dan Do Rekka) animation. **No new engine kind was
needed** for Hana: S2 is a parry (the Mei-Lin Chi Sao precedent),
S3 is a command grab (the Yuki/Kenji precedent), S4 is a DP strike,
S1 is a rush strike — all existing kinds.

**S4 Low Heel Spin — a rising low spin, not a dragon punch.** The
bible calls S4 a rising low spin with the feet STAYING PLANTED (a DP
translation, not a dragon punch and not a jump); it is wired as the
DP-slot strike (6f startup, 3f active, 29f recovery, 12 damage, high,
120 reach, chip, soft KD, AA invuln 1–10f vs AIRBORNE ONLY, −20 on
block). It is reported plainly as the bible's DP translation, not as
a dragon punch and not as a grab. Verified in `verify_hana.py` §E:
the move hits a jumping opponent and a grounded foe alike for 11
(×0.90) and is −20 on block.

**S2 Won Parry — a parry, not a strike.** The bible says S2 is a
held parry (QCB hold, high/mid only, 8–12f active); it is wired as
the cyclone-slot parry (8f startup, 12f active, 24f recovery, 0
damage, mid, 0 reach, kind 'parry' — the Mei-Lin Chi Sao precedent,
same numbers). It catches high/mid strikes, never lows, throws or
projectiles; success stuns the attacker 30f; it deals NO damage.
Verified in `verify_hana.py` §E: the parry catches a jab (attacker
stunned 30f), does NOT catch a low, and a jab after the window
connects.

**S3 Viper Lock — a command grab, and her damage engine.** The bible
says S3 is a joint-lock command grab; it is wired as the slam-slot
grab (14f startup, 3f active, 20f recovery, 12 damage, throw height,
85 reach, kind 'throw', HARD KD, 8f tech window, unblockable). The
12 is a judgment call, recorded plainly: her command grab is her
damage engine, and 12 sits between Mei-Lin's 10 and Yuki's 14.
Verified in `verify_hana.py` §E: the grab connects at close range
for 11 (×0.90) with a hard KD, and whiffs out of range.

**S1 Dan Do Rekka — a three-hit rekka as a blast pair.** The bible
says S1 is a QCF rekka (three hits); the engine has no rekka input,
so the blast pair is the light/heavy pair of ONE special_1 animation
(the Daichi Oshidashi precedent): light 12f / 12 damage / −8, heavy
14f / 14 damage / −10, both rush strikes with a forward advance,
soft KD, chip. The atlas damage array is [0, 12, 0] — only the
middle frame deals damage. Verified in `verify_hana.py` §E: light
deals 11 (×0.90) and heavy 13 (×0.90), both with a forward advance.

**Damage-0 chain/finisher openers — the v0.7.7 non-hit rule.** Four
openers are dmg 0 in the atlas: A2 hit 1 (circular parry deflect),
B1 hit 1 (parry), B2 hits 1–2 (parries high/low), B4 hit 1 (pivot +
parry). Each connects, deals nothing, no stun, and the chain
continues to the next hit (the finisher path already skips 0-damage
frames, the Kenji B1 precedent). The atlas damage arrays are A1
[4, 5, 6, 7], A2 [0, 5, 6, 7], A3 [5, 6, 7, 8], A4 [5, 6, 7, 8],
B1 [0, 6, 7, 8], B2 [0, 0, 7, 8], B3 [5, 6, 7, 8], B4 [0, 6, 7, 8].
Verified in `verify_hana.py` §E: A2 deals 16 total (the kick1
parry deflect deals nothing and the chain continues), and the B
finishers deal 18 / 13 / 23 / 18.

**The A3 chain's knockdown is atlas-only.** The bible gives A3
(Gooseneck Drag) a knockdown on hit 3, but the A-string finishers
are strikes, not knockdowns: kick4 is wired with NO knockdown for
Hana (unlike Daichi's kick4, which has the hard KD). The ↓+K sweep
(9f, −13, hard KD) is the real knockdown; the A3 chain's KD exists
only in the atlas damage array ([5, 6, 7, 8], no kinds entry), the
same way Sora's, Akira's, Kenji's and Min-jun's A3 are atlas-only.

**B-string finishers are all strikes (no kinds arrays).** Every
B-string finisher frame is a strike or a parry — the locks are
depicted as control, none throws the opponent; only S3 throws — so
no per-frame `kinds` entry, and the v0.7.9 finisher-strike step-in
applies (a finisher strike steps toward the foe the way throw frames
do, but only while the foe is farther than at finisher start).
Expected HP (atlas damage ×0.90, rounded per hit): A1 20, A2 16,
B1 18, B2 13, B3 23, B4 18 — verified in `verify_hana.py` §D.
A3/A4 are atlas-only, as with Sora/Akira/Kenji/Min-jun. The throw
uses the S3 reach pose (03-3-1, no drawn throw frame yet, like
Daichi/Sora/Kenji/Min-jun).

**The open lock hands are the bible's 'free hand' read.** Five lock
frames draw the lock hand open without a visible knife (01-1-3,
01-2-2, 01-4-3, 03-3-1, 03-3-2). One targeted edit (add a knife to
the empty hand in 01-4-3) made no change, and a full redraw of sheet
01 (v3) was worse (ground lines, a long sword, a high back kick), so
v2 ships with the open lock hands recorded in the atlas
`known_flaws`. The bible's own 'free hand' language makes the open
lock hand a defensible read; the knives are in both hands in every
other frame and never change length.

Pipeline note (build_hana.py): the fit box is 360px; BAND_PAD is
120px; is_fx excludes ALL near-white (R>200 & G>200 & B>200) — her
S1 slash arcs are NEUTRAL white (median 253,253,253), so Min-jun's
green-tinted-only exclusion would not have caught them; the thin
silver knife blades are excluded the same way, harmlessly. Post-F2
audit found the dash-forward row drawn overlapping (the left
figure's outstretched knife crosses the right figure's hand), so the
h-split cut through R4C1's and R4C3's hands — fix_hana_fragments.py
surgically moved each hand+blade back onto its own arm stub
(scale-corrected: R4C1 1.41x, R4C3 1.04x), erased the foreign hand
from the donor, and inpainted the donor's vertical knife where the
blade had crossed it; it also erased two sheet-01 foreign fragments
(a dark dome at the ground in 01-3-3, a boot-sole bar above the head
in 01-4-3). The restored dash frames are 434px wide in the 512 cell
(2px right margin) — a FRAME FIT RULE exception, recorded in the
atlas `known_flaws`. The idle is front-on (two generations both drew
the neutral stance front-on), the walk is front-on to match, the dash
forward reads as a run (the same class as Renji's/Min-jun's
dash-forward read), and the dash-back frames are near-identical —
all recorded in the atlas `known_flaws`.

### 1.12 Tae "Bull" Kim — grappler, Ssireum / boxing (HP 115, walk 145 px/s, damage ×1.15)

Tenth real fighter after Hana (v0.7.14). Bible:
`characters/tae-kim.md`. Thick-necked Korean man, buzz cut, bomber
jacket, weighted gloves (never leave the hands, never change hands),
low square slightly crouched wrestling stance. The slowest walk in
the faction by design (145 px/s) and the slowest dash (a stomp, not
a sprint). All kicks below the knee; only two low leg hooks in the
whole kit. The uppercut IS real boxing (the combo-arc rule's
uppercut exception). Throws are real ssireum techniques (baedjigi,
deulbaejigi, andari, batdari, homigeori, eokkae jechigi) with the
grip adapted to collar-and-arm — a GAME INVENTION flagged in the
bible, because there is no satba belt in a fighting game. S2 Bull
Guard is an armoured walk, NOT a parry (GAME INVENTION). The jump is
one heavy hop with ONE downward elbow drop at the apex (GAME
INVENTION). **No spins, no high kicks, no projectiles, no teleports,
no thrown weapons, no suplex as a normal, no ground submissions**
(the bible's shared bans). **No projectile anywhere** — his →+L and
↓→+L are both the S1 Deulbaejigi command grab (the grappler/brawler
rule, §1.3).

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 6 | 2 | 9 | 12 | 8 | 4 | mid | 100 | +2 | −2 | Bull Rush hit 1 (A1): jab, lead glove (opener, half-step in) |
| Jab 2 | J | 6 | 2 | 10 | 13 | 9 | 5 | mid | 100 | +2 | −2 | Bull Rush hit 2 (A1): cross, rear glove (link) |
| Jab 3 | J | 7 | 2 | 10 | 13 | 9 | 6 | mid | 100 | +2 | −2 | Bull Rush hit 3 (A1): hook, lead glove (link, hooks around the guard) |
| Jab 4 | J | 7 | 3 | 11 | 16 | 11 | 7 | mid | 105 | +3 | −2 | Bull Rush hit 4 (A1): uppercut, rear glove (finisher — real boxing, ends in guard) |
| Jab 5 | J | 7 | 3 | 12 | 14 | 10 | 8 | mid | 105 | 0 | −4 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 6 | 3 | 12 | 0 | 0 | 0 | mid | 100 | — | — | Satba Grip hit 1 (A2): collar grip, **dmg 0** — the v0.7.7 non-hit rule, see below (no stun is defined, so no advantage applies) |
| Kick 2 | K | 8 | 3 | 13 | 17 | 13 | 5 | mid | 100 | +2 | −2 | Satba Grip hit 2 (A2): jab, free glove while holding the collar (link) |
| Kick 3 | K | 5 | 3 | 20 | 0 | 0 | 14 | throw | 85 | KD | — | Satba Grip hit 3 (A2): baedjigi, hip lift-and-throw — a REAL kind-'throw' chain hit (Yuki A-string precedent: hold D between hits to stay in the 85px grab range) |
| Kick 4 | K | 9 | 3 | 15 | 19 | 12 | 8 | mid | 100 | +2 | −5 | Satba Grip hit 4 (A2): stomping forearm — **WHIFFS by design** (foe down after the hit-3 throw, downed invulnerability, the Yuki-B1 pattern) |
| Kick 5 | K | 10 | 4 | 16 | 20 | 13 | 10 | mid | 100 | +1 | −6 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 9 | 3 | 14 | 22 | 13 | 9 | mid | 105 | +6 | −3 | anti-air (S4 dip frame 03-4-1), a deep knee dip |
| Sweep | ↓+K | 10 | 3 | 22 | 0 | 12 | 9 | low | 115 | KD | −12 | hard knockdown (A3 frame 1, 01-3-1, low sweep to the ankle) — the real knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 105 | +2 | −4 | reactable (20f), uppercut (A1 hit 4, 01-1-4), TAGGED high |
| Step kick | →+K | 9 | 3 | 12 | 17 | 11 | 8 | mid | 125 | +3 | −3 | jab stepping in (B3 frame 1, 02-3-1), the advancing normal |
| Bull Uppercut (DP) | L | 6 | 3 | 29 | 28 | 11 | 12 | high | 120 | KD | −20 | S4 as the DP **STRIKE**, AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip. Feet stay planted (rises on toes, does not jump) |
| Bull Guard | ←+L | 8 | 12 | 24 | 0 | 0 | 0 | mid | 0 | — | — | S2 as an **ARMOURED WALK** (NEW kind 'armour') — 12f window, advances at walk speed (145 px/s), absorbs ONE high/mid melee hit, then spent; see below |
| Andari Sweep | ↓+L | 13 | 4 | 24 | 24 | 14 | 12 | low | 150 | KD | −13 | S3 as a **LOW STRIKE**, two quick leg hooks at ankle height, hard KD, chip — NOT a command grab (the Min-jun S3 low-strike precedent) |
| Deulbaejigi (light) | →+L | 14 | 3 | 24 | 0 | 0 | 14 | throw | 85 | KD | — | S1 as a **COMMAND GRAB** (kind 'throw') — 14f startup, dmg 14, reach 85, hard KD, 8f tech window, unblockable |
| Deulbaejigi (heavy) | ↓→+L | 14 | 3 | 24 | 0 | 0 | 14 | throw | 85 | KD | — | S1, heavy slot — **IDENTICAL to blastLight**: S1 has a single form, so there is no light/heavy distinction |
| Air jab | air J | 5 | 6 | — | 14 | 10 | 5 | high | 105 | — | — | air-to-air capable |
| Air kick (elbow drop) | air K | 7 | until landing | — | 18 | 14 | 9 | high | 115 | — | — | the downward elbow drop at the apex; NO cross-up |
| Throw | J+K / T / THR | 5 | 3 | 20 | 0 | 0 | 14 | throw | 85 | KD | — | hard KD, tech window 8f (uses the S1 grip pose, 03-1-2, no drawn throw frame yet, like Daichi/Sora/Kenji/Min-jun/Hana) |

**Slot mapping (his bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S4 Bull Uppercut as the DP **strike**; cyclone
slot (←+L) → S2 Bull Guard as an **ARMOURED WALK** (NEW kind
'armour'); slam slot (↓+L) → S3 Andari Sweep as a **LOW STRIKE**
(kind 'special', NOT a grab); blastLight (→+L) → S1 Deulbaejigi as
a COMMAND GRAB (kind 'throw'); blastHeavy (↓→+L) → S1 Deulbaejigi,
**identical** — the blast pair is NOT split (unlike Yuki §1.6):
both blast slots are the same single-form command grab, because the
bible's S1 has no light/heavy distinction. Both blast slots use the
special_1 (S1 Deulbaejigi) animation. **One new engine kind was
needed** for Tae: S2 is the armoured walk (the Mei-Lin parry /
Sora evade precedent for a new defensive kind); S3 is a low strike
(the Min-jun precedent), S4 is a DP strike, S1 is a command grab —
all otherwise existing kinds.

**S2 Bull Guard — an armoured walk, NOT a parry (NEW kind
'armour').** The bible says S2 is an armoured walk (a GAME
INVENTION flagged in the bible): he walks forward in a guard and
absorbs one hit. It is wired as the cyclone-slot armour (8f
startup, 12f active, 24f recovery, 0 damage, mid, 0 reach, kind
'armour', numeric `advance: 145` on the move — the attack update
advances him at `m.advance` px/s during the active frames, the
same way `rush`/`retreat` advance). While in the window, ONE
high/mid melee hit is absorbed: no damage, no hitstun, reduced
pushback 7px, the armour is then spent (`armourSpent`, reset in
`startMove`), and the move keeps walking. Lows connect fully.
Throws and projectiles are unaffected. Unlike a parry, the attacker
is NOT stunned and their chain continues — the strike is spent
(`att.moveHitDone = true`, so it does not retry on later active
frames), but the attacker is free to keep swinging. Verified in
`verify_tae.py` §E: the armour absorbs a mid jab (no damage either
way, attacker not stunned, exactly one 'armour' event in the fight
log, Tae advances 15px net), does NOT absorb a low sweep, and a jab
after the window connects.

**S3 Andari Sweep — a low strike, NOT a command grab.** The bible
gives S3 as a low sweeping leg-hook attack; it is wired as the
slam-slot low strike (13f startup, 4f active, 24f recovery, 12
damage, low, 150 reach, hard KD, chip, −13 on block — the Min-jun
S3 low-strike precedent). The slam slot is the grab slot for most
grapplers, but Tae's grab lives on the blast pair, so S3 stays a
strike. Verified in `verify_tae.py` §E: the strike deals 14
(×1.15) with a hard KD (downF 51) and whiffs out of range.

**S1 Deulbaejigi — one command grab on both blast slots.** The
bible says S1 is a single-form command grab (deulbaejigi, a
two-handed lift-and-throw); there is no light/heavy distinction,
so blastLight and blastHeavy are identical objects (14f startup,
3f active, 24f recovery, 14 damage, throw height, 85 reach, kind
'throw', hard KD, 8f tech window, unblockable). Verified in
`verify_tae.py` §E: both slots connect at close range for 16
(×1.15) with a hard KD, Tae does not advance, and both whiff out
of range.

**S4 Bull Uppercut — a DP strike, feet planted.** The bible calls
S4 a rising uppercut; it is wired as the uppercut-slot DP strike
(6f startup, 3f active, 29f recovery, 12 damage, high, 120 reach,
chip, soft KD, AA invuln 1–10f vs AIRBORNE ONLY, −20 on block).
Feet stay planted (he rises on his toes, does not jump). Verified
in `verify_tae.py` §E: the move hits a jumping opponent and a
grounded foe alike for 14 (×1.15), the anti-air downF is 39
(soft KD) against the S3 hard KD's 51, and it is −20 on block.

**Damage-0 chain openers — the v0.7.7 non-hit rule.** Two openers
are dmg 0 in the atlas: A2 hit 1 (collar grip) and B1 hits 1–2
(grip entries). Each connects, deals nothing, no stun, and the
chain continues to the next hit (the finisher path already skips
0-damage frames, the Kenji B1 precedent). The atlas damage arrays
are A1 [4, 5, 6, 7], A2 [0, 5, 14, 8], A3 [5, 6, 7, 8], A4 [5, 6,
7, 8], B1 [0, 0, 14, 14], B2 [5, 6, 7, 14], B3 [5, 6, 7, 14],
B4 [0, 5, 7, 7]. Verified in `verify_tae.py` §E: the A2 chain
deals 22 total (the kick1 grip deals nothing, the hit-3 throw
connects for 16, the hit-4 forearm whiffs), and the B finishers
deal 16 / 37 / 37 / 22.

**B-string finishers use per-frame `kinds` (v0.7.6).** B1
Deulbaejigi Chain is ["", "", "throw", "throw"]: hit 3 is the
baedjigi throw (connects for 16), hit 4's throw whiffs (foe already
down, the Yuki-B1 pattern) — 16 HP total. B2 Hook-and-Hip Exchange
and B3 Bull Charge are ["", "", "", "throw"]: three strikes then
the throw finisher — 37 HP each. B4 Wrestler's Turn has NO kinds
(all strikes): the bible says the hit-3 baedjigi makes the
opponent "stagger sideways", a stagger not a knockdown, so it
resolves as a strike — 22 HP, no knockdown. The hit-3 strike
hitstun in B2/B3 is tuned 20f → 10f in the atlas so the stun ends
inside the hit-4 throw frame (the Yuki-B2 pattern). **The B2
throw frame is 200ms, not 160ms** (see the pipeline note below):
all three strikes push (45px each), so the throw frame starts at
dist 213 and must close 118px, and the v0.7.6 step-in (max 645
px/s) covers only ~107px in a 160ms frame — the throw whiffed at
dist 106 in the first verify run. B3's throw frame is 200ms for
the same reason and lands; Yuki's and Daichi's B2 have a 0-damage
opener so only two strikes push (throw starts at 168). The
200ms is an atlas tuning, not a bible change — the bible does not
specify ms durations.

**The A2 hit-3 throw is a REAL kind-'throw' chain hit.** The A2
Satba Grip chain's third hit is the baedjigi as a throw (5f
startup, 14 damage, 85px reach, hard KD — the Yuki A-string
precedent; the player holds D between hits to stay in range).
The hit-4 stomping forearm whiffs by design (foe down after the
hit-3 throw). The A2 knockdown is asserted from the fight log in
`verify_tae.py`, not from a snapshot: the hard KD lasts 52f
(~867ms) but the snapshot is taken 600ms after the kick4 press,
so the foe has legitimately woken up by then (the v0.7.13
log-over-polling rule). The A3 chain's knockdown is atlas-only,
as with Sora/Akira/Kenji/Min-jun/Hana: the ↓+K sweep (10f, −12,
hard KD) is the real knockdown. The throw uses the S1 grip pose
(03-1-2, no drawn throw frame yet).

Pipeline note (build_tae.py): the fit box is 360px (the Mei-Lin
box — the 460px Daichi box would oversize him); BAND_PAD is
120px; is_fx excludes ALL near-white (R>200 & G>200 & B>200, the
Hana rule); the vertical split cuts at the FIRST row starting a
sustained dark run (the Min-jun rule); stage-D SKIP = the duck
(04-1-1..1-3), the S4 deep knee dip (03-4-1), the S3 low wind-up
crouch (03-3-1), the takeoff crouch (04-3-1) and the tucked jump
(04-3-2/3-3); AIRBORNE = 04-3-2, 04-3-3. The B grouped 16/16/12/20
poses correctly; the idle robustH is 350 (in the 334–368 band); 0
frames rescaled in stage D; stage E planted 2 frames; stage F
scaled 0, dropped 0; F2 erased 46 foreign fragments. Post-F2
audit found one more fragment (a 37×5px dark sliver floating 2px
above the raised glove in 02-special-combos-3-3, the B3 hit-3
uppercut) — fix_tae_fragments.py erased exactly those 146px and
recomputed the trimmed box. **B2's throw frame is 200ms** (see
above): the first verify run failed B2 at 21 HP (the throw
whiffed at dist 106), and lengthening the throw frame from 160ms
to 200ms — matching B3's throw frame — let the step-in close the
gap; the bible's damage array is unchanged. Known flaws (atlas
`known_flaws`): sheet 01 R4C2 shows an open bare grip hand (a
single component, part of the pose); sheet 03 R3C3 reads as a
kneeling guard rather than a leg-hook lift; the duck hands are
fingerless/open gloves (the bible's duck description says "hands
open for a grip"); the dash forward reads run-ish (the same class
as Renji's/Min-jun's dash-forward read); sheet 02 R2C4's shoulder
throw reads as crossed arms and R2C3's homigeori reads as a lunge.

### 1.13 Soo-ah "Mute" Choi — rushdown, Jeet Kune Do / nunchaku (HP 88, walk 215 px/s, damage ×0.85)

Eleventh Mei-Lin-pipeline fighter, thirteenth real sprite overall
after Tae (v0.7.15). Bible: `characters/soo-ah-choi.md`. Hoodie up,
quiet, fast hands; strong side forward, side-on/bladed stance. The
lead hand holds one pair of nunchaku and strikes with it (never an
empty-hand punch); the rear empty hand is the fast straight lead and
does the trapping (pak sao / lop sao). The nunchaku never teleports,
changes hands, changes length or disappears; the figure eight is a
one-beat transition, never a helicopter spin. All kicks below the
knee (shin/knee stop kicks, ankle sweep). Fastest normals in the
game (jab 3f class); nunchaku strikes are slower with longer reach.
**No projectile, no Shoryuken/uppercut launcher, no thrown nunchaku,
no teleport, no air dash/double jump, no high kicks, no ground
grappling** (the bible's bans). **No projectile anywhere** — her →+L
is the S1 Intercept Rekka rush strikes (the grappler/brawler rule,
§1.3). Chip on blocked nunchaku specials only. The jump is a small
tight hop with ONE downward nunchaku strike at the apex (GAME
INVENTION flagged in the bible). S3's throw is a GAME INVENTION built
on the real chain trap; S4's scoop keeps both feet planted.

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 3 | 2 | 8 | 12 | 8 | 4 | mid | 105 | +3 | −1 | Straight Lead hit 1 (A1): rear empty hand, fastest normal in the game |
| Jab 2 | J | 5 | 2 | 9 | 13 | 9 | 5 | mid | 120 | +3 | −1 | Straight Lead hit 2 (A1): nunchaku straight strike, lead hand — slower, longer reach |
| Jab 3 | J | 4 | 2 | 9 | 14 | 10 | 6 | mid | 105 | +4 | 0 | Straight Lead hit 3 (A1): straight lead, rear hand |
| Jab 4 | J | 6 | 3 | 11 | 16 | 12 | 7 | mid | 125 | +3 | −1 | Straight Lead hit 4 (A1): nunchaku straight strike finisher |
| Jab 5 | J | 6 | 3 | 12 | 17 | 11 | 8 | mid | 125 | +4 | −2 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 6 | 3 | 11 | 0 | 0 | 0 | mid | 105 | — | — | Pak Sao Trap hit 1 (A2): pak sao deflect, **dmg 0** — the v0.7.7 non-hit rule, see below |
| Kick 2 | K | 6 | 3 | 12 | 16 | 11 | 5 | mid | 120 | +2 | −3 | Pak Sao Trap hit 2 (A2): nunchaku straight strike through the opened line |
| Kick 3 | K | 6 | 3 | 13 | 17 | 11 | 6 | mid | 105 | +2 | −4 | Pak Sao Trap hit 3 (A2): lop sao, rear hand hooks the arm down |
| Kick 4 | K | 7 | 3 | 14 | 18 | 12 | 7 | mid | 125 | +2 | −4 | Pak Sao Trap hit 4 (A2): nunchaku straight strike down the centerline — NO knockdown |
| Kick 5 | K | 8 | 4 | 16 | 20 | 13 | 8 | mid | 125 | +2 | −6 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 6 | 3 | 12 | 14 | 10 | 5 | mid | 105 | 0 | −4 | anti-air (S4 dip frame 03-4-1), deep knee dip, AA invuln vs air 1–6f |
| Sweep | ↓+K | 9 | 3 | 22 | 0 | 11 | 8 | low | 120 | KD | −13 | hard knockdown (A3 frame 2, 01-3-3, low sweep rear leg) — the real knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 120 | +2 | −4 | reactable (20f), nunchaku straight strike (A1 hit 4, 01-1-4), TAGGED high |
| Step kick | →+K | 8 | 3 | 12 | 17 | 11 | 8 | mid | 130 | +3 | −3 | straight lead half-step (A1 hit 1, 01-1-1), the advancing normal |
| Rising Scoop (DP) | L | 6 | 3 | 26 | 28 | 11 | 12 | high | 120 | KD | −17 | S4 as the DP **STRIKE**, AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip. Feet stay planted (rises on toes, NOT a dragon punch) |
| Stop-Hit | ←+L | 8 | 12 | 24 | 0 | 0 | 0 | mid | 0 | — | — | S2 as a **PARRY** (kind 'parry', the Mei-Lin Chi Sao precedent) — 12f catch window, high/mid only; see below |
| Chain Trap | ↓+L | 14 | 3 | 24 | 0 | 0 | 10 | throw | 85 | KD | — | S3 as a **COMMAND GRAB** (kind 'throw') — 14f startup, dmg 10, reach 85, hard KD, 8f tech window, unblockable, long whiff recovery |
| Intercept Rekka (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 130 | KD | −8 | S1 as a **RUSH STRIKE**, soft KD, chip — NOT a projectile |
| Intercept Rekka (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 19 | 14 | mid | 135 | KD | −10 | S1 heavy (blockstun 19, not the archetype 14, so adv() reports the bible's −10) |
| Air jab | air J | 4 | 6 | — | 13 | 9 | 4 | high | 105 | — | — | air-to-air capable |
| Air kick | air K | 6 | until landing | — | 17 | 13 | 8 | high | 120 | — | — | the one downward nunchaku strike at the apex; NO cross-up |
| Throw | J+K / T / THR | 5 | 3 | 20 | 0 | 0 | 8 | throw | 70 | KD | — | hard KD, tech window 8f (uses the S3 chain-reach pose, 03-3-1, no drawn throw frame yet, like Daichi/Sora/Kenji/Min-jun/Hana/Tae) |

**Slot mapping (her bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S4 Rising Scoop as the DP **strike**; cyclone
slot (←+L) → S2 Stop-Hit as a **PARRY** (kind 'parry'); slam slot
(↓+L) → S3 Chain Trap as a **COMMAND GRAB** (kind 'throw');
blastLight (→+L) / blastHeavy (↓→+L) → S1 Intercept Rekka RUSH
STRIKES, light + heavy — the blast pair is NOT split, both slots use
the special_1 animation. No new engine kind was needed for her
moves; the two engine additions that landed with her are the
per-frame `knockdowns` array (B2, below) and the atlas `ext` rect
(EXTENSION RULE, FRAMEWORK.md §2.12).

**S2 Stop-Hit — a parry, not a block.** Wired as the cyclone-slot
parry (8f startup, 12f active, 24f recovery, 0 damage, kind 'parry'
— the Mei-Lin Chi Sao precedent): catches high/mid melee only,
success stuns the attacker 30f, never reflects projectiles, whiff is
punishable. Verified in `verify_sooah.py` §E: catches a mid jab
(no damage either way, one 'parry' event in the fight log), does NOT
catch a low sweep, and a jab after the window connects.

**S3 Chain Trap — a command grab.** 14f startup, dmg 10 (rushdown
grab, the Mei-Lin precedent), reach 85, hard KD, 8f tech window,
unblockable; the miss recovery (24f) is the extended chain.
Verified in §E: connects at close range for 9 (×0.85) with the foe
down, whiffs out of range.

**S1 Intercept Rekka — rush strikes, not a projectile.** Light
12f/−8, heavy 14f/−10, both advance during active frames, soft KD,
chip. Verified in §E: light 10 / heavy 12 (×0.85), foe down, p1
advances; whiffs out of range.

**S4 Rising Scoop — a DP strike, feet planted.** 6f startup, AA
invuln 1–10f vs AIRBORNE ONLY, −17 on block, soft KD. Verified in
§E: hits a jumping opponent and a grounded foe alike for 10
(×0.85); §E2 reads soft-KD downF 39 against the sweep's hard 51.

**Damage-0 chain/finisher openers — the v0.7.7 non-hit rule.** A2
hit 1 (pak sao) and A4 hit 1 (feint) are dmg 0 in the chain; B1
hits 1–2 (block, figure-eight transition), B2 hit 1 (dropped-guard
bait), B3 hit 2 (wrist roll) and B4 hit 1 (pivot + feint) are dmg 0
in the finisher atlas. Each connects, deals nothing, no stun, and
the string continues (the finisher path skips 0-damage frames). The
atlas damage arrays are A1 [4, 5, 6, 7], A2 [0, 5, 6, 7], A3 [5, 6,
7, 8], A4 [0, 6, 7, 8], B1 [0, 0, 7, 8], B2 [0, 6, 7, 8], B3 [5, 0,
6, 8], B4 [0, 6, 7, 8]. Verified in §E/§E3: A1 18 HP, A2 15 HP,
B1–B4 13/18/16/18 HP (×0.85).

**B2 hit 4 — the first KNOCKDOWN FINISHER STRIKE (v0.7.15).** Her
bible's B2 "Attack by Drawing" finisher is a low sweep that "knocks
them down as they overextend" — a knockdown STRIKE, which the
finisher path could not express before (only kind-'throw' frames,
per-frame `kinds` v0.7.6, knocked down). The atlas now carries a
per-frame `knockdowns` array parallel to `damage`, same shape as
`kinds` ('' = none, 'hard'/'soft' = knockdown); `buildAnims()`
passes it through and the finisher strike branch sets
`fm.knockdown` from it, so the hit resolves through `tryMeleeHit`
at finisher strike reach (140) — **no grab range, no tech window**.
Only Soo-ah's B2 carries knockdowns (['', '', '', 'hard']); her B
strings carry NO `kinds` (all strikes — B3's chain wrap traps, it
does not throw; B4 hit 3 staggers sideways). Additive only: no
other fighter's finisher changes (asserted in `verify_sooah.py` §C
across all 13 atlases, plus the full regression). Verified from the
fight log in §E3, not from state: B2 hits land at attIdx 1/2/3,
hit 4 is kind 'special' with knockdown 'hard', one hard knockdown
event (downF 52), zero tech/throw events. A3/A4 are atlas-only, as
with Sora/Akira/Kenji/Min-jun/Hana/Tae; the A3 chain's
knockdown-on-hit-3 is atlas-only too — the ↓+K sweep is the real
hard KD. The throw uses the S3 chain-reach pose (03-3-1, no drawn
throw frame yet).

**EXTENSION RULE (FRAMEWORK.md §2.12) — first fighter built under
it.** Atlas animation entries may carry a per-frame `ext` array
parallel to `frames`: `ext[i]` is `null` (plain 512 cell) or
`{w, h, dx, dy}` — source-rect size in sheet px and offset of its
origin from the nominal cell origin (dx,dy ≤ 0 extending left/up).
The renderer draws the extended rect at the same SCALE with the
pivot (256,478) on the same screen point in both facings; visual
only. Three of her frames carry ext: 01-1-2 (A1 hit 2, full
nunchaku extension, content x5–505, ext {w:529,h:512,dx:−9,dy:0})
and 03-4-2/4-3 (S4 scoop/recovery, stick raised overhead, ext
h:519/521, dy:−7/−9). The rects overlap only transparent neighbour
margin (asserted at build). Atlases without `ext` draw exactly as
before.

Pipeline note (build_sooah.py): her sheets were drawn on flat BLUE
(~(76,122,180)), not black — stage A keys pixels within distance 40
of the border-median background to pure black (plus blue despill)
before the proven black-background stages run; at threshold 35–55
every sheet gives exactly the expected component count
(16/16/12/20/4) and nothing on her body is blue. **One uniform
scale per sheet** anchored to a reference upright pose at 360px
(01-1-1 303, 02-1-1 320, 03-2-2 399, 04 idle 359) replaces the
per-pose fit box (EXTENSION RULE): under fit-box her wide strikes
were morphed small (01-1-2 robustH 247 vs idle 348); at sheet scale
353 vs 352, and every A/B strike frame's robustH is within
0.80–1.10× idle. BAND_PAD 120px; `is_fx` excludes ALL near-white;
stage-D SKIP = duck (04-1-1..1-3), S1 crouch (03-1-1), S4 dip +
scoop + recovery (03-4-1..4-3 — the raised stick makes robustH
measure the weapon arc, and stage D's shrink would morph her ~24%
small), takeoff (04-3-1), tucked jump (04-3-2/3-3); AIRBORNE =
04-3-2, 04-3-3. Idle robustH 352; 0 frames rescaled in stage D;
stage E planted 9; stage F scaled 0, dropped 1 fragment, emitted
the 3 ext rects; F2 erased 85 foreign fragments; final alpha
cleanup zeroed 47px of ≤12-alpha blue keying residue. Post-F2 audit
found no severed figure (no non-main component ≥200px in any cell).
Known flaws (atlas `known_flaws`): mixed facing (01/04/05 left,
02/03 mostly right — recorded, not mirrored, the Kage precedent);
01-2-1 pak sao nunchaku dangles from the waist, both hands open
(splice keeper); chain length varies, several strikes staff-like
(02-1-3, 02-3-1, 03-1-2, 03-3-1); B4 stop kick at knee height;
stand-block bar extends both sides like a staff; S4 recovery
front-on; dash forward reads run-like; dash back near-identical.

### 1.14 Jae "Shadow" Shin — brawler, Muay Thai / elbows and knees (HP 105, walk 170 px/s, damage ×1.05)

Twelfth Mei-Lin-pipeline fighter, fourteenth real sprite overall
after Soo-ah (v0.7.16). Bible: `characters/jae-shin.md`. Bare
chest, sak yant-style tattoos, Muay Thai shorts, barefoot; upright
square stance, hands high, elbows tight. Elbows (sok) and knees
(khao) are the identity; the clinch (chap kho) is his damage
engine; the teep controls range. **Every kick body height or
below** — the bible deliberately excludes the high roundhouse and
the spinning elbow (sok klap); Min-jun keeps the high kicks. His
uppercut is an ELBOW (sok ngat), never an uppercut punch. **No
projectile (no Tiger Shot), no teleport, no air dash/double jump,
no thrown weapon, no ground grappling, no clinch as a permanent
hold, tattoos never disappear** (the bible's bans). **No
projectile anywhere** — his →+L is the S3 Teep Rekka rush strikes
(the grappler/brawler rule, §1.3). Chip on blocked specials. The
jump is a springy hop with ONE flying knee (khao loi) at the apex;
the flying knee is the jump attack only (S4 is the grounded
step-up knee, khao yiap).

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 5 | 2 | 9 | 13 | 9 | 4 | mid | 100 | +3 | −1 | Eight Limbs hit 1 (A1): jab (mat na), lead fist, 5f brawler class |
| Jab 2 | J | 6 | 2 | 10 | 14 | 10 | 5 | mid | 90 | +3 | −1 | Eight Limbs hit 2 (A1): horizontal elbow (sok tat) — fast, SHORT range |
| Jab 3 | J | 8 | 3 | 13 | 17 | 12 | 7 | mid | 95 | +2 | −3 | Eight Limbs hit 3 (A1): straight knee (khao trong) — slower, more damage |
| Jab 4 | J | 7 | 3 | 12 | 17 | 12 | 7 | mid | 105 | +3 | −2 | Eight Limbs hit 4 (A1): cross (mat trong) finisher — NO knockdown |
| Jab 5 | J | 8 | 3 | 14 | 19 | 13 | 9 | mid | 105 | +3 | −3 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 8 | 3 | 12 | 0 | 0 | 0 | mid | 85 | — | — | Plum Clinch hit 1 (A2): double collar tie (chap kho), **dmg 0** — the v0.7.7 non-hit rule, see below |
| Kick 2 | K | 8 | 3 | 13 | 17 | 12 | 6 | mid | 95 | +2 | −3 | Plum Clinch hit 2 (A2): diagonal knee (khao chiang) to the ribs |
| Kick 3 | K | 7 | 3 | 13 | 18 | 12 | 7 | mid | 90 | +3 | −3 | Plum Clinch hit 3 (A2): uppercut elbow (sok ngat) launcher — an ELBOW, not a punch |
| Kick 4 | K | 10 | 3 | 16 | 20 | 13 | 8 | mid | 120 | +2 | −5 | Plum Clinch hit 4 (A2): roundhouse (te tat) BODY height finisher — never a high kick, NO knockdown |
| Kick 5 | K | 11 | 3 | 18 | 21 | 14 | 10 | mid | 120 | +1 | −6 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 8 | 3 | 13 | 20 | 12 | 8 | mid | 95 | +5 | −3 | anti-air (S1 dip frame 03-1-1), deep knee dip, AA invuln vs air 1–6f |
| Sweep | ↓+K | 10 | 3 | 22 | 0 | 12 | 9 | low | 115 | KD | −12 | hard knockdown (A4 frame 1, 01-4-1, low roundhouse te chiang) — the real knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 95 | +2 | −4 | reactable (20f), uppercut elbow (sok ngat, A2 hit 3, 01-2-3), TAGGED high |
| Step kick | →+K | 9 | 3 | 13 | 17 | 11 | 8 | mid | 130 | +2 | −4 | straight teep (thip trong, A3 hit 1, 01-3-1), the advancing normal — longest normal reach |
| Sok Ngat Rising (DP) | L | 6 | 3 | 28 | 28 | 11 | 13 | high | 100 | KD | −19 | S1 as the DP **STRIKE**, AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip. Feet stay planted (rises on toes, NOT a dragon punch, NOT an uppercut punch) |
| Khao Yiap | ←+L | 13 | 4 | 22 | 23 | 14 | 12 | mid | 110 | KD | −11 | S4 step-up knee as an advancing **STRIKE** (kind 'special', rush — the Min-jun cyclone-strike precedent), soft KD, chip — NOT a parry (his bible has no parry special) |
| Chap Kho Clinch | ↓+L | 12 | 3 | 26 | 0 | 0 | 12 | throw | 85 | KD | — | S2 as a **COMMAND GRAB** (kind 'throw') — 12f startup, dmg 12, reach 85, hard KD, 8f tech window, unblockable, long whiff recovery (the open arms) |
| Teep Rekka (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 130 | KD | −8 | S3 as a **RUSH STRIKE** (teep, knee, elbow stages), soft KD, chip — NOT a projectile |
| Teep Rekka (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 19 | 14 | mid | 135 | KD | −10 | S3 heavy (blockstun 19, not the archetype 14, so adv() reports the bible's −10) |
| Air jab | air J | 5 | 6 | — | 14 | 10 | 5 | high | 100 | — | — | air-to-air capable |
| Air kick | air K | 7 | until landing | — | 18 | 14 | 9 | high | 110 | — | — | the ONE flying knee (khao loi) at the apex; NO cross-up |
| Throw | J+K / T / THR | 5 | 3 | 20 | 0 | 0 | 10 | throw | 75 | KD | — | hard KD, tech window 8f (uses the S2 open-arms tie pose, 03-2-1, no drawn throw frame yet, like Daichi/Sora/Kenji/Min-jun/Hana/Tae/Soo-ah) |

**Slot mapping (his bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S1 Sok Ngat Rising as the DP **strike**;
cyclone slot (←+L) → S4 Khao Yiap as an advancing **STRIKE**
(kind 'special', rush — the Min-jun precedent; his forearm parry
is the B1 finisher opener only, he has no parry special); slam
slot (↓+L) → S2 Chap Kho Clinch as a **COMMAND GRAB** (kind
'throw'); blastLight (→+L) / blastHeavy (↓→+L) → S3 Teep Rekka
RUSH STRIKES, light + heavy — the blast pair is NOT split, both
slots use the special_3 animation. No new engine kind was needed
for his moves.

**S1 Sok Ngat Rising — a DP strike, feet planted.** 6f startup,
AA invuln 1–10f vs AIRBORNE ONLY, −19 on block, soft KD. Verified
in `verify_jae.py` §E: hits a jumping opponent and a grounded foe
alike for 14 (×1.05); §E2 reads soft-KD downF 39 against the
sweep's hard 51.

**S4 Khao Yiap — an advancing strike, not a parry.** 13f startup,
rush advance, −11 on block, soft KD, chip. Verified in §E:
connects at close range for 13 (×1.05) with p1 advancing and the
foe down; whiffs out of range.

**S2 Chap Kho Clinch — a command grab.** 12f startup, dmg 12
(the clinch is his damage engine), reach 85, hard KD, 8f tech
window, unblockable; the miss recovery (26f) is the open arms.
Verified in §E: connects at close range for 13 (×1.05) with the
foe down, whiffs out of range.

**S3 Teep Rekka — rush strikes, not a projectile.** Light
12f/−8, heavy 14f/−10, both advance during active frames, soft
KD, chip. Verified in §E: light 13 / heavy 15 (×1.05), foe down,
p1 advances; whiffs out of range.

**Damage-0 chain/finisher openers — the v0.7.7 non-hit rule.**
A2 hit 1 (collar tie), B1 hits 1–2 (forearm parry, tie) and B4
hit 1 (pivot + tie) are dmg 0 in the chain/finisher atlas. Each
connects, deals nothing, no stun, and the string continues (the
finisher path skips 0-damage frames). The atlas damage arrays are
A1 [4, 5, 7, 7], A2 [0, 6, 7, 8], A3 [5, 6, 7, 8], A4 [5, 6, 7,
8], B1 [0, 0, 7, 8], B2 [6, 7, 7, 8], B3 [5, 6, 7, 9], B4 [0, 6,
7, 8]. Verified in §E/§E3: A1 23 HP, A2 21 HP, B1–B4
15/28/27/21 HP (×1.05).

**B finishers are ALL STRIKES.** His B strings carry NO `kinds`
and NO `knockdowns` (the clinch throw is S2, not a finisher
frame; B4 hit 3 staggers sideways, a strike). B1's alternating
clinch knees ×2 are one drawn knee frame, one engine hit.
Asserted in `verify_jae.py` §C (knockdowns still ride ONLY on
Soo-ah's B2 and ext ONLY on Soo-ah's A1/S4 across all 14
atlases) and proven from the fight log in §E3: hits land as kind
'special' at attIdx [2,3] / [0,1,2,3] / [0,1,2,3] / [1,2,3]
(dmg-0 frames skipped), zero knockdown/tech/throw events, foe
never down. A3/A4 are atlas-only, as with
Sora/Akira/Kenji/Min-jun/Hana/Tae/Soo-ah; the A3 chain's
knockdown-on-hit-3 is atlas-only too — the ↓+K sweep is the real
hard KD. The throw uses the S2 open-arms tie pose (03-2-1, no
drawn throw frame yet).

**EXTENSION RULE (FRAMEWORK.md §2.12) — no ext frames needed.**
Every frame fits [14,498] at full body scale (minimum margin
33px), so Jae carries no `ext` rects; the teep frame (01-3-1)
robustH 344 vs idle 355 proves the extended limb did not shrink
the body (§G).

Pipeline note (build_jae.py): his sheets are on pure BLACK, so
stage A keys the background ONLY if the border median is bright
(mean > 30) — keying black would eat his black shorts and hair.
**One uniform scale per sheet** anchored to a reference upright
pose at 360px (01 jab 321, 02 jab 312, 03 guard recovery 432, 04
idle 348). Stage-D SKIP = duck (04-1-1..1-3), S1 dip (03-1-1),
takeoff (04-3-1), jump (04-3-2/3-3); AIRBORNE = 04-3-2, 04-3-3.
Idle robustH 355; 0 frames rescaled in stage D; stage E planted
11; stage F scaled 0, dropped 0, emitted 0 ext rects; F2 erased
100 foreign fragments. Elbow poses the generator kept drawing as
punches were spliced from a dedicated 2-pose elbow sheet (and
02-4-1's uppercut elbow into 03-1-2) — pure-black backgrounds
make the splices seamless. Known flaws (atlas `known_flaws`):
spliced elbows' tattoo pattern differs slightly; 03-1-3 S1
recovery elbow cocked behind the head; 01-3-2 low roundhouse at
body height (01-4-1 lower, angled — the sweep frame); clinch
grips grip empty air (01-2-1 hands clasped, 01-2-2 one hand
raised, 03-2-2 hands at his own head); 02-4-1 pivot reads
arm-across-face; 02-2-3 hands reach to the knee; B1 knees ×2 one
frame; 03-4-1 step-back foot off the ground; 04-3-2 flying knee
tucked/soft read; dash forward run-like; dash back
near-identical; tattoo/shorts pattern varies slightly but tattoos
never disappear.

### 1.15 Eun "Spider" Jung — assassin, Silat (Harimau) / twin kerambit (HP 85, walk 220 px/s, damage ×0.85)

Thirteenth Mei-Lin-pipeline fighter, fifteenth real sprite
overall after Jae (v0.7.17). Bible: `characters/eun-jung.md`.
Korean woman, dark streetwear, hood up, twin kerambit in
**REVERSE grip** (the documented exception — blade points
downward from the bottom of the fist, curves forward, finger
ring visible; forward grip never appears as the default).
**Deep low crouch is home** — she never stands upright as a
neutral; idle robustH 297, the lowest silhouette in the
faction. Short, fast, close-range hooking/raking strikes;
**every kick below the knee** (only low sweeps, no
roundhouse/high kicks); the **shortest weapon range in the
game** (normals reach 80–90). **No projectile, no
uppercut/Shoryuken launcher, no spinning kerambit, no thrown
kerambit, no teleport, no air dash** (bible override of the
assassin archetype — her low ground dash is the gap-closer),
**no double jump, no ground grappling, no empty-hand punch
while holding a kerambit** (the A4 hit-3 ring punch is allowed
because the finger ring itself is the weapon). Chip only on
blocked specials. The jump is a small tight hop with ONE
downward raking cut; no cross-up.

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 3 | 2 | 8 | 12 | 8 | 4 | mid | 85 | +3 | −1 | Tiger Claw hit 1 (A1): raking cut, 3f assassin class |
| Jab 2 | J | 4 | 2 | 9 | 13 | 9 | 4 | mid | 85 | +3 | −1 | Tiger Claw hit 2 (A1): rear raking cut, other hand/other line |
| Jab 3 | J | 5 | 2 | 10 | 14 | 10 | 5 | mid | 80 | +3 | −1 | Tiger Claw hit 3 (A1): hooking cut — shortest normal |
| Jab 4 | J | 6 | 3 | 11 | 16 | 12 | 6 | mid | 90 | +3 | −1 | Tiger Claw hit 4 (A1): cross-body rake finisher — NO knockdown |
| Jab 5 | J | 7 | 3 | 13 | 17 | 12 | 8 | mid | 90 | +3 | −1 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 6 | 3 | 12 | 15 | 10 | 4 | low | 105 | +1 | −4 | Harimau Pounce hit 1 (A2): low sweep sapuan opener (damaging, not dmg-0) |
| Kick 2 | K | 5 | 2 | 10 | 14 | 10 | 5 | mid | 85 | +3 | −1 | Harimau Pounce hit 2 (A2): raking cut |
| Kick 3 | K | 6 | 3 | 12 | 17 | 11 | 6 | mid | 80 | +3 | −3 | Harimau Pounce hit 3 (A2): hooking cut |
| Kick 4 | K | 7 | 3 | 13 | 18 | 12 | 7 | mid | 90 | +3 | −3 | Harimau Pounce hit 4 (A2): centerline rake finisher — NO knockdown |
| Kick 5 | K | 8 | 3 | 15 | 19 | 13 | 9 | mid | 90 | +3 | −3 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 5 | 3 | 11 | 14 | 10 | 5 | low | 85 | +1 | −3 | low raking cut (A4 hit 2, 01-4-2) |
| Sweep | ↓+K | 9 | 3 | 22 | 0 | 11 | 8 | low | 110 | KD | −13 | hard knockdown (A2 frame 1, 01-2-1, sapuan) — the real knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 8 | high | 85 | +2 | −4 | reactable (20f), raking cut high (B2 hit 1, 02-2-1), TAGGED high |
| Step kick | →+K | 8 | 3 | 12 | 16 | 11 | 7 | low | 110 | +2 | −3 | step-in low sweep (A4 hit 1, 01-4-1) — K is low only, NO knockdown |
| Rising Claw (DP) | L | 6 | 3 | 28 | 28 | 11 | 12 | high | 90 | KD | −19 | S4 as the DP **STRIKE**, AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip. Feet stay planted (rises on toes, does NOT jump) |
| Kucing Evade | ←+L | 8 | 12 | 24 | 0 | 0 | 0 | — | 0 | — | — | S2 as a **height-gated EVADE** (kind 'evade', lowProfile) — high/mid pass over her, LOWS connect outright, no retreat, NOT a block |
| Claw Snatch | ↓+L | 12 | 3 | 26 | 0 | 0 | 12 | throw | 80 | KD | — | S3 as a **COMMAND GRAB** (kind 'throw') — hook-and-throw with low sweep, reach 80 (shortest grab), hard KD, unblockable |
| Harimau Rake (light) | →+L | 11 | 4 | 20 | 23 | 15 | 11 | mid | 105 | KD | −8 | S1 as a **RUSH STRIKE** (QCF rekka), soft KD, chip — NOT a projectile |
| Harimau Rake (heavy) | ↓→+L | 13 | 4 | 26 | 24 | 19 | 13 | mid | 110 | KD | −10 | S1 heavy |
| Air jab | air J | 4 | 6 | — | 14 | 10 | 4 | high | 80 | — | — | air-to-air capable |
| Air kick | air K | 6 | until landing | — | 18 | 14 | 8 | high | 90 | — | — | ONE downward raking cut; NO cross-up |
| Throw | J+K / T / THR | 5 | 3 | 20 | 0 | 0 | 8 | throw | 70 | KD | — | hard KD (uses the S3 hook pose, 03-3-1, no drawn throw frame yet, like the other pipeline fighters) |

**Slot mapping (her bible's S1–S4 onto the four special slots):**
uppercut slot (L) → S4 Rising Claw as the DP **strike**;
cyclone slot (←+L) → S2 Kucing Evade as the height-gated
**evade**; slam slot (↓+L) → S3 Claw Snatch as a **COMMAND
GRAB** (kind 'throw'); blastLight (→+L) / blastHeavy (↓→+L) →
S1 Harimau Rake RUSH STRIKES, light + heavy — the blast pair is
NOT split, both slots use the special_1 animation.

**S2 Kucing Evade — the height-gated evade (new, additive).**
The bible: she drops even lower and high/mid attacks pass over
her for 8–12f; on success she rakes from below; whiff leaves
her stuck low and punishable; **she loses to lows outright**.
It is explicitly a game invention, not a Silat technique, and
not a block. The existing `kind: 'evade'` (Sora's Smoke Veil)
whiffed every height and stepped backward, so v0.7.17 adds one
additive flag: `lowProfile: true` on Eun's cyclone move makes
the evade whiff only non-low melee in `tryMeleeHit`; a low
falls through and connects. No `retreat`, so she stays in
place. Sora has no flag and behaves exactly as before.
Verified in `verify_eun.py` §E three ways: mid jab into the
window whiffs (no damage either way, attacker NOT stunned —
not a parry — 'evade' in the fight log, p1 x unchanged); low
sweep into the window connects with no evade event; jab after
the window connects. The "rake from below" on success is the
player's follow-up normal from the low stance, not an
automatic counter.

**S4 Rising Claw — a DP strike, feet planted.** 6f startup, AA
invuln 1–10f vs AIRBORNE ONLY, −19 on block, soft KD.
Verified in §E: hits a jumping opponent and a grounded foe
alike for 10 (×0.85); §E2 reads soft-KD downF 39 against the
sweep's hard 51.

**S3 Claw Snatch — a command grab.** 12f startup, dmg 12,
reach 80 (shortest grab in the game), hard KD, unblockable.
Verified in §E: connects at close range for 10 (×0.85) with
the foe down, whiffs out of range.

**S1 Harimau Rake — rush strikes, not a projectile.** Light
11f/−8, heavy 13f/−10, both advance during active frames,
soft KD, chip. Verified in §E: light 9 / heavy 11 (×0.85),
foe down, p1 advances; whiffs out of range.

**Damage-0 finisher opener — the v0.7.7 non-hit rule.** B1
hit 1 (pukulan parry) is dmg 0 in the finisher atlas; it
connects, deals nothing, no stun, and the string continues
(the finisher path skips 0-damage frames). B1's raking cuts
×2 are one double-rake frame, one engine hit. The atlas
damage arrays are A1 [4, 4, 5, 6], A2 [4, 5, 6, 7], A3 [4, 5,
6, 7], A4 [4, 5, 6, 7], B1 [0, 5, 6, 7], B2 [5, 5, 6, 7], B3
[5, 6, 6, 8], B4 [5, 6, 6, 7]. Verified in §E/§E3: A1 15 HP,
A2 18 HP, B1–B4 15/19/21/20 HP (×0.85).

**B finishers are ALL STRIKES.** Her B strings carry NO
`kinds` and NO `knockdowns` (the grab is S3, not a finisher
frame). Asserted in `verify_eun.py` §C (knockdowns still ride
ONLY on Soo-ah's B2 and ext ONLY on Soo-ah's A1/S4 across all
15 atlases) and proven from the fight log in §E3: hits land
as kind 'special' at attIdx [1,2,3] / [0,1,2,3] / [0,1,2,3] /
[0,1,2,3] (dmg-0 frame skipped), zero knockdown/tech/throw
events, foe never down. A3/A4 are atlas-only, as with the
other pipeline fighters; the A3 chain's knockdown-on-hit-3 is
atlas-only too — the ↓+K sweep is the real hard KD. The throw
uses the S3 hook pose (03-3-1, no drawn throw frame yet).

**EXTENSION RULE (FRAMEWORK.md §2.12) — no ext frames
needed.** Every frame fits [14,498] at full body scale
(minimum margin 34px), so Eun carries no `ext` rects; the
double-rake frame (01-4-4) robustH 281 vs idle 297 proves the
extended limbs did not shrink the body (§G).

Pipeline note (build_eun.py): her sheets are on pure BLACK,
so stage A keys the background ONLY if the border median is
bright. **One uniform scale per sheet** anchored to the
reference CROUCH pose at 300px (01: 326, 02: 319, 03: 352, 04:
297) — she never stands upright, so the usual 360px upright
anchor would inflate her crouch to standing-fighter height.
Stage-D SKIP = duck (04-1-1..1-3), S2 evade row (03-2-1..2-3),
S4 row (03-4-1..4-3, the rise), jump takeoff/apex/descent
(04-3-1..3-3). Idle robustH 297; stage D rescaled only walk
frames 2–4 (357/356/356 → 295/296/296); stage E planted 0;
stage F scaled 0, dropped 0, emitted 0 ext rects; F2 erased 6
foreign fragments. Sheet 01 v1 and its edit hid the rear
kerambit (bible violation) and were rejected for a fresh v2
with both blades in every frame. Known flaws (atlas
`known_flaws`): 02-1-3 rear blade tip only; striking blade
reads long/thin in 02-3-1/3-2/4-1/4-2/4-4; 01-3-3 sweep
partly front-on; 02-4-3 B4 elbow reads as tucked guard; B1
raking cuts ×2 one frame; S3 reach/recovery hook arm cocked
back; hurt frame 04-2-4 feet off ground; dash forward
run-like; dash back near-identical; walk frames 2–4 taller
bent-over crouch, face hidden by hood; hood point/sleeve
patch varies slightly between sheets; throw uses S3 hook pose.

### 1.16 Dong-hyuk "Preacher" Bae — brawler, street boxing / barbed-wire bat (HP 105, walk 170 px/s, damage ×1.05)

Fourteenth Mei-Lin-pipeline fighter, sixteenth real sprite
overall after Eun (v0.7.18). Bible:
`characters/dong-hyuk-bae.md`. Calm Korean man, long charcoal
coat to the calves, prayer beads on the **lead wrist**, ONE
black fingerless glove on the lead hand, and the barbed-wire
bat in the **REAR hand in every frame** — it never changes
hands, length, disappears, spins or is thrown. **One hand
boxes, the other carries the bat**: the lead gloved hand does
all the punching (jab, cross, hook, uppercut — cross/uppercut
are lead-hand here because the rear hand holds the bat, per
the bible), and a punch from the bat hand is a bat strike, not
a fist. Bat motion is escrima/arnis solo baston (abanico fan,
banda y banda slash, rompida overhead circling strike,
sungkiti thrust); **no sinawali** (one bat, one empty boxing
hand). The barbed wire is a flagged street-weapon invention:
it justifies **chip on blocked bat strikes (specials only)**
and never extends reach. Upright stance, guard high, bat
low/back, calm stillness — not a bladed boxer stance, not a
horse stance. **All kicks below the knee; ONE low shin kick in
the whole kit**; never a roundhouse/high kick. **No
projectile, no teleport, no air dash/double jump, no ground
grappling, no run**; prayer beads are never a weapon. The jump
is a short heavy hop with ONE downward rompida at the apex; no
cross-up. Bat normals are **slower with longer reach than his
punches** (125–130 vs 95–105) — the trade is the kit, and
whiffed bat swings are very punishable. He must feel different
from Jae despite the same brawler shape: bat reach instead of
elbows/knees. Beats rushdowns overextending into the bat arc;
loses to zoners and assassins inside it.

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 5 | 2 | 9 | 13 | 9 | 4 | mid | 100 | +3 | −1 | Sermon hit 1 (A1): jab, lead gloved hand, 5f brawler class |
| Jab 2 | J | 7 | 3 | 12 | 16 | 11 | 5 | mid | 125 | +2 | −3 | Sermon hit 2 (A1): abanico fan strike with the bat — slower, LONGER reach |
| Jab 3 | J | 6 | 2 | 10 | 14 | 10 | 6 | mid | 105 | +3 | −1 | Sermon hit 3 (A1): cross, lead hand straight punch as the bat retracts |
| Jab 4 | J | 9 | 3 | 15 | 19 | 13 | 7 | mid | 130 | +2 | −4 | Sermon hit 4 (A1): banda y banda horizontal bat slash finisher — NO knockdown |
| Jab 5 | J | 10 | 3 | 17 | 21 | 14 | 9 | mid | 130 | +2 | −5 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 5 | 2 | 9 | 13 | 9 | 4 | mid | 100 | +3 | −1 | Confession hit 1 (A2): jab, lead hand, draws the guard up |
| Kick 2 | K | 8 | 3 | 14 | 17 | 12 | 6 | mid | 130 | +1 | −4 | Confession hit 2 (A2): sungkiti bat thrust to the stomach |
| Kick 3 | K | 7 | 2 | 11 | 15 | 10 | 6 | mid | 95 | +3 | −2 | Confession hit 3 (A2): hook, lead hand around the guard |
| Kick 4 | K | 11 | 3 | 18 | 20 | 13 | 8 | mid | 120 | 0 | −7 | Confession hit 4 (A2): rompida overhead bat finisher — biggest whiff recovery, NO knockdown |
| Kick 5 | K | 12 | 3 | 20 | 21 | 14 | 10 | mid | 120 | +1 | −6 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 8 | 3 | 13 | 20 | 12 | 8 | mid | 95 | +5 | −3 | uppercut (A3 hit 3, 01-3-3): rising lead glove, antiAir, invuln vs air 0–5 |
| Sweep | ↓+K | 10 | 3 | 22 | 0 | 12 | 9 | low | 125 | KD | −12 | banda y banda low (A4 frame 1, 01-4-1), hard knockdown — the real knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 120 | +2 | −4 | reactable (20f), rompida overhead bat strike (A2 hit 4, 01-2-4), TAGGED high |
| Step kick | →+K | 9 | 3 | 12 | 16 | 11 | 7 | low | 115 | +2 | −3 | low shin kick stepping in (A3 hit 1, 01-3-1) — K is low only, NO knockdown |
| Preacher's Uppercut (DP) | L | 6 | 3 | 28 | 28 | 11 | 13 | high | 100 | KD | −19 | S4 as the DP **STRIKE** — a REAL boxing uppercut, AA invuln 1–10f vs AIRBORNE ONLY, soft KD, **NO chip** (chip is the wire snag on blocked BAT strikes; this is the fist). Feet stay planted (rises on toes, does NOT jump) |
| Beads Guard | ←+L | 8 | 12 | 24 | 0 | 0 | 0 | — | 0 | — | — | S2 as **PLANTED ARMOUR** (kind 'armour', NO advance) — bat-bar block, absorbs ONE high/mid melee hit, 7px reduced pushback, then spent; LOWS connect outright; NOT a parry |
| Collection | ↓+L | 12 | 3 | 26 | 0 | 0 | 12 | throw | 85 | KD | — | S3 as a **COMMAND GRAB** (kind 'throw') — collar grab + bat press, reach 85, hard KD, unblockable |
| Rompida Drop (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 135 | KD | −8 | S1 as a **RUSH STRIKE** (QCF rekka ×3: banda, sungkiti, rompida), soft KD, chip — NOT a projectile |
| Rompida Drop (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 19 | 14 | mid | 140 | KD | −10 | S1 heavy |
| Air jab | air J | 5 | 6 | — | 14 | 10 | 5 | high | 100 | — | — | air-to-air capable |
| Air kick | air K | 7 | until landing | — | 18 | 14 | 9 | high | 115 | — | — | ONE downward rompida bat strike at the apex; NO cross-up |
| Throw | J+K / T / THR | 5 | 3 | 20 | 0 | 0 | 10 | throw | 75 | KD | — | hard KD (uses the S3 collar-reach pose, 03-3-1, no drawn throw frame yet, like the other pipeline fighters) |

**Slot mapping (his bible's S1–S4 onto the four special
slots):** uppercut slot (L) → S4 Preacher's Uppercut as the DP
**strike**; cyclone slot (←+L) → S2 Beads Guard as **planted
armour**; slam slot (↓+L) → S3 Collection as a **COMMAND
GRAB** (kind 'throw'); blastLight (→+L) / blastHeavy (↓→+L) →
S1 Rompida Drop RUSH STRIKES, light + heavy — the blast pair
is NOT split, both slots use the special_1 animation. NO new
engine kind and NO engine change at all in v0.7.18: every move
is expressible with existing kinds.

**S2 Beads Guard — planted armour, not a parry.** The bible
(QCB, hold — flagged game invention): he plants the bat across
his body as a deflecting bar and holds, beads still; blocks
high/mid for 8–12f with reduced pushback; **loses to lows
outright**; explicitly **not a parry**. The existing
`kind: 'armour'` (Tae's Bull Guard) with the `advance` field
omitted is exactly this: during the 12f active window ONE
high/mid melee hit is absorbed — no damage, no hitstun, 7px
reduced pushback — then the armour is spent (a second high/mid
hit inside the same window connects); lows connect fully;
throws/projectiles unaffected; the attacker is not stunned
and their move is not cancelled. Tae walks through the hit;
Dong-hyuk holds his ground. The fixed 12f window follows the
Tae/Eun precedent for bible "QCB, hold" specials. Verified in
`verify_donghyuk.py` §E three ways: mid jab into the window
absorbed (no damage either way, attacker NOT stunned,
'armour' in the fight log, p1 moved exactly the 7px pushback
and did NOT advance, armour spent); low sweep into the window
connects with no armour event; jab after the window connects.

**S4 Preacher's Uppercut — a DP strike, feet planted.** A
real boxing uppercut (deep knee dip, glove low/coiled, bat
back; rises on toes, feet stay planted, does not jump). 6f
startup, AA invuln 1–10f vs AIRBORNE ONLY, −19 on block, soft
KD, **no chip** — chip is the barbed-wire snag on blocked
**bat** strikes, and this is the fist; that differs from the
prior DP-chip convention on purpose, per the bible. Verified
in §E: hits a jumping opponent and a grounded foe alike for
14 (×1.05), blocked S4 chips 0 while blocked S1 chips 2; §E2
reads soft-KD downF 39 against the sweep's hard 51.

**S3 Collection — a command grab.** 12f startup, dmg 12,
reach 85, hard KD, unblockable (lead hand collar grab, bat
presses across the chest, steps through, throws to the
ground; miss recovery is the extended bat). Verified in §E:
connects at close range for 13 (×1.05) with the foe down,
whiffs out of range.

**S1 Rompida Drop — rush strikes, not a projectile.** Light
12f/−8, heavy 14f/−10, both advance during active frames,
soft KD, chip (the wire snag). Verified in §E: light 13 /
heavy 15 (×1.05), foe down, p1 advances; whiffs out of range;
blocked light chips 2.

**No damage-0 frames.** No parry/tie/grip openers in his
strings, so no atlas damage array contains a 0. The atlas
damage arrays are A1 [4, 5, 6, 7], A2 [4, 6, 6, 8], A3 [5, 5,
7, 8], A4 [5, 6, 7, 7], B1 [5, 5, 7, 9], B2 [6, 6, 7, 8], B3
[5, 6, 6, 9], B4 [6, 5, 7, 7]. Verified in §E/§E3: A1 22 HP,
A2 24 HP, B1–B4 26/27/26/25 HP (×1.05).

**B finishers are ALL STRIKES.** His B strings carry NO
`kinds` and NO `knockdowns` (B4 hit 3 staggers sideways — a
strike, following the Tae/Jae B4 precedent). Asserted in
`verify_donghyuk.py` §C (knockdowns still ride ONLY on
Soo-ah's B2 and ext ONLY on Soo-ah's A1/S4 across all 16
atlases) and proven from the fight log in §E3: hits land as
kind 'special' at attIdx [0,1,2,3] each, zero
knockdown/tech/throw events, foe never down. A3/A4 are
atlas-only, as with the other pipeline fighters; the A3
chain's knockdown-on-hit-3 is atlas-only too — the ↓+K sweep
(A4 banda low frame) is the real hard KD. The throw uses the
S3 collar-reach pose (03-3-1, no drawn throw frame yet).

**EXTENSION RULE (FRAMEWORK.md §2.12) — no ext frames
needed.** Every frame fits [14,498] at full body scale
(minimum margin 19px, frame 03-1-2), so Dong-hyuk carries no
`ext` rects; the extended abanico frame (01-1-2) robustH 362
vs idle 356 proves the extended bat did not shrink the body
(§G). The two B rompida finishers (02-1-4, 02-3-4) read
robustH ~1.11× idle because the bat is overhead; shrinking
them to the band would morph the body to fit the bat, so they
skip stage D (FRAMEWORK §2.7 metric-artefact precedent) and
§G asserts a named ≤1.15× bound for exactly those two frames.

Pipeline note (build_donghyuk.py): his sheets are on pure
BLACK, so stage A keys the background ONLY if the border
median is bright (all five medians (0,0,0) — nothing keyed;
keying would eat the charcoal coat). **One uniform scale per
sheet** anchored to a reference upright pose at 360px (01 jab
365, 02 jab 348, 03 S2 guard recovery 413, 04 idle 347).
Stage-D SKIP = duck (04-1-1..1-3), S4 dip (03-4-1), jump
takeoff/apex/descent (04-3-1..3-3), B rompida finishers
(02-1-4, 02-3-4). Idle robustH 356; stage D rescaled 0; stage
E planted 0; stage F scaled 0, dropped 0, emitted 0 ext rects;
F2 erased 7 foreign fragments. Sheet 01 v1 drew the A3 shin
kick at hip height (bible violation), hooks as straight
punches, the A3 uppercut as a crouched guard, the A4
banda-low at waist height and rompida two-handed — fixed by
one targeted edit (kick lowered angled-down to standing-knee
height, hook bent, uppercut glove rising high, banda-low at
knee height, rompida one-handed with the lead glove guarding
the chin); sheet 02 hooks/rompida grips likewise. Facing
RIGHT throughout. Known flaws (atlas `known_flaws`): in
several bat-strike frames the lead glove rides close to the
bat grip as the rear arm reaches forward (lead hand does not
grip the bat, but the hands read close at sprite size);
generator also drew a glove on the rear bat hand in most
frames and a bead bracelet on the rear wrist in some (lead
glove/beads correct every frame — extra, not a hand-change);
shin kick boot at standing-knee height, not ankle; hooks
compact rather than wide; banda-low/sweep bat at knee height,
not ankle; 03-1-3 lead arm thrown up behind the head rather
than guarding; 03-3-3 bat rests behind the shoulders rather
than pressed across the chest; idle/walk/block bat angles
down-forward across the legs rather than pointing back; dash
back near-identical small steps; coat length/hair parting
vary slightly; throw uses S3 collar-reach pose.

### 1.17 Rei "Unit-7" Amamiya — shoto, kenjutsu / iaido, laser sword (HP 100, walk 175 px/s, damage ×1.00)

Fifteenth Mei-Lin-pipeline fighter, seventeenth real sprite
overall after Dong-hyuk (v0.7.19). Bible:
`characters/rei-amamiya.md`. Corporate cyborg of the Soryu
Corporation private army: white segmented armour suit over a
black undersuit, thin glowing cyan seams, sleek black bob,
**expressionless face in every frame** — she does not react,
taunt or celebrate. The laser sword is a flagged invention
staged exactly as a **katana**: **blade OFF in idle/walk**,
hilt at the left hip, hand resting on it; it **ignites on the
draw** and once drawn is in **BOTH hands** in every frame —
no one-handed flourishes, no tossing, no length change, no
spin, no teleport, no thrown blade, and **never a projectile**
(the laser sword is not a licence for a fireball; she loses
the fireball war outright and walks it down behind her
parry). Chudan no kamae neutral, blade on the centreline;
duck is gedan no kamae (blade low across the shins); stand
block uke nagashi (diagonal guard), crouch block gedan uke
(blade low and horizontal). Dash forward is okuri-ashi
sliding steps with the blade on the centreline; dash back is
a shorter, slower pivoting step — a deliberate weakness.
**No kicks above the knee; ONE low fumikomi stomp in the
whole kit** (foot at ankle height). The jump is a small hop,
knees tucked, with ONE diagonal kesagiri at the apex (flagged
game invention); no cross-up, no air dash. Draw, cut once,
resheathe: mid-range control is the sword's reach (normals
115–130) and the draw-cut; **weak up close** (the draw needs
room), **weak against lows**, and very punishable after a
whiffed heavy cut. **No new engine kind and no engine
change** — every move is expressible with existing kinds.

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 4 | 2 | 9 | 13 | 9 | 4 | mid | 120 | +3 | −1 | Nukitsuke hit 1 (A1): draw cut, half-step in, blade ignites, 4f shoto class |
| Jab 2 | J | 5 | 2 | 10 | 14 | 10 | 5 | mid | 125 | +3 | −1 | Nukitsuke hit 2 (A1): kesagiri diagonal down, the other line |
| Jab 3 | J | 6 | 3 | 11 | 16 | 11 | 6 | mid | 120 | +3 | −2 | Nukitsuke hit 3 (A1): kiriage rising cut, launcher, feet planted |
| Jab 4 | J | 7 | 3 | 13 | 18 | 12 | 7 | mid | 125 | +3 | −3 | Nukitsuke hit 4 (A1): shomen giri vertical centre cut finisher, ends in chudan — NO knockdown |
| Jab 5 | J | 8 | 3 | 15 | 19 | 12 | 8 | mid | 125 | +2 | −5 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 5 | 2 | 10 | 0 | 0 | 0 | mid | 115 | — | — | Uke Nagashi hit 1 (A2): receiving parry, **dmg 0** — deflect, no hit yet, chain continues |
| Kick 2 | K | 6 | 2 | 11 | 15 | 10 | 6 | mid | 130 | +3 | −2 | Uke Nagashi hit 2 (A2): tsuki two-handed thrust, the simultaneous strike |
| Kick 3 | K | 7 | 3 | 12 | 17 | 11 | 7 | mid | 125 | +3 | −3 | Uke Nagashi hit 3 (A2): gyaku kesagiri reverse diagonal, launcher |
| Kick 4 | K | 9 | 3 | 15 | 19 | 12 | 8 | mid | 130 | +2 | −5 | Uke Nagashi hit 4 (A2): yokogiri horizontal cut finisher, blade low — whiffed heavy very punishable, NO knockdown |
| Kick 5 | K | 10 | 3 | 17 | 20 | 12 | 9 | mid | 130 | +1 | −7 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 9 | 4 | 14 | 23 | 13 | 9 | mid | 120 | +6 | −4 | kiriage dip frame (03-4-1) as the cr. attack: blade low and crossed, antiAir |
| Sweep | ↓+K | 10 | 3 | 22 | 0 | 12 | 9 | low | 130 | KD | −12 | gedan kesagiri (A3 hit 3, 01-3-3): blade sweeps the legs, hard knockdown — the real knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 125 | +2 | −4 | reactable (20f), shomen giri vertical centre cut (A1 hit 4, 01-1-4), TAGGED high |
| Step kick | →+K | 9 | 3 | 12 | 16 | 11 | 7 | low | 115 | +2 | −3 | fumikomi stomp stepping in (B4 hit 3, 02-4-3) — K is low only, foot at ankle height, NO knockdown |
| Kiriage (DP) | L | 6 | 3 | 30 | 28 | 11 | 12 | high | 125 | KD | −21 | S4 as the DP **STRIKE** — rising cut, feet STAY PLANTED, AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip, −21 on block (bible: −20 or worse). NOT a dragon punch, never a meterless invincible reversal |
| Uke Nagashi | ←+L | 8 | 12 | 24 | 0 | 0 | 0 | — | 0 | — | — | S2 as a **PARRY** (kind 'parry') — 12f catch window, high/mid only, success stuns the attacker 30f; LOWS, throws and projectiles connect outright; never a projectile reflect |
| Tsuka Ate | ↓+L | 12 | 3 | 26 | 0 | 0 | 12 | throw | 80 | KD | — | S3 as a **COMMAND GRAB** (kind 'throw') — hilt strike and drag, **blade OFF the whole move**, close range only (reach 80), hard KD, unblockable; the re-sheathe is the whiff recovery |
| Nukitsuke Rekka (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 140 | KD | −8 | S1 as a **RUSH STRIKE** per the bible's **MECHANICS §1.3 OVERRIDE**: the shoto blast slot becomes an advancing nukitsuke cut (12f/4f/20f, −8, soft KD, chip) — NOT a projectile under any name |
| Nukitsuke Rekka (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 19 | 14 | mid | 145 | KD | −10 | S1 heavy, rush strike, chip — NOT a projectile |
| Air jab | air J | 5 | 6 | — | 14 | 10 | 5 | high | 120 | — | — | air-to-air capable |
| Air kick | air K | 7 | 99 | — | 18 | 14 | 9 | high | 125 | — | — | the ONE diagonal kesagiri at the apex (flagged game invention); active until landing, NO cross-up |
| Throw | J+K | 5 | 3 | 20 | 0 | 0 | 8 | throw | 70 | KD | — | S3 hilt-reach pose as the grab pose — flagged: needs a drawn throw frame later |

Slot mapping (the four special slots onto her bible's S1–S4):
**L** → S4 Kiriage (DP strike); **←+L** → S2 Uke Nagashi
(parry); **↓+L** → S3 Tsuka Ate (command grab, blade off);
**→+L / ↓→+L** → S1 Nukitsuke Rekka light/heavy rush strikes
(the blast pair is **not split** and **not a projectile** —
bible §1.3 override). A3 Suriage and A4 Sanpo Giri are
atlas-only (A3's knockdown-on-hit-3 likewise; the ↓+K sweep
reuses A3's gedan kesagiri frame as the real hard KD).
**Dmg-0 openers**: A2 hit 1 (uke nagashi parry), A3 hit 1
(suriage deflection), B4 hit 1 (pivot + uke nagashi) — the
v0.7.7 non-hit rule, chain continues. B finishers are **all
strikes** (no `kinds`, no `knockdowns`): B1 So Giri 28 HP,
B2 Shiho Giri 27, B3 Nukiuchi 28, B4 Kiriage Turn 20 (dmg-0
opener), none knocks down (fight log, verify_rei E3). Chip
on blocked laser cuts (S1 pair and S4). One bible tension,
recorded not edited: B2 hit 4's text says "one-handed
thrust", but the sprite rules/Flags say the blade is always
in both hands once drawn — the absolute rule wins, the frame
is drawn two-handed.

Extension Rule (§2.12): two frames extend past the 512 cell
at full body scale and carry atlas `ext` rects — 02-3-3 (B3
kiriage, content y0, `{w:512,h:526,dx:0,dy:-14}`) and 03-1-2
(S1 draw cut, content x11–501, `{w:519,h:512,dx:-3,dy:0}`);
the rects overlap only transparent neighbour margin
(asserted at build). Every other frame fits [14,498] (min
trimmed margin 11px on 03-1-2 itself). The extended S1 frame
robustH 319 vs idle 353 (≥90%) proves the extended blade did
not shrink the body (§G). The overhead-blade kiriage frames
(02-2-3, 02-3-3) read robustH 1.10–1.13× idle because blade
+ raised arms extend above the head; shrinking them would
morph the body to fit the blade, so they skip stage D and §G
asserts a named ≤1.15× bound; the gedan-low frames (01-3-3,
01-4-1) read 0.74–0.81× (deep crouch, body folded not
shrunk) with a named ≥0.70× bound.

Pipeline note (build_rei.py): her sheets are on pure BLACK,
so stage A keys the background ONLY if the border median is
bright (all five medians (0,0,0) — nothing keyed). **One
uniform scale per sheet** anchored to a reference upright
pose at 360px (01 shomen 365, 02 shomen 370, 03 S2 guard
400, 04 idle 307). `is_fx` excludes saturated cyan only —
her armour is near-white, so a near-white rule would erase
her body from the robust-height measure (Yuki precedent).
Stage-D SKIP = duck (04-1-1..1-3), S4 dip (03-4-1), jump
(04-3-1..3-3), overhead-blade kiriage (02-2-3, 02-3-3,
03-4-2, 03-4-3). Idle robustH 353; stage D rescaled 0;
stage E planted 0 (body bottoms 470–477); stage F scaled 0,
dropped 2 fragments, emitted 2 ext rects; F2 erased 17
foreign fragments. Sheet 03 v1 drew an elliptical slash ring
on S1 (spin/projectile read) and a one-handed S4 — fixed by
one targeted edit; sheet 02 B3-1 short ignition blade + B4-3
stomp foot high fixed likewise; B1-4/B3-4 thrusts drawn
wider than the cell at sheet scale (551px) and sheet 03 S4
active too tall (512px, clipped) fixed by compacting /
lowering the blade angle — never a shrink. Facing RIGHT
throughout. Known flaws (atlas `known_flaws`): nukitsuke
reads somewhat thrust-like; parry/block blade angles more
up-forward than laid across the body; some yokogiri read
close to thrusts, A4 hit 2 partly front-on; blade
length/curvature varies somewhat; B4 stomp foot at shin
height, not ankle; hip housing reads long like a saya in
several frames; jump takeoff drawn tucked/airborne rather
than coiling; dash forward reads run-like/airborne rather
than low sliding steps; dash back near-identical small
steps; B2 hit 4 drawn two-handed (see above); throw uses S3
hilt-reach pose.

### 1.18 Kazuo "Director" Soryu — zoner, karate / pistol (HP 90, walk 165 px/s, damage ×0.90)

Sixteenth Mei-Lin-pipeline fighter, eighteenth real sprite
overall after Rei (v0.7.20). Bible:
`characters/kazuo-soryu.md`; roster #23 agrees exactly
(Soryu Corporation, karate and pistol, tailored suit, zoner).
The boss fights: tailored navy suit, white shirt, loose
bright blue tie, black dress shoes, ONE pistol holstered at
the right hip, zenkutsu-dachi with the left hand leading.
**Zoning comes from karate pokes** — mae geri and gyaku zuki
(reach 130–140) — **not gunfire**. The pistol is primarily a
close-range melee club (pistol-whip butt/barrel strikes,
reversed grip) and fires **exactly once per S1 use**, at
point-blank ~110px, after a telegraphed 14f draw-and-aim,
with a 32f re-holster recovery — the bible's flagged
**GAME INVENTION** (the user's Dec 4 rule: pistols are a mix
of range and melee with limited shots as written; pistols
are the only granted projectiles). **Expressibility:** the
existing projectile code spawns at +70px and travels until
offscreen with no range/lifetime cap, so a traveling
projectile cannot honestly be a 110px point-blank shot — and
the bible's game mapping says explicitly "Do not wire a
projectile to him under any name" (blast slot becomes the S1
close special). S1 is therefore the existing **'special'
close strike**, reach 76 (engine melee range = reach + 34 =
**110px**), chip 2, chip never KOs, no knockdown; blast
light and heavy are the **same single form** (Tae precedent),
so every shot pays the full draw/re-aim and re-holster —
never twice without it, never mid/full screen. **No new
engine kind and no engine change.** Pistol holstered during
karate strings; drawn right hand only in A2-4, B1-4, B3, S1,
S3; fires only in S1. No fireball/projectile zoning, no
spinning or high kicks (mawashi geri to ribs or below), no
Shoryuken launcher (age zuki is S4 anti-air only, feet
planted), no thrown pistol, no gunfire in normals/combos/
dashes, no teleport, no ground grappling, no second gun,
tie is never a weapon. Weak against lows (parry is high/mid
only) and very punishable after a blocked/whiffed shot (−19).

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 5 | 2 | 10 | 13 | 9 | 4 | mid | 130 | +2 | −2 | Sanbon Zuki hit 1 (A1): kizami zuki lead jab, 5f zoner class, pistol holstered |
| Jab 2 | J | 6 | 2 | 11 | 15 | 10 | 5 | mid | 135 | +2 | −2 | Sanbon Zuki hit 2 (A1): gyaku zuki reverse punch, the zoning poke |
| Jab 3 | J | 8 | 3 | 14 | 18 | 12 | 7 | mid | 140 | +2 | −4 | Sanbon Zuki hit 3 (A1): mawashi geri to the ribs — bible knockdown is atlas-only, NO knockdown in game |
| Jab 4 | J | 7 | 3 | 15 | 19 | 13 | 7 | mid | 135 | +2 | −4 | Sanbon Zuki hit 4 (A1): gyaku zuki finisher — NO knockdown |
| Jab 5 | J | 9 | 3 | 17 | 20 | 13 | 8 | mid | 135 | +1 | −5 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 6 | 2 | 10 | 13 | 9 | 5 | mid | 130 | +2 | −2 | Shuto Line hit 1 (A2): shuto uchi knife-hand strike — empty open hand, never a blade |
| Kick 2 | K | 6 | 2 | 11 | 15 | 10 | 5 | mid | 125 | +2 | −2 | Shuto Line hit 2 (A2): uraken backfist |
| Kick 3 | K | 7 | 3 | 12 | 17 | 11 | 7 | mid | 105 | +3 | −3 | Shuto Line hit 3 (A2): empi uchi elbow, close range |
| Kick 4 | K | 9 | 3 | 16 | 20 | 13 | 8 | mid | 110 | +2 | −5 | Shuto Line hit 4 (A2): pistol-whip finisher, reversed-grip butt strike — club only, NEVER fires, NO knockdown |
| Kick 5 | K | 10 | 3 | 18 | 21 | 13 | 9 | mid | 115 | +1 | −6 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 9 | 4 | 14 | 23 | 13 | 8 | mid | 120 | +6 | −4 | age zuki dip frame (03-4-1) as the cr. attack, antiAir |
| Sweep | ↓+K | 10 | 3 | 22 | 0 | 12 | 9 | low | 125 | KD | −12 | fumikomi stomp (A3 hit 3, 01-3-3), hard knockdown — the real knockdown |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 130 | +2 | −4 | reactable (20f), shuto neck-line (A2 hit 1, 01-2-1), TAGGED high |
| Step kick | →+K | 8 | 3 | 13 | 17 | 11 | 8 | low | 140 | +2 | −4 | mae geri shin poke stepping in (A3 hit 2, 01-3-2), low, NO knockdown |
| Age Zuki (DP) | L | 6 | 3 | 30 | 28 | 11 | 12 | high | 115 | KD | −21 | S4 as the DP **STRIKE** — rising block, feet STAY PLANTED, AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip, −21 on block. NOT a dragon punch, never a meterless invincible reversal |
| Shuto Uke | ←+L | 8 | 12 | 24 | 0 | 0 | 0 | — | 0 | — | — | S2 as a **PARRY** (kind 'parry') — 8–12f catch window (12f active), high/mid only, success stuns the attacker 30f; LOWS, throws and projectiles connect outright; never a projectile reflect |
| Collar Grab | ↓+L | 12 | 3 | 28 | 0 | 0 | 12 | throw | 80 | KD | — | S3 as a **COMMAND GRAB** (kind 'throw') — free-hand collar grab, pistol-whip, knee, shove down; close range only (reach 80), hard KD, unblockable |
| Point-Blank | →+L | 14 | 2 | 32 | 34 | 14 | 16 | mid | 76 | +1 | −19 | S1, the ONE shot (GAME INVENTION): 14f telegraphed draw-and-aim, fires once at **110px effective** (reach 76 + 34 engine), 32f re-holster, chip 2 never KOs, NO knockdown, NO projectile spawned — a close 'special' strike, never mid/full screen |
| Point-Blank (heavy input) | ↓→+L | 14 | 2 | 32 | 34 | 14 | 16 | mid | 76 | +1 | −19 | S1 single form: identical data — never twice without the full re-aim |
| Air jab | air J | 5 | 6 | — | 14 | 10 | 4 | high | 115 | — | — | air-to-air capable, antiAir |
| Air kick | air K | 7 | 99 | — | 18 | 14 | 8 | high | 125 | — | — | mae geri at the apex (jump frame 3); active until landing, NO cross-up |
| Throw | J+K | 5 | 3 | 20 | 0 | 0 | 8 | throw | 70 | KD | — | S3 collar-reach pose as the grab pose — flagged: needs a drawn throw frame later |

Slot mapping (the four special slots onto his bible's
S1–S4): **L** → S4 Age Zuki (DP strike); **←+L** → S2
Shuto Uke (parry); **↓+L** → S3 Collar Grab (command
grab); **→+L / ↓→+L** → S1 Point-Blank, identical single
form (the blast pair is **not split** and **not a
projectile** — bible game mapping). A3 Gedan Line and A4
Uke Counter are atlas-only (A1/A3 knockdowns likewise; the
↓+K sweep reuses A3's fumikomi frame as the real hard KD).
**Dmg-0 openers**: A4 hit 1, B2 hit 1, B4 hit 1 — the
v0.7.7 non-hit rule, chain continues. B finishers are **all
strikes** (no `kinds`, no `knockdowns`): B1 Kumite Flow
24 HP, B2 Uchi Uke Exchange 18, B3 Pistol-Whip Line 25,
B4 Taisabaki Turn 18 (×0.90 dealt; dmg-0 openers B2/B4),
none knocks down (fight log, verify_kazuo E3). Chip on
blocked S1 shot and S4 Age Zuki; chip never KOs (probed
at 2 HP).

Extension Rule (§2.12): **no ext rects needed** — every
frame fits [14,498] at full body scale (tightest margin
30px, the S1 muzzle-flash frame 03-1-2, content x30–481).
A/B robustH 0.80–1.03× idle (356); tightest B3-3 crouched
low pistol-whip 286 (0.80×, body folded low, not shrunk);
S1 shot frame robustH 357 vs idle 356 proves the extended
arm + flash did not shrink the body (§G). No named
exceptions.

Pipeline note (build_kazuo.py): his sheets are on pure
BLACK, so stage A keys the background ONLY if the border
median is bright (all five medians (0,0,0) — nothing
keyed). **One uniform scale per sheet** anchored to a
reference upright pose at 360px (01: 378, 02: 387, 03: 461,
04: 387). `is_fx` excludes muzzle-flash yellow only — his
shirt is near-white and his suit/tie are blue, so either
rule would erase body from the robust-height measure.
Stage-D SKIP = duck (04-1-1..1-3), S4 dip/active/recovery
(03-4-1..4-3, overhead fist inflates robustH), jump
(04-3-1..3-3). Idle robustH 356; stage D rescaled 0;
stage E planted 0 (airborne exceptions jump 04-3-2/3-3 at
body_bottom 477/476); stage F scaled 0, dropped 0
fragments, emitted 0 ext rects; F2 erased 20 foreign
fragments. Builder fixes for the dark navy suit: component
grouping distance 24→80px and no small-component drop
(the suit splits limbs into separated <4000px components —
B2-4 standing leg, 04-2-3 front leg were severed by the
inherited rules), and F2 keeps large separated limbs while
erasing small / edge-touching / >40px-distant neighbour
bleed (dash frames). Sheet fixes by targeted edits: v1
knife-hands drew actual metal knives (01/02/04) — edited
to empty open hands; pistol-whips that read as aiming —
edited to reversed-grip butt-first club swings; S2 blade —
edited to empty knife-hand parry; S3 aiming — edited to
collar-grab/whip; walk lead fist extended like a punch —
edited to bent-elbow guard. Facing RIGHT throughout. Known
flaws (atlas `known_flaws`): in some drawn frames
(03-1-2, 03-3-2, 02-3-2/3-3) the empty holster still reads
dark/filled at sprite size (no second gun in hand);
B1-4/B3-1 reversed-grip whip guns read somewhat
flashlight-like; mawashi/mae geri at waist-to-rib height,
some read as straight side/front kicks rather than
bent-shin roundhouse (01-1-3, 02-1-3, 02-4-3); A3-2 shin
kick and B3-3 low kick drawn at body height; A3-3 fumikomi
foot at shin height, not ankle; no kick above the
ribs/chest line; dash forward/back read run-like/airborne
rather than low ayumi-ashi steps; hurt frame leans back
airborne-looking; stand-block forearm more vertical than
laid across the body; idle/walk lead fist held close in
guard; throw uses S3 collar-reach pose.

### 1.19 Mika "Circuit" Ito — rushdown, boxing / electric gloves (HP 88, walk 215 px/s, damage ×0.85)

Seventeenth Mei-Lin-pipeline fighter, nineteenth real sprite
overall after Kazuo (v0.7.21). Bible:
`characters/mika-ito.md`; roster #24 agrees exactly
(Soryu Corporation, electric gloves, bodysuit with cables,
shaved side of the head, sparks on her fists, rushdown).
The boxing is real (1–6 numbering: jab/cross/hooks/
uppercuts, slip/roll/parry defence, step-drag footwork);
the electricity is the flagged **GAME INVENTION**: a spark
burst on the connecting glove, active frames only — NOT a
ranged shock, NOT a projectile, NOT a stun, NOT a body-wide
aura, adds no hitstun beyond the punch. **NO KICKS AT ALL**:
her K button throws a low body punch (A2 Hook Line chain;
↓+K sweep = A2-3 rear hook to the body, →+K stepKick =
A3-2 cross to the body). Weak by design: no long normal
(reach 95–125, shortest in the faction), no answer to a low
kick except to slip it, whiffed rear uppercut open a full
beat. **Expressibility:** every move maps to existing
kinds — **no new engine kind and no engine change**. The
bible's MECHANICS §1.3 OVERRIDE: the rushdown blast slot
becomes the advancing Circuit Rekka step (12f startup, 4f
active, 20f recovery, −8 on block, soft knockdown — the
grappler/brawler rush-strike shape), NOT a projectile under
any name. Cross-up air jab (archetype + bible), no air dash.

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 3 | 2 | 8 | 12 | 8 | 4 | mid | 105 | +3 | −1 | One-Two hit 1 (A1): jab (1) lead straight, opener, half-step in, 3f rushdown class |
| Jab 2 | J | 4 | 2 | 9 | 13 | 9 | 5 | mid | 110 | +3 | −1 | One-Two hit 2 (A1): cross (2) rear straight, hips turn |
| Jab 3 | J | 6 | 3 | 13 | 17 | 11 | 7 | mid | 100 | +2 | −4 | One-Two hit 3 (A1): rear uppercut (6) launcher — boxing genuinely has uppercuts; launch is atlas-only, NO knockdown |
| Jab 4 | J | 5 | 3 | 12 | 16 | 11 | 7 | mid | 100 | +2 | −3 | One-Two hit 4 (A1): lead hook (3) finisher, ends back in stance — NO knockdown |
| Jab 5 | J | 7 | 3 | 14 | 18 | 12 | 8 | mid | 105 | +2 | −4 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 4 | 2 | 9 | 13 | 9 | 5 | mid | 100 | +3 | −1 | Hook Line hit 1 (A2): lead hook (3) — K button is a PUNCH, never a kick |
| Kick 2 | K | 5 | 2 | 10 | 14 | 10 | 5 | mid | 95 | +3 | −1 | Hook Line hit 2 (A2): rear hook (4), other hand, shorter range |
| Kick 3 | K | 6 | 3 | 13 | 17 | 11 | 7 | low | 95 | +2 | −4 | Hook Line hit 3 (A2): rear hook to the body, liver shot, LOW; bible knockdown is atlas-only in chain |
| Kick 4 | K | 4 | 2 | 10 | 13 | 9 | 4 | mid | 105 | +2 | −2 | Hook Line hit 4 (A2): jab (1) finisher, snap back to guard — NO knockdown |
| Kick 5 | K | 7 | 3 | 14 | 18 | 12 | 8 | mid | 100 | +2 | −4 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 6 | 3 | 12 | 14 | 10 | 6 | mid | 100 | 0 | −4 | S4 dip frame (03-4-1) as the cr. attack, antiAir + air invuln 1–6f (Soo-ah pattern) |
| Sweep | ↓+K | 9 | 3 | 22 | 0 | 11 | 8 | low | 100 | KD | −13 | rear hook to the body (A2 hit 3, 01-2-3), hard knockdown — the real knockdown; a body punch, not a sweep kick |
| Overhead | →+J | 20 | 3 | 15 | 19 | 13 | 9 | high | 105 | +2 | −4 | reactable (20f), lead hook (A2 hit 1, 01-2-1), TAGGED high |
| Step kick | →+K | 7 | 3 | 12 | 16 | 11 | 7 | low | 110 | +2 | −3 | cross to the body stepping in (A3 hit 2, 01-3-2), LOW body punch, NO knockdown |
| Rear Uppercut (DP) | L | 6 | 3 | 30 | 28 | 11 | 12 | high | 105 | KD | −21 | S4 as the DP **STRIKE** — real boxing uppercut, feet STAY PLANTED (rises on toes), AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip, −21 on block. NOT a dragon punch, never a meterless invincible reversal |
| Slip Counter | ←+L | 8 | 12 | 24 | 0 | 0 | 0 | — | 0 | — | — | S2 as a **PARRY** (kind 'parry') — head slip + shoulder roll, 8–12f catch window (12f active), high/mid only, success stuns the attacker 30f; LOWS, throws and projectiles connect outright; never a projectile reflect |
| Clinch | ↓+L | 12 | 3 | 26 | 0 | 0 | 12 | throw | 80 | KD | — | S3 as a **COMMAND GRAB** (kind 'throw') — tie up, short uppercut inside, shove down; close range only (reach 80), hard KD, unblockable; on miss the tie-up attempt IS the long recovery |
| Circuit Rekka (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 120 | 0 | −8 | S1, the 1-2-3 rekka as an advancing **RUSH STRIKE** (bible §1.3 OVERRIDE shape), soft KD, chip 2 never KOs, NO projectile spawned |
| Circuit Rekka (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 19 | 14 | mid | 125 | −5 | −10 | S1 heavy: same rekka, more damage/recovery (blockstun 19 so adv() reports −10) |
| Air jab | air J | 4 | 6 | — | 13 | 9 | 4 | high | 105 | — | — | the ONE jab at the apex (flagged game invention), antiAir |
| Air kick | air K | 6 | 99 | — | 17 | 13 | 8 | high | 110 | — | — | cross-up jab at the apex — K in air is still a punch, NO kicks; true cross-up (rushdown archetype), active until landing |
| Throw | J+K | 5 | 3 | 20 | 0 | 0 | 8 | throw | 70 | KD | — | S3 clinch tie-up pose as the grab pose — flagged: needs a drawn throw frame later |

Slot mapping (the four special slots onto her bible's
S1–S4): **L** → S4 Rear Uppercut (DP strike); **←+L** → S2
Slip Counter (parry); **↓+L** → S3 Clinch (command grab);
**→+L / ↓→+L** → S1 Circuit Rekka rush strikes light +
heavy (the blast pair is **not a projectile** — bible
§1.3 OVERRIDE). A3 Body Work and A4 Slip Line are
atlas-only (A2-3/B2-3 body-hook knockdowns likewise; the
↓+K sweep reuses A2's body-hook frame as the real hard
KD). **No dmg-0 openers** — A4/B2/B4 hit 1 are real jabs.
B finishers are **all strikes** (no `kinds`, no
`knockdowns`): B1 One-Two-Three-Two 17 HP, B2 Weave 20,
B3 Double Jab 20, B4 Pivot Line 18 (×0.85 dealt), none
knocks down (fight log, verify_mika E3, attIdx [0,1,2,3]
all four). Chip on blocked S1 rekka and S4 Rear Uppercut;
chip never KOs (probed at 2 HP).

Extension Rule (§2.12): **no ext rects needed** — every
frame fits [14,498] at full body scale (tightest margin
24px, the S1 spark frame 03-1-2). A/B robustH 0.83–1.03×
idle (354) except B2-3 lead hook to the body 264 (0.75×,
torso bent double over the liver shot, body folded low not
shrunk — named exception, Kazuo B3-3 precedent); S1 spark
frame robustH 336 vs idle 354 proves the extended arm +
spark did not shrink the body (§G).

Pipeline note (build_mika.py): her sheets are on pure
BLACK, so stage A keys the background ONLY if the border
median is bright (all five medians (0,0,0) — nothing
keyed). **One uniform scale per sheet** anchored to a
reference upright pose at 360px (01: 391, 02: 385, 03:
491, 04: 393). `is_fx` excludes spark yellow only — her
bodysuit panels are near-white and her gloves blue, so
either rule would erase body from the robust-height
measure. Stage-D SKIP = duck (04-1-1..1-3), S4
dip/active/recovery (03-4-1..4-3, overhead fist inflates
robustH), jump (04-3-1..3-3). Idle robustH 354; stage D
rescaled 0; stage E planted 0 (airborne exceptions jump
04-3-2/3-3 at body_bottom 476); stage F scaled 0, dropped
0 fragments, emitted 0 ext rects; F2 erased 22 foreign
fragments. Sheet fixes by targeted edits: 02/03 v1 drew
full-length leggings vs 01/04/05 shorts — edited to shorts
+ shin guards; 02 B2 row v1 split the roll and uppercut
and dropped the cross — redrawn jab / roll+uppercut /
body hook / cross; 01 stray hip spark removed, A1-3
uppercut fist raised, shin guards added; 03 S1-3
bare-looking hand edited to a boxing glove; 05 shin
guards added. Facing RIGHT throughout. Known flaws (atlas
`known_flaws`): hooks read straighter than drawn intent in
several frames (01-1-4, 01-2-1/2-2, 02-1-3, 02-3-4,
02-4-4); A1-1/A1-4 lost their spark in the shin-guard
edit; build reads more muscular on 02/03 than 04/05; S1-3
far glove smaller/darker; S4 recovery glove reads
open-fingered; throw uses S3 tie-up pose.

### 1.20 Takeshi "Wall" Ono — grappler, riot staff / bojutsu (HP 115, walk 145 px/s, damage ×1.15)

Eighteenth Mei-Lin-pipeline fighter, twentieth real sprite
overall after Mika (v0.7.22). Bible:
`characters/takeshi-ono.md`; roster #25 agrees exactly
(Soryu Corporation, ex-military, riot baton and staff,
heavy armour vest, buzz cut, stands still, grappler/tank).
ONE weapon: a long riot staff held TWO-HANDED in chudan
grip, fixed length, both hands on it in every strike frame;
the short belt baton is holstered gear, never drawn. The
techniques are real (police baton arrest-and-control +
Ryukyu kobujutsu/bojutsu: maede/nuki tsuki, yoko/jodan/
gedan/ura uchi, furiage uchi, harai/soto/uchi uke). Identity:
stand still, receive, one thrust/sweep/takedown; slowest
walker class, NO projectile, no fast normal, no cross-up,
no air dash; weak to rushdown/zoning and whiffed heavies.
Game mapping picks the **grappler row** over tank (bible
call): HP 115, walk 145, ×1.15, jab 6f, command throw
14 dmg / 85 range. **Expressibility:** every move maps to
existing kinds — **no new engine kind and no engine
change**. No §1.3 override needed: the grappler blast slot
IS the advancing rush strike (12f/4f/20f, −8, soft KD),
which is exactly S1 Bo Rekka's shape. K button is a
short/low staff strike, never a kick (no kicks above the
knee; fumikomi low only).

| Move | Input | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Height | Reach | Adv hit | Adv block | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab 1 | J | 6 | 2 | 11 | 15 | 9 | 4 | mid | 150 | +3 | −3 | Chudan Line hit 1 (A1): maede tsuki front-hand thrust opener, half-step in, 6f grappler class, staff length |
| Jab 2 | J | 7 | 2 | 12 | 14 | 10 | 5 | mid | 155 | +1 | −3 | Chudan Line hit 2 (A1): nuki tsuki sliding thrust, longest normal |
| Jab 3 | J | 9 | 3 | 16 | 18 | 12 | 6 | mid | 145 | 0 | −6 | Chudan Line hit 3 (A1): yoko uchi side strike; bible knockdown is atlas-only in chain |
| Jab 4 | J | 8 | 3 | 15 | 18 | 12 | 7 | mid | 140 | +1 | −5 | Chudan Line hit 4 (A1): jodan uchi overhead finisher — NO knockdown |
| Jab 5 | J | 10 | 3 | 18 | 19 | 13 | 8 | mid | 145 | −1 | −7 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Kick 1 | K | 6 | 2 | 11 | 13 | 9 | 5 | mid | 125 | +1 | −3 | Short Grip hit 1 (A2): short horizontal, choked grip — K button is a STAFF strike, never a kick |
| Kick 2 | K | 7 | 2 | 12 | 14 | 10 | 5 | mid | 130 | +1 | −3 | Short Grip hit 2 (A2): short thrust |
| Kick 3 | K | 9 | 3 | 16 | 18 | 12 | 7 | mid | 135 | 0 | −6 | Short Grip hit 3 (A2): furiage uchi rising strike, feet planted; bible launcher atlas-only |
| Kick 4 | K | 8 | 3 | 14 | 17 | 11 | 7 | low | 140 | +1 | −5 | Short Grip hit 4 (A2): gedan uchi low finisher — NO knockdown |
| Kick 5 | K | 10 | 3 | 18 | 19 | 13 | 8 | low | 140 | −1 | −7 | chain hit 5 (unreachable in the 4-hit string; defined for completeness) |
| Crouch HP | ↓+J | 9 | 3 | 14 | 22 | 13 | 9 | mid | 140 | +6 | −3 | S4 dip frame (03-4-1) as the cr. attack, antiAir + air invuln 1–6f |
| Sweep | ↓+K | 11 | 3 | 24 | 0 | 12 | 9 | low | 155 | KD | −14 | gedan nuki tsuki (A3 hit 3, 01-3-3), hard knockdown — the real knockdown; a low staff thrust, not a sweep kick |
| Overhead | →+J | 22 | 3 | 16 | 20 | 14 | 10 | high | 145 | +2 | −4 | reactable (22f), jodan uchi (A1 hit 4, 01-1-4), TAGGED high |
| Step kick | →+K | 9 | 3 | 13 | 17 | 11 | 8 | low | 150 | +2 | −4 | gedan uchi stepping in (A3 hit 1, 01-3-1), LOW staff, NO knockdown |
| Furiage Uchi (DP) | L | 7 | 3 | 32 | 28 | 11 | 12 | high | 140 | KD | −23 | S4 as the DP **STRIKE** — rising staff anti-air, feet PLANTED (on toes), AA invuln 1–10f vs AIRBORNE ONLY, soft KD, chip, −23 on block. NOT a dragon punch, never a meterless invincible reversal |
| Harai Uke | ←+L | 8 | 12 | 26 | 0 | 0 | 0 | — | 0 | — | — | S2 as a **PARRY** (kind 'parry') — sweeping staff block, 8–12f catch window (12f active), high/mid only, success stuns the attacker 30f; LOWS, throws and projectiles connect outright; never a projectile reflect |
| Arm-Bar Takedown | ↓+L | 14 | 3 | 28 | 0 | 0 | 14 | throw | 85 | KD | — | S3 as a **COMMAND GRAB** (kind 'throw') — staff lever arm-bar, close range only (reach 85), hard KD, unblockable; on miss the reach IS the long recovery |
| Bo Rekka (light) | →+L | 12 | 4 | 20 | 23 | 15 | 12 | mid | 145 | 0 | −8 | S1, the jodan/yoko/nuki rekka as an advancing **RUSH STRIKE** (grappler rush shape, no override needed), soft KD, chip 2 never KOs, NO projectile spawned |
| Bo Rekka (heavy) | ↓→+L | 14 | 4 | 26 | 24 | 19 | 14 | mid | 150 | −5 | −10 | S1 heavy: same rekka, more damage/recovery |
| Air jab | air J | 6 | 6 | — | 14 | 10 | 5 | high | 140 | — | — | downward staff strike at the apex, antiAir |
| Air kick | air K | 8 | 99 | — | 18 | 14 | 9 | high | 145 | — | — | downward jodan uchi at the apex — K in air is still staff, NO cross-up (grappler archetype), active until landing |
| Throw | J+K | 5 | 3 | 20 | 0 | 0 | 14 | throw | 85 | KD | — | S3 arm-bar reach pose as the grab pose — flagged: needs a drawn throw frame later |

Slot mapping (the four special slots onto his bible's
S1–S4): **L** → S4 Furiage Uchi (DP strike); **←+L** → S2
Harai Uke (parry); **↓+L** → S3 Arm-Bar Takedown (command
grab); **→+L / ↓→+L** → S1 Bo Rekka rush strikes light +
heavy (the blast pair is **not a projectile**). A3 Gedan
Line and A4 Uke Counter are atlas-only (hit-3 bible
knockdowns likewise; the ↓+K sweep reuses A3's gedan nuki
frame as the real hard KD). **Dmg-0 uke block openers** in
the atlas: A3-2, A4-1, A4-2, B2-1, B4-1 — so B2/B4
finisher attIdx is [1,2,3]. B finishers are **all strikes**
(no `kinds`, no `knockdowns`): B1 Shiho Kon 32 HP, B2
Harai Flow 24, B3 Riot Line 32, B4 Taisabaki Turn 24
(×1.15 dealt), none knocks down (fight log,
verify_takeshi E3). Chip on blocked S1 rekka and S4
Furiage Uchi; chip never KOs (probed at 2 HP). Jab 1
hitstun 15 (+3) is load-bearing: at 13 the foe recovered
before Takeshi did and the finisher window never opened
(caught by verify run 1, fixed in game data).

Extension Rule (§2.12): **4 ext rects** — B1 thrust
02-1-4 {w:518,dx:-3}, B3 thrust 02-3-3 {w:533,dx:-11},
S4 staff tip 03-4-2 {h:518,dy:-6}, dash spearhead 04-4-3
{w:527,dx:-8}; tight margins are exactly those 4 frames.
A/B robustH 0.86–1.07× idle (347), no exception needed;
ext-frame bodies 0.91–0.93× idle prove the staff extended
without shrinking the body (§G).

Pipeline note (build_takeshi.py): his sheets are on pure
BLACK (border medians (0,0,0) — nothing keyed). **One
uniform scale per sheet** anchored to a reference upright
pose at 360px (01: 328, 02: 325, 03: 368, 04: 308 — 02/04
raised so thrust/dash crops fit the 512 cell at full body
scale, 03 raised so the S4 staff tip fits with its ext
rect). `is_fx` excludes near-white flash/shimmer only
(armour trim is light blue = body). Stage-D SKIP = duck
(04-1-1..1-3), S4 (03-4-1..4-3), jump (04-3-1..3-3). Idle
robustH 347; stage D rescaled 0; stage E planted 1
(04-2-3 crouch block +9; airborne exceptions jump
04-3-2/3-3 at body_bottom 476); stage F scaled 0, dropped
2 fragments, emitted 4 ext rects; F2 erased 45 foreign
fragments. Sheet fixes by targeted edits: 03 S1-2 v1/v2
thrust/diagonal crops exceeded the 512 cell at body scale
— v3 compact side swing, hands apart; 05 walk staff angle
edited horizontal → diagonal to match idle chudan. Facing
RIGHT except the ura uchi back strikes (01-4-3, 02-4-3)
turn the back to camera. Known flaws (atlas
`known_flaws`): A1-3/B1-2/B3-2 side strikes read
thrust-like; A3 low poses similar; S1-2 hands close; duck
04-1-2/1-3 near-identical; dash-forward leans run-ish;
jump takeoff reads guard; throw uses S3 reach pose.

### 1.21 Stand-in fighters (the other 22)




Same move structure, numbers generated from their archetype
(`buildArchetypeMoves()` in `main.js`, archetype table in §9):
jab startup = archetype jab (3–6f), kick = archetype kick, sweep,
overhead (20–26f), DP (5–8f, AA invuln 1–12f). Blast slot is a projectile
for shoto / rushdown / zoner / setplay / balanced / assassin, and an
advancing rush strike (12f startup, 4f active, 20f recovery, −8 on block,
soft knockdown) for grappler / brawler / tank. Throws use archetype damage
(8–14) and range (70–85). When a fighter gets their real sheet, their table
gets hand-tuned like Ember's and Kage's above.

---

## 2. Tight movement and blocking

- **Input buffer — 6 frames.** A press made during blockstun, recovery,
  hitstop or knockdown is remembered (`buf` on the fighter) and fires on
  the first valid frame, including reversals: a DP buffered during
  blockstun comes out on the first frame after blockstun ends. Entries
  expire after 6f; max 3 buffered. The buffer fills during hitstop (the
  scene reads input during the freeze, as the combo queue already did).
- **Pre-jump — 4 frames.** Pressing jump enters `prejump` for 4f: grounded,
  throwable, cannot act. Then the jump starts.
- **Landing recovery — 2 frames.** Touching down enters `land` for 2f:
  cannot act (but can be hit). This is what makes safe jumps work.
- **Block on frame 1.** Holding back (away from the foe) blocks the moment
  an attack is active; block has no startup. Block release recovery is 0f
  (you can act the frame you stop blocking).
- **Walk starts frame 1.** No acceleration ramp — walk speed applies the
  first frame the direction is held. Walk speeds: Kage 215, Ember 165,
  archetypes 140–220 px/s (see §9).
- **Dash — 11f total, cancellable at 8f.** Dash speed 430 px/s, cooldown
  0.4s. From frame 8 a dash cancels into block or any attack. Backdash is
  throw-invincible for its first 8f, NOT strike-invincible.
- **Hitstop scales with strength:** light 8f, medium 10f, heavy 14f,
  special 12f. Both fighters freeze; cancel inputs are accepted during it.
- **Pushback:** on hit 22px (medium 30, heavy 55, special 45), on block
  14px. Pushback is what ends blockstrings naturally.
- **A dmg <= 0 hit is a NON-HIT (v0.7.7).** `takeHit` returns false
  before any damage, stun, pushback, combo count, or chain reset when
  `move.dmg <= 0` — the hit connects visually but does nothing: foe HP
  unchanged, no hitstun or blockstun (no chip, even on block), no
  pushback, attacker's `comboCount` unchanged, and the defender's
  in-progress chain is not dropped. The chain still continues past the
  link: the combo window opens at the end of the move exactly as after
  any hit, so the next press plays the next hit of the string. First
  use: Daichi A2 Yorikiri hit 1, the mawashi grip — "takes the grip, no
  hit yet" (bible §A2). The only other dmg:0 move is the parry kind,
  which never reaches `takeHit`; finisher 0-damage frames are already
  skipped by the finisher path. Verified in `verify_dmg0.py` (19
  checks): HP/stun/pushback/comboCount unchanged, defender's chain
  kept, chain continues to jab2 for real damage, and the control (dmg
  restored to 4) deals 4 HP + stun + pushback + comboCount 1.

---

## 3. Blocking and chip

- **Stand block** (hold back): beats mid and high, loses to low.
- **Crouch block** (hold down-back): beats low and mid, loses to high
  (overheads and jump-ins).
- Blocking is recomputed from the defender's CURRENT inputs and the
  attacker's CURRENT position at the moment of the hit — so a cross-up
  (attacker now behind you) is only blocked by holding the NEW away
  direction. The BLK button blocks the facing side only; it does not
  auto-block a cross-up.
- **Chip damage ONLY from specials and projectiles** (2 HP per blocked
  special/projectile hit). Normals chip 0. **Chip can never KO** — HP
  floors at 1 from chip.
- Blockstun: light 8–12f, medium 12–16f, heavy 16–22f (per move, §1).
  The defender cannot act during blockstun, and is throw-invulnerable
  for 5f after it ends.

---

## 4. Wake-up / okizeme

Knockdowns come in two types with fixed durations:

| Type | Duration | Quick rise | From |
|---|---|---|---|
| Soft | 40f | hold up on knockdown → −8f (32f) | DP, ground slam, rush strikes |
| Hard | 52f | cannot be quick-risen | sweep, throw |

- **One delayed wake-up timing:** hold down on knockdown → +10f down time
  (either type). That is the only variable timing — oki setups stay plannable.
- **Wake-up invulnerability — 3f.** The rising fighter cannot be hit or
  thrown for the first 3 frames of standing up. This is what prevents
  inescapable knockdown loops.
- **Defender's options on wake-up:** block (crouch block is the safe
  default), delay-tech (hold down-back, then throw — covers a frame-1 meaty
  and a throw), backdash (throw-invincible only — loses to meaties),
  jump (airborne = throw-invincible, loses to anti-air), wake-up normal
  (a fast normal beats a shimmy, loses to a meaty and to a throw).
- **NO meterless invincible reversal exists in v0.7.** There is no meter
  yet, so there is no fully-invincible wake-up reversal at all. The DP is
  anti-air invulnerable only (Ember 1–14f, Kage 1–10f, vs airborne attacks
  only) — a grounded meaty BEATS a wake-up DP. When meter arrives, the
  metered DP will be the wake-up reversal (−20 or worse on block). Say this
  plainly to the player: waking up, you block, tech, backdash or jump —
  you do not DP through pressure.
- **Attacker's oki:** meaty (time an attack so its active frames overlap
  the first vulnerable wake-up frame — later active frames give +1
  advantage per frame), safe jump (jump attack timed to land just before
  the DP's startup completes — safe jumps exist because DP startup is 5–6f
  and landing recovery is 2f), throw / throw loop, shimmy (walk into throw
  range, walk back, whiff-punish the tech), cross-up, empty jump into
  low/throw.
- **Counter-hit:** catching the defender during their attack startup is a
  counter-hit: +20% damage, +2f hitstun.

---

## 5. Mix-ups — three axes only

Every mix-up option must have a distinct counter. No option may be both
unreactable (<15f) and lead to full damage without meter.

1. **High / low.** Sweep (low, 9–10f) beats stand block, loses to crouch
   block. Overhead (high, 20–22f, reactable) beats crouch block, loses to
   stand block. Jump-ins are overheads. Mids are blocked either way.
2. **Left / right.** Kage's air kick is a true cross-up (hitbox behind his
   axis — block direction flips). Ember has no cross-up air normal. In the
   corner, holding back cannot be crossed up. Engine rule: a cross-up air
   normal connects from either side (the facing check is bypassed for it),
   but blocking is still recomputed from the attacker's CURRENT side, so
   the defender must hold the NEW away direction.
3. **Strike / throw.** Throws are unblockable, 5f startup, very short
   range (70px, grapplers 85px), tech window 8f. Throw beats block, loses
   to jump, backdash, and to a strike that is active on the connect frame
   (strike wins). A teched throw pushes both fighters apart, no damage.
   Throw-invulnerable 5f after blockstun and after wake-up. Engine rule:
   a throw resolves ONLY in tryThrowHit — it is never also a melee hit
   (before v0.7.1 the throw move fell through tryMeleeHit as well, dealt
   counter-hit damage, and skipped the tech window entirely).

Empty jump into low/throw is the third leg of the jump-in mix-up: land
with no attack (2f landing recovery), then immediately sweep (fastest low)
or throw (5f).

---

## 6. Air game

- **Jump:** 4f pre-jump, fixed parabolic arc, air control 90 px/s, 2f
  landing recovery. One air attack per jump.
- **Jump-ins are overheads.** Advantage scales with depth — the deeper
  (lower) the hit connects, the more advantage — and is CAPPED at +8 on
  block / +10 on hit, so a blocked jump-in gives pressure, not a free
  second jump-in.
- **An air attack only connects near the ground.** A jump kick started
  at the apex whiffs a grounded foe — the attacker's feet must be within
  130 px of the floor when it connects. That is what makes a jump-in
  deep or shallow, and what lets an anti-air win: the jump-in has to come
  down to you. Air-vs-air needs vertical overlap (feet within 160 px).
  Anti-air strikes reach up, but not to the jump apex (200 px).
- **Air-to-air:** air jab (Ember 5f, Kage 4f) meets the opponent in the
  air; the player who jumps second / higher usually wins.
- **Cross-up:** Kage's air kick only (see §5). Ember has none.
- **Air dash / double jump are ARCHETYPE traits, not universal.** Kage
  (assassin) gets ONE gap-closer: air dash — 4f startup, 8f active
  (520 px/s), 4f recovery, cancel into an air attack after frame 6
  (enforced in startAirMove — a cancel before frame 6 is refused),
  one per jump. It is punishable: it loses to anti-air (he stays airborne)
  and its landing is 2f recovery. Ember gets NO air dash and NO double
  jump — pressing dash in the air does nothing for him.
- **Empty jump** into low/throw works (see §5).

---

## 7. Anti-airs

| Tool | Data | Strength | Weakness |
|---|---|---|---|
| Ember DP (uppercut) | 5f, AA invuln 1–14f, −23 block | Beats any jump-in, knockdown + oki | Whiff/block = full punish (−23); loses to safe jump / bait; NOT invulnerable vs grounded strikes |
| Ember crouch HP (↓+J) | 9f, +6 hit / −4 block | No meter, tall hitbox, good vs deep jump-ins | Loses to cross-ups and empty jumps (whiffs, punishable) |
| Kage 6P slash (↓+J) | 6f, upper-body invuln 1–6f vs air, 0/−4 | Fast, safe-ish, beats air-to-air attempts | Low damage (5), no knockdown alone |

Getting hit mid-air cancels your air attack (takeHit clears airMove):
an anti-air that connects beats the jump-in cleanly instead of trading
with a kick that comes out after your hitstun — the 6P's invuln had
already expired by then, which is why the 6P traded before this rule.
| Kage shadow uppercut | 6f, AA invuln 1–10f, −17 block | Beats jump-ins, knockdown | Weaker than Ember's DP in every number |

Anti-airs must be very punishable on whiff/block, or jumping dies:
DP whiff = 32f recovery after its active frames; crouch HP whiff = 14f.
The attacker counters anti-airs by jumping at ranges/timings where they
whiff (cross-up, empty jump, air dash to change arc, jump-in after
conditioning crouch-block with low pokes).

---

## 8. Zoning / footsies

The fireball triangle must hold: **fireball beats walk/dash, jump beats
fireball, anti-air beats jump.** If any leg is missing, the matchup
collapses into one option.

- **Fireball:** light = slow projectile + fast recovery (Ember 300 px/s,
  total 34f); heavy = fast projectile + more recovery (Ember 480 px/s,
  total 44f). Punishable up close (a jump-in during the 20–32f recovery
  lands free), safe at full screen. Two same-strength projectiles cancel
  each other. Blocked fireball chips 2 HP, never a KO.
- **Footsies:** walk in/out of poke range, threaten, whiff-punish during
  recovery. Heavy attacks have 20f+ recovery on whiff so they are
  punishable. Pushback ends blockstrings naturally.
- **Kage's gap-closer** (air dash) is punishable on block and loses to
  anti-air. Ember's "get off me" tool is the DP: −23 on block, no meter,
  but AA-invulnerable only.
- **Zoner vs rushdown:** the zoner wins at full/mid screen by controlling
  space; the rushdown wins by collapsing distance and running strike/throw
  mix. Once the zoner is cornered, zoning is gone.

---

## 9. Character meta / archetypes

| Archetype | HP | Walk | Dmg | Jab | Toolset |
|---|---|---|---|---|---|
| Shoto | 100 | 175 | ×1.00 | 4f | Fireball + DP, balanced, no best-in-class tool |
| Rushdown | 88 | 215 | ×0.85 | 3f | Fastest normals, cross-up, pressure; weak zoning/defence |
| Zoner | 90 | 165 | ×0.90 | 5f | Projectiles, long pokes; crumples up close |
| Grappler | 115 | 145 | ×1.15 | 6f | Command throws (14 dmg, 85 range), armour-less; struggles vs zoning |
| Brawler | 105 | 170 | ×1.05 | 5f | Heavy normals, rush special; honest, mid-range everything |
| Assassin | 85 | 220 | ×0.85 | 3f | Air dash, cross-up, lowest HP; dies in 2–3 mistakes |
| Setplay | 95 | 180 | ×0.95 | 4f | Knockdown → repeatable oki |
| Mix-up | 92 | 190 | ×0.90 | 4f | High/low + strike/throw gates, parry into lock; no projectile, no long range |
| Tank | 120 | 140 | ×1.10 | 6f | Highest HP, slowest; walks through pokes, dies to mix-ups |
| Balanced | 100 | 180 | ×1.00 | 4f | No weakness, no strength |

**Ember = shoto** (mid walk, HP 100, fireball + DP, high damage per hit,
long recovery, no air dash). **Kage = rushdown assassin** (fastest walk,
HP 88, 3–4f jab, low damage per hit, damage from openings and mix-ups,
air dash + true cross-up, no fireball, no meterless invincible DP).

**Balance test:** at full screen the brawler wins (fireball + anti-air);
at close range the ninja wins (faster buttons, ambiguous mix). The game is
the ninja spending health to get in once, and the brawler spending
position to get out once. **Tune HP / walk speed / recovery before damage.
Never buff both sides' damage.**

---

## 10. Frame reuse (no new poses in v0.7)

No new sprite poses were drawn for v0.7. New moves reuse the closest
existing frame; where no fitting frame exists, the move uses the closest
frame and is flagged here as needing a drawn frame later.

| Move | Ember frame | Kage frame | Mei-Lin frame (v0.7.2) | Renji frame (v0.7.3) | Akira frame (v0.7.4) | Yuki frame (v0.7.5) | Note |
|---|---|---|---|---|---|---|---|
| Crouch HP / 6P (↓+J) | 03 R1C1 (uppercut crouch) | 01 R1C1 (quick slash) | 03 R4C1 (Lau Cham dip frame) | 03 R3C1 (Kiriage dip frame) | 03 R4C1 (Tsukiage dip frame) | 03 R4C1 (Koshinage dip frame) | closest crouch-attack frames |
| Sweep (↓+K) | 01 R3C4 (the sweep frame) | 01 R3C4 | 01 R3C3 (the low stamp kick) | 01 R3C3 (the ashi-barai sweep) | 01 R4C1 (the ashi-barai sweep) | 01 R4C1 (the de-ashi-barai sweep) | the sweep IS this frame |
| Overhead (→+J) | 01 R1C3 (committed punch) | 01 R1C3 | 01 R1C3 (Cham chop) | 01 R2C1 (men cut) | 01 R1C4 (mawashi zuki finisher) | 01 R2C2 (gyakute-mochi thrust) | punch frame |
| Step kick/slash (→+K) | 01 R4C4 (step-kick frame) | 01 R4C4 | 01 R4C4 (Biu double press) | 01 R4C3 (morote-tsuki thrust) | 01 R2C3 (mae geri body) | 01 R1C1 (irimi step-in) | the step frame |
| Air jab (air J) | 04 R3C2 (air tuck) | 04 R3C2 | 04 R3C2 (jump apex) | 04 R3C2 (jump apex kesagiri) | 04 R3C2 (jump apex mae geri) | 04 R3C2 (jump apex gyakute thrust) | tucked air frame |
| Air kick (air K) | 04 R3C3 (air frame) | 04 R3C3 | 04 R3C3 (diagonal Pik cut) | 04 R3C3 (air frame) | 04 R3C3 (air frame) | 04 R3C3 (air frame) | extended air frame |
| Throw (J+K / T) | 01 R1C1 (jab frame) | 01 R1C1 | 01 R1C1 (chain-punch grab pose) | 01 R1C1 (Shohatto draw pose) | 01 R1C1 (Sanbon Zuki grab pose) | 03 R1C1 (Kotegaeshi open-hands reach) | **FLAGGED — needs a drawn throw/grab frame later** (Yuki's is the S1 reach, the closest real grab pose) |
| Finisher (Ember/Kage) | special-combo sheets (existing) | special-combo sheets | — | — | — | — | full animations, unchanged |
| Finisher (Mei-Lin) | — | — | special_combo_N_meilin_* (Flow/Exchange/Cross/Turn) | — | — | — | full animations, v0.7.2 |
| Finisher (Renji) | — | — | — | special_combo_N_renji_* (Nukiuchi/Sanpogiri/Morote-tsuki/Ukenagashi) | — | — | full animations, v0.7.3 |
| Finisher (Akira) | — | — | — | — | special_combo_N_akira_* (Oi Zuki Rush/Empi Exchange/Ren Geri/Kokutsu Turn) | — | full animations, v0.7.4 |
| Finisher (Yuki) | — | — | — | — | — | special_combo_N_yuki_* (Tenkan Flow/Shihonage/Tokushu Hook/Hanmi Turn) | full animations, v0.7.5 — throw depictions resolve as strikes (see §1.6) |
| Finisher (stand-ins) | — | — | — | — | **No special-combo finisher yet** — L while the foe reels plays their cyclone special; the full finisher comes with their drawn sheets | **No special-combo finisher yet** — L while the foe reels plays their cyclone special; the full finisher comes with their drawn sheets |

---

## 11. Stand-in fighters (the other 22)

Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae, Eun, Dong-hyuk, Rei, Kazuo, Mika and Takeshi use their real sprite sheets. The other 22 are TEMPORARY
canvas-drawn stand-ins matched to their ROSTER.md style / weapon / colours /
silhouette (laser sword glows, butterfly knives, tonfa, war
fans, and so on). The select screen says "SPRITE COMING" on every stand-in
card, and the game never presents them as finished art. Every stand-in gets
the full mechanics in this file (frame data, wake-up, mix-ups, air,
anti-air, zoning) with their archetype's stats — only the art is temporary.
Real sheets are drawn one fighter at a time later, per the user's rule.

---

## 12. Design rules (checklist — from the research report)

1. 60 fps, 1f = 16.7 ms; all timings in whole frames, documented in one
   notation (hitbox appears on the stated startup frame).
2. Jab 3–5f, medium 6–9f, heavy 10–18f, sweep −10 or worse and knockdown;
   fastest move sets the punish threshold.
3. Hitstun > blockstun always; advantage = recovery difference; −3 or
   worse is punishable.
4. Hitstop scales with strength (light 8f, heavy 14f); accept cancels
   during hitstop.
5. Input buffer 6f; pre-jump 4f; landing recovery 2f; block on frame 1.
6. Throws 5f, unblockable, short range, tech window 8f; throw-invulnerable
   5f after blockstun/wake-up.
7. One delayed wake-up timing (+10f); 3f wake-up invulnerability; NO
   meterless invincible reversal — DP is anti-air invulnerable only,
   −20 or worse on block.
8. Mix-ups on three axes only; unreactable only at ≲15f; grounded
   overheads 20–22f.
9. Anti-air: fast + tall hitbox + invulnerability, big punish on
   whiff/block; jump-in advantage capped (+8 block / +10 hit) and
   depth-scaled.
10. Fireball: slow projectile = fast recovery, fast projectile = slow
    recovery; punishable up close, safe at full screen; chip only from
    specials, never a KO.
11. Air dash / double jump / teleport are archetype traits, not universal;
    each needs startup + recovery.
12. Archetype triangle must hold: every character has a losing range and a
    winning range; tune HP / walk speed / recovery before damage.

---

## 13. Controller support — Xbox, Gamepad API (v0.7.1)

The controller drives player 1 (1P vs CPU only — there is no local
2-player versus). It feeds the SAME `p.input` fields as keyboard and
touch (`readPlayerInput()` in `main.js`) — there is no second input
path, so everything in this file applies to the pad exactly as it does
to the keyboard: the 6f input buffer (§2), press-per-hit combos, wake-up
rules, chip rules, and frame data are identical.

| Pad input | Action | Same as |
|---|---|---|
| D-pad (12–15) or left stick (axes 0/1, 0.30 deadzone) | Walk / duck | A/D, ←/→, S/↓ |
| A (0) | Jump (4f pre-jump) | W / ↑ / Space |
| X (2) | Punch — one press = ONE hit | J |
| Y (3) | Kick — one press = ONE hit | K |
| RB (5) | Special, with a direction held (alone = uppercut, ↓ = slam, → = blast, ← = cyclone) | L |
| LB (4) | Dash (Kage: air dash in the air) | Shift |
| B (1) | Throw (tech with your own throw) | J+K / T |
| LT (6, analog, held past ~35% travel) | Block hold | BLK button |
| Start (9) | Pause / resume | P / Esc |

- **D-pad wins over the stick** when both are held in the same direction.
- **Edge detection:** punch / kick / special / dash / throw / jump fire
  ONCE per press. `Pad.poll()` (once per frame, at the top of
  `FightScene.update()`) compares each button with the previous frame's
  state and produces one-frame pressed edges — the same semantics as
  Pocket's `keyPressed()`. Holding X does not repeat the punch: the
  edge fires once, `Fighter.update()` edge-detects again on top, and
  the 6f buffer only ever holds a real press.
- **Directions are held states** (like `key()`): walk, duck and block
  read the live pad state every frame. Hold-back blocking still works
  alongside LT.
- **Right stick, RT (7) and Back/View (8) are deliberately unmapped.**
  They do nothing — say so plainly if a player asks; do not wire them
  to anything without a design reason.
- **Connect / disconnect:** `Pad.poll()` detects the transition every
  frame (not only via the `gamepadconnected` event), so a pad plugged
  in or pulled out mid-game is picked up at once. The menu and the HUD
  show a plain status line ("🎮 Controller connected — <name>" /
  "No controller connected"). Disconnecting falls back to keyboard /
  touch cleanly — nothing restarts, the fight carries on.
- **No real controller was available for headless verification.**
  `verify/verify_gamepad.py` injects a mocked `navigator.getGamepads`
  (a fake Xbox pad driven from the test) and runs the full input suite
  against it — see FRAMEWORK.md §7. A real Xbox controller on a real
  browser is still the verdict for feel (stick deadzone, trigger
  travel, button comfort).

## 14. Fight log (v0.7.13 — the user's design, Dec 5 2026)

A structured, frame-numbered event log of what happened in a fight —
built because the regression probes kept missing short-lived moments
(Mei-Lin A2's chain clearing before the snapshot, Yuki B2's 80px tech
push-apart landing inside one 2ms sample, Yuki B4's ~4-frame throw
window) while the game behaved correctly every time. The probes now
assert from the log instead of polling live state.

- **Where it lives:** `FightScene.fightLog`, exposed as
  `window.__FG.fightLog` (the scene IS `__FG`). A plain array of
  JSON-serializable event objects — numbers, strings, booleans, null
  and plain objects only, so a verify script can read it straight out
  of the page. Capped at the last **2000 events** (oldest drop off),
  so memory stays flat; a match generates a few hundred. A rematch
  starts a fresh log on the new scene.
- **What each event carries:** `f` (the scene's loop-frame number —
  one `update()` call is one frame, hitstop included), `t` (game
  time in seconds), `type`, and the event's own fields. Hit / block /
  throw events also carry the attacker's running damage total
  (`totDealt`); `round_end` and `match_end` carry the full per-slot
  totals (`fightLogTotals`: dealt / taken / hits / blocks / techs per
  fighter slot).
- **What it records:**
  - Animation: `anim_start` (anim name, fighter, frame index, move)
    and `anim_end` (why: done / parried) for every attack, chain hit,
    throw, air attack and finisher. The frame index is the attack's
    `animIdx` — for a finisher that IS the frame of the string, which
    is how a probe proves a throw connected on frame 3 and not frame 2.
  - Combat: `hit` (attacker, move, kind, damage, defender HP
    before/after, hitstun, combo count, counter flag, knockdown),
    `block` (chip, blockstun, HP before/after), `whiff` (move, reason:
    range / air / other, distance), `nonhit` (a dmg-0 link that
    connects and deals nothing — the v0.7.7 rule), `tech` (move,
    finisher frame, distance and both fighters' x before/after the
    push-apart), `parry` (caught move, 30f stun), `evade` (once per
    move, not once per tick), `throw` (grab connect, damage, HP
    before/after, knockdown), `knockdown` (hard/soft, downF),
    `wakeup` (actual frames spent down — delayed wake-up / quick rise
    included), `ko`, `projectile` (spawn; the hit logs through
    `takeHit`).
  - Movement: `dash` (forward/back), `jump`, `air_dash`, `walk`
    (direction CHANGES only — toward/away flips; a stop-start walk in
    the same direction is one event, so the CPU's think cycle does not
    spam it).
  - Timing: `frame_stats`, one per round, at round end — frames in the
    fight phase, elapsed seconds, min/avg/max loop delta in ms, and
    the hitch count (loops over ~33ms).
  - Lifecycle: `match_start` (fighters, stage, difficulty, via:
    menu / rematch / retry / next), `round_start`, `round_end`
    (winner, KO/time, score, totals), `match_end` (winner, score).
- **Observation only, by construction.** The log reads state and
  appends to an array; it never writes game state. No timing, damage,
  reach or outcome changes — proven by the full regression suite
  staying green with identical check counts, not by assertion. The
  only behavioural-adjacent code is the `via` parameter on the
  `FightScene` constructor (default `'menu'`; REMATCH passes
  `'rematch'`, NEXT OPPONENT `'next'`, RETRY `'retry'`), which only
  feeds the `match_start` event.
- **Where the user sees it:** the results screen (VS match panel and
  all three arcade-ladder panels) has a "FIGHT LOG" section under the
  score — a scrollable box of plain-words lines (`f131 — EMBER jab1
  hits KAGE for 4 (1→0 HP, combo 1)`), last 500 events at most. Nothing
  shows during play; the HUD stays clean. The panel itself scrolls
  (`.panel-wrap` is `overflow-y: auto` with `safe center`) so a long
  log never clips the winner heading off the top.
- **How the detector reads it:** a probe records
  `G.fightLog.length` before the move it is testing, then filters the
  slice afterwards — e.g. `anim_start` events on the chain's atlas
  anim prove every chain hit played, `hit` events on that anim sum to
  the HP lost, a `throw` event's `attIdx` is the finisher frame the
  grab connected on, and a `tech` event's `distAfter − distBefore` is
  the push-apart. Live assertions (HP, states, anim names) stay where
  they test real behaviour the log alone cannot prove; the log
  replaces only the polling of short-lived moments, and every
  converted check asserts the same evidence (same damage numbers,
  same knockdown/tech outcome, same anim names) — nothing was
  weakened to make a flake go away.
