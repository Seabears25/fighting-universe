// FIGHTING UNIVERSE — traditional 2D fighting game, v0.7.
// v0.7: MECHANICS POLISH PASS — the full core-mechanics framework lands
// (see MECHAINCS.md, the per-game mechanics framework; FRAMEWORK.md points
// at it). Frame data for every move, 6f input buffer, 4f pre-jump, 2f
// landing recovery, hitstop scaling, wired low/mid/high blocking, chip
// only from specials (never a KO), wake-up/okizeme (meaty, safe jump,
// delayed wake-up, throw-invulnerable backdash, NO meterless invincible
// reversal — the DP is anti-air invulnerable only), throws with tech,
// air game (jump-ins, cross-ups, Kage air dash — Ember has none),
// anti-airs (Ember DP + cr.HP, Kage 6P-style slash), zoning triangle
// (fireball beats walk, jump beats fireball, anti-air beats jump).
// Combo mechanic UNCHANGED (press-per-hit, 300ms window, no CHAIN OPEN
// HUD text). Kage's facing still awaits the user's call — not fixed.
// v0.7 also expands the game to the full 42-fighter universe (ROSTER.md):
// Ember and Kage use their REAL sprite sheets; the other 40 are
// TEMPORARY canvas-drawn stand-ins (say so on the select screen) — real
// sheets get drawn one fighter at a time later, per the user's rule.
// Browser delivery only — no APK in v0.7.
// v0.7.2 — MEI-LIN JOINS AS A REAL FIGHTER. Her 5 sheets (assets/meilin/)
// load as real assets (15 sheets + 4 stages = 19). MEILIN_MOVES is her
// bible's game mapping (characters/meilin.md): rushdown, 3-5f normals,
// chip on blocked cuts, no projectile. Her four special slots map onto
// S1-S4 (rekka rush strikes / Chi Sao parry / Kop Cham command grab /
// Lau Cham scoop) — the parry is a NEW kind, 'parry', resolved in
// tryMeleeHit. She is the template for the remaining 39 stand-ins.
// v0.7.3 — RENJI JOINS AS A REAL FIGHTER. His 5 sheets (assets/renji/)
// load as real assets (20 sheets + 4 stages = 24). RENJI_MOVES is his
// bible's game mapping (characters/renji-mori.md): shoto, 4-6f draw cuts
// (+3 hit / -1 block), sweep 10f -12 hard KD, overhead 20f reactable,
// Kiriage DP 6f AA invuln 1-12f -20 block. NO projectile anywhere: his
// ->+L is the advancing Oikakegiri thrust, not a blast. Slot mapping:
//   uppercut slot (L)      -> S3 Kiriage rising cut (AA, feet planted)
//   cyclone slot (<-+L)    -> S2 Ukenagashi PARRY (kind 'parry')
//   slam slot (v+L)        -> S1 Nukitsuke rekka (rush strike)
//   blast slots (->+L)     -> S4 Oikakegiri thrust (rush strikes, light
//                            + heavy — the bible's S1 is the slam slot,
//                            NOT the blast slots; see MECHANICS.md §1.4)
// v0.7.4 — AKIRA JOINS AS A REAL FIGHTER. His 5 sheets (assets/akira/)
// load as real assets (25 sheets + 4 stages = 29). AKIRA_MOVES is his
// bible's game mapping (characters/akira-sato.md): brawler, HP 105,
// walk 170, dmg x1.05, 5f jab class, gyaku zuki 5-7f +2 hit / -2 block,
// mawashi geri body 9f -4 block, sweep (ashi barai) 10f -12 hard KD,
// overhead (mawashi zuki) 20f reactable, Tsukiage DP 6f AA invuln 1-12f
// -20 block. NO projectile anywhere: his ->+L is the Gyaku Zuki Cannon
// advancing rush (12f startup, 4f active, 19f recovery, -8 block, soft
// KD — the grappler/brawler rule, MECHANICS.md §1.3). Slot mapping:
//   uppercut slot (L)      -> S4 Tsukiage Cannon (AA, feet planted)
//   cyclone slot (<-+L)    -> S2 Soto Uke PARRY (kind 'parry')
//   slam slot (v+L)        -> S3 Kumite Grab (command grab, kind 'throw')
//   blast slots (->+L)     -> S1 Gyaku Zuki Cannon rekka (rush strikes,
//                            light + heavy — NOT a blast)
// Pipeline fix landed with him: the SIZE RULE never GROWs a wide
// horizontal pose (build_akira.py) — the first run grew five lunge
// poses 1.46-1.71x and they towered over the rest of the sheet.
// v0.7.5 — YUKI JOINS AS A REAL FIGHTER. Her 5 sheets (assets/yuki/)
// load as real assets (30 sheets + 4 stages = 34). YUKI_MOVES is her
// bible's game mapping (characters/yuki-tanaka.md): grappler, HP 115,
// walk 145, dmg x1.15, 6f jab class, tonfa strikes 6-8f +2 hit / -2
// block, de-ashi-barai sweep 10f -12 hard KD, overhead (gyakute-mochi
// thrust) 20f reactable, command grabs 5f startup, 85px range, 14 dmg,
// hard KD, tech window 8f. NO projectile anywhere: her ->+L is an
// advancing irimi step into kotegaeshi (12f startup, 4f active, 20f
// recovery, -8 block, soft KD — MECHANICS.md §1.3 grappler/brawler
// rule). Slot mapping (MECHANICS.md §1.6):
//   uppercut slot (L)      -> S4 Koshinage (DP — a STRIKE in this engine;
//                            the bible itself calls the DP role a game
//                            translation of a real throw; tryThrowHit
//                            cannot hit airborne foes, so a kind-'throw'
//                            S4 would whiff vs jumpers)
//   cyclone slot (<-+L)    -> S2 Ukenagashi PARRY (kind 'parry')
//   slam slot (v+L)        -> S3 Shihonage COMMAND GRAB (kind 'throw')
//   blastLight (->+L)      -> advancing irimi step into kotegaeshi RUSH
//                            STRIKE (kind 'special', rush: true)
//   blastHeavy (v->+L)     -> S1 Kotegaeshi COMMAND GRAB (kind 'throw')
//                            (the blast pair is SPLIT: light=rush,
//                            heavy=grab — the only way to have a testable
//                            S1 grab AND a testable S3 grab with 5 special
//                            inputs; see MECHANICS.md §1.6)
//   A1 hit 4 (iriminage) and A2 hit 4 (shihonage) are REAL kind-'throw'
//   chain hits (jab4/kick4) — honest grabs via tryThrowHit, not strikes.
//   B-string throw frames are REAL grabs too since v0.7.6 (per-frame
//   kind on the finisher path; see the v0.7.6 header below). A3/A4 throw
//   frames are unplayed single-move frames, as with Akira's A3.
// Pipeline notes landed with her (build_yuki.py): the white kimono is
// >205 in all channels, so is_fx excludes NOTHING (the faint parry
// shimmer cannot be separated from the gi by brightness); the y-band
// clip pad is 120px (sheet 03's R3C2 overhead tonfa overhangs ~74px);
// the vertical split cuts at the FIRST dark row (her R3C2 tonfa bridges
// the row boundary and the last-dark-row cut would sever it mid-shaft).
// v0.7.6 — ENGINE FIX: Yuki's B-string finisher throws are REAL GRABS.
// The finisher path was strike-based for every fighter, so her B1 hits
// 2-4, B2 hit 4, B3 hits 3-4 and B4 hit 3 played throw animations but
// resolved as finisher strikes (flagged in MECHANICS.md §1.6, v0.7.5).
// The atlas now carries a per-frame `kinds` array parallel to `damage`
// ("" = strike, "throw" = grab) and an optional per-frame `hitstun`
// array; buildAnims passes both through. A throw frame steps in toward
// the foe and calls tryThrowHit EVERY tick while the frame is displayed,
// so it connects the moment the foe's hitstun expires inside the frame;
// a success or a tech spends the frame, a whiff retries next tick and
// deals nothing. The step delivers the attacker to the 85px grab-range
// edge by the frame's final tick — at least dash speed (430 px/s),
// faster when the gap needs it, never faster than 1.5x dash, never past
// the edge — because a flat dash speed is 1.3px short on B2's throw
// frame (two 45px finisher-strike pushes put the foe at 168px, 73px to
// close in a 160ms frame; dash speed covers 71.7px). B2's hit-3 strike
// hitstun is tuned 20f -> 10f in the atlas so the hitstun ends inside
// the hit-4 throw frame. Every other fighter's finishers have no kinds
// entry and behave exactly as before. No bible changed.
// v0.7.7 — ENGINE FIX: a dmg <= 0 hit is a NON-HIT (user's pick).
// Daichi A2 Yorikiri hit 1 is the mawashi grip — "takes the grip, no
// hit yet" (bible §A2) — but takeHit floored damage at Math.max(1, ...),
// so a connecting 0-damage chain hit still dealt 1 HP, applied hitstun,
// and incremented the attacker's comboCount (proven headless on v0.7.6:
// foe 88 -> 87 HP, comboCount -> 1). takeHit now returns false before
// any damage, stun, pushback, combo count, or chain reset when
// move.dmg <= 0. The chain still continues past the link: the combo
// window opens at the end of the move exactly as after any hit, so the
// next press plays the next hit. Affects zero existing moves (the only
// dmg:0 move is the parry kind, which never reaches takeHit; finisher
// 0-damage frames are skipped by the finisher path). No bible changed.
// Verified in verify/verify_dmg0.py (19 checks) + full regression 351.
// v0.7.8 — DAICHI JOINS AS A REAL FIGHTER. His 5 sheets (assets/daichi/)
// load as real assets (35 sheets + 4 stages = 39). DAICHI_MOVES is his
// bible's game mapping (characters/daichi-ito.md): grappler/tank, HP 120,
// walk 140, dmg x1.15, 6f jab class, command grabs 5f startup, 85px
// range, 14 dmg, hard KD, tech window 8f. NO projectile anywhere: his
// ->+L is the advancing tachiai charge into oshidashi (12f startup, 4f
// active, 20f recovery, -8 block, soft KD — MECHANICS.md §1.3
// grappler/brawler rule). Slot mapping (MECHANICS.md §1.7):
//   uppercut slot (L)      -> S4 Koshinage (DP — a STRIKE in this engine;
//                            the bible itself calls the DP role a game
//                            translation of a real throw; tryThrowHit
//                            cannot hit airborne foes, so a kind-'throw'
//                            S4 would whiff vs jumpers)
//   cyclone slot (<-+L)    -> S2 Hatakikomi PARRY (kind 'parry')
//   slam slot (v+L)        -> S3 Uwatenage COMMAND GRAB (kind 'throw')
//   blast slots (->+L)     -> S1 Oshidashi rekka RUSH STRIKES, light +
//                            heavy (NOT a projectile, NOT a blast)
//   A2 hit 1 (yorikiri grip) is dmg 0 — the v0.7.7 non-hit rule: it
//   connects, deals nothing, applies no stun/pushback, and the chain
//   continues to hit 2. B-string finisher throws are REAL grabs
//   (per-frame kinds, v0.7.6). A3/A4 are atlas-only, as with Akira's A3.
// Pipeline notes landed with him (build_daichi.py): the fit box is
// 460px, NOT 360px — his poses are ~420-460px wide and the 360px box
// would cap width at 360 and shrink his robust height ~30% shorter
// than Ember (idle robust 340px at 460px; the SIZE RULE is most
// important for him, mass never shrinks between frames); BAND_PAD is
// 120px (sheet 03 R2C2 parry flash streaks bridge the row boundary);
// is_fx DOES exclude near-white (white palm flash; nothing on his body
// is near-white). Post-F2 audit fixed 5 fragments that touched the
// main component (03-1-1 speck, 03-2-1 fingertip sliver, 03-3-2 hand +
// motion lines from R2C2, 04-5-1/04-5-3 foot-sole bars from the R4 dash
// row) — see fix_daichi_fragments.py; the 1251px dust blob in 03-3-3
// is a legitimate throw-impact dust puff and was kept.
// v0.7.9 — ENGINE FIX: finisher STRIKE frames step in like throw
// frames (user's pick). Daichi B1 Tachiai is all strikes (atlas
// [8, 6, 10, 12]) and its 4th strike whiffed: each strike's 45px
// pushback put the foe at 123, 168, 213, but a finisher strike only
// reaches 140 + 34 = 174px, so B1 dealt 28 HP, not the atlas-computed
// 42 (flagged in MECHANICS.md §1.7, v0.7.8). A finisher strike frame
// now steps the attacker toward the foe the way throw frames already
// do (same speed rules: at least dash 430 px/s, at most 1.5x dash,
// never past the step-in bound) — but ONLY while the foe is farther
// than at finisher start, so the step only ever follows pushback
// earned inside this finisher and never closes past the finisher-start
// distance: a genuine whiff (foe far at finisher start) stays a whiff,
// and no existing finisher changes behaviour — their strikes already
// connect on the first tick, before any step. The frame is spent only
// when the strike attempt connects (tryMeleeHit returns true); a miss
// retries on the next tick while the frame is displayed. No bible
// changed, no pushback/reach constant changed.
// v0.7.10 — SORA JOINS AS A REAL FIGHTER. Her 5 sheets (assets/sora/)
// load as real assets (40 sheets + 4 stages = 44). SORA_MOVES is her
// bible's game mapping (characters/sora-hayashi.md): rushdown, HP 88,
// walk 215, dmg x0.85, 3f jab class, thrusts 3-5f +3 hit / -1 block,
// sweep 9f -13 hard KD, overhead 20f high tsuki, one air dash per jump,
// TRUE cross-up air kick (shared with Kage only). NO projectile
// anywhere: her ->+L is the advancing Twin Fang double thrust (12f
// startup, 4f active, 20f recovery, -8 block, soft KD — the
// grappler/brawler rule, MECHANICS.md §1.3). Slot mapping
// (MECHANICS.md §1.8):
//   uppercut slot (L)      -> S4 Rising Fang (DP — a STRIKE in this
//                            engine; a rising thrust, NOT a dragon punch;
//                            feet STAY PLANTED, AA invuln 1-10f vs
//                            AIRBORNE ONLY, -17 block)
//   cyclone slot (<-+L)    -> S2 Smoke Veil EVADE (kind 'evade', NEW —
//                            NOT a parry, the bible says so explicitly.
//                            Steps back 260px/s through the 12f active
//                            window (mirror of rush) and melee hits
//                            whiff inside it; she is still there, just
//                            harder to hit — NO invuln granted, see
//                            tryMeleeHit)
//   slam slot (v+L)        -> S3 Ring Drag COMMAND GRAB (kind 'throw';
//                            the rope at full length — the ONLY move
//                            where it is)
//   blast slots (->+L)     -> S1 Twin Fang rekka RUSH STRIKES, light +
//                            heavy (NOT a projectile, NOT split)
//   A3/A4 are atlas-only, as with Akira's A3/A4. The A3 chain's
//   knockdown-on-hit-3 is atlas-only too: kick4 has no KD for Sora,
//   the ↓+K sweep is the real hard KD (see MECHANICS.md §1.8).
//   Wiring (main.js): chainAnim() and the trySpecial finisher branch
//   both key on the fighter — Sora needed her own cases in each
//   (twin_thrust / hook_pull chains; raven_flow / feather_exchange /
//   crow_cross / hood_turn finishers). Without them her chains played
//   move data with no sprite animation and L while the foe reeled fell
//   through to the stand-in cyclone path (Smoke Veil) — caught by
//   verify_sora.py §E on the first run (11 failures), fixed in the
//   game, not the test. Her air dash goes through startAirDash(), not
//   tryDash() (ground dash only) — the test called the wrong one.
//   The mode-select help now says "Kage and Sora only" for the air dash.
// Pipeline notes landed with her (build_sora.py): the fit box is 360px
// (Mei-Lin box — 460px would make her ~24% taller than Ember/Kage);
// BAND_PAD is 120px; is_fx excludes near-white (pale slash arcs /
// kunai glints). Post-F2 audit found ONE severed figure: the two tall
// front-on poses in sheet 03 column 3 merged into one component and
// the row-split cut the S4 recovery in half (head+arms in R3C3, torso
// in R4C3) — stitched back together at the true join and fit-scaled
// 0.872, so the recovery reads ~13% smaller than the other S4 frames;
// see fix_sora_fragments.py. The R3C3 cell keeps the severed head+arms
// half and is unreferenced.
// v0.7.22 — TAKESHI "WALL" ONO JOINS AS A REAL FIGHTER. His 5
// sheets (assets/takeshi/) load as real assets (100 sheets + 4 stages
// = 104). TAKESHI_MOVES is his bible's game mapping
// (characters/takeshi-ono.md): GRAPPLER row (bible pick over tank),
// HP 115, walk 145, dmg x1.15, jab 6f, long riot staff two-handed,
// short belt baton holstered gear never drawn. NO new engine kind and
// NO engine change. Slot mapping (MECHANICS.md §1.20):
//   uppercut slot (L)      -> S4 Furiage Uchi DP STRIKE (feet PLANTED,
//                            AA invuln 1-10f airborne only, -23, chip —
//                            NOT a dragon punch)
//   cyclone slot (<-+L)    -> S2 Harai Uke PARRY (kind 'parry',
//                            8f/12f/26f, high/mid only, never a reflect)
//   slam slot (v+L)        -> S3 Arm-Bar Takedown COMMAND GRAB
//                            (kind 'throw', 14f, dmg 14, reach 85, hard KD)
//   blast slots (->+L)     -> S1 Bo Rekka RUSH STRIKES light + heavy
//                            (grappler rush shape 12f/4f/20f -8 soft KD;
//                            bible §1.3 note: no override needed, NOT
//                            a projectile under any name)
//   A3/A4 atlas-only; dmg-0 uke block openers (A3-2, A4-1/2, B2-1,
//   B4-1); hit-3 bible knockdowns atlas-only, down+K sweep real hard
//   KD. B finishers all strikes. No cross-up, no air dash.
//   Pipeline build_takeshi.py, EXTENSION RULE: uniform scale/sheet
//   (328/325/368/308), black sheets, S1-2 edited to compact swing,
//   walk staff edited diagonal to match idle; 4 ext rects.
// v0.7.21 — MIKA "CIRCUIT" ITO JOINS AS A REAL FIGHTER. Her 5
// sheets (assets/mika/) load as real assets (95 sheets + 4 stages
// = 99). MIKA_MOVES is her bible's game mapping
// (characters/mika-ito.md): RUSHDOWN, HP 88, walk 215, dmg x0.85,
// jab 3f, boxing with electric gloves — the electricity is the
// flagged GAME INVENTION: spark on contact only, never a projectile,
// ranged shock, stun or aura. NO KICKS AT ALL: her K button is a low
// body punch (A2 Hook Line; sweep = A2-3 body hook, stepKick = A3-2
// cross to the body). NO new engine kind and NO engine change.
// Slot mapping (MECHANICS.md §1.19):
//   uppercut slot (L)      -> S4 Rear Uppercut (DP STRIKE, feet
//                            PLANTED, AA invuln 1-10f airborne only,
//                            -21, chip — NOT a dragon punch)
//   cyclone slot (<-+L)    -> S2 Slip Counter PARRY (kind 'parry',
//                            8f/12f/24f, high/mid only, never a
//                            projectile reflect)
//   slam slot (v+L)        -> S3 Clinch COMMAND GRAB (kind 'throw',
//                            12f, dmg 12, reach 80, hard KD)
//   blast slots (->+L)     -> S1 Circuit Rekka RUSH STRIKES light +
//                            heavy (bible §1.3 OVERRIDE: advancing
//                            rekka step 12f/4f/20f -8 soft KD, NOT a
//                            projectile under any name)
//   A3/A4 atlas-only; A2-3/B2-3 body-hook knockdowns atlas-only in
//   chain/finisher, the down+K sweep is the real hard KD. No dmg-0
//   openers (measuring/pivot jabs are real hits). B finishers all
//   strikes. Cross-up air jab (archetype + bible), no air dash.
//   Pipeline build_mika.py, EXTENSION RULE: uniform scale/sheet
//   (391/385/491/393), black sheets, leggings edited to shorts +
//   shin guards, B2 row redrawn to bible order.
// v0.7.20 — KAZUO "DIRECTOR" SORYU JOINS AS A REAL FIGHTER. His 5
// sheets (assets/kazuo/) load as real assets (90 sheets + 4 stages
// = 94). KAZUO_MOVES is his bible's game mapping
// (characters/kazuo-soryu.md): ZONER, HP 90, walk 165, dmg x0.90,
// jab 5f, karate + pistol in a tailored navy suit, loose tie, pistol
// holstered at the RIGHT hip. Zoning is mae geri / gyaku zuki reach,
// NOT the gun: the pistol is a close-range melee tool (pistol-whip
// normals/B3) that fires EXACTLY ONCE in S1 Point-Blank (GAME
// INVENTION, 14f telegraphed draw, ~110px melee range, 32f re-holster
// recovery, chip 2). NO new engine kind and NO engine change: the
// shot is a kind-'special' close melee strike (reach 76, effective
// 110px with tryMeleeHit's +34 allowance), NOT a projectile spawn —
// the bible's MECHANICS 1.3 OVERRIDE says do not wire a projectile
// to him under any name, and the existing projectile code (spawn at
// x+-70, travels to screen edge, no range cap) cannot express a
// 110px point-blank shot honestly. Slot mapping (MECHANICS 1.18):
//   uppercut slot (L)      -> S4 Age Zuki (DP STRIKE, feet planted,
//                            AA invuln 1-10f airborne only, -21, chip)
//   cyclone slot (<-+L)    -> S2 Shuto Uke PARRY (kind 'parry')
//   slam slot (v+L)        -> S3 Collar Grab (kind 'throw', reach 80)
//   blast slots (->+L)     -> S1 Point-Blank, BOTH slots IDENTICAL
//                            single form (14f/2f/32f, -19 block, chip)
//   Dmg-0 openers: A4/B2/B4 hit 1 (uke deflections, atlas-only A4).
//   B finishers all strikes. Pipeline build_kazuo.py, EXTENSION
//   RULE: uniform scale/sheet (378/387/461/387), black sheets,
//   knife-hand knives edited out, pistol-whips redrawn butt-first.
// v0.7.19 — REI "UNIT-7" AMAMIYA JOINS AS A REAL FIGHTER. Her 5
// sheets (assets/rei/) load as real assets (85 sheets + 4 stages
// = 89). REI_MOVES is her bible's game mapping
// (characters/rei-amamiya.md): SHOTO, HP 100, walk 175, dmg x1.00,
// jab 4f, kenjutsu/iaido with a laser sword staged as a katana —
// blade OFF in idle/walk, BOTH hands on the hilt whenever ignited,
// NO projectile anywhere (the laser sword is not a licence for a
// fireball; she loses the fireball war and walks it down behind
// her parry). NO new engine kind and NO engine change at all:
// every move is expressible with existing kinds. Slot mapping
// (MECHANICS.md §1.17):
//   uppercut slot (L)      -> S4 Kiriage (DP — a STRIKE; rising cut,
//                            feet STAY PLANTED, AA invuln 1-10f vs
//                            AIRBORNE ONLY, -21, soft KD, chip;
//                            NOT a dragon punch)
//   cyclone slot (<-+L)    -> S2 Uke Nagashi PARRY (kind 'parry',
//                            8f/12f/24f, high/mid only, never a
//                            projectile reflect)
//   slam slot (v+L)        -> S3 Tsuka Ate (a COMMAND GRAB, kind
//                            'throw' — hilt strike, blade OFF the
//                            whole move, 12f, dmg 12, reach 80,
//                            hard KD)
//   blast slots (->+L)     -> S1 Nukitsuke Rekka RUSH STRIKES,
//                            light + heavy (the bible's MECHANICS
//                            §1.3 OVERRIDE: the shoto blast slot
//                            becomes an advancing nukitsuke cut
//                            12f/4f/20f -8 soft KD, NOT a
//                            projectile under any name)
//   A3/A4 are atlas-only; A3 knockdown-on-hit-3 atlas-only, the
//   down+K sweep (A3 gedan kesagiri frame) is the real hard KD.
//   Dmg-0 openers: A2 hit 1 (uke nagashi parry), A3 hit 1
//   (suriage), B4 hit 1 (pivot + uke nagashi). No B kinds or
//   knockdowns (all strikes; B4 stomp staggers sideways).
//   Pipeline (build_rei.py, EXTENSION RULE §2.12): ONE uniform
//   scale per sheet anchored to a reference upright pose at 360px
//   (01 shomen 365, 02 shomen 370, 03 S2 guard 400, 04 idle 307);
//   pure black sheets, stage A keys nothing; is_fx excludes
//   saturated cyan only (her armour is near-white). Idle robustH
//   353; stage D rescaled 0 (overhead-blade kiriage frames SKIP —
//   shrinking them would morph the body to fit the blade); stage
//   E planted 0; stage F scaled 0, emitted 2 ext rects (02-3-3
//   B3 kiriage dy-14, 03-1-2 S1 draw cut dx-3); F2 erased 17
//   foreign fragments. Sheet 03 v1 elliptical slash ring +
//   one-handed S4, sheet 02 over-wide thrusts (551px at sheet
//   scale) and sheet 03 too-tall S4 fixed by targeted edits —
//   never a shrink. Facing RIGHT throughout. Throw uses the S3
//   hilt-reach pose (03-3-1).
//   Wiring (main.js): chainAnim() and the trySpecial finisher
//   branch both key on the fighter — Rei needed her own cases in
//   each (nukitsuke / uke_nagashi chains; so_giri / shiho_giri /
//   nukiuchi / kiriage_turn finishers).
// v0.7.18 — DONG-HYUK "PREACHER" BAE JOINS AS A REAL FIGHTER. His 5
// sheets (assets/dong-hyuk/) load as real assets (80 sheets + 4 stages
// = 84). DONGHYUK_MOVES is his bible's game mapping
// (characters/dong-hyuk-bae.md): BRAWLER, HP 105, walk 170, dmg x1.05,
// jab 5f, street boxing + barbed-wire bat in the REAR hand in every
// frame (the lead gloved hand, prayer beads on that wrist, does all
// the punching; bat strikes are escrima arcs — abanico, banda y
// banda, rompida, sungkiti; the wire is a street-weapon invention
// that justifies chip on blocked bat strikes). NO projectile, NO
// spinning/thrown bat, NO sinawali, NO high kicks (one low shin kick
// in the whole kit), NO air dash/cross-up; his uppercut is a REAL
// boxing uppercut. NO new engine kind and NO engine change at all:
// every move is expressible with existing kinds. Slot mapping
// (MECHANICS.md §1.16):
//   uppercut slot (L)      -> S4 Preacher's Uppercut (DP — a STRIKE;
//                            rising uppercut, feet STAY PLANTED, AA
//                            invuln 1-10f vs AIRBORNE ONLY, -19, soft
//                            KD; NO chip — chip is the wire's snag
//                            on blocked BAT strikes, this is the fist)
//   cyclone slot (<-+L)    -> S2 Beads Guard (kind 'armour' with NO
//                            advance — PLANTED bat-bar block, not a
//                            parry: 8f startup, 12f window, 24f
//                            recovery, ONE high/mid melee hit
//                            absorbed, no damage, 7px reduced
//                            pushback, then spent; lows connect
//                            outright. Tae's Bull Guard walks; his
//                            holds. The existing armour kind with
//                            the advance field omitted is exactly
//                            the bible's held guard — no new flag)
//   slam slot (v+L)        -> S3 Collection (a COMMAND GRAB, kind
//                            'throw' — 12f, dmg 12, reach 85, hard
//                            KD, 8f tech window, unblockable)
//   blast slots (->+L)     -> S1 Rompida Drop rekka RUSH STRIKES,
//                            light + heavy (chip, soft KD — NOT a
//                            projectile, NOT split)
//   A3/A4 are atlas-only; A3 knockdown-on-hit-3 atlas-only, the
//   down+K sweep (A4 banda y banda low frame) is the real hard KD.
//   No dmg-0 frames (no parry/tie/grip openers in his strings). No B
//   string carries kinds or knockdowns: every finisher frame is a
//   strike (B4 hit 3 staggers sideways). Bat normals are slower with
//   longer reach than his punches (abanico/banda/sungkiti 125-130px
//   vs jab/cross/hook 95-105px) — the trade is the kit; whiffed bat
//   swings are very punishable (banda -4, rompida -7 on block).
//   Pipeline (build_donghyuk.py, EXTENSION RULE §2.12): ONE uniform
//   scale per sheet anchored to a reference upright pose at 360px
//   (01 jab 365, 02 jab 348, 03 S2 guard recovery 413, 04 idle 347);
//   pure black sheets, stage A keys nothing. Idle robustH 356; stage
//   D rescaled 0 (the two B rompida finishers SKIP stage D — the
//   overhead bat inflates robustH, shrinking would morph the body);
//   stage E planted 0; stage F scaled 0, NO ext rects needed (min
//   margin 19px); F2 erased 7 foreign fragments. Sheet 01 v1 shin
//   kick at hip height (bible violation) + straight-punch hooks +
//   two-handed rompida fixed by one targeted edit; sheet 02 hooks/
//   rompida grips likewise. Facing RIGHT throughout. Throw uses the
//   S3 collar-reach pose (03-3-1).
//   Wiring (main.js): chainAnim() and the trySpecial finisher branch
//   both key on the fighter — Dong-hyuk needed his own cases in each
//   (sermon / confession chains; litany / two_hands / long_coat /
//   turn_the_other_cheek finishers).
// v0.7.17 — EUN JOINS AS A REAL FIGHTER + HEIGHT-GATED EVADE. Her 5
// sheets (assets/eun/) load as real assets (75 sheets + 4 stages =
// 79). EUN_MOVES is her bible's game mapping
// (characters/eun-jung.md): ASSASSIN, HP 85, walk 220, dmg x0.85,
// jab 3f, Silat Harimau / twin kerambit in REVERSE GRIP (the real
// default for kerambit — documented exception, unlike Mei-Lin's
// butterfly knives), deep low crouch (lowest idle silhouette in the
// faction, robustH 297 vs ~350 standing), shortest weapon range in
// the game (normals 80-90px), all kicks below the knee (two low
// sweeps), NO projectile, NO air dash (her gap-closer is the low
// ground dash — the bible says so plainly, overriding the assassin
// archetype's air dash), NO cross-up, NO teleport/spin/thrown
// kerambit/forward grip. Slot mapping (MECHANICS.md §1.15):
//   uppercut slot (L)      -> S4 Rising Claw (DP — a STRIKE in this
//                            engine; rising diagonal rake, blades
//                            in a V, feet STAY PLANTED, AA invuln
//                            1-10f vs AIRBORNE ONLY, -19, soft KD)
//   cyclone slot (<-+L)    -> S2 Kucing Evade (kind 'evade' with
//                            lowProfile: true — HEIGHT-GATED evade,
//                            NEW in v0.7.17: high/mid melee whiffs
//                            over her low profile, LOWS connect
//                            outright, no retreat step-back; Sora's
//                            Smoke Veil has no lowProfile flag and
//                            still whiffs every height + retreats)
//   slam slot (v+L)        -> S3 Claw Snatch (a COMMAND GRAB, kind
//                            'throw' — 12f, dmg 12, reach 80, the
//                            shortest grab in the game, hard KD)
//   blast slots (->+L)     -> S1 Harimau Rake rekka RUSH STRIKES,
//                            light + heavy (NOT a projectile)
//   A3/A4 atlas-only; A3 knockdown-on-hit-3 atlas-only, the down+K
//   sweep (A2 sapuan frame) is the real hard KD. Damage-0 opener:
//   B1 hit 1 (parry). No B string carries kinds or knockdowns.
//   Pipeline (build_eun.py, EXTENSION RULE §2.12): ONE uniform scale
//   per sheet anchored to a reference CROUCH pose at 300px (she
//   never stands upright; the 360px upright box would inflate her
//   crouch to standing height); pure black sheets, stage A keys
//   nothing. Idle robustH 297; stage D rescaled only walk 2-4
//   (357->295, matching idle), 0 fit-scaled, NO ext rects needed
//   (min margin 34px). Sheet 01 v1 hid the rear kerambit (bible
//   violation) — v2 keeper has both blades visible every frame.
//   Facing RIGHT throughout. Throw uses the S3 hook pose (03-3-1).
// v0.7.16 — JAE JOINS AS A REAL FIGHTER. His 5 sheets (assets/jae/)
// load as real assets (70 sheets + 4 stages = 74). JAE_MOVES is his
// bible's game mapping (characters/jae-shin.md): BRAWLER, HP 105,
// walk 170, dmg x1.05, jab 5f, Muay Thai — elbows (sok) and knees
// (khao), clinch (chap kho), teep; bare chest, sak yant tattoos,
// shorts. Every kick body height or below (the bible deliberately
// excludes the high roundhouse and the spinning elbow sok klap —
// Min-jun keeps the high kicks); his uppercut is an ELBOW (sok ngat),
// never an uppercut punch. NO projectile anywhere (no Tiger Shot):
// his ->+L is the S3 Teep Rekka rush strikes (the grappler/brawler
// rule, MECHANICS.md §1.3). NO air dash, NO cross-up; the flying
// knee (khao loi) is the jump attack only. Slot mapping
// (MECHANICS.md §1.14):
//   uppercut slot (L)      -> S1 Sok Ngat Rising (DP — a STRIKE in
//                            this engine; a rising uppercut ELBOW,
//                            feet STAY PLANTED, AA invuln 1-10f vs
//                            AIRBORNE ONLY, -19 block, soft KD)
//   cyclone slot (<-+L)    -> S4 Khao Yiap step-up knee (an advancing
//                            STRIKE, kind 'special', rush: true — the
//                            Min-jun cyclone-strike precedent; Jae
//                            has no parry special, his forearm parry
//                            is the B1 finisher opener)
//   slam slot (v+L)        -> S2 Chap Kho Clinch (a COMMAND GRAB,
//                            kind 'throw' — 12f startup, dmg 12,
//                            reach 85, hard KD, 8f tech window,
//                            unblockable; the clinch is his damage
//                            engine)
//   blast slots (->+L)     -> S3 Teep Rekka RUSH STRIKES, light +
//                            heavy (teep, knee, elbow stages; NOT a
//                            projectile, NOT split)
//   A3/A4 are atlas-only, as with Sora/Akira/Kenji/Min-jun/Hana/Tae/
//   Soo-ah. The A3 chain's knockdown-on-hit-3 is atlas-only too: the
//   down+K sweep (A4 low roundhouse frame) is the real hard KD.
//   Damage-0 openers (v0.7.7 non-hit rule): A2 hit 1 (collar tie),
//   B1 hits 1-2 (forearm parry, tie) and B4 hit 1 (pivot + tie) are
//   dmg 0 — the tie/parry deals nothing, the string continues. No B
//   string carries kinds or knockdowns: every finisher frame is a
//   strike (B1's alternating clinch knees x2 are one drawn knee
//   frame, one engine hit). No new engine kind was needed.
//   Pipeline (build_jae.py, EXTENSION RULE §2.12): ONE uniform scale
//   per sheet anchored to a reference upright pose at 360px; sheets
//   drawn on pure black as prompted (border median (0,0,0), so stage
//   A keys nothing — keying black would eat his black shorts/hair).
//   Idle robustH 355; 0 frames rescaled in stage D, 0 fit-scaled in
//   stage F, NO ext rects needed (min margin 33px at full body
//   scale). ELBOW SPLICES (splice_jae.py): the generator kept
//   drawing horizontal/downward elbows as punches and S1/S3 elbows
//   cocked backward; a dedicated folded-wing elbow sheet was spliced
//   into 01-1-2/3-4, 02-2-1/2-2, 03-3-3 and 02-4-3's uppercut elbow
//   into 03-1-2. Facing is RIGHT in every frame. The throw uses the
//   S2 open-arms tie pose (03-2-1) — flagged: needs a drawn throw
//   frame later, as with Daichi/Sora/Kenji/Min-jun/Hana/Tae/Soo-ah.
//   Wiring (main.js): chainAnim() and the trySpecial finisher branch
//   both key on the fighter — Jae needed his own cases in each
//   (eight_limbs / plum_clinch chains; clinch_flow / sok_exchange /
//   khao_bomb / clinch_turn finishers).
// v0.7.15 — SOO-AH JOINS AS A REAL FIGHTER + KNOCKDOWN FINISHER
// STRIKES + THE EXTENSION RULE. Her 5 sheets (assets/soo-ah/) load as
// real assets (65 sheets + 4 stages = 69). SOOAH_MOVES is her bible's
// game mapping (characters/soo-ah-choi.md): RUSHDOWN, HP 88, walk 215,
// dmg x0.85, jab 3f, Jeet Kune Do + one pair of nunchaku (lead hand
// holds it, rear empty hand punches/traps; kicks below the knee only).
// NO projectile anywhere: her ->+L is the S1 Intercept Rekka rush
// strikes (the grappler/brawler rule, MECHANICS.md §1.3). NO air dash,
// NO cross-up air kick (the bible grants neither). Slot mapping
// (MECHANICS.md §1.13):
//   uppercut slot (L)      -> S4 Rising Scoop (DP — a STRIKE in this
//                            engine; a rising nunchaku scoop, feet STAY
//                            PLANTED, AA invuln 1-10f vs AIRBORNE ONLY,
//                            -17 block, soft KD)
//   cyclone slot (<-+L)    -> S2 Stop-Hit (kind 'parry' — the Mei-Lin
//                            Chi Sao precedent: 8f startup, 12f catch
//                            window, high/mid only, never vs lows/
//                            throws/projectiles; success stuns the
//                            attacker 30f; deals NO damage)
//   slam slot (v+L)        -> S3 Chain Trap (a COMMAND GRAB, kind
//                            'throw' — 14f startup, dmg 10, reach 85,
//                            hard KD, 8f tech window, unblockable)
//   blast slots (->+L)     -> S1 Intercept Rekka RUSH STRIKES, light +
//                            heavy (NOT a projectile, NOT split)
//   A3/A4 are atlas-only, as with Sora/Akira/Kenji/Min-jun/Hana/Tae.
//   The A3 chain's knockdown-on-hit-3 is atlas-only too: the ↓+K sweep
//   is the real hard KD. Damage-0 chain/finisher openers (v0.7.7
//   non-hit rule): A2 hit 1 (pak sao) and A4 hit 1 (feint) are dmg 0 —
//   they connect, deal nothing, no stun, and the chain continues; B1
//   hits 1-2 (block, figure-eight transition), B2 hit 1 (dropped-guard
//   bait) and B4 hit 1 (pivot + feint) are dmg 0 in the atlas the same
//   way (the finisher path already skips 0-damage frames).
//   ENGINE FIX (v0.7.15) — PER-FRAME KNOCKDOWN FINISHER STRIKES: her
//   B2 hit 4 is a low sweep that "knocks them down as they
//   overextend" — a knockdown STRIKE, which the finisher path could
//   not express (only kind-'throw' frames knocked down). The atlas
//   now carries a per-frame `knockdowns` array parallel to `damage`,
//   same shape as `kinds` ('' = none, 'hard'/'soft' = knockdown);
//   buildAnims passes it through and the finisher strike branch sets
//   fm.knockdown from it, so the hit resolves through tryMeleeHit at
//   finisher strike reach — no grab range, no tech window. Only
//   Soo-ah's B2 carries knockdowns (['', '', '', 'hard']); every other
//   fighter's finishers are untouched (full regression proves it).
//   EXTENSION RULE (user, Dec 13 2026; FRAMEWORK.md §2.12): "the size
//   of the character should remain the same but the frame of the
//   sprite should be able to extend with the extension of arms or legs
//   without morphing the character." Atlas animation entries may carry
//   a per-frame `ext` array parallel to frames: ext[i] = {w, h, dx, dy}
//   (source rect size in sheet px, offset of its origin from the
//   nominal 512 cell origin; dx,dy <= 0 extending left/up) or null for
//   a plain 512 cell. buildAnims attaches ext to each built frame;
//   Fighter.render draws the extended rect at the same SCALE with the
//   pivot (256,478) mapped to the same screen point in both facings.
//   Atlases without ext draw exactly as before. VISUAL ONLY: reach,
//   hitboxes, damage and timing are unchanged. Her pipeline
//   (build_sooah.py) is the first built under the rule: ONE uniform
//   scale per sheet anchored to a reference upright pose at 360px
//   instead of the per-pose fit box that shrank wide strikes small
//   (01-1-2 robustH 247 vs idle 348 under fit-box; 353 vs 352 now),
//   stage F emits ext rects instead of fit-scaling down (three frames:
//   01-1-2 full nunchaku extension, 03-4-2/4-3 stick raised overhead),
//   and her blue-background sheets are keyed to black in stage A
//   before the proven black-background stages run. Mixed facing
//   (01/04/05 left, 02/03 mostly right) is recorded in the atlas
//   known_flaws, not mirrored — the Kage precedent. The throw uses the
//   S3 chain-reach pose (03-3-1) — flagged: needs a drawn throw frame
//   later, as with Daichi/Sora/Kenji/Min-jun/Hana/Tae.
//   Wiring (main.js): chainAnim() and the trySpecial finisher branch
//   both key on the fighter — Soo-ah needed her own cases in each
//   (straight_lead / pak_sao_trap chains; figure_eight_flow /
//   attack_by_drawing / chain_wrap / broken_rhythm finishers).
// v0.7.14 — TAE JOINS AS A REAL FIGHTER. His 5 sheets (assets/tae/)
// load as real assets (60 sheets + 4 stages = 64). TAE_MOVES is his
// bible's game mapping (characters/tae-kim.md): GRAPPLER, HP 115,
// walk 145 (the slowest in the Night Dogs by design), dmg x1.15,
// jab 6f, ssireum throws + boxing, weighted gloves that never leave
// his hands. NO projectile anywhere: his ->+L is the S1 Deulbaejigi
// command grab (the grappler/brawler rule, MECHANICS.md §1.3). The
// grappler archetype is reused (MECHANICS.md §9 — Yuki/Daichi's);
// no new archetype. Slot mapping (MECHANICS.md §1.12):
//   uppercut slot (L)      -> S4 Bull Uppercut (DP — a STRIKE in this
//                            engine; a REAL boxing uppercut, feet STAY
//                            PLANTED, AA invuln 1-10f vs AIRBORNE ONLY,
//                            -20 block, soft KD — the combo-arc rule's
//                            uppercut exception applies here)
//   cyclone slot (<-+L)    -> S2 Bull Guard (kind 'armour' — NEW, the
//                            Mei-Lin parry / Sora evade precedent: 8f
//                            startup, 12f active, 24f recovery, 0 dmg.
//                            During the window he WALKS forward at walk
//                            speed (145 px/s, the numeric 'advance'
//                            field, mirror of rush/retreat) and ONE
//                            high/mid melee hit is absorbed — no damage,
//                            no hitstun, 7px pushback — then the armour
//                            is spent (armourSpent, reset in startMove).
//                            Lows connect fully (he cannot block low
//                            while it is active); throws/projectiles
//                            resolve on their own paths. It is NOT a
//                            parry: no catch, no attacker stun, no
//                            cancel — the defender keeps walking)
//   slam slot (v+L)        -> S3 Andari Sweep (a LOW STRIKE, kind
//                            'special' — two quick leg hooks at ankle
//                            height, 13f startup, dmg 12, hard KD, -13
//                            block; NOT a command grab)
//   blast slots (->+L)     -> S1 Deulbaejigi COMMAND GRAB, BOTH slots
//                            the same single-form grab (14f startup,
//                            dmg 14, reach 85, hard KD, 8f tech window,
//                            unblockable — S1 has one form, so there is
//                            no light/heavy distinction; recorded
//                            plainly in MECHANICS.md §1.12)
//   A3/A4 are atlas-only, as with Sora/Akira/Kenji/Min-jun/Hana. The
//   A3 chain's knockdown-on-hit-3 is atlas-only too: the ↓+K sweep is
//   the real hard KD. Damage-0 chain/finisher openers (v0.7.7 non-hit
//   rule): A2 hit 1 (collar grip) is dmg 0 — it connects, deals
//   nothing, no stun, and the chain continues; B1 hits 1-2 (parry,
//   grip) and B4 hit 1 (pivot + grip) are dmg 0 in the atlas the same
//   way (the finisher path already skips 0-damage frames, the Kenji
//   B1 precedent). A2 hit 3 (baedjigi) is a REAL kind-'throw' chain
//   hit (Yuki A-string precedent — the player holds D between hits
//   to stay in the 85px grab range); A2 hit 4 (stomping forearm)
//   WHIFFS because the foe is already down (downed invulnerability,
//   the Yuki-B1 pattern), so A2 deals 22 HP, not 30. B1 hits 3-4,
//   B2 hit 4 and B3 hit 4 are REAL kind-'throw' finisher frames
//   (v0.7.6); only the first throw of a finisher ever connects —
//   B1 hit 4 whiffs (foe down after hit 3), so B1 deals 16 HP, not
//   32. B2/B3 hit-3 strike hitstun is tuned 20f -> 10f in the atlas
//   so the stun ends inside the hit-4 throw frame (the Yuki-B2
//   pattern). B4 is ALL STRIKES — its hit-3 baedjigi makes the
//   opponent "stagger sideways" per the bible, a stagger not a
//   knockdown, so it resolves as a 7-damage strike and the hit-4
//   hook connects. The overhead →+J uses the uppercut (A1 hit 4,
//   01-1-4), tagged high; the step kick →+K uses the jab stepping
//   in (B3 frame 1, 02-3-1), reach 125. The throw uses the S1
//   collar-grip pose (03-1-2) — flagged: needs a drawn throw frame
//   later, as with Daichi/Sora/Kenji/Min-jun/Hana.
//   Wiring (main.js): chainAnim() and the trySpecial finisher branch
//   both key on the fighter — Tae needed his own cases in each
//   (bull_rush / satba_grip chains; deulbaejigi_chain /
//   hook_hip_exchange / bull_charge / wrestlers_turn finishers).
// Pipeline notes landed with him (build_tae.py): the fit box is
// 360px (the Mei-Lin box — the 460px Daichi box would oversize him
// ~24%); BAND_PAD is 120px; is_fx excludes ALL near-white
// (R>200 & G>200 & B>200, Hana's rule — he has no FX in the sheets
// and nothing on his body is near-white); the vertical split cuts at
// the FIRST row starting a sustained dark run (Min-jun's rule).
// Post-F2 audit found ONE foreign fragment: a 37x5px sliver floating
// 2px above the raised glove in 02-3-3 (B3 hit 3) — F2's 5px rule
// kept it — fix_tae_fragments.py erased exactly those 146px.
// Sheet history: 01 FIXED (the v1 hook artifact in R1C3 replaced
// with a glove by targeted edit), 03 v2 and 04 v2 are keepers after
// v1 rejections (bare feet/open jacket/ground lines; landscape
// stagger). See the atlas known_flaws for the reads.
// v0.7.13 — HANA JOINS AS A REAL FIGHTER. Her 5 sheets (assets/hana/)
// load as real assets (55 sheets + 4 stages = 59). HANA_MOVES is her
// bible's game mapping (characters/hana-lee.md): MIX-UP, HP 92,
// walk 190, dmg x0.90, jab 4f class, joint locks and parries into a
// command grab, high/low + strike/throw gates. NO projectile anywhere:
// her ->+L is the advancing Dan Do Rekka (12f light / 14f heavy, rush
// strikes, soft KD — the grappler/brawler rule, MECHANICS.md §1.3).
// The Mix-up archetype is NEW (MECHANICS.md §9): the bible proposes
// HP 92, walk 190, dmg x0.90, jab 4f, and main.js gains a matching
// ARCHETYPES.mixup entry — it changes no existing fighter. Slot mapping
// (MECHANICS.md §1.11):
//   uppercut slot (L)      -> S4 Low Heel Spin (DP — a STRIKE in this
//                            engine; a rising low spin, feet STAY
//                            PLANTED, AA invuln 1-10f vs AIRBORNE ONLY,
//                            -20 block, soft KD)
//   cyclone slot (<-+L)    -> S2 Won Parry (kind 'parry' — the Mei-Lin
//                            Chi Sao precedent: 8f startup, 12f catch
//                            window, high/mid only, never vs lows/
//                            throws/projectiles; success stuns the
//                            attacker 30f; deals NO damage)
//   slam slot (v+L)        -> S3 Viper Lock (a COMMAND GRAB, kind
//                            'throw' — 14f startup, dmg 12, reach 85,
//                            hard KD, 8f tech window, unblockable)
//   blast slots (->+L)     -> S1 Dan Do Rekka RUSH STRIKES, light +
//                            heavy (NOT a projectile, NOT split)
//   A3/A4 are atlas-only, as with Sora/Akira/Kenji/Min-jun. The A3
//   chain's knockdown-on-hit-3 is atlas-only too: the ↓+K sweep is the
//   real hard KD. Damage-0 chain/finisher openers (v0.7.7 non-hit
//   rule): A2 hit 1 (circular parry deflect), B1 hit 1 (parry), B2
//   hits 1-2 (parries high/low), B4 hit 1 (pivot + parry) are all
//   dmg 0 — they connect, deal nothing, no stun, and the chain
//   continues (the finisher path already skips 0-damage frames, the
//   Kenji B1 precedent). The S3 grab dmg 12 is a judgment call — her
//   command grab is her damage engine, between Mei-Lin's 10 and
//   Yuki's 14 (see MECHANICS.md §1.11). The overhead →+J uses the
//   diagonal cut (A1 hit 4, 01-1-4), tagged high; the step kick →+K
//   uses the thrust half-step (A1 hit 1, 01-1-1), reach 130.
//   Wiring (main.js): chainAnim() and the trySpecial finisher branch
//   both key on the fighter — Hana needed her own cases in each
//   (viper_bite / kul_nut_key chains; won_circle / hwa_blend /
//   twin_fang / yu_flow_turn finishers). All four B finishers are ALL
//   STRIKES (no kinds arrays in the atlas) — the finisher path's
//   per-frame kinds only matter for Yuki's throws.
// Pipeline notes landed with her (build_hana.py): the fit box is
// 360px; BAND_PAD is 120px; is_fx excludes ALL near-white
// (R>200 & G>200 & B>200) — her S1 slash arcs are NEUTRAL white
// (median 253,253,253), so Min-jun's green-tinted-only exclusion
// would not have caught them; the thin silver knife blades are
// excluded the same way, harmlessly. Post-F2 audit found the
// dash-forward row drawn overlapping (the left figure's outstretched
// knife crosses the right figure's hand), so the h-split cut through
// R4C1's and R4C3's hands — fix_hana_fragments.py surgically moved
// each hand+blade back onto its own arm stub (scale-corrected:
// R4C1 1.41x, R4C3 1.04x), erased the foreign hand from the donor,
// and inpainted the donor's vertical knife where the blade had
// crossed it; it also erased two sheet-01 foreign fragments (a dark
// dome at the ground in 01-3-3, a boot-sole bar above the head in
// 01-4-3). The restored dash frames are 434px wide in the 512 cell
// (2px right margin) — a FRAME FIT RULE exception, recorded in the
// atlas known_flaws.
// v0.7.13 also adds the FIGHT LOG (user's design, Dec 5 2026): a
// structured, frame-numbered event log on the FightScene
// (window.__FG.fightLog, JSON-serializable, capped at the last 2000
// events). It records animation starts/ends (anim name, fighter,
// frame index), hit connects (attacker, move, kind, damage, defender
// HP before/after, hitstun, combo), blocks (chip, blockstun), whiffs,
// dmg-0 non-hits, techs (positions before/after the push-apart),
// parry catches, evades, throw/grab connects, knockdowns + wake-ups,
// dashes, jumps, air dashes, walk direction changes, per-loop frame
// timing (frames, elapsed, min/avg/max delta, hitches over 33ms — a
// summary entry at each round end), and round end / KO / match end
// markers, plus running damage totals per fighter. It is
// OBSERVATION ONLY: it reads state and appends to an array, it never
// writes game state — no timing, damage, reach or outcome changes.
// The verify scripts assert from it instead of polling short-lived
// state (Mei-Lin A2, Yuki B2 tech, Yuki B4 finisher frames, Daichi
// B2 tech — the v0.7.13 regression flakes were all probes missing
// short-lived moments while the game behaved correctly). The results
// screen shows a readable "Fight Log" section (scrollable, plain
// words) so the user can see what happened too; nothing shows during
// play, the HUD stays clean. See MECHANICS.md §14.
// v0.7.12 — MIN-JUN JOINS AS A REAL FIGHTER. His 5 sheets (assets/min-jun/)
// load as real assets (50 sheets + 4 stages = 54). MINJUN_MOVES is his
// bible's game mapping (characters/min-jun-park.md): rushdown, HP 88,
// walk 215, dmg x0.85, jab 3f class, bandal kicks fast/safe, spins slow
// start-up (12-16f) with big damage/recovery. NO projectile anywhere:
// his ->+L is the advancing Hunting Hawk double kick (12f light / 14f
// heavy, rush strikes, soft KD — the grappler/brawler rule, MECHANICS.md
// §1.3). Slot mapping (MECHANICS.md §1.10):
//   uppercut slot (L)      -> S2 Sky Rocket (DP — a STRIKE in this
//                            engine; a rising knee-to-kick, NOT a dragon
//                            punch; feet STAY PLANTED, AA invuln 1-12f vs
//                            AIRBORNE ONLY, -20 block, soft KD)
//   cyclone slot (<-+L)    -> S1 Dwi Huryeo Chagi (a STRIKE, kind
//                            'special' — a spinning hook kick at head
//                            height, the bible's justified high-kick
//                            exception; 14f startup, -13 block, big
//                            recovery — NOT a parry, NOT an evade, NOT a
//                            grab; no new engine kind needed)
//   slam slot (v+L)        -> S3 Tornado Sweep (a LOW STRIKE, kind
//                            'special' — a spinning low sweep, grounded,
//                            HARD KD; NOT a command grab, NOT a slam;
//                            no new engine kind needed)
//   blast slots (->+L)     -> S4 Hunting Hawk RUSH STRIKES, light +
//                            heavy (NOT a projectile, NOT split)
//   A3/A4 are atlas-only, as with Sora/Akira/Kenji. The A3 chain's
//   knockdown-on-hit-3 is atlas-only too: kick4 has no KD for Min-jun,
//   the ↓+K sweep is the real hard KD (see MECHANICS.md §1.10). B4
//   hit 1 (chamber feint) is dmg 0 — the v0.7.7 non-hit rule: it
//   connects, deals nothing, no stun, and the chain continues (the
//   finisher path already skips 0-damage frames, the Kenji B1
//   precedent). The overhead →+J does NOT use the head kick
//   (01-4-4) — the bible bans high kicks as normals, so it uses
//   01-2-2 (ap chagi, body height, tagged high).
//   Wiring (main.js): chainAnim() and the trySpecial finisher branch
//   both key on the fighter — Min-jun needed his own cases in each
//   (bandal_barrage / mireo_push chains; machine_gun / switch_step /
//   back_kick / chamber_feint finishers). All four B finishers are ALL
//   STRIKES (no kinds arrays in the atlas) — the finisher path's
//   per-frame kinds only matter for Yuki's throws.
// Pipeline notes landed with him (build_minjun.py): the fit box is
// 360px (Mei-Lin/Akira/Yuki/Sora/Kenji box); BAND_PAD is 120px; is_fx
// excludes green-tinted near-white ONLY (R>200 & G>200 & B>200 &
// G-R>15) — the white sneakers are neutral near-white, the jacket
// green is R<120, the hair blond is B<200, so neither is near-white.
// Sheet 04 v2 is the keeper (1408x1760 portrait) — v1 drew kicks
// into the block/hurt/jump rows (back-turned idle); v3 fixed the
// dash-forward run but broke the crouch block, hurt frame and jump
// apex. Sheet 05 v2 is the keeper (2736x912) — v1 faced left,
// opposite the idle. Post-F2 audit found THREE severed figures
// (01-3-2, 02-3-2, 04-4-4 — leaning-back figures taller than their
// row band, sliced at the row boundary) rebuilt from source with
// no-close components, the 01-4-4 kicking foot stitched back at its
// own scale, and 11 foreign fragments erased by rect/color mask
// (fused to the main component by the solidify/blur, so F2 kept
// them) plus the neighbour head's blond hair / dark outline / hand
// below the standing foot (warm exclusion + remnant mask); see
// fix_minjun_fragments.py. Two pipeline-behavior fixes landed in
// the fix script: solidify's blanket alpha rule (it forced alpha 255
// on neighbour pixels inside a loose crop) and the RULE 2 centroid
// guard (a near component is included only if its centroid y is
// inside the piece's y-range).
// v0.7.11 — KENJI JOINS AS A REAL FIGHTER. His 5 sheets (assets/kenji/)
// load as real assets (45 sheets + 4 stages = 49). KENJI_MOVES is his
// bible's game mapping (characters/kenji-watanabe.md): zoner, HP 90,
// walk 165, dmg x0.90, chain strikes +2 hit / -2 block, dash forward
// the shortest in the game (one short step) and dash back the longest
// (one long gliding step). NO projectile anywhere: his ->+L is the
// advancing Nine Sections rekka (12f light / 14f heavy, rush strikes,
// soft KD — the grappler/brawler rule, MECHANICS.md §1.3). Slot mapping
// (MECHANICS.md §1.9):
//   uppercut slot (L)      -> S4 Rising Dart (DP — a STRIKE in this
//                            engine; a rising dart strike, NOT a dragon
//                            punch; deep knee dip, chain circling low,
//                            feet STAY PLANTED, AA invuln 1-12f vs
//                            AIRBORNE ONLY, -20 block, soft KD)
//   cyclone slot (<-+L)    -> S2 Coil Guard PARRY (kind 'parry', the
//                            Mei-Lin v0.7.2 kind, reused — no engine
//                            change: tryMeleeHit already resolves a
//                            parry defender generically)
//   slam slot (v+L)        -> S3 Long Drag COMMAND GRAB (kind 'throw';
//                            14f startup, 200px reach — the longest
//                            grab in the game, the chain's reach not
//                            arm's length; 10 damage, SOFT knockdown:
//                            the drag does not slam them)
//   blast slots (->+L)     -> S1 Nine Sections rekka RUSH STRIKES,
//                            light + heavy (NOT a projectile, NOT split)
//   A3/A4 are atlas-only, as with Sora/Akira. The A3 chain's
//   knockdown-on-hit-3 is atlas-only too: kick4 has no KD for Kenji,
//   the ↓+K sweep is the real hard KD (see MECHANICS.md §1.9). A2
//   hit 1 (wrap arm) is dmg 0 — the v0.7.7 non-hit rule: it connects,
//   deals nothing, no stun, and the chain continues.
//   Wiring (main.js): chainAnim() and the trySpecial finisher branch
//   both key on the fighter — Kenji needed his own cases in each
//   (long_line / wrap_pull chains; meteor_circle / chain_exchange /
//   long_pull / coat_turn finishers). All four B finishers are ALL
//   STRIKES (no kinds arrays in the atlas) — the finisher path's
//   per-frame kinds only matter for Yuki's throws.
//   ENGINE FIX (v0.7.11): tryThrowHit hard-coded KNOCKDOWN_HARD_F for
//   every throw, so S3's bible SOFT knockdown was unreachable. It now
//   reads move.knockdown ('soft' -> KNOCKDOWN_SOFT_F, else hard) and
//   grants the same quick-rise (-8f on hold-up) the melee path already
//   gave soft KDs. Every existing throw declares knockdown 'hard'
//   (Mei-Lin/Yuki/Daichi/Sora slams, Ember/Kage/archetype throws,
//   Yuki chain throws, finisher throw frames hard-code 'hard' in
//   their local tm object), so no existing throw changes behaviour —
//   only Kenji's S3 lands soft. See MECHANICS.md §1.9.
// Pipeline notes landed with him (build_kenji.py): the fit box is
// 360px (Mei-Lin/Akira/Yuki/Sora box); BAND_PAD is 120px; is_fx
// excludes near-white (silver chain links / white dart flashes never
// inflate the body measurement). Sheet 04 v3 is the tall portrait
// sheet (992x2480, 5 rows) — v1/v2 drew only 4 rows (dash-back row
// missing, dash-forward as a run). Two split-rule fixes, Kenji-only:
// the vertical split cuts at the FIRST row that STARTS a sustained
// dark run (next 8 rows all dark) so the row-3 figures' feet survive
// the 960 boundary, and the sheet-04 row-5 blob splits at a hard-coded
// x=555 (the gap between C2's outstretched arm and C3's torso) after
// both the nominal and middle-third cuts severed a head. Post-F2
// audit found the 01 row-3 severed legs (the y~786 split cut the
// row-2 figures' lower legs, which dangled into row 3 touching the
// row-3 heads by a pixel) — erased by rectangle, heads spared; the
// 04-5-2 dash-back frame was REBUILT from source (a split piece had
// caught half of C1's head), 04-5-3 rescaled back to full height, and
// the S4 overhead chains were pasted above the raised hands (the
// split had severed them at y~920); see fix_kenji_fragments.py.
// Flat ground, no platforms, no stocks. Best of 3 rounds, 99s timer.
// Built on Pocket 1.0.0 + the game-shipped VDom, same patterns as RANGER CLASH.
(function () {
  'use strict';
  const { Game, Scene, Entity, Texture, Button } = Pocket;
  const { h, Root } = VDom;
  const VW = 960, VH = 540, ROUND_TIME = 99, SCALE = 0.46;
  const CELL = 512, PIVOT_X = 256, PIVOT_Y = 478;
  // v0.4 COMBO RULE — the chain window, in milliseconds. One press plays
  // ONE hit of a punch/kick string; press again inside this window to
  // chain the next hit, wait past it and the chain drops to hit 1.
  const COMBO_WINDOW_MS = 300;
  const COMBO_QUEUE_MAX = 3;
  // v0.7 MECHANICS — all timings in FRAMES (1f = 1/60s; the Pocket loop is
  // a fixed 60Hz step, so one Fighter.update() call is exactly one frame).
  const INPUT_BUFFER_F = 6;    // input buffer window (research: 5-6f sweet spot)
  const PREJUMP_F = 4;         // pre-jump: grounded, throwable, cannot act
  const LAND_F = 2;            // landing recovery after a jump
  const WAKE_INVULN_F = 3;     // invulnerable while standing up (2-4f standard)
  const THROW_TECH_F = 8;      // throw tech window (7-10f standard)
  const THROW_INVULN_F = 5;    // throw-invulnerable after blockstun / wake-up
  const KNOCKDOWN_SOFT_F = 40; // soft knockdown (quick-risable, -8f by holding up)
  const KNOCKDOWN_HARD_F = 52; // hard knockdown (cannot be quick-risen)
  const DELAYED_WAKE_F = 10;   // ONE delayed wake-up timing: hold down on knockdown
  const DASH_F = 11;           // dash total frames; cancellable into block/attack at 8f
  const DASH_CANCEL_F = 8;
  const HITSTOP = { light: 8, medium: 10, heavy: 14, special: 12 }; // frames, scales with strength

  /* ------------------------------------------------------------ gamepad */
  // v0.7.1 — XBOX CONTROLLER SUPPORT (Gamepad API, standard mapping).
  // The pad feeds the SAME p.input fields as keyboard/touch — there is
  // NO second input path. Directions are HELD states (like key());
  // action buttons are ONE-FRAME pressed edges (like keyPressed()),
  // computed here from the previous frame's button states. Fighter
  // .update() edge-detects again on top, so a held button can never
  // repeat a punch. Poll ONCE per frame (FightScene.update / MenuScene
  // .update call Pad.poll() at the top) and cache the result — polling
  // twice would eat an edge, and readPlayerInput() can run twice in one
  // frame (hitstop path + fight path, though only one runs).
  // Player 1 only — this game is 1P vs CPU; there is NO local 2-player
  // versus (FRAMEWORK.md §6.2). The first non-null gamepad is P1.
  const PAD_DEADZONE = 0.30; // left-stick deadzone (stick ignored inside it)
  const PAD_BUTTONS = { A: 0, B: 1, X: 2, Y: 3, LB: 4, RB: 5, LT: 6, RT: 7, BACK: 8, START: 9, UP: 12, DOWN: 13, LEFT: 14, RIGHT: 15 };
  const Pad = {
    connected: false, id: '', prev: [],
    held: { left: false, right: false, down: false, up: false, block: false },
    pressed: { punch: false, kick: false, special: false, dash: false, throw: false, start: false },
    pad() {
      if (typeof navigator === 'undefined' || !navigator.getGamepads) return null;
      const gps = navigator.getGamepads();
      for (let i = 0; i < gps.length; i++) if (gps[i] && gps[i].connected) return gps[i];
      return null;
    },
    shortId() {
      const id = this.id || 'Gamepad';
      const cut = id.indexOf(' (');
      return (cut > 0 ? id.slice(0, cut) : id).slice(0, 40);
    },
    // Poll once per frame. Returns true when the connection state changed
    // (connected / disconnected / different pad) so scenes can re-sync
    // their status line. Transition detection lives HERE, not only in the
    // gamepadconnected event — a missed event still shows up next frame.
    poll() {
      const g = this.pad();
      const wasConnected = this.connected, wasId = this.id;
      this.connected = !!g;
      this.id = g ? (g.id || 'Gamepad') : '';
      const b = g ? g.buttons : [];
      const isDown = (i) => !!(b[i] && b[i].pressed);
      const val = (i) => (b[i] ? (b[i].value || 0) : 0);
      const edge = (i) => isDown(i) && !this.prev[i];
      // Directions: D-pad WINS over the left stick when both are held.
      const dUp = isDown(PAD_BUTTONS.UP), dDown = isDown(PAD_BUTTONS.DOWN),
        dLeft = isDown(PAD_BUTTONS.LEFT), dRight = isDown(PAD_BUTTONS.RIGHT);
      const ax = g && g.axes ? g.axes : [0, 0];
      const sLeft = ax[0] < -PAD_DEADZONE, sRight = ax[0] > PAD_DEADZONE,
        sUp = ax[1] < -PAD_DEADZONE, sDown = ax[1] > PAD_DEADZONE;
      const dpadX = dLeft || dRight, dpadY = dUp || dDown;
      this.held.left = dLeft || (!dpadX && sLeft);
      this.held.right = dRight || (!dpadX && sRight);
      this.held.down = dDown || (!dpadY && sDown);
      // Up is held (D-pad / stick) OR the A button held — exactly like
      // keyboard W (held key()) OR'd with the JMP button pulse.
      this.held.up = dUp || (!dpadY && sUp) || isDown(PAD_BUTTONS.A);
      // LT is an analog trigger: pressed past ~35% travel counts as held.
      this.held.block = val(PAD_BUTTONS.LT) > 0.35;
      this.pressed.punch = edge(PAD_BUTTONS.X);   // X = punch (same as J)
      this.pressed.kick = edge(PAD_BUTTONS.Y);    // Y = kick (same as K)
      this.pressed.special = edge(PAD_BUTTONS.RB); // RB = special (same as L)
      this.pressed.dash = edge(PAD_BUTTONS.LB);   // LB = dash (same as Shift)
      this.pressed.throw = edge(PAD_BUTTONS.B);   // B = throw (same as J+K / T)
      this.pressed.start = edge(PAD_BUTTONS.START); // Start = pause (same as P / Esc)
      // Back/View (8) and RT (7) are deliberately UNMAPPED — see
      // MECHAINCS.md §13. Right stick is unused.
      this.prev = b.map((btn) => !!btn.pressed);
      return this.connected !== wasConnected || this.id !== wasId;
    },
  };
  // Test hook (headless verification reads Pad, never the UI).
  window.FG_PAD = Pad;
  // Belt-and-braces: the browser also fires connect/disconnect events.
  // Re-poll and re-sync the current scene's status line right away.
  window.addEventListener('gamepadconnected', () => { Pad.poll(); if (window.__FG && window.__FG.sync) window.__FG.sync(); });
  window.addEventListener('gamepaddisconnected', () => { Pad.poll(); if (window.__FG && window.__FG.sync) window.__FG.sync(); });

  /* ------------------------------------------------------------ factions */
  const FACTIONS = [
    { key: 'lotus', name: 'CRIMSON LOTUS TRIAD', sub: 'Hong Kong triad — docks and markets', color: '#ff5a3c', accent: '#f9d733' },
    { key: 'kurogane', name: 'KUROGANE-KAI', sub: 'Tokyo yakuza — towers and money', color: '#c0c0c0', accent: '#8a8f98' },
    { key: 'dogs', name: 'NIGHT DOGS', sub: 'Seoul street gang — clubs and streets', color: '#39ff6a', accent: '#111111' },
    { key: 'soryu', name: 'SORYU CORPORATION', sub: 'Company private army — owns the grid', color: '#e8f0ff', accent: '#4a90ff' },
    { key: 'baekdu', name: 'BAEKDU GROUP', sub: 'Rival chaebol — wants the grid', color: '#f9d733', accent: '#111111' },
    { key: 'scu', name: 'SPECIAL COMBAT UNIT', sub: 'Metropolitan police — everyone\'s enemy', color: '#4a6cff', accent: '#1a2a5e' },
  ];

  /* ------------------------------------------------------------ archetypes */
  // Archetype stats (MECHAINCS.md §9). Tune HP / walk / recovery before
  // damage — never buff both sides' damage. jab = fastest normal startup.
  const ARCHETYPES = {
    shoto:    { hp: 100, walk: 175, dmgMul: 1.00, jab: 4, kick: 7, sweep: 10, oh: 22, dp: 5, blast: 'proj', airDash: false, crossup: false, throwDmg: 8,  throwRange: 70 },
    rushdown: { hp: 88,  walk: 215, dmgMul: 0.85, jab: 3, kick: 6, sweep: 9,  oh: 20, dp: 6, blast: 'proj', airDash: false, crossup: true,  throwDmg: 8,  throwRange: 70 },
    zoner:    { hp: 90,  walk: 165, dmgMul: 0.90, jab: 5, kick: 8, sweep: 11, oh: 24, dp: 7, blast: 'proj', airDash: false, crossup: false, throwDmg: 8,  throwRange: 70 },
    grappler: { hp: 115, walk: 145, dmgMul: 1.15, jab: 6, kick: 9, sweep: 12, oh: 26, dp: 8, blast: 'rush', airDash: false, crossup: false, throwDmg: 14, throwRange: 85 },
    brawler:  { hp: 105, walk: 170, dmgMul: 1.05, jab: 5, kick: 8, sweep: 11, oh: 22, dp: 6, blast: 'rush', airDash: false, crossup: false, throwDmg: 10, throwRange: 75 },
    assassin: { hp: 85,  walk: 220, dmgMul: 0.85, jab: 3, kick: 6, sweep: 9,  oh: 20, dp: 6, blast: 'proj', airDash: true,  crossup: true,  throwDmg: 8,  throwRange: 70 },
    setplay:  { hp: 95,  walk: 180, dmgMul: 0.95, jab: 4, kick: 7, sweep: 10, oh: 22, dp: 6, blast: 'proj', airDash: false, crossup: false, throwDmg: 8,  throwRange: 70 },
    mixup:    { hp: 92,  walk: 190, dmgMul: 0.90, jab: 4, kick: 7, sweep: 10, oh: 22, dp: 6, blast: 'rush', airDash: false, crossup: false, throwDmg: 12, throwRange: 85 },
    tank:     { hp: 120, walk: 140, dmgMul: 1.10, jab: 6, kick: 9, sweep: 12, oh: 26, dp: 8, blast: 'rush', airDash: false, crossup: false, throwDmg: 12, throwRange: 80 },
    balanced: { hp: 100, walk: 180, dmgMul: 1.00, jab: 4, kick: 7, sweep: 10, oh: 22, dp: 6, blast: 'proj', airDash: false, crossup: false, throwDmg: 8,  throwRange: 70 },
  };

  /* ------------------------------------------------------------ roster */
  // ROSTER.md is the source of truth — this table mirrors it. Working
  // names only; the user names things himself. Ember, Kage, Mei-Lin,
  // Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae,
  // Soo-ah, Jae, Eun, Dong-hyuk, Rei, Kazuo and Mika are 'real' (existing sprite
  // sheets); the other 23 are TEMPORARY
  // canvas-drawn stand-ins matched to their style / weapon / colours /
  // silhouette — the select screen says so plainly, and real sheets are
  // drawn one fighter at a time later. Do NOT present stand-ins as
  // finished art.
  // blast: 'proj' = projectile special, 'rush' = advancing strike.
  // weapon drives the stand-in drawing (see drawStandin).
  const ROSTER = [
    // 1. CRIMSON LOTUS TRIAD
    { key: 'ember', name: 'EMBER', nick: '', faction: 0, style: 'Boxing / street brawler', weapon: 'fire fists', archetype: 'shoto', color: '#ff5a3c', accent: '#ffb03c', build: 'normal', sprite: 'real', dir: 'assets/ember/', atlas: window.EMBER_ATLAS, desc: 'Heavy, close-up. Fire fists, big damage up close.' },
    { key: 'mei-lin', name: 'MEI-LIN', nick: '"Lotus" Chen', faction: 0, style: 'Wing Chun', weapon: 'butterfly knives', archetype: 'rushdown', color: '#ff5a3c', accent: '#f9d733', build: 'slim', sprite: 'real', dir: 'assets/meilin/', atlas: window.MEILIN_ATLAS, desc: 'Red qipao, gold sash, hair pinned up. Fast hands, faster knives.' },
    { key: 'bao', name: 'BAO', nick: '"Ox" Huang', faction: 0, style: 'Shaolin iron body', weapon: 'weighted gloves', archetype: 'tank', color: '#d4a017', accent: '#8b5a00', build: 'huge', sprite: 'standin', desc: 'Huge, open tank top, prayer beads, shaved head. Iron body.' },
    { key: 'jin-wei', name: 'JIN', nick: '"Ghost" Wei', faction: 0, style: 'Drunken Fist', weapon: 'wine gourd and chain', archetype: 'setplay', color: '#b5651d', accent: '#f9d733', build: 'normal', sprite: 'standin', desc: 'Loose stained robes, always swaying. You never know where he is.' },
    { key: 'xiao', name: 'XIAO', nick: '"Needle" Feng', faction: 0, style: 'Praying Mantis kung fu', weapon: 'twin daggers', archetype: 'rushdown', color: '#2b2b33', accent: '#c0c0c0', build: 'slim', sprite: 'standin', desc: 'Slim black suit, mantis stance, sharp collar. Strikes from nowhere.' },
    { key: 'lao', name: 'LAO', nick: '"Dragon" Zhang', faction: 0, style: 'Tai Chi / Baguazhang', weapon: 'war fans', archetype: 'setplay', color: '#7a5c2e', accent: '#f9d733', build: 'normal', sprite: 'standin', desc: 'Long embroidered coat, grey beard, slow hands that are never slow.' },
    { key: 'hui', name: 'HUI', nick: '"Sister" Lan', faction: 0, style: 'Sanda', weapon: 'bat wrapped in barbed wire', archetype: 'brawler', color: '#c0392b', accent: '#111111', build: 'normal', sprite: 'standin', desc: 'Leather jacket, red bandana, boots. The bat does the talking.' },
    // 2. KUROGANE-KAI
    { key: 'kage', name: 'KAGE', nick: '', faction: 1, style: 'Ninjutsu', weapon: 'katana', archetype: 'assassin', color: '#b06bff', accent: '#e0a7ff', build: 'slim', sprite: 'real', dir: 'assets/kage/', atlas: window.KAGE_ATLAS, desc: 'Fast, long-range. Katana reach, shuriken from afar.' },
    { key: 'renji', name: 'RENJI', nick: '"Blade" Mori', faction: 1, style: 'Kendo / Iaido', weapon: 'laser sword', archetype: 'shoto', color: '#111111', accent: '#00e5ff', build: 'normal', sprite: 'real', dir: 'assets/renji/', atlas: window.RENJI_ATLAS, desc: 'Tailored black suit, katana at the hip, slicked hair. One cut, done.' },
    { key: 'akira', name: 'AKIRA', nick: '"Fist" Sato', faction: 1, style: 'Karate', weapon: 'bare fists and MMA gloves', archetype: 'brawler', color: '#f5f5f5', accent: '#c0392b', build: 'normal', sprite: 'real', dir: 'assets/akira/', atlas: window.AKIRA_ATLAS, desc: 'Open gi top, full-back irezumi. Fists like hammers.' },
    { key: 'yuki', name: 'YUKI', nick: '"Snow" Tanaka', faction: 1, style: 'Aikido / Judo', weapon: 'tonfa', archetype: 'grappler', color: '#ffffff', accent: '#4a6cff', build: 'normal', sprite: 'real', dir: 'assets/yuki/', atlas: window.YUKI_ATLAS, desc: 'White kimono over dark hakama, calm. Throws everything.' },
    { key: 'daichi', name: 'DAICHI', nick: '"Boar" Ito', faction: 1, style: 'Sumo / Judo', weapon: 'bare hands', archetype: 'tank', color: '#8b4513', accent: '#f9d733', build: 'huge', sprite: 'real', dir: 'assets/daichi/', atlas: window.DAICHI_ATLAS, desc: 'Massive, street clothes stretched tight, topknot. A wall that walks.' },
    { key: 'sora', name: 'SORA', nick: '"Raven" Hayashi', faction: 1, style: 'Ninjutsu', weapon: 'kunai and smoke', archetype: 'rushdown', color: '#5a4a6a', accent: '#b06bff', build: 'slim', sprite: 'real', dir: 'assets/sora/', atlas: window.SORA_ATLAS, desc: 'Hooded, crow-feather trim, purple-grey. Gone before you blink.' },
    { key: 'kenji', name: 'KENJI', nick: '"Wire" Watanabe', faction: 1, style: 'Chain whip / rope dart', weapon: 'chain whip', archetype: 'zoner', color: '#222222', accent: '#f9d733', build: 'normal', sprite: 'real', dir: 'assets/kenji/', atlas: window.KENJI_ATLAS, desc: 'Long coat, sunglasses at night, cigarette never lit. Range is his.' },
    // 3. NIGHT DOGS
    { key: 'min-jun', name: 'MIN-JUN', nick: '"Wolf" Park', faction: 2, style: 'Taekwondo', weapon: 'spinning kicks', archetype: 'rushdown', color: '#39ff6a', accent: '#111111', build: 'normal', sprite: 'real', dir: 'assets/min-jun/', atlas: window.MINJUN_ATLAS, desc: 'Tracksuit and sneakers, bleached hair. Kicks from everywhere.' },
    { key: 'hana', name: 'HANA', nick: '"Viper" Lee', faction: 2, style: 'Hapkido', weapon: 'knives', archetype: 'mixup', color: '#2ecc71', accent: '#111111', build: 'slim', sprite: 'real', dir: 'assets/hana/', atlas: window.HANA_ATLAS, desc: 'Crop top and cargo pants, joint locks, snake tattoo. Bends you wrong.' },
    { key: 'tae', name: 'TAE', nick: '"Bull" Kim', faction: 2, style: 'Ssireum / boxing', weapon: 'weighted gloves', archetype: 'grappler', color: '#27ae60', accent: '#f9d733', build: 'wide', sprite: 'real', dir: 'assets/tae/', atlas: window.TAE_ATLAS, desc: 'Bomber jacket, thick neck, buzz cut. Picks you up and puts you down.' },
    { key: 'soo-ah', name: 'SOO-AH', nick: '"Mute" Choi', faction: 2, style: 'Jeet Kune Do', weapon: 'nunchaku', archetype: 'rushdown', color: '#111111', accent: '#39ff6a', build: 'slim', sprite: 'real', dir: 'assets/soo-ah/', atlas: window.SOOAH_ATLAS, desc: 'Hoodie up, quiet, fast hands. You hear the nunchaku too late.' },
    { key: 'jae', name: 'JAE', nick: '"Shadow" Shin', faction: 2, style: 'Muay Thai', weapon: 'elbows and knees', archetype: 'brawler', color: '#e67e22', accent: '#111111', build: 'normal', sprite: 'real', dir: 'assets/jae/', atlas: window.JAE_ATLAS, desc: 'Bare chest, sak yant tattoos, shorts. Eight limbs, all of them hurt.' },
    { key: 'eun', name: 'EUN', nick: '"Spider" Jung', faction: 2, style: 'Silat', weapon: 'kerambit knives', archetype: 'assassin', color: '#111111', accent: '#39ff6a', build: 'slim', sprite: 'real', dir: 'assets/eun/', atlas: window.EUN_ATLAS, desc: 'Dark streetwear, hood, low crouching stance. Strikes from the floor.' },
    { key: 'dong-hyuk', name: 'DONG-HYUK', nick: '"Preacher" Bae', faction: 2, style: 'Street boxing', weapon: 'bat wrapped in barbed wire', archetype: 'brawler', color: '#1a1a1a', accent: '#f9d733', build: 'normal', sprite: 'real', dir: 'assets/dong-hyuk/', atlas: window.DONGHYUK_ATLAS, desc: 'Long coat, prayer beads, calm voice. Forgives you after the bat.' },
    // 4. SORYU CORPORATION
    { key: 'rei', name: 'REI', nick: '"Unit-7" Amamiya', faction: 3, style: 'Kenjutsu / Iaido', weapon: 'laser sword', archetype: 'shoto', color: '#ffffff', accent: '#00e5ff', build: 'normal', sprite: 'real', dir: 'assets/rei/', atlas: window.REI_ATLAS, desc: 'White armour suit, glowing seams, no expression. Built to win.' },
    { key: 'kazuo', name: 'KAZUO', nick: '"Director" Soryu', faction: 3, style: 'Karate and pistol', weapon: 'pistol', archetype: 'zoner', color: '#1e3a6e', accent: '#4a90ff', build: 'normal', sprite: 'real', dir: 'assets/kazuo/', atlas: window.KAZUO_ATLAS, desc: 'Tailored suit, tie loose, pistol holstered at the hip. The boss fights.' },
    { key: 'mika', name: 'MIKA', nick: '"Circuit" Ito', faction: 3, style: 'Boxing / electric gloves', weapon: 'electric gloves', archetype: 'rushdown', color: '#4a90ff', accent: '#f9d733', build: 'slim', sprite: 'real', dir: 'assets/mika/', atlas: window.MIKA_ATLAS, desc: 'Bodysuit with cables, shaved side of the head, sparks on her fists. Get inside, stay glued.' },
    { key: 'takeshi', name: 'TAKESHI', nick: '"Wall" Ono', faction: 3, style: 'Ex-military', weapon: 'riot baton and staff', archetype: 'grappler', color: '#2c3e50', accent: '#95a5a6', build: 'huge', sprite: 'real', dir: 'assets/takeshi/', atlas: window.TAKESHI_ATLAS, desc: 'Heavy armour vest, buzz cut, stands still. Good luck moving him.' },
    { key: 'aiko', name: 'AIKO', nick: '"Null" Sato', faction: 3, style: 'Knives and EMP', weapon: 'knives and EMP', archetype: 'setplay', color: '#111111', accent: '#00e5ff', build: 'slim', sprite: 'standin', desc: 'Sleek black techwear, visor, quiet. Kills the lights, then you.' },
    { key: 'hiro', name: 'HIRO', nick: '"Scope" Tanaka', faction: 3, style: 'Pistol specialist', weapon: 'scoped sidearm', archetype: 'zoner', color: '#2c3e50', accent: '#c0c0c0', build: 'normal', sprite: 'standin', desc: 'Long coat, one eye always half-closed. Never misses twice.' },
    { key: 'yuna-vex', name: 'YUNA', nick: '"Vex" Mori', faction: 3, style: 'Chain and wire', weapon: 'chain and wire', archetype: 'zoner', color: '#ffffff', accent: '#e91e63', build: 'normal', sprite: 'standin', desc: 'Corporate dress with armoured panels, heels, cold smile.' },
    // 5. BAEKDU GROUP
    { key: 'seung', name: 'SEUNG', nick: '"Iron" Han', faction: 4, style: 'Boxing', weapon: 'weighted gloves', archetype: 'brawler', color: '#f9d733', accent: '#111111', build: 'normal', sprite: 'standin', desc: 'Suit with rolled sleeves, gold watch, heavy hands. Old money, hard fists.' },
    { key: 'ji-woo', name: 'JI-WOO', nick: '"Blade" Moon', faction: 4, style: 'Wushu', weapon: 'laser sword', archetype: 'rushdown', color: '#f9d733', accent: '#e91e63', build: 'slim', sprite: 'standin', desc: 'Hanbok-inspired techwear, ribboned hair, flowing sleeves. A storm.' },
    { key: 'dae-ho', name: 'DAE-HO', nick: '"Hammer" Kwon', faction: 4, style: 'Muay Thai and bat', weapon: 'bat wrapped in barbed wire', archetype: 'grappler', color: '#d4a017', accent: '#111111', build: 'wide', sprite: 'standin', desc: "Workman's vest, hard hat on his back. Brings the job site with him." },
    { key: 'nari', name: 'NARI', nick: '"Hex" Song', faction: 4, style: 'Baguazhang', weapon: 'war fans and knives', archetype: 'zoner', color: '#111111', accent: '#f9d733', build: 'normal', sprite: 'standin', desc: 'Elegant black dress, fan snaps open. Beautiful until it is not.' },
    { key: 'kyung', name: 'KYUNG', nick: '"Smoke" Bae', faction: 4, style: 'Ninjutsu', weapon: 'smoke bombs and katana', archetype: 'assassin', color: '#111111', accent: '#888888', build: 'slim', sprite: 'standin', desc: 'Black suit, face half-covered. The smoke clears and you are down.' },
    { key: 'woo', name: 'WOO', nick: '"Doc" Jin', faction: 4, style: 'Pressure-point / Dim Mak', weapon: 'needles', archetype: 'setplay', color: '#ffffff', accent: '#27ae60', build: 'normal', sprite: 'standin', desc: 'Lab coat over street clothes, gloves, calm hands. One touch, done.' },
    { key: 'rin', name: 'RIN', nick: '"Static" Park', faction: 4, style: 'Electric baton', weapon: 'electric baton', archetype: 'rushdown', color: '#f9d733', accent: '#4a90ff', build: 'normal', sprite: 'standin', desc: 'Security uniform, short hair, baton crackles. Corporate muscle.' },
    // 6. SPECIAL COMBAT UNIT
    { key: 'wei', name: 'WEI', nick: 'Inspector "Iron" Chen', faction: 5, style: 'Wing Chun and tonfa', weapon: 'tonfa', archetype: 'balanced', color: '#1a2a5e', accent: '#4a6cff', build: 'normal', sprite: 'standin', desc: 'Police uniform, badge out, sleeves rolled. The law, with fists.' },
    { key: 'yuna-shield', name: 'YUNA', nick: 'Sergeant "Shield" Park', faction: 5, style: 'Judo', weapon: 'riot shield and baton', archetype: 'tank', color: '#1a2a5e', accent: '#c0c0c0', build: 'wide', sprite: 'standin', desc: 'Tactical vest, helmet under the arm. You do not get past her.' },
    { key: 'ryo', name: 'RYO', nick: 'Detective "Hound" Nakamura', faction: 5, style: 'Boxing', weapon: 'gloves', archetype: 'brawler', color: '#5d4037', accent: '#8d6e63', build: 'normal', sprite: 'standin', desc: 'Trench coat, tired eyes, heavy jab. Seen it all, still standing.' },
    { key: 'mei-flash', name: 'MEI', nick: 'Officer "Flash" Lin', faction: 5, style: 'Taekwondo and sidearm', weapon: 'pistol', archetype: 'rushdown', color: '#1a2a5e', accent: '#ffffff', build: 'slim', sprite: 'standin', desc: 'Uniform, ponytail, fast kicks. The sidearm is the backup plan.' },
    { key: 'dae-jung', name: 'DAE', nick: 'Captain "Judge" Jung', faction: 5, style: 'Karate and katana', weapon: 'katana', archetype: 'shoto', color: '#1a2a5e', accent: '#ffffff', build: 'normal', sprite: 'standin', desc: 'Dress uniform, white gloves, by the book. The book hits hard.' },
    { key: 'bo', name: 'BO', nick: 'Constable "Brick" Li', faction: 5, style: 'Sanda', weapon: 'bat wrapped in barbed wire', archetype: 'brawler', color: '#1a2a5e', accent: '#f9d733', build: 'wide', sprite: 'standin', desc: 'Street uniform, big grin. The bat is confiscated. He kept it.' },
    { key: 'aya', name: 'AYA', nick: 'Inspector "Crow" Fujita', faction: 5, style: 'Ninjutsu (ex-clan)', weapon: 'kunai', archetype: 'assassin', color: '#111111', accent: '#4a6cff', build: 'slim', sprite: 'standin', desc: 'Black tactical gear, crow pin. Left the clan, kept the skills.' },
  ];
  const FIGHTERS = {};
  ROSTER.forEach((d) => { FIGHTERS[d.key] = d; });
  const ORDER = ROSTER.map((d) => d.key);
  const STAGES = [
    { name: 'Neon Dojo Rooftop', file: 'assets/stages/stage-dojo.jpg', accent: '#ff8c42', ground: 0.80, note: 'New — home stage' },
    { name: 'Solar Foundry', file: 'assets/stages/stage-solar.jpg', accent: '#ff8c42', ground: 0.641, note: 'Ranger Clash' },
    { name: 'Neon District', file: 'assets/stages/stage-neon.jpg', accent: '#ff5ce1', ground: 0.730, note: 'Ranger Clash' },
    { name: 'Void Engine', file: 'assets/stages/stage-void.jpg', accent: '#9d7bff', ground: 0.639, note: 'Ranger Clash' },
  ];
  const DIFFS = [
    { name: 'EASY', react: 0.24, speed: 0.82, cdMul: 1.6, blunder: 0.25, block: 0.25 },
    { name: 'NORMAL', react: 0.14, speed: 1.0, cdMul: 1.0, blunder: 0.08, block: 0.45 },
    { name: 'HARD', react: 0.08, speed: 1.12, cdMul: 0.7, blunder: 0.0, block: 0.65 },
    { name: 'TRAINING', react: 99, speed: 0, cdMul: 99, blunder: 1, block: 0, idle: true },
  ];
  const DIFF_DESC = ['Slow reactions, makes mistakes', 'A fair fight', 'Fast, relentless, no mistakes', 'Stands still — practice your moves'];

  /* ------------------------------------------------------------ frame data */
  // One data table per fighter (MECHAINCS.md §1): every move is
  // startup / active / recovery in FRAMES, with hitstun / blockstun in
  // frames, damage, height, reach, kind. Hitstun is ALWAYS longer than
  // blockstun for the same move — that gap is what makes combos possible
  // on hit but only pressure on block. Frame advantage on first active
  // frame: adv = stun - (recovery + active - 1). -3 or worse is punishable
  // (fastest attack is 3f). adv(move, onHit) is exposed for the tests.
  // kind: 'normal' | 'special' | 'projectile' | 'throw' | 'air'.
  // strength drives hitstop: light 8f / medium 10f / heavy 14f / special 12f.
  function mv(o) { return o; }
  function adv(m, onHit) {
    const stun = onHit ? m.hitstun : m.blockstun;
    return stun - (m.recovery + m.active - 1);
  }
  // Ember — shoto, exact hand-tuned table (MECHAINCS.md §1.1).
  const EMBER_MOVES = {
    jab1: mv({ startup: 4, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab2: mv({ startup: 4, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab3: mv({ startup: 5, active: 2, recovery: 10, hitstun: 15, blockstun: 10, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab4: mv({ startup: 5, active: 3, recovery: 11, hitstun: 16, blockstun: 11, dmg: 7, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }),
    jab5: mv({ startup: 6, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }),
    kick1: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 5, height: 'mid', reach: 115, kind: 'normal', strength: 'light' }),
    kick2: mv({ startup: 8, active: 3, recovery: 13, hitstun: 17, blockstun: 12, dmg: 6, height: 'mid', reach: 115, kind: 'normal', strength: 'medium' }),
    kick3: mv({ startup: 8, active: 3, recovery: 14, hitstun: 18, blockstun: 12, dmg: 7, height: 'mid', reach: 115, kind: 'normal', strength: 'medium' }),
    kick4: mv({ startup: 9, active: 3, recovery: 15, hitstun: 19, blockstun: 12, dmg: 5, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }),
    kick5: mv({ startup: 10, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 10, height: 'mid', reach: 120, kind: 'normal', strength: 'heavy' }),
    crouchPunch: mv({ startup: 9, active: 4, recovery: 14, hitstun: 23, blockstun: 13, dmg: 9, height: 'mid', reach: 110, kind: 'normal', strength: 'medium', antiAir: true }), // cr.HP anti-air: +6/-4
    sweep: mv({ startup: 10, active: 3, recovery: 22, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 115, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // -12 on block
    overhead: mv({ startup: 22, active: 3, recovery: 16, hitstun: 20, blockstun: 14, dmg: 10, height: 'high', reach: 100, kind: 'normal', strength: 'medium' }), // reactable 22f
    stepKick: mv({ startup: 9, active: 3, recovery: 12, hitstun: 16, blockstun: 10, dmg: 8, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // +2/-4
    uppercut: mv({ startup: 5, active: 4, recovery: 32, hitstun: 30, blockstun: 12, dmg: 14, height: 'high', reach: 115, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 13 } }), // DP: -23 on block, AA invuln 1-14f, NOT invulnerable vs grounded strikes
    cyclone: mv({ startup: 12, active: 6, recovery: 20, hitstun: 22, blockstun: 14, dmg: 12, height: 'high', reach: 140, kind: 'special', strength: 'special', chip: true }),
    slam: mv({ startup: 14, active: 4, recovery: 24, hitstun: 24, blockstun: 14, dmg: 18, height: 'low', reach: 150, kind: 'special', strength: 'special', chip: true, knockdown: 'soft' }),
    blastLight: mv({ startup: 14, active: 0, recovery: 20, hitstun: 16, blockstun: 14, dmg: 10, height: 'mid', reach: 0, kind: 'projectile', strength: 'special', chip: true, projSpeed: 300 }), // slow projectile, fast recovery — total 34f
    blastHeavy: mv({ startup: 12, active: 0, recovery: 32, hitstun: 18, blockstun: 14, dmg: 12, height: 'mid', reach: 0, kind: 'projectile', strength: 'special', chip: true, projSpeed: 480 }), // fast projectile, more recovery — total 44f
    airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 115, kind: 'air', strength: 'medium' }), // active until landing; deep = more advantage, capped +8 on block
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Kage — rushdown assassin, exact hand-tuned table (MECHAINCS.md §1.2).
  const KAGE_MOVES = {
    jab1: mv({ startup: 3, active: 2, recovery: 8, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab2: mv({ startup: 4, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab3: mv({ startup: 4, active: 2, recovery: 10, hitstun: 14, blockstun: 9, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab4: mv({ startup: 5, active: 3, recovery: 11, hitstun: 15, blockstun: 10, dmg: 7, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }),
    kick1: mv({ startup: 6, active: 3, recovery: 11, hitstun: 15, blockstun: 10, dmg: 5, height: 'mid', reach: 120, kind: 'normal', strength: 'light' }),
    kick2: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 6, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }),
    kick3: mv({ startup: 7, active: 3, recovery: 13, hitstun: 17, blockstun: 11, dmg: 7, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }),
    kick4: mv({ startup: 9, active: 4, recovery: 15, hitstun: 19, blockstun: 12, dmg: 10, height: 'mid', reach: 125, kind: 'normal', strength: 'heavy' }),
    crouchPunch: mv({ startup: 6, active: 3, recovery: 12, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 105, kind: 'normal', strength: 'light', antiAir: true, invuln: { vs: 'air', from: 0, to: 5 } }), // 6P-style: upper-body invuln 1-6f vs air, +0/-4, no knockdown
    sweep: mv({ startup: 9, active: 3, recovery: 21, hitstun: 0, blockstun: 11, dmg: 8, height: 'low', reach: 120, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // -13 on block
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 105, kind: 'normal', strength: 'medium' }), // reactable 20f
    stepKick: mv({ startup: 8, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 130, kind: 'normal', strength: 'medium' }), // +3/-3
    uppercut: mv({ startup: 6, active: 3, recovery: 26, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // weaker DP: -17 on block, AA invuln 1-10f only
    cyclone: mv({ startup: 11, active: 6, recovery: 19, hitstun: 21, blockstun: 13, dmg: 12, height: 'high', reach: 145, kind: 'special', strength: 'special', chip: true }),
    slam: mv({ startup: 13, active: 4, recovery: 23, hitstun: 23, blockstun: 13, dmg: 18, height: 'low', reach: 155, kind: 'special', strength: 'special', chip: true, knockdown: 'soft' }),
    blastLight: mv({ startup: 14, active: 0, recovery: 20, hitstun: 16, blockstun: 14, dmg: 10, height: 'mid', reach: 0, kind: 'projectile', strength: 'special', chip: true, projSpeed: 320 }),
    blastHeavy: mv({ startup: 12, active: 0, recovery: 32, hitstun: 18, blockstun: 14, dmg: 12, height: 'mid', reach: 0, kind: 'projectile', strength: 'special', chip: true, projSpeed: 500 }),
    airJab: mv({ startup: 4, active: 6, recovery: 0, hitstun: 13, blockstun: 9, dmg: 4, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 6, active: 99, recovery: 0, hitstun: 17, blockstun: 13, dmg: 8, height: 'high', reach: 120, kind: 'air', strength: 'medium', crossup: true }), // true cross-up air normal
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Mei-Lin — rushdown, Wing Chun / Baat Jaam Dao (characters/meilin.md).
  // Fastest normals in the 3-5f class, chip on blocked cuts, no
  // projectile, dash-in + parry approach. Slot mapping (MECHANICS.md §1.3):
  //   uppercut slot (L)      -> S4 Lau Cham rising scoop (AA, feet planted)
  //   cyclone slot (<-+L)    -> S2 Chi Sao PARRY (kind 'parry', see tryMeleeHit)
  //   slam slot (v+L)        -> S3 Kop Cham COMMAND GRAB (kind 'throw')
  //   blast slots (->+L)     -> S1 Baat Cham Dao rekka as RUSH strikes
  //                            (NOT a projectile — kind 'special', rush: true)
  const MEILIN_MOVES = {
    jab1: mv({ startup: 3, active: 2, recovery: 8, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab2: mv({ startup: 4, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab3: mv({ startup: 4, active: 2, recovery: 10, hitstun: 14, blockstun: 9, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab4: mv({ startup: 5, active: 3, recovery: 11, hitstun: 15, blockstun: 10, dmg: 7, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }),
    jab5: mv({ startup: 5, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }),
    kick1: mv({ startup: 6, active: 3, recovery: 11, hitstun: 15, blockstun: 10, dmg: 5, height: 'mid', reach: 120, kind: 'normal', strength: 'light' }),
    kick2: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 6, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }),
    kick3: mv({ startup: 7, active: 3, recovery: 13, hitstun: 17, blockstun: 11, dmg: 7, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }),
    kick4: mv({ startup: 9, active: 4, recovery: 15, hitstun: 19, blockstun: 12, dmg: 10, height: 'mid', reach: 125, kind: 'normal', strength: 'heavy' }),
    kick5: mv({ startup: 10, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 10, height: 'mid', reach: 120, kind: 'normal', strength: 'heavy' }),
    crouchPunch: mv({ startup: 6, active: 3, recovery: 12, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 105, kind: 'normal', strength: 'light', antiAir: true, invuln: { vs: 'air', from: 0, to: 5 } }), // 6P-style: upper-body invuln 1-6f vs air, +0/-4, no knockdown
    sweep: mv({ startup: 9, active: 3, recovery: 21, hitstun: 0, blockstun: 11, dmg: 8, height: 'low', reach: 120, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // -13 on block
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 105, kind: 'normal', strength: 'medium' }), // reactable 20f
    stepKick: mv({ startup: 8, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 130, kind: 'normal', strength: 'medium' }), // +3/-3
    uppercut: mv({ startup: 6, active: 3, recovery: 26, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Lau Cham: -17 on block, AA invuln 1-10f, feet stay planted (NOT a Shoryuken)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Chi Sao parry: 12f catch window, high/mid only, never vs lows/throws/projectiles; success stuns the attacker 30f (see tryMeleeHit)
    slam: mv({ startup: 14, active: 3, recovery: 24, hitstun: 0, blockstun: 0, dmg: 10, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Kop Cham command grab: resolves through tryThrowHit (tech window applies)
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 22, blockstun: 14, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 rekka, 1 stage: advancing strike, NOT a projectile
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 14, dmg: 14, height: 'mid', reach: 135, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 rekka, 3 stages: same animation, more damage/recovery
    airJab: mv({ startup: 4, active: 6, recovery: 0, hitstun: 13, blockstun: 9, dmg: 4, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 6, active: 99, recovery: 0, hitstun: 17, blockstun: 13, dmg: 8, height: 'high', reach: 120, kind: 'air', strength: 'medium', crossup: true }), // true cross-up air normal
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Renji — shoto, Kendo / Iaido (characters/renji-mori.md). Draw cuts
  // 4-6f startup, +3 hit / -1 block; no projectile anywhere in his
  // table. Slot mapping (MECHANICS.md §1.4):
  //   uppercut slot (L)      -> S3 Kiriage rising cut (AA, feet planted)
  //   cyclone slot (<-+L)    -> S2 Ukenagashi PARRY (kind 'parry', see tryMeleeHit)
  //   slam slot (v+L)        -> S1 Nukitsuke rekka (rush strike)
  //   blast slots (->+L)     -> S4 Oikakegiri thrust, light + heavy
  //                            (rush strikes, longest reach — NOT a blast)
  const RENJI_MOVES = {
    jab1: mv({ startup: 4, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab2: mv({ startup: 4, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab3: mv({ startup: 5, active: 2, recovery: 10, hitstun: 15, blockstun: 10, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab4: mv({ startup: 5, active: 3, recovery: 11, hitstun: 16, blockstun: 11, dmg: 7, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }),
    jab5: mv({ startup: 6, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }),
    kick1: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 5, height: 'mid', reach: 115, kind: 'normal', strength: 'light' }),
    kick2: mv({ startup: 8, active: 3, recovery: 13, hitstun: 17, blockstun: 12, dmg: 6, height: 'mid', reach: 115, kind: 'normal', strength: 'medium' }),
    kick3: mv({ startup: 8, active: 3, recovery: 14, hitstun: 18, blockstun: 12, dmg: 7, height: 'mid', reach: 115, kind: 'normal', strength: 'medium' }),
    kick4: mv({ startup: 9, active: 3, recovery: 15, hitstun: 19, blockstun: 12, dmg: 5, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }),
    kick5: mv({ startup: 10, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 10, height: 'mid', reach: 120, kind: 'normal', strength: 'heavy' }),
    crouchPunch: mv({ startup: 9, active: 4, recovery: 14, hitstun: 23, blockstun: 13, dmg: 9, height: 'mid', reach: 110, kind: 'normal', strength: 'medium', antiAir: true }), // Kiriage dip frame (03-3-1) as the cr. attack: +6/-4
    sweep: mv({ startup: 10, active: 3, recovery: 22, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 115, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // ashi-barai (01-3-3): -12 on block
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 105, kind: 'normal', strength: 'medium' }), // men cut (01-2-1): reactable 20f
    stepKick: mv({ startup: 9, active: 3, recovery: 12, hitstun: 16, blockstun: 10, dmg: 8, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // morote-tsuki (01-4-3): +2/-4
    uppercut: mv({ startup: 6, active: 3, recovery: 29, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 11 } }), // S3 Kiriage: -20 on block, AA invuln 1-12f, feet stay planted (NOT a Shoryuken)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Ukenagashi parry: 12f catch window, high/mid only, never vs lows/throws/projectiles; success stuns the attacker 30f (see tryMeleeHit)
    slam: mv({ startup: 12, active: 4, recovery: 20, hitstun: 22, blockstun: 14, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Nukitsuke rekka, single form: advancing strike, NOT a projectile (-9 on block)
    blastLight: mv({ startup: 14, active: 4, recovery: 24, hitstun: 22, blockstun: 14, dmg: 12, height: 'mid', reach: 160, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S4 Oikakegiri, light: longest reach, advancing thrust, NOT a projectile (-13 on block)
    blastHeavy: mv({ startup: 12, active: 4, recovery: 30, hitstun: 24, blockstun: 14, dmg: 14, height: 'mid', reach: 165, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S4 Oikakegiri, heavy: same thrust, more damage/recovery
    airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 115, kind: 'air', strength: 'medium' }), // active until landing; deep = more advantage, capped +8 on block
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Akira — brawler, Karate (characters/akira-sato.md). Honest
  // fundamentals: hardest-hitting normals (dmg x1.05) to pay for the
  // shortest reach in the game, no projectile, no cross-up, no air dash.
  // Slot mapping (MECHANICS.md §1.5):
  //   uppercut slot (L)      -> S4 Tsukiage Cannon (AA, feet planted)
  //   cyclone slot (<-+L)    -> S2 Soto Uke PARRY (kind 'parry', see tryMeleeHit)
  //   slam slot (v+L)        -> S3 Kumite Grab COMMAND GRAB (kind 'throw')
  //   blast slots (->+L)     -> S1 Gyaku Zuki Cannon rekka as RUSH strikes
  //                            (NOT a projectile — kind 'special', rush: true)
  const AKIRA_MOVES = {
    jab1: mv({ startup: 5, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab2: mv({ startup: 5, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
    jab3: mv({ startup: 6, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // gyaku zuki (A1 hit 3): 5-7f startup, +2 hit / -2 block per the bible
    jab4: mv({ startup: 6, active: 3, recovery: 11, hitstun: 16, blockstun: 11, dmg: 7, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }),
    jab5: mv({ startup: 7, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }),
    kick1: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 5, height: 'mid', reach: 115, kind: 'normal', strength: 'light' }),
    kick2: mv({ startup: 8, active: 3, recovery: 13, hitstun: 17, blockstun: 12, dmg: 6, height: 'mid', reach: 115, kind: 'normal', strength: 'medium' }),
    kick3: mv({ startup: 8, active: 3, recovery: 14, hitstun: 18, blockstun: 12, dmg: 7, height: 'mid', reach: 115, kind: 'normal', strength: 'medium' }),
    kick4: mv({ startup: 9, active: 3, recovery: 14, hitstun: 19, blockstun: 12, dmg: 5, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }),
    kick5: mv({ startup: 10, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 10, height: 'mid', reach: 120, kind: 'normal', strength: 'heavy' }),
    crouchPunch: mv({ startup: 9, active: 4, recovery: 14, hitstun: 23, blockstun: 13, dmg: 9, height: 'mid', reach: 110, kind: 'normal', strength: 'medium', antiAir: true }), // Tsukiage dip frame (03-4-1) as the cr. attack: +6/-4
    sweep: mv({ startup: 10, active: 3, recovery: 22, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 115, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // ashi-barai (01-4-1): -12 on block
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 105, kind: 'normal', strength: 'medium' }), // mawashi zuki (01-1-4): reactable 20f
    stepKick: mv({ startup: 9, active: 3, recovery: 12, hitstun: 16, blockstun: 10, dmg: 8, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // mae geri (01-2-3): +2/-4
    uppercut: mv({ startup: 6, active: 3, recovery: 29, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 11 } }), // S4 Tsukiage Cannon: -20 on block, AA invuln 1-12f, feet stay planted (NOT a Shoryuken)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Soto Uke parry: 12f catch window, high/mid only, never vs lows/throws/projectiles; success stuns the attacker 30f (see tryMeleeHit)
    slam: mv({ startup: 14, active: 3, recovery: 24, hitstun: 0, blockstun: 0, dmg: 10, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Kumite Grab command grab: resolves through tryThrowHit (tech window applies)
    blastLight: mv({ startup: 12, active: 4, recovery: 19, hitstun: 22, blockstun: 14, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Gyaku Zuki Cannon, light: advancing rush, NOT a projectile (-8 on block)
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 14, dmg: 14, height: 'mid', reach: 135, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Gyaku Zuki Cannon, heavy: same rekka, more damage/recovery
    airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 115, kind: 'air', strength: 'medium' }), // active until landing; deep = more advantage, capped +8 on block; NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 10, height: 'throw', reach: 75, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Yuki — grappler, Aikido / Judo (characters/yuki-tanaka.md). Calm,
  // throws everything: the A-strings embed REAL throws as combo hits
  // (A1 hit 4 iriminage, A2 hit 4 shihonage — jab4/kick4 are kind 'throw'
  // and resolve through tryThrowHit; the player must walk forward
  // between hits, knockback pushes the foe out of 85px grab range).
  // Slot mapping (MECHANICS.md §1.6):
  //   uppercut slot (L)      -> S4 Koshinage as the DP STRIKE (the bible
  //                            itself calls the DP role a game translation
  //                            of a real throw; tryThrowHit cannot hit
  //                            airborne foes, so a kind-'throw' S4 would
  //                            whiff vs jumpers — wired as a strike, AA
  //                            invuln 1-10f vs AIRBORNE ONLY, -20 block)
  //   cyclone slot (<-+L)    -> S2 Ukenagashi PARRY (kind 'parry')
  //   slam slot (v+L)        -> S3 Shihonage COMMAND GRAB (kind 'throw')
  //   blastLight (->+L)      -> advancing irimi step into kotegaeshi
  //                            RUSH STRIKE (kind 'special', rush: true)
  //   blastHeavy (v->+L)     -> S1 Kotegaeshi COMMAND GRAB (kind 'throw')
  //                            (the blast pair is SPLIT — see §1.6)
  const YUKI_MOVES = {
    jab1: mv({ startup: 6, active: 2, recovery: 9, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // irimi step-in (A1 hit 1): 6f, tonfa +2 hit / -2 block
    jab2: mv({ startup: 6, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // atemi palm strike (A1 hit 2)
    jab3: mv({ startup: 7, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // kotegaeshi wrist turn (A1 hit 3)
    jab4: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // iriminage entering throw (A1 hit 4): REAL grab via tryThrowHit — hold D between hits to stay in range
    jab5: mv({ startup: 7, active: 3, recovery: 12, hitstun: 14, blockstun: 10, dmg: 8, height: 'mid', reach: 100, kind: 'normal', strength: 'medium' }), // unreachable in the 4-hit string; defined for completeness
    kick1: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 12, dmg: 5, height: 'mid', reach: 115, kind: 'normal', strength: 'light' }), // honte-mochi block (A2 hit 1)
    kick2: mv({ startup: 8, active: 3, recovery: 13, hitstun: 17, blockstun: 13, dmg: 6, height: 'mid', reach: 115, kind: 'normal', strength: 'medium' }), // gyakute-mochi thrust (A2 hit 2)
    kick3: mv({ startup: 8, active: 3, recovery: 14, hitstun: 18, blockstun: 14, dmg: 7, height: 'mid', reach: 115, kind: 'normal', strength: 'medium' }), // kotegaeshi wrist turn (A2 hit 3)
    kick4: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // shihonage four-direction throw (A2 hit 4): REAL grab via tryThrowHit — hold D between hits to stay in range
    kick5: mv({ startup: 10, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 10, height: 'mid', reach: 115, kind: 'normal', strength: 'heavy' }), // unreachable in the 4-hit string; defined for completeness
    crouchPunch: mv({ startup: 9, active: 4, recovery: 14, hitstun: 23, blockstun: 13, dmg: 9, height: 'mid', reach: 110, kind: 'normal', strength: 'medium', antiAir: true }), // S4 dip frame (03-4-1) as the cr. attack: +6/-4
    sweep: mv({ startup: 10, active: 3, recovery: 22, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 115, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // de-ashi-barai (01-4-1): -12 on block
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 105, kind: 'normal', strength: 'medium' }), // gyakute-mochi thrust (01-2-2): reactable 20f
    stepKick: mv({ startup: 9, active: 3, recovery: 12, hitstun: 16, blockstun: 10, dmg: 8, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // irimi step-in (01-1-1): +2/-4
    uppercut: mv({ startup: 6, active: 3, recovery: 29, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Koshinage as the DP STRIKE: -20 on block, AA invuln 1-10f vs AIRBORNE ONLY, feet stay planted (the bible's DP translation — NOT a grab, tryThrowHit cannot hit airborne foes)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Ukenagashi parry: 12f catch window, high/mid only, never vs lows/throws/projectiles; success stuns the attacker 30f (see tryMeleeHit)
    slam: mv({ startup: 5, active: 3, recovery: 24, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Shihonage command grab: resolves through tryThrowHit (tech window applies)
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // advancing irimi step into kotegaeshi, light: RUSH STRIKE, NOT a projectile (-8 on block)
    blastHeavy: mv({ startup: 5, active: 3, recovery: 24, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S1 Kotegaeshi command grab (down-forward + L): resolves through tryThrowHit (tech window applies)
    airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 115, kind: 'air', strength: 'medium' }), // active until landing; deep = more advantage, capped +8 on block; NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 12, height: 'throw', reach: 80, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Daichi Ito (characters/daichi-ito.md): grappler/tank, HP 120, walk
  // 140, dmg x1.15, 6f jab class, command grabs 5f startup, 85px range,
  // 14 dmg, hard KD, tech window 8f. NO projectile anywhere: his ->+L is
  // the advancing tachiai charge into oshidashi (12f startup, 4f active,
  // 20f recovery, -8 block, soft KD — MECHANICS.md §1.3 grappler/brawler
  // rule). Slot mapping (MECHANICS.md §1.7):
  //   uppercut slot (L)      -> S4 Koshinage (DP — a STRIKE in this engine;
  //                            the bible itself calls the DP role a game
  //                            translation of a real throw; tryThrowHit
  //                            cannot hit airborne foes, so a kind-'throw'
  //                            S4 would whiff vs jumpers — wired as a
  //                            strike, AA invuln 1-10f vs AIRBORNE ONLY,
  //                            -20 block)
  //   cyclone slot (<-+L)    -> S2 Hatakikomi PARRY (kind 'parry')
  //   slam slot (v+L)        -> S3 Uwatenage COMMAND GRAB (kind 'throw')
  //   blast slots (->+L)     -> S1 Oshidashi rekka RUSH STRIKES (light +
  //                            heavy — NOT a projectile, NOT a blast)
  //   A2 hit 1 (yorikiri grip) is dmg 0 — the v0.7.7 non-hit rule: it
  //   connects, deals nothing, applies no stun/pushback, and the chain
  //   continues to hit 2. B-string finisher throws are REAL grabs
  //   (per-frame kinds, v0.7.6). A3/A4 are atlas-only, as with Akira's A3.
  const DAICHI_MOVES = {
    jab1: mv({ startup: 6, active: 2, recovery: 9, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // tsuppari thrust (A1 hit 1): 6f, +2 hit / -2 block
    jab2: mv({ startup: 6, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // tsuppari thrust (A1 hit 2)
    jab3: mv({ startup: 7, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // tsuppari thrust (A1 hit 3)
    jab4: mv({ startup: 7, active: 3, recovery: 11, hitstun: 16, blockstun: 11, dmg: 8, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }), // oshidashi double-palm push finisher (A1 hit 4)
    jab5: mv({ startup: 7, active: 3, recovery: 12, hitstun: 14, blockstun: 10, dmg: 8, height: 'mid', reach: 100, kind: 'normal', strength: 'medium' }), // unreachable in the 4-hit string; defined for completeness
    kick1: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 12, dmg: 0, height: 'mid', reach: 115, kind: 'normal', strength: 'light' }), // mawashi grip (A2 hit 1): dmg 0 — the v0.7.7 non-hit rule, the grip connects and the chain continues to hit 2
    kick2: mv({ startup: 8, active: 3, recovery: 13, hitstun: 17, blockstun: 13, dmg: 6, height: 'mid', reach: 115, kind: 'normal', strength: 'medium' }), // yorikiri drive (A2 hit 2)
    kick3: mv({ startup: 8, active: 3, recovery: 14, hitstun: 18, blockstun: 14, dmg: 7, height: 'mid', reach: 115, kind: 'normal', strength: 'medium' }), // yorikiri drive (A2 hit 3)
    kick4: mv({ startup: 9, active: 3, recovery: 15, hitstun: 19, blockstun: 12, dmg: 10, height: 'mid', reach: 120, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // yoritaoshi crush-out finisher (A2 hit 4): hard KD
    kick5: mv({ startup: 10, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 10, height: 'mid', reach: 115, kind: 'normal', strength: 'heavy' }), // unreachable in the 4-hit string; defined for completeness
    crouchPunch: mv({ startup: 9, active: 4, recovery: 14, hitstun: 23, blockstun: 13, dmg: 9, height: 'mid', reach: 110, kind: 'normal', strength: 'medium', antiAir: true }), // S4 dip frame (03-4-1) as the cr. attack: +6/-4
    sweep: mv({ startup: 10, active: 3, recovery: 22, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 115, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // kekaeshi foot sweep (01-4-1): -12 on block
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 105, kind: 'normal', strength: 'medium' }), // oshidashi double-palm (01-1-4): reactable 20f
    stepKick: mv({ startup: 9, active: 3, recovery: 12, hitstun: 16, blockstun: 10, dmg: 8, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // tachiai charge step-in (02-1-1): +2/-4
    uppercut: mv({ startup: 6, active: 3, recovery: 29, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Koshinage as the DP STRIKE: -20 on block, AA invuln 1-10f vs AIRBORNE ONLY, feet stay planted (the bible's DP translation — NOT a grab, tryThrowHit cannot hit airborne foes)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Hatakikomi parry: 12f catch window, high/mid only, never vs lows/throws/projectiles; success stuns the attacker 30f (see tryMeleeHit)
    slam: mv({ startup: 5, active: 3, recovery: 24, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Uwatenage command grab: resolves through tryThrowHit (tech window applies)
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Oshidashi rekka, light: RUSH STRIKE, NOT a projectile (-8 on block)
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 14, height: 'mid', reach: 135, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Oshidashi rekka, heavy: RUSH STRIKE, NOT a projectile (-10 on block; blockstun 19, not the archetype 14, so adv() reports the bible's -10)
    airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 115, kind: 'air', strength: 'medium' }), // active until landing; deep = more advantage, capped +8 on block; NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Soo-ah — rushdown, Jeet Kune Do / nunchaku (characters/soo-ah-choi.md).
  // HP 88, walk 215, dmg x0.85, jab 3f class, fastest normals in the
  // game; the nunchaku hand strikes slower with longer reach, the rear
  // empty hand is the fast straight lead. Kicks below the knee only.
  // NO projectile anywhere: her ->+L is the advancing Intercept Rekka
  // (12f light / 14f heavy, rush strikes, soft KD — the grappler/brawler
  // rule, MECHANICS.md §1.3). NO air dash, NO cross-up air kick. Slot
  // mapping (MECHANICS.md §1.13):
  //   uppercut slot (L)      -> S4 Rising Scoop (DP — a STRIKE in this
  //                            engine; a rising nunchaku scoop, feet STAY
  //                            PLANTED, AA invuln 1-10f vs AIRBORNE ONLY,
  //                            -17 block, soft KD)
  //   cyclone slot (<-+L)    -> S2 Stop-Hit (kind 'parry' — the Mei-Lin
  //                            Chi Sao precedent: 8f startup, 12f catch
  //                            window, high/mid only, never vs lows/
  //                            throws/projectiles; success stuns the
  //                            attacker 30f; deals NO damage)
  //   slam slot (v+L)        -> S3 Chain Trap (a COMMAND GRAB, kind
  //                            'throw' — 14f startup, dmg 10, reach 85,
  //                            hard KD, 8f tech window, unblockable)
  //   blast slots (->+L)     -> S1 Intercept Rekka RUSH STRIKES, light +
  //                            heavy (NOT a projectile, NOT split)
  //   A3/A4 are atlas-only, as with Sora/Akira/Kenji/Min-jun/Hana/Tae.
  //   The A3 chain's knockdown-on-hit-3 is atlas-only too: the ↓+K sweep
  //   is the real hard KD. Damage-0 chain openers (v0.7.7 non-hit rule):
  //   A2 hit 1 (pak sao) is dmg 0 — it connects, deals nothing, no stun,
  //   and the chain continues. B2 hit 4 is the game's first knockdown
  //   finisher STRIKE (per-frame knockdowns, v0.7.15 — see the finisher
  //   branch): it knocks down through tryMeleeHit, NOT tryThrowHit.
  const SOOAH_MOVES = {
    jab1: mv({ startup: 3, active: 2, recovery: 8, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 105, kind: 'normal', strength: 'light' }), // Straight Lead hit 1 (A1): 3f class — rear empty hand, fastest normal in the game, +3/-1
    jab2: mv({ startup: 5, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 120, kind: 'normal', strength: 'light' }), // Straight Lead hit 2 (A1): nunchaku straight strike, lead hand — slower, longer reach, +3/-1
    jab3: mv({ startup: 4, active: 2, recovery: 9, hitstun: 14, blockstun: 10, dmg: 6, height: 'mid', reach: 105, kind: 'normal', strength: 'light' }), // Straight Lead hit 3 (A1): straight lead, rear hand, +4/0
    jab4: mv({ startup: 6, active: 3, recovery: 11, hitstun: 16, blockstun: 12, dmg: 7, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // Straight Lead hit 4 (A1): nunchaku straight strike finisher, +3/-1
    jab5: mv({ startup: 6, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // unreachable in the 4-hit string; defined for completeness
    kick1: mv({ startup: 6, active: 3, recovery: 11, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 105, kind: 'normal', strength: 'light' }), // Pak Sao Trap hit 1 (A2): pak sao deflect, dmg 0 — the v0.7.7 non-hit rule: it connects, deals nothing, no stun, and the chain continues
    kick2: mv({ startup: 6, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 5, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }), // Pak Sao Trap hit 2 (A2): nunchaku straight strike through the opened line, +2/-3
    kick3: mv({ startup: 6, active: 3, recovery: 13, hitstun: 17, blockstun: 11, dmg: 6, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }), // Pak Sao Trap hit 3 (A2): lop sao, rear hand hooks the arm down, +2/-4
    kick4: mv({ startup: 7, active: 3, recovery: 14, hitstun: 18, blockstun: 12, dmg: 7, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // Pak Sao Trap hit 4 (A2): nunchaku straight strike down the centerline, +2/-4 — NO knockdown (only B2's sweep knocks down)
    kick5: mv({ startup: 8, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 8, height: 'mid', reach: 125, kind: 'normal', strength: 'heavy' }), // unreachable in the 4-hit string; defined for completeness
    crouchPunch: mv({ startup: 6, active: 3, recovery: 12, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 105, kind: 'normal', strength: 'medium', antiAir: true, invuln: { vs: 'air', from: 0, to: 5 } }), // S4 dip frame (03-4-1) as the cr. attack: deep knee dip, anti-air, 0/-4
    sweep: mv({ startup: 9, active: 3, recovery: 22, hitstun: 0, blockstun: 11, dmg: 8, height: 'low', reach: 120, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // low sweep, rear leg (A3 frame 2, 01-3-3): -13 on block, hard KD — the real knockdown
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 120, kind: 'normal', strength: 'medium' }), // nunchaku straight strike (A1 hit 4, 01-1-4), TAGGED high, +2/-4
    stepKick: mv({ startup: 8, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 130, kind: 'normal', strength: 'medium' }), // straight lead half-step (A1 hit 1, 01-1-1): +3/-3, the advancing normal
    uppercut: mv({ startup: 6, active: 3, recovery: 26, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Rising Scoop as the DP STRIKE: -17 on block, AA invuln 1-10f vs AIRBORNE ONLY, feet stay planted (rises on toes, NOT a dragon punch)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Stop-Hit: 12f catch window, high/mid only, never vs lows/throws/projectiles; success stuns the attacker 30f (see tryMeleeHit)
    slam: mv({ startup: 14, active: 3, recovery: 24, hitstun: 0, blockstun: 0, dmg: 10, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Chain Trap as the COMMAND GRAB: 14f startup, dmg 10 (rushdown grab, the Mei-Lin precedent), reach 85, hard KD, 8f tech window, long whiff recovery
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Intercept Rekka, light: RUSH STRIKE, NOT a projectile (-8 on block)
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 14, height: 'mid', reach: 135, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Intercept Rekka, heavy: RUSH STRIKE, NOT a projectile (-10 on block; blockstun 19, not the archetype 14, so adv() reports the bible's -10)
    airJab: mv({ startup: 4, active: 6, recovery: 0, hitstun: 13, blockstun: 9, dmg: 4, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 6, active: 99, recovery: 0, hitstun: 17, blockstun: 13, dmg: 8, height: 'high', reach: 120, kind: 'air', strength: 'medium' }), // active until landing; the one downward nunchaku strike at the apex; NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Jae — brawler, Muay Thai / elbows and knees (characters/jae-shin.md).
  // HP 105, walk 170, dmg x1.05, jab 5f class; elbows fast and
  // short-range, knees slower with more damage, the clinch grab is
  // his damage engine. Every kick body height or below (no high
  // roundhouse, no spinning elbow — the bible's deliberate
  // exclusions); his uppercut is an ELBOW (sok ngat). NO projectile
  // anywhere: his ->+L is the advancing Teep Rekka (12f light / 14f
  // heavy, rush strikes, soft KD — the grappler/brawler rule,
  // MECHANICS.md §1.3). NO air dash, NO cross-up air kick; the flying
  // knee (khao loi) is the jump attack only. Slot mapping
  // (MECHANICS.md §1.14):
  //   uppercut slot (L)      -> S1 Sok Ngat Rising (DP — a STRIKE in
  //                            this engine; a rising uppercut elbow,
  //                            feet STAY PLANTED, AA invuln 1-10f vs
  //                            AIRBORNE ONLY, -19 block, soft KD)
  //   cyclone slot (<-+L)    -> S4 Khao Yiap step-up knee (advancing
  //                            STRIKE, kind 'special', rush: true,
  //                            chip, soft KD, -11 block — the Min-jun
  //                            cyclone-strike precedent; no parry
  //                            special in his bible)
  //   slam slot (v+L)        -> S2 Chap Kho Clinch (a COMMAND GRAB,
  //                            kind 'throw' — 12f startup, dmg 12,
  //                            reach 85, hard KD, 8f tech window,
  //                            unblockable)
  //   blast slots (->+L)     -> S3 Teep Rekka RUSH STRIKES, light +
  //                            heavy (NOT a projectile, NOT split)
  //   A3/A4 are atlas-only, as with Sora/Akira/Kenji/Min-jun/Hana/Tae/
  //   Soo-ah. The A3 chain's knockdown-on-hit-3 is atlas-only too:
  //   the down+K sweep (A4 low roundhouse frame) is the real hard KD.
  //   Damage-0 openers (v0.7.7 non-hit rule): A2 hit 1 (collar tie)
  //   is dmg 0 in the chain; B1 hits 1-2 (parry, tie) and B4 hit 1
  //   (pivot + tie) are dmg 0 in the finisher atlas.
  const JAE_MOVES = {
    jab1: mv({ startup: 5, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Eight Limbs hit 1 (A1): jab (mat na), lead fist, 5f brawler class, +3/-1
    jab2: mv({ startup: 6, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 90, kind: 'normal', strength: 'light' }), // Eight Limbs hit 2 (A1): horizontal elbow (sok tat) — fast, SHORT range, +3/-1
    jab3: mv({ startup: 8, active: 3, recovery: 13, hitstun: 17, blockstun: 12, dmg: 7, height: 'mid', reach: 95, kind: 'normal', strength: 'medium' }), // Eight Limbs hit 3 (A1): straight knee (khao trong) — slower, more damage, +2/-3
    jab4: mv({ startup: 7, active: 3, recovery: 12, hitstun: 17, blockstun: 12, dmg: 7, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }), // Eight Limbs hit 4 (A1): cross (mat trong) finisher, +3/-2
    jab5: mv({ startup: 8, active: 3, recovery: 14, hitstun: 19, blockstun: 13, dmg: 9, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }), // chain hit 5 (unreachable in the 4-hit string; defined for completeness)
    kick1: mv({ startup: 8, active: 3, recovery: 12, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 85, kind: 'normal', strength: 'light' }), // Plum Clinch hit 1 (A2): double collar tie (chap kho), dmg 0 — the v0.7.7 non-hit rule: the tie deals nothing, the knees do
    kick2: mv({ startup: 8, active: 3, recovery: 13, hitstun: 17, blockstun: 12, dmg: 6, height: 'mid', reach: 95, kind: 'normal', strength: 'medium' }), // Plum Clinch hit 2 (A2): diagonal knee (khao chiang) to the ribs, +2/-3
    kick3: mv({ startup: 7, active: 3, recovery: 13, hitstun: 18, blockstun: 12, dmg: 7, height: 'mid', reach: 90, kind: 'normal', strength: 'medium' }), // Plum Clinch hit 3 (A2): uppercut elbow (sok ngat) launcher — an ELBOW, not a punch, +3/-3
    kick4: mv({ startup: 10, active: 3, recovery: 16, hitstun: 20, blockstun: 13, dmg: 8, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }), // Plum Clinch hit 4 (A2): roundhouse (te tat) BODY height finisher, +2/-5 — never a high kick
    kick5: mv({ startup: 11, active: 3, recovery: 18, hitstun: 21, blockstun: 14, dmg: 10, height: 'mid', reach: 120, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable in the 4-hit string; defined for completeness)
    crouchPunch: mv({ startup: 8, active: 3, recovery: 13, hitstun: 20, blockstun: 12, dmg: 8, height: 'mid', reach: 95, kind: 'normal', strength: 'medium', antiAir: true, invuln: { vs: 'air', from: 0, to: 5 } }), // S1 dip frame (03-1-1) as the cr. attack: deep knee dip, anti-air, +5/-3
    sweep: mv({ startup: 10, active: 3, recovery: 22, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 115, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // low roundhouse (te chiang, A4 frame 1, 01-4-1): -12 on block, hard KD — the real knockdown
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 95, kind: 'normal', strength: 'medium' }), // uppercut elbow (sok ngat, A2 hit 3, 01-2-3), TAGGED high, reactable 20f, +2/-4
    stepKick: mv({ startup: 9, active: 3, recovery: 13, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 130, kind: 'normal', strength: 'medium' }), // straight teep (thip trong, A3 hit 1, 01-3-1), the advancing normal — longest normal reach, +2/-4
    uppercut: mv({ startup: 6, active: 3, recovery: 28, hitstun: 28, blockstun: 11, dmg: 13, height: 'high', reach: 100, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S1 Sok Ngat Rising as the DP STRIKE: -19 on block, AA invuln 1-10f vs AIRBORNE ONLY, feet stay planted (rises on toes, NOT a dragon punch, NOT an uppercut punch)
    cyclone: mv({ startup: 13, active: 4, recovery: 22, hitstun: 23, blockstun: 14, dmg: 12, height: 'mid', reach: 110, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S4 Khao Yiap step-up knee as an advancing STRIKE: -11 on block, rush advance, soft KD — NOT a parry (his bible has no parry special)
    slam: mv({ startup: 12, active: 3, recovery: 26, hitstun: 0, blockstun: 0, dmg: 12, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S2 Chap Kho Clinch as a COMMAND GRAB: 12f startup, dmg 12 (the clinch is his damage engine), reach 85, hard KD, 8f tech window, unblockable, long whiff recovery (the open arms)
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S3 Teep Rekka, light: RUSH STRIKE (teep, knee, elbow), NOT a projectile (-8 on block)
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 14, height: 'mid', reach: 135, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S3 Teep Rekka, heavy: RUSH STRIKE, NOT a projectile (-10 on block; blockstun 19 so adv() reports -10)
    airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 100, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 110, kind: 'air', strength: 'medium' }), // the ONE flying knee (khao loi) at the apex; NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 10, height: 'throw', reach: 75, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Eun — assassin, Silat Harimau / twin kerambit (characters/eun-jung.md).
  // HP 85, walk 220, dmg x0.85, jab 3f class, shortest weapon range in
  // the game (normals 80-90px), every kick below the knee (low sweeps
  // only), reverse grip is the real kerambit default. NO projectile
  // anywhere: her ->+L is the advancing Harimau Rake rekka (11f light /
  // 13f heavy, rush strikes, soft KD, chip). NO air dash (the bible
  // overrides the assassin archetype: her gap-closer is the low ground
  // dash), NO cross-up air kick, NO teleport/spin/thrown kerambit.
  // Slot mapping (MECHANICS.md §1.15):
  //   uppercut slot (L)      -> S4 Rising Claw (DP — a STRIKE in this
  //                            engine; rising diagonal rake, blades
  //                            in a V, feet STAY PLANTED, AA invuln
  //                            1-10f vs AIRBORNE ONLY, -19 block,
  //                            soft KD — NOT a dragon punch/uppercut)
  //   cyclone slot (<-+L)    -> S2 Kucing Evade (kind 'evade',
  //                            lowProfile: true — height-gated evade
  //                            NEW in v0.7.17: high/mid whiffs over
  //                            her, lows connect, NO retreat; the
  //                            bible's low-profile evade, not a
  //                            block and not Sora's step-back)
  //   slam slot (v+L)        -> S3 Claw Snatch (a COMMAND GRAB, kind
  //                            'throw' — 12f startup, dmg 12, reach
  //                            80, shortest grab in the game, hard
  //                            KD, 8f tech window, unblockable)
  //   blast slots (->+L)     -> S1 Harimau Rake rekka RUSH STRIKES,
  //                            light + heavy (NOT a projectile)
  //   A3/A4 are atlas-only. The A3 chain's knockdown-on-hit-3 is
  //   atlas-only too: the down+K sweep (A2 sapuan frame) is the real
  //   hard KD. Damage-0 opener (v0.7.7): B1 hit 1 (parry). No B
  //   string carries kinds or knockdowns: every finisher frame is a
  //   strike (B1's raking cuts x2 are one double-rake frame).
  const EUN_MOVES = {
    jab1: mv({ startup: 3, active: 2, recovery: 8, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 85, kind: 'normal', strength: 'light' }), // Tiger Claw hit 1 (A1): raking cut lead kerambit, 3f assassin class, shortest range, +3/-1
    jab2: mv({ startup: 4, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 4, height: 'mid', reach: 85, kind: 'normal', strength: 'light' }), // Tiger Claw hit 2 (A1): raking cut rear kerambit, other hand/other line, +3/-1
    jab3: mv({ startup: 5, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 80, kind: 'normal', strength: 'light' }), // Tiger Claw hit 3 (A1): hooking cut lead kerambit, hooks and pulls, +3/-1
    jab4: mv({ startup: 6, active: 3, recovery: 11, hitstun: 16, blockstun: 12, dmg: 6, height: 'mid', reach: 90, kind: 'normal', strength: 'medium' }), // Tiger Claw hit 4 (A1): cross-body rake finisher, ends in crouch, +3/-1, NO knockdown
    jab5: mv({ startup: 7, active: 3, recovery: 13, hitstun: 17, blockstun: 12, dmg: 8, height: 'mid', reach: 90, kind: 'normal', strength: 'medium' }), // chain hit 5 (unreachable in the 4-hit string; defined for completeness)
    kick1: mv({ startup: 6, active: 3, recovery: 12, hitstun: 15, blockstun: 10, dmg: 4, height: 'low', reach: 105, kind: 'normal', strength: 'light' }), // Harimau Pounce hit 1 (A2): low sweep sapuan lead leg to the ankle, forces a low block, +1/-4
    kick2: mv({ startup: 5, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 85, kind: 'normal', strength: 'light' }), // Harimau Pounce hit 2 (A2): raking cut lead kerambit rising into the cut, +3/-1
    kick3: mv({ startup: 6, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 6, height: 'mid', reach: 80, kind: 'normal', strength: 'medium' }), // Harimau Pounce hit 3 (A2): hooking cut rear kerambit launcher, hooks the arm and pulls, +3/-3
    kick4: mv({ startup: 7, active: 3, recovery: 13, hitstun: 18, blockstun: 12, dmg: 7, height: 'mid', reach: 90, kind: 'normal', strength: 'medium' }), // Harimau Pounce hit 4 (A2): raking cut down the centerline finisher, +3/-3, NO knockdown
    kick5: mv({ startup: 8, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'mid', reach: 90, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable in the 4-hit string; defined for completeness)
    crouchPunch: mv({ startup: 5, active: 3, recovery: 11, hitstun: 14, blockstun: 10, dmg: 5, height: 'low', reach: 85, kind: 'normal', strength: 'light' }), // low raking cut (A4 hit 2, 01-4-2): catches a croucher, +1/-3
    sweep: mv({ startup: 9, active: 3, recovery: 22, hitstun: 0, blockstun: 11, dmg: 8, height: 'low', reach: 110, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // low sweep sapuan (A2 hit 1, 01-2-1): -13 on block, hard KD — the real knockdown
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 8, height: 'high', reach: 85, kind: 'normal', strength: 'medium' }), // raking cut high (B2 hit 1, 02-2-1), TAGGED high, reactable 20f, +2/-4
    stepKick: mv({ startup: 8, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 7, height: 'low', reach: 110, kind: 'normal', strength: 'medium' }), // step-in low sweep sapuan (A4 hit 1, 01-4-1): K is low only per the bible, +2/-3, NO knockdown
    uppercut: mv({ startup: 6, active: 3, recovery: 28, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 90, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Rising Claw as the DP STRIKE: -19 on block, AA invuln 1-10f vs AIRBORNE ONLY, feet stay planted (rises on toes, NOT a dragon punch, NOT an uppercut)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'evade', strength: 'light', lowProfile: true }), // S2 Kucing Evade: 12f window, high/mid melee whiffs over her low profile, LOWS connect outright, no retreat, deals no damage (height-gated evade, v0.7.17 — see tryMeleeHit)
    slam: mv({ startup: 12, active: 3, recovery: 26, hitstun: 0, blockstun: 0, dmg: 12, height: 'throw', reach: 80, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Claw Snatch as a COMMAND GRAB: 12f startup, dmg 12, reach 80 (shortest grab in the game), hard KD, 8f tech window, long whiff recovery (the extended hook)
    blastLight: mv({ startup: 11, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 11, height: 'mid', reach: 105, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Harimau Rake rekka, light: RUSH STRIKE, NOT a projectile (-8 on block)
    blastHeavy: mv({ startup: 13, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 13, height: 'mid', reach: 110, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Harimau Rake rekka, heavy: RUSH STRIKE, NOT a projectile (-10 on block; blockstun 19 so adv() reports -10)
    airJab: mv({ startup: 4, active: 6, recovery: 0, hitstun: 13, blockstun: 9, dmg: 4, height: 'high', reach: 80, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 6, active: 99, recovery: 0, hitstun: 17, blockstun: 13, dmg: 8, height: 'high', reach: 90, kind: 'air', strength: 'medium' }), // active until landing; the ONE downward raking cut at the apex; NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Dong-hyuk "Preacher" Bae — brawler, street boxing / barbed-wire
  // bat (characters/dong-hyuk-bae.md). HP 105, walk 170, dmg x1.05,
  // jab 5f class. The bat is in the REAR hand in every frame; the lead
  // gloved hand (prayer beads on that wrist) does all the punching —
  // a punch from the bat hand is a bat strike, not a fist. Bat
  // strikes are escrima arcs (abanico fan, banda y banda slash,
  // rompida overhead, sungkiti thrust), slower with longer reach than
  // his punches; whiffed bat swings very punishable. Chip on blocked
  // bat strikes (the wire snag — specials only). NO projectile, NO
  // spinning/thrown bat, NO sinawali, NO high kicks (one low shin
  // kick), NO air dash/cross-up. His uppercut is a REAL boxing
  // uppercut. Slot mapping (MECHANICS.md §1.16):
  //   uppercut slot (L)      -> S4 Preacher's Uppercut (DP STRIKE,
  //                            feet planted, AA invuln 1-10f vs
  //                            AIRBORNE ONLY, -19, soft KD, NO chip)
  //   cyclone slot (<-+L)    -> S2 Beads Guard (kind 'armour', NO
  //                            advance — planted bat-bar block, not
  //                            a parry; one high/mid absorbed, 7px
  //                            reduced pushback, lows connect)
  //   slam slot (v+L)        -> S3 Collection (COMMAND GRAB, kind
  //                            'throw', 12f, dmg 12, reach 85, hard KD)
  //   blast slots (->+L)     -> S1 Rompida Drop rekka RUSH STRIKES,
  //                            light + heavy (chip, soft KD, NOT a
  //                            projectile, NOT split)
  //   A3/A4 are atlas-only; A3 knockdown-on-hit-3 atlas-only, the
  //   down+K sweep (A4 banda low frame) is the real hard KD. No
  //   dmg-0 frames; no B kinds/knockdowns (all strikes).
  const DONGHYUK_MOVES = {
    jab1: mv({ startup: 5, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Sermon hit 1 (A1): jab, lead gloved hand, 5f brawler class, +3/-1
    jab2: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 5, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // Sermon hit 2 (A1): abanico fan strike with the bat across the face — slower, LONGER reach than the jab, +2/-3
    jab3: mv({ startup: 6, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 6, height: 'mid', reach: 105, kind: 'normal', strength: 'light' }), // Sermon hit 3 (A1): cross, lead hand straight punch as the bat retracts, +3/-1
    jab4: mv({ startup: 9, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 7, height: 'mid', reach: 130, kind: 'normal', strength: 'medium' }), // Sermon hit 4 (A1): banda y banda horizontal bat slash finisher, +2/-4 — whiffed bat very punishable, NO knockdown
    jab5: mv({ startup: 10, active: 3, recovery: 17, hitstun: 21, blockstun: 14, dmg: 9, height: 'mid', reach: 130, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable in the 4-hit string; defined for completeness)
    kick1: mv({ startup: 5, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Confession hit 1 (A2): jab, lead hand, draws the guard up, +3/-1
    kick2: mv({ startup: 8, active: 3, recovery: 14, hitstun: 17, blockstun: 12, dmg: 6, height: 'mid', reach: 130, kind: 'normal', strength: 'medium' }), // Confession hit 2 (A2): sungkiti bat thrust to the stomach under the raised guard, +1/-4
    kick3: mv({ startup: 7, active: 2, recovery: 11, hitstun: 15, blockstun: 10, dmg: 6, height: 'mid', reach: 95, kind: 'normal', strength: 'light' }), // Confession hit 3 (A2): hook, lead hand around the guard, +3/-2
    kick4: mv({ startup: 11, active: 3, recovery: 18, hitstun: 20, blockstun: 13, dmg: 8, height: 'mid', reach: 120, kind: 'normal', strength: 'heavy' }), // Confession hit 4 (A2): rompida overhead bat strike finisher, 0/-7 — biggest whiff recovery, NO knockdown
    kick5: mv({ startup: 12, active: 3, recovery: 20, hitstun: 21, blockstun: 14, dmg: 10, height: 'mid', reach: 120, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable in the 4-hit string; defined for completeness)
    crouchPunch: mv({ startup: 8, active: 3, recovery: 13, hitstun: 20, blockstun: 12, dmg: 8, height: 'mid', reach: 95, kind: 'normal', strength: 'medium', antiAir: true, invuln: { vs: 'air', from: 0, to: 5 } }), // uppercut (A3 hit 3, 01-3-3) as the cr. attack: rising lead glove, anti-air, +5/-3
    sweep: mv({ startup: 10, active: 3, recovery: 22, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 125, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // banda y banda low (A4 frame 1, 01-4-1): bat at the legs, -12 on block, hard KD — the real knockdown
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 120, kind: 'normal', strength: 'medium' }), // rompida overhead bat strike (A2 hit 4, 01-2-4), TAGGED high, reactable 20f, +2/-4
    stepKick: mv({ startup: 9, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 7, height: 'low', reach: 115, kind: 'normal', strength: 'medium' }), // low shin kick stepping in (A3 hit 1, 01-3-1): K is low only per the bible, +2/-3, NO knockdown
    uppercut: mv({ startup: 6, active: 3, recovery: 28, hitstun: 28, blockstun: 11, dmg: 13, height: 'high', reach: 100, kind: 'special', strength: 'special', antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Preacher's Uppercut as the DP STRIKE: -19 on block, AA invuln 1-10f vs AIRBORNE ONLY, feet stay planted, NO chip (chip is the wire snag on blocked BAT strikes; this is the fist)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'armour', strength: 'light' }), // S2 Beads Guard: PLANTED bat-bar block (kind 'armour', NO advance — unlike Tae's walking Bull Guard he holds), 12f window absorbs ONE high/mid melee hit, no damage, 7px reduced pushback, then spent; lows connect outright; NOT a parry (see tryMeleeHit)
    slam: mv({ startup: 12, active: 3, recovery: 26, hitstun: 0, blockstun: 0, dmg: 12, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Collection as a COMMAND GRAB: collar grab + bat press, 12f startup, dmg 12, reach 85, hard KD, 8f tech window, long whiff recovery (the extended bat)
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 135, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Rompida Drop rekka, light: RUSH STRIKE (banda, sungkiti, rompida stages), chip = the wire snag, NOT a projectile (-8 on block)
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 14, height: 'mid', reach: 140, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Rompida Drop rekka, heavy: RUSH STRIKE, chip, NOT a projectile (-10 on block; blockstun 19 so adv() reports -10)
    airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 100, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 115, kind: 'air', strength: 'medium' }), // the ONE downward rompida bat strike at the apex; NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 10, height: 'throw', reach: 75, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Rei "Unit-7" Amamiya — shoto, kenjutsu/iaido, laser sword staged
  // as a katana (characters/rei-amamiya.md). HP 100, walk 175,
  // dmg x1.00, jab 4f. Draw, cut once, resheathe: blade OFF in
  // idle/walk, ignites on the draw, BOTH hands on the hilt whenever
  // ignited, same katana length every frame. NO projectile anywhere
  // — her mid-range control is the sword's reach (normals 115-130)
  // and the draw-cut; she loses the fireball war outright and walks
  // it down behind the S2 parry. NO spin/teleport/thrown blade, NO
  // kicks above the knee (one fumikomi stomp, low only), NO air
  // dash/cross-up. Weak up close (the draw needs room) and after a
  // whiffed heavy cut. Slot mapping (MECHANICS.md §1.17):
  //   uppercut slot (L)      -> S4 Kiriage (DP STRIKE, feet planted,
  //                            AA invuln 1-10f vs AIRBORNE ONLY,
  //                            -21, soft KD, chip — NOT a Shoryuken)
  //   cyclone slot (<-+L)    -> S2 Uke Nagashi PARRY (kind 'parry',
  //                            12f window, high/mid only, never vs
  //                            lows/throws/projectiles)
  //   slam slot (v+L)        -> S3 Tsuka Ate (COMMAND GRAB, kind
  //                            'throw', blade OFF, reach 80, hard KD)
  //   blast slots (->+L)     -> S1 Nukitsuke Rekka RUSH STRIKES,
  //                            light + heavy (bible §1.3 OVERRIDE:
  //                            advancing nukitsuke cut, NOT a
  //                            projectile, NOT split)
  //   A3/A4 atlas-only; A3 knockdown-on-hit-3 atlas-only, the
  //   down+K sweep (A3 gedan kesagiri) is the real hard KD.
  //   Dmg-0 openers A2/A3/B4 hit 1; no B kinds/knockdowns.
  const REI_MOVES = {
    jab1: mv({ startup: 4, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 4, height: 'mid', reach: 120, kind: 'normal', strength: 'light' }), // Nukitsuke hit 1 (A1): draw cut, opener, fastest, half-step in, blade ignites, 4f shoto class, +3/-1
    jab2: mv({ startup: 5, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 125, kind: 'normal', strength: 'light' }), // Nukitsuke hit 2 (A1): kesagiri diagonal down, other line, +3/-1
    jab3: mv({ startup: 6, active: 3, recovery: 11, hitstun: 16, blockstun: 11, dmg: 6, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }), // Nukitsuke hit 3 (A1): kiriage rising cut, launcher, feet planted, +3/-2
    jab4: mv({ startup: 7, active: 3, recovery: 13, hitstun: 18, blockstun: 12, dmg: 7, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // Nukitsuke hit 4 (A1): shomen giri vertical centre cut finisher, ends in chudan, +3/-3, NO knockdown
    jab5: mv({ startup: 8, active: 3, recovery: 15, hitstun: 19, blockstun: 12, dmg: 8, height: 'mid', reach: 125, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable in the 4-hit string; defined for completeness)
    kick1: mv({ startup: 5, active: 2, recovery: 10, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 115, kind: 'normal', strength: 'light' }), // Uke Nagashi hit 1 (A2): receiving parry, dmg 0 — deflect, no hit yet, chain continues (v0.7.7 non-hit rule)
    kick2: mv({ startup: 6, active: 2, recovery: 11, hitstun: 15, blockstun: 10, dmg: 6, height: 'mid', reach: 130, kind: 'normal', strength: 'medium' }), // Uke Nagashi hit 2 (A2): tsuki two-handed thrust, the simultaneous strike, +3/-2
    kick3: mv({ startup: 7, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 7, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // Uke Nagashi hit 3 (A2): gyaku kesagiri reverse diagonal, launcher, +3/-3
    kick4: mv({ startup: 9, active: 3, recovery: 15, hitstun: 19, blockstun: 12, dmg: 8, height: 'mid', reach: 130, kind: 'normal', strength: 'heavy' }), // Uke Nagashi hit 4 (A2): yokogiri horizontal cut finisher, blade low, +2/-5 — whiffed heavy very punishable, NO knockdown
    kick5: mv({ startup: 10, active: 3, recovery: 17, hitstun: 20, blockstun: 12, dmg: 9, height: 'mid', reach: 130, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable in the 4-hit string; defined for completeness)
    crouchPunch: mv({ startup: 9, active: 4, recovery: 14, hitstun: 23, blockstun: 13, dmg: 9, height: 'mid', reach: 120, kind: 'normal', strength: 'medium', antiAir: true }), // kiriage dip frame (03-4-1) as the cr. attack: blade low and crossed, anti-air, +6/-4 (Renji pattern)
    sweep: mv({ startup: 10, active: 3, recovery: 22, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 130, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // gedan kesagiri (A3 hit 3, 01-3-3): blade sweeps the legs, -12 on block, hard KD — the real knockdown
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 125, kind: 'normal', strength: 'medium' }), // shomen giri vertical centre cut (A1 hit 4, 01-1-4), TAGGED high, reactable 20f, +2/-4
    stepKick: mv({ startup: 9, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 7, height: 'low', reach: 115, kind: 'normal', strength: 'medium' }), // fumikomi stomp stepping in (B4 hit 3, 02-4-3): K is low only, foot at ankle height, +2/-3, NO knockdown
    uppercut: mv({ startup: 6, active: 3, recovery: 30, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 125, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Kiriage as the DP STRIKE: rising cut, feet STAY PLANTED, AA invuln 1-10f vs AIRBORNE ONLY, -21 on block (bible: -20 or worse), soft KD, chip — NOT a dragon punch, never a meterless invincible reversal
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Uke Nagashi PARRY: 12f catch window, high/mid only, never vs lows/throws/projectiles, never a projectile reflect; success stuns the attacker 30f (see tryMeleeHit)
    slam: mv({ startup: 12, active: 3, recovery: 26, hitstun: 0, blockstun: 0, dmg: 12, height: 'throw', reach: 80, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Tsuka Ate as a COMMAND GRAB: hilt strike and drag, blade OFF the whole move, close range only (reach 80), hard KD, 8f tech window, re-sheathe is the whiff recovery
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 140, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Nukitsuke Rekka, light: advancing nukitsuke RUSH STRIKE per the bible §1.3 OVERRIDE (12f/4f/20f, -8 on block, soft KD, chip), NOT a projectile
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 14, height: 'mid', reach: 145, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Nukitsuke Rekka, heavy: RUSH STRIKE, chip, NOT a projectile (-10 on block)
    airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 120, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 125, kind: 'air', strength: 'medium' }), // the ONE diagonal kesagiri at the apex (flagged game invention); NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };

  // Kazuo "Director" Soryu — zoner, Karate and pistol (characters/kazuo-soryu.md).
  // HP 90, walk 165, dmg x0.90, jab 5f. Long karate pokes zone; the pistol
  // is a melee club that fires ONCE in S1 at point-blank (see header).
  const KAZUO_MOVES = {
    jab1: mv({ startup: 5, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 4, height: 'mid', reach: 130, kind: 'normal', strength: 'light' }), // Kizami zuki (A1 hit 1): jab opener, half-step in, 5f zoner class, +2/-2, pistol holstered
    jab2: mv({ startup: 6, active: 2, recovery: 11, hitstun: 15, blockstun: 10, dmg: 5, height: 'mid', reach: 135, kind: 'normal', strength: 'light' }), // Gyaku zuki (A1 hit 2): reverse punch, hips rotate, +2/-2
    jab3: mv({ startup: 8, active: 3, recovery: 14, hitstun: 18, blockstun: 12, dmg: 7, height: 'mid', reach: 140, kind: 'normal', strength: 'medium' }), // Mawashi geri (A1 hit 3): roundhouse to the ribs, committed, +2/-4; bible knockdown is atlas-only
    jab4: mv({ startup: 7, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 7, height: 'mid', reach: 135, kind: 'normal', strength: 'medium' }), // Gyaku zuki finisher (A1 hit 4) held out, +2/-4, NO knockdown
    jab5: mv({ startup: 9, active: 3, recovery: 17, hitstun: 20, blockstun: 13, dmg: 8, height: 'mid', reach: 135, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable in the 4-hit string)
    kick1: mv({ startup: 6, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 130, kind: 'normal', strength: 'light' }), // Shuto uchi (A2 hit 1): empty knife-hand to the neck line, +2/-2
    kick2: mv({ startup: 6, active: 2, recovery: 11, hitstun: 15, blockstun: 10, dmg: 5, height: 'mid', reach: 125, kind: 'normal', strength: 'light' }), // Uraken (A2 hit 2): backfist snap, other hand, +2/-2
    kick3: mv({ startup: 7, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 7, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }), // Empi uchi (A2 hit 3): elbow, close range only, +3/-3
    kick4: mv({ startup: 9, active: 3, recovery: 16, hitstun: 20, blockstun: 13, dmg: 8, height: 'mid', reach: 110, kind: 'normal', strength: 'heavy' }), // Pistol-whip butt strike (A2 hit 4): gun drawn in wind-up, right hand, +2/-5, never fires
    kick5: mv({ startup: 10, active: 3, recovery: 18, hitstun: 21, blockstun: 13, dmg: 9, height: 'mid', reach: 115, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable)
    crouchPunch: mv({ startup: 9, active: 4, recovery: 14, hitstun: 23, blockstun: 13, dmg: 8, height: 'mid', reach: 120, kind: 'normal', strength: 'medium', antiAir: true }), // Age zuki dip frame (03-4-1) as cr. attack, anti-air, +6/-4
    sweep: mv({ startup: 10, active: 3, recovery: 22, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 125, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // Fumikomi stomp (A3 hit 3): foot at ankle height, -12, hard KD
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 130, kind: 'normal', strength: 'medium' }), // Shuto uchi neck line (A2 hit 1), TAGGED high, reactable 20f, +2/-4
    stepKick: mv({ startup: 8, active: 3, recovery: 13, hitstun: 17, blockstun: 11, dmg: 8, height: 'low', reach: 140, kind: 'normal', strength: 'medium' }), // Mae geri stepping in (A3 hit 2), low shin poke — his zoning leg, +2/-4, NO knockdown
    uppercut: mv({ startup: 6, active: 3, recovery: 30, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 115, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Age Zuki DP STRIKE: rising punch, feet PLANTED, AA invuln 1-10f airborne only, -21, soft KD, chip
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Shuto Uke PARRY: 12f catch, high/mid only, never vs lows/throws/projectiles, never a reflect
    slam: mv({ startup: 12, active: 3, recovery: 28, hitstun: 0, blockstun: 0, dmg: 12, height: 'throw', reach: 80, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Collar Grab command grab: collar pull + pistol-whip + knee + shove, reach 80, hard KD, re-holster whiff recovery
    blastLight: mv({ startup: 14, active: 2, recovery: 32, hitstun: 34, blockstun: 14, dmg: 16, height: 'mid', reach: 76, kind: 'special', strength: 'special', chip: true }), // S1 Point-Blank: ONE shot, 14f telegraph, effective range 110px (76+34), 32f re-holster, -19 on block, chip 2 — close melee strike, NOT a projectile
    blastHeavy: mv({ startup: 14, active: 2, recovery: 32, hitstun: 34, blockstun: 14, dmg: 16, height: 'mid', reach: 76, kind: 'special', strength: 'special', chip: true }), // S1 Point-Blank heavy slot — IDENTICAL single form (Tae precedent): the bible shot has one form, never twice without a full re-aim
    airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 4, height: 'high', reach: 115, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 8, height: 'high', reach: 125, kind: 'air', strength: 'medium' }), // ONE mae geri at the apex (game invention); NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };

  // Mika "Circuit" Ito — rushdown, Boxing / electric gloves (characters/mika-ito.md).
  // HP 88, walk 215, dmg x0.85, jab 3f. Fastest normals, short reach (no
  // long normal), cross-up air jab, NO kicks (K = low body punch), spark
  // on contact only — no projectile anywhere (see header).
  const MIKA_MOVES = {
    jab1: mv({ startup: 3, active: 2, recovery: 8, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 105, kind: 'normal', strength: 'light' }), // Jab (1) (A1 hit 1): lead straight opener, half-step in, 3f rushdown class, +3/-1
    jab2: mv({ startup: 4, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 110, kind: 'normal', strength: 'light' }), // Cross (2) (A1 hit 2): rear straight link, hips turn, +3/-1
    jab3: mv({ startup: 6, active: 3, recovery: 13, hitstun: 17, blockstun: 11, dmg: 7, height: 'mid', reach: 100, kind: 'normal', strength: 'medium' }), // Rear uppercut (6) (A1 hit 3): launcher (atlas-only launch), +2/-4, whiffed uppercut punishable
    jab4: mv({ startup: 5, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 7, height: 'mid', reach: 100, kind: 'normal', strength: 'medium' }), // Lead hook (3) (A1 hit 4): finisher back in stance, +2/-3, NO knockdown
    jab5: mv({ startup: 7, active: 3, recovery: 14, hitstun: 18, blockstun: 12, dmg: 8, height: 'mid', reach: 105, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable in the 4-hit string)
    kick1: mv({ startup: 4, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Lead hook (3) (A2 hit 1): K button is a punch, never a kick, +3/-1
    kick2: mv({ startup: 5, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 95, kind: 'normal', strength: 'light' }), // Rear hook (4) (A2 hit 2): other hand, shorter range, +3/-1
    kick3: mv({ startup: 6, active: 3, recovery: 13, hitstun: 17, blockstun: 11, dmg: 7, height: 'low', reach: 95, kind: 'normal', strength: 'medium' }), // Rear hook to the body (A2 hit 3): liver shot, LOW; bible knockdown atlas-only in chain, +2/-4
    kick4: mv({ startup: 4, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 4, height: 'mid', reach: 105, kind: 'normal', strength: 'light' }), // Jab (1) finisher (A2 hit 4): snap back to guard, +2/-2, NO knockdown
    kick5: mv({ startup: 7, active: 3, recovery: 14, hitstun: 18, blockstun: 12, dmg: 8, height: 'mid', reach: 100, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable)
    crouchPunch: mv({ startup: 6, active: 3, recovery: 12, hitstun: 14, blockstun: 10, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'medium', antiAir: true, invuln: { vs: 'air', from: 0, to: 5 } }), // S4 dip frame (03-4-1) as cr. attack: deep knee dip, anti-air, 0/-4 (Soo-ah pattern)
    sweep: mv({ startup: 9, active: 3, recovery: 22, hitstun: 0, blockstun: 11, dmg: 8, height: 'low', reach: 100, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // Rear hook to the body (A2 hit 3 frame): low body punch, -13, hard KD — the real knockdown (no sweep kick, boxing)
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 105, kind: 'normal', strength: 'medium' }), // Lead hook (A2 hit 1 frame), TAGGED high, reactable 20f, +2/-4
    stepKick: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 7, height: 'low', reach: 110, kind: 'normal', strength: 'medium' }), // Cross to the body stepping in (A3 hit 2 frame): K is a LOW BODY PUNCH, +2/-3, NO knockdown
    uppercut: mv({ startup: 6, active: 3, recovery: 30, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 105, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Rear Uppercut DP STRIKE: feet STAY PLANTED, AA invuln 1-10f vs AIRBORNE ONLY, -21, soft KD, chip — NOT a dragon punch, never a meterless invincible reversal
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Slip Counter PARRY: head slip + shoulder roll, 12f catch high/mid only, never vs lows/throws/projectiles, never a reflect
    slam: mv({ startup: 12, active: 3, recovery: 26, hitstun: 0, blockstun: 0, dmg: 12, height: 'throw', reach: 80, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Clinch command grab: tie up, short uppercut inside, shove down, close range only, hard KD
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 120, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Circuit Rekka light: advancing rekka RUSH STRIKE per bible §1.3 OVERRIDE (12f/4f/20f, -8, soft KD, chip), NOT a projectile
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 14, height: 'mid', reach: 125, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Circuit Rekka heavy: RUSH STRIKE, chip, NOT a projectile (-10; blockstun 19 so adv() reports -10)
    airJab: mv({ startup: 4, active: 6, recovery: 0, hitstun: 13, blockstun: 9, dmg: 4, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }), // the ONE jab at the apex (flagged game invention)
    airKick: mv({ startup: 6, active: 99, recovery: 0, hitstun: 17, blockstun: 13, dmg: 8, height: 'high', reach: 110, kind: 'air', strength: 'medium', crossup: true }), // cross-up jab at the apex (K in air is still a punch — no kicks); true cross-up, rushdown archetype
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Takeshi "Wall" Ono — grappler/tank, ex-military riot staff (characters/takeshi-ono.md).
  // HP 115, walk 145, dmg x1.15, jab 6f (grappler row, bible pick). Long
  // staff reach 125-155, slowest normals, no projectile, no kicks above
  // ankle, both hands on staff always (see header).
  const TAKESHI_MOVES = {
    jab1: mv({ startup: 6, active: 2, recovery: 11, hitstun: 15, blockstun: 9, dmg: 4, height: 'mid', reach: 150, kind: 'normal', strength: 'light' }), // Maede tsuki (A1 hit 1): front-hand thrust opener, half-step in, 6f grappler class, +3/-3 (finisher window opens)
    jab2: mv({ startup: 7, active: 2, recovery: 12, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 155, kind: 'normal', strength: 'light' }), // Nuki tsuki (A1 hit 2): spear thrust other end, hips turn, longest normal, +2/-3
    jab3: mv({ startup: 9, active: 3, recovery: 16, hitstun: 18, blockstun: 12, dmg: 6, height: 'mid', reach: 145, kind: 'normal', strength: 'medium' }), // Yoko uchi (A1 hit 3): side strike, bible knockdown atlas-only in chain, 0/-6
    jab4: mv({ startup: 8, active: 3, recovery: 15, hitstun: 18, blockstun: 12, dmg: 7, height: 'mid', reach: 140, kind: 'normal', strength: 'medium' }), // Jodan uchi (A1 hit 4): high strike finisher ends chudan kamae, +1/-5, NO knockdown
    jab5: mv({ startup: 10, active: 3, recovery: 18, hitstun: 19, blockstun: 13, dmg: 8, height: 'mid', reach: 145, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable in the 4-hit string)
    kick1: mv({ startup: 6, active: 2, recovery: 11, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 125, kind: 'normal', strength: 'light' }), // Short horizontal strike (A2 hit 1): staff choked up, baton range, K is a staff strike never a kick, +2/-3
    kick2: mv({ startup: 7, active: 2, recovery: 12, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 130, kind: 'normal', strength: 'light' }), // Short thrust (A2 hit 2): choked grip other end, +2/-3
    kick3: mv({ startup: 9, active: 3, recovery: 16, hitstun: 18, blockstun: 12, dmg: 7, height: 'mid', reach: 135, kind: 'normal', strength: 'medium' }), // Furiage uchi (A2 hit 3): upward rising strike launcher, feet PLANTED, not an uppercut, 0/-6
    kick4: mv({ startup: 8, active: 3, recovery: 14, hitstun: 17, blockstun: 11, dmg: 7, height: 'low', reach: 140, kind: 'normal', strength: 'medium' }), // Gedan uchi (A2 hit 4): low strike finisher planted, LOW, +1/-5
    kick5: mv({ startup: 10, active: 3, recovery: 18, hitstun: 19, blockstun: 13, dmg: 8, height: 'low', reach: 140, kind: 'normal', strength: 'heavy' }), // chain hit 5 (unreachable)
    crouchPunch: mv({ startup: 9, active: 3, recovery: 14, hitstun: 22, blockstun: 13, dmg: 9, height: 'mid', reach: 140, kind: 'normal', strength: 'medium', antiAir: true, invuln: { vs: 'air', from: 0, to: 5 } }), // S4 dip frame (03-4-1) as cr. attack: deep knee dip staff low, anti-air, +6/-3
    sweep: mv({ startup: 11, active: 3, recovery: 24, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 155, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // Gedan nuki tsuki (A3 hit 3 frame): low spear thrust, -14, hard KD — the real knockdown
    overhead: mv({ startup: 22, active: 3, recovery: 16, hitstun: 20, blockstun: 14, dmg: 10, height: 'high', reach: 145, kind: 'normal', strength: 'medium' }), // Jodan uchi (A1 hit 4 frame), TAGGED high, reactable 22f, +2/-4
    stepKick: mv({ startup: 9, active: 3, recovery: 13, hitstun: 17, blockstun: 11, dmg: 8, height: 'low', reach: 150, kind: 'normal', strength: 'medium' }), // Gedan uchi stepping in (A3 hit 1 frame): K is LOW staff only, +2/-4, NO knockdown
    uppercut: mv({ startup: 7, active: 3, recovery: 32, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 140, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Furiage Uchi DP STRIKE: rising staff, feet STAY PLANTED, AA invuln 1-10f airborne only, -23, soft KD, chip — NOT a dragon punch
    cyclone: mv({ startup: 8, active: 12, recovery: 26, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Harai Uke PARRY: sweeping block, 12f catch high/mid only, never vs lows/throws/projectiles, never a reflect
    slam: mv({ startup: 14, active: 3, recovery: 28, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Arm-Bar Takedown command grab: staff lever, grappler row dmg 14 reach 85, hard KD, long whiff recovery
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 145, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Bo Rekka light: advancing RUSH STRIKE grappler shape (12f/4f/20f, -8, soft KD, chip), NOT a projectile
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 14, height: 'mid', reach: 150, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Bo Rekka heavy: RUSH STRIKE, chip, NOT a projectile (-10)
    airJab: mv({ startup: 6, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 140, kind: 'air', strength: 'light', antiAir: true }), // ONE downward jodan uchi at apex (flagged game invention)
    airKick: mv({ startup: 8, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 145, kind: 'air', strength: 'medium' }), // downward jodan uchi at apex; K in air is staff, NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Sora — rushdown, Ninjutsu / twin kunai (characters/sora-hayashi.md).
  // HP 88, walk 215, dmg x0.85, 3f jab class, thrusts 3-5f +3 hit / -1
  // block, sweep 9f -13 hard KD, overhead 20f high tsuki, one air dash
  // per jump, TRUE cross-up air kick (shared with Kage only). NO
  // projectile anywhere: her ->+L is the advancing Twin Fang double
  // thrust (12f startup, 4f active, 20f recovery, -8 block, soft KD —
  // the grappler/brawler rule, MECHANICS.md §1.3). Slot mapping
  // (MECHANICS.md §1.8):
  //   uppercut slot (L)      -> S4 Rising Fang (DP — a STRIKE in this
  //                            engine; a rising thrust, NOT a dragon
  //                            punch; feet STAY PLANTED, AA invuln
  //                            1-10f vs AIRBORNE ONLY, -17 block)
  //   cyclone slot (<-+L)    -> S2 Smoke Veil EVADE (kind 'evade', NEW
  //                            — NOT a parry, the bible says so
  //                            explicitly; steps back during the 12f
  //                            active window and melee hits whiff
  //                            inside it, see tryMeleeHit)
  //   slam slot (v+L)        -> S3 Ring Drag COMMAND GRAB (kind
  //                            'throw'; the rope at full length — the
  //                            ONLY move where it is)
  //   blast slots (->+L)     -> S1 Twin Fang rekka RUSH STRIKES, light
  //                            + heavy (NOT a projectile, NOT split)
  //   A3/A4 are atlas-only, as with Akira's A3/A4. The A3 chain's
  //   knockdown-on-hit-3 is atlas-only too: kick4 has no KD for Sora,
  //   the ↓+K sweep is the real hard KD.
  const SORA_MOVES = {
    jab1: mv({ startup: 3, active: 2, recovery: 8, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // twin thrust (A1 hit 1): 3f, +3 hit / -1 block
    jab2: mv({ startup: 4, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // twin thrust (A1 hit 2)
    jab3: mv({ startup: 4, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // twin thrust (A1 hit 3)
    jab4: mv({ startup: 5, active: 3, recovery: 11, hitstun: 16, blockstun: 12, dmg: 7, height: 'mid', reach: 100, kind: 'normal', strength: 'medium' }), // twin thrust finisher (A1 hit 4)
    jab5: mv({ startup: 5, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 100, kind: 'normal', strength: 'medium' }), // unreachable in the 4-hit string; defined for completeness
    kick1: mv({ startup: 6, active: 3, recovery: 11, hitstun: 15, blockstun: 10, dmg: 5, height: 'mid', reach: 120, kind: 'normal', strength: 'light' }), // hook and pull (A2 hit 1)
    kick2: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 6, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }), // hook and pull (A2 hit 2)
    kick3: mv({ startup: 7, active: 3, recovery: 13, hitstun: 17, blockstun: 11, dmg: 7, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }), // hook and pull (A2 hit 3)
    kick4: mv({ startup: 9, active: 4, recovery: 15, hitstun: 19, blockstun: 12, dmg: 10, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }), // crow line double slash (A2 hit 4 / A4 finisher): NO knockdown — the A-string finishers are slashes, not KDs; the A3 chain's KD is atlas-only
    kick5: mv({ startup: 10, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 10, height: 'mid', reach: 120, kind: 'normal', strength: 'heavy' }), // unreachable in the 4-hit string; defined for completeness
    crouchPunch: mv({ startup: 6, active: 3, recovery: 12, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 105, kind: 'normal', strength: 'light', antiAir: true, invuln: { vs: 'air', from: 0, to: 5 } }), // 6P-style (Mei-Lin pattern): S4 dip frame (03-4-1) as the cr. attack, upper-body invuln 1-6f vs air, +0/-4
    sweep: mv({ startup: 9, active: 3, recovery: 22, hitstun: 0, blockstun: 11, dmg: 8, height: 'low', reach: 120, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // low sweep (A3 frame 0): -13 on block, hard KD — the real knockdown
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 105, kind: 'normal', strength: 'medium' }), // high tsuki (A1 frame 4): reactable 20f
    stepKick: mv({ startup: 8, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 130, kind: 'normal', strength: 'medium' }), // raven flow dash-in (B1 frame 0): +3/-3
    uppercut: mv({ startup: 6, active: 3, recovery: 26, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Rising Fang as the DP STRIKE: -17 on block, AA invuln 1-10f vs AIRBORNE ONLY, feet stay planted (a rising thrust, NOT a dragon punch)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'evade', strength: 'light', retreat: true }), // S2 Smoke Veil EVADE: 12f window, steps back 260px/s, melee hits whiff inside it — NOT a parry, no invuln (see tryMeleeHit); dmg 0, so the v0.7.7 non-hit rule also applies
    slam: mv({ startup: 5, active: 3, recovery: 24, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Ring Drag command grab: resolves through tryThrowHit (tech window applies); close range only
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Twin Fang rekka, light: RUSH STRIKE, NOT a projectile (-8 on block)
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 14, height: 'mid', reach: 135, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Twin Fang rekka, heavy: RUSH STRIKE, NOT a projectile (-10 on block; blockstun 19, not the archetype 14, so adv() reports the bible's -10)
    airJab: mv({ startup: 4, active: 6, recovery: 0, hitstun: 13, blockstun: 9, dmg: 4, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 6, active: 99, recovery: 0, hitstun: 17, blockstun: 13, dmg: 8, height: 'high', reach: 120, kind: 'air', strength: 'medium', crossup: true }), // active until landing; deep = more advantage, capped +8 on block; TRUE cross-up (shared with Kage only)
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Kenji — zoner, Chain whip / rope dart (characters/kenji-watanabe.md).
  // HP 90, walk 165, dmg x0.90, chain strikes +2 hit / -2 block, dash
  // forward the shortest in the game (one short step) and dash back the
  // longest (one long gliding step). NO projectile anywhere: his ->+L is
  // the advancing Nine Sections rekka (12f light / 14f heavy, rush
  // strikes, soft KD — the grappler/brawler rule, MECHANICS.md §1.3).
  // Slot mapping (MECHANICS.md §1.9):
  //   uppercut slot (L)      -> S4 Rising Dart (DP — a STRIKE in this
  //                            engine; a rising dart strike, NOT a dragon
  //                            punch; deep knee dip, chain circling low,
  //                            feet STAY PLANTED, AA invuln 1-12f vs
  //                            AIRBORNE ONLY, -20 block, soft KD)
  //   cyclone slot (<-+L)    -> S2 Coil Guard PARRY (kind 'parry', the
  //                            Mei-Lin v0.7.2 kind, reused — no engine
  //                            change: tryMeleeHit resolves a parry
  //                            defender generically, 8-12f active,
  //                            high/mid only, never projectile reflect)
  //   slam slot (v+L)        -> S3 Long Drag COMMAND GRAB (kind 'throw';
  //                            14f startup, 200px reach — the longest
  //                            grab in the game, the chain's reach not
  //                            arm's length; 10 damage, SOFT knockdown:
  //                            the drag does not slam them; longest
  //                            recovery in the game on miss)
  //   blast slots (->+L)     -> S1 Nine Sections rekka RUSH STRIKES,
  //                            light + heavy (NOT a projectile, NOT split)
  //   A3/A4 are atlas-only, as with Sora/Akira. The A3 chain's
  //   knockdown-on-hit-3 is atlas-only too: kick4 has no KD for Kenji,
  //   the ↓+K sweep is the real hard KD. A2 hit 1 (wrap arm) is dmg 0
  //   — the v0.7.7 non-hit rule: it connects, deals nothing, no stun,
  //   and the chain continues.
  const KENJI_MOVES = {
    jab1: mv({ startup: 5, active: 2, recovery: 9, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 180, kind: 'normal', strength: 'light' }), // dart thrust (A1 hit 1): +2 hit / -2 block
    jab2: mv({ startup: 5, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 180, kind: 'normal', strength: 'light' }), // dart slash low (A1 hit 2)
    jab3: mv({ startup: 6, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 6, height: 'mid', reach: 180, kind: 'normal', strength: 'light' }), // dart thrust high (A1 hit 3)
    jab4: mv({ startup: 6, active: 3, recovery: 11, hitstun: 15, blockstun: 11, dmg: 7, height: 'mid', reach: 180, kind: 'normal', strength: 'medium' }), // retrieval pull finisher (A1 hit 4)
    jab5: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 12, dmg: 8, height: 'mid', reach: 180, kind: 'normal', strength: 'medium' }), // unreachable in the 4-hit string; defined for completeness
    kick1: mv({ startup: 8, active: 3, recovery: 12, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 170, kind: 'normal', strength: 'light' }), // wrap arm (A2 hit 1): NO HIT YET — dmg 0, the v0.7.7 non-hit rule: connects, deals nothing, no stun, chain continues
    kick2: mv({ startup: 8, active: 3, recovery: 13, hitstun: 17, blockstun: 13, dmg: 6, height: 'mid', reach: 170, kind: 'normal', strength: 'medium' }), // pull (A2 hit 2)
    kick3: mv({ startup: 8, active: 3, recovery: 14, hitstun: 18, blockstun: 14, dmg: 7, height: 'mid', reach: 170, kind: 'normal', strength: 'medium' }), // thrust (A2 hit 3)
    kick4: mv({ startup: 9, active: 4, recovery: 15, hitstun: 20, blockstun: 16, dmg: 10, height: 'mid', reach: 170, kind: 'normal', strength: 'medium' }), // release + retrieval (A2 hit 4): NO knockdown — the A-string finishers are strikes, not KDs; the A3 chain's KD is atlas-only
    kick5: mv({ startup: 10, active: 4, recovery: 16, hitstun: 21, blockstun: 17, dmg: 10, height: 'mid', reach: 170, kind: 'normal', strength: 'heavy' }), // unreachable in the 4-hit string; defined for completeness
    crouchPunch: mv({ startup: 9, active: 4, recovery: 14, hitstun: 23, blockstun: 13, dmg: 9, height: 'mid', reach: 150, kind: 'normal', strength: 'medium', antiAir: true }), // S4 dip frame (03-4-1) as the cr. attack: +6/-4
    sweep: mv({ startup: 10, active: 3, recovery: 22, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 170, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // chain sweep low (A3 frame 0): -12 on block, hard KD — the real knockdown
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 150, kind: 'normal', strength: 'medium' }), // high thrust (A1 frame 2): reactable 20f, +2/-4
    stepKick: mv({ startup: 9, active: 3, recovery: 12, hitstun: 16, blockstun: 10, dmg: 8, height: 'mid', reach: 160, kind: 'normal', strength: 'medium' }), // slash from the circle (A4 frame 1): +2/-4
    uppercut: mv({ startup: 6, active: 3, recovery: 29, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 11 } }), // S4 Rising Dart as the DP STRIKE: -20 on block, AA invuln 1-12f vs AIRBORNE ONLY, feet stay planted (a rising dart strike, NOT a dragon punch)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Coil Guard PARRY: 8-12f catch window, high/mid only, never vs lows/throws/projectiles, never a projectile reflect; success stuns the attacker 30f (see tryMeleeHit)
    slam: mv({ startup: 14, active: 3, recovery: 24, hitstun: 0, blockstun: 0, dmg: 10, height: 'throw', reach: 200, kind: 'throw', strength: 'medium', knockdown: 'soft', unblockable: true }), // S3 Long Drag command grab: resolves through tryThrowHit (tech window applies); 200px reach — the chain's reach, not arm's length; SOFT knockdown (the drag does not slam them); longest recovery in the game on miss
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Nine Sections rekka, light: RUSH STRIKE, NOT a projectile (-8 on block)
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 14, height: 'mid', reach: 135, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Nine Sections rekka, heavy: RUSH STRIKE, NOT a projectile (-10 on block; blockstun 19, not the archetype 14, so adv() reports the bible's -10)
    airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 115, kind: 'air', strength: 'medium' }), // active until landing; deep = more advantage, capped +8 on block; NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Min-jun — rushdown, Taekwondo / spinning kicks (characters/min-jun-park.md).
  // HP 88, walk 215, dmg x0.85, jab 3f class, bandal kicks fast/safe,
  // spins slow start-up (12-16f) with big damage/recovery. NO projectile
  // anywhere: his ->+L is the advancing Hunting Hawk double kick (12f
  // light / 14f heavy, rush strikes, soft KD — the grappler/brawler
  // rule, MECHANICS.md §1.3). NO air dash, NO cross-up air kick.
  // Slot mapping (MECHANICS.md §1.10):
  //   uppercut slot (L)      -> S2 Sky Rocket (DP — a STRIKE in this
  //                            engine; a rising knee-to-kick, NOT a dragon
  //                            punch; feet STAY PLANTED, AA invuln 1-12f vs
  //                            AIRBORNE ONLY, -20 block, soft KD)
  //   cyclone slot (<-+L)    -> S1 Dwi Huryeo Chagi (a STRIKE, kind
  //                            'special' — a spinning hook kick at head
  //                            height, the bible's justified high-kick
  //                            exception; 14f startup, -13 block)
  //   slam slot (v+L)        -> S3 Tornado Sweep (a LOW STRIKE, kind
  //                            'special' — a spinning low sweep, grounded,
  //                            HARD KD; NOT a command grab)
  //   blast slots (->+L)     -> S4 Hunting Hawk RUSH STRIKES, light +
  //                            heavy (NOT a projectile, NOT split)
  //   A3/A4 are atlas-only, as with Sora/Akira/Kenji. The A3 chain's
  //   knockdown-on-hit-3 is atlas-only too: kick4 has no KD for Min-jun,
  //   the ↓+K sweep is the real hard KD. B4 hit 1 (chamber feint) is
  //   dmg 0 — the v0.7.7 non-hit rule: it connects, deals nothing, no
  //   stun, and the chain continues. The overhead →+J does NOT use the
  //   head kick (01-4-4) — the bible bans high kicks as normals, so it
  //   uses 01-2-2 (ap chagi, body height, tagged high).
  const MINJUN_MOVES = {
    jab1: mv({ startup: 3, active: 2, recovery: 8, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 120, kind: 'normal', strength: 'light' }), // bandal chagi (A1 hit 1): 3f class, fast/safe — his fastest normals are kicks, and J plays kicks
    jab2: mv({ startup: 4, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 120, kind: 'normal', strength: 'light' }), // bandal chagi (A1 hit 2)
    jab3: mv({ startup: 4, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 6, height: 'mid', reach: 120, kind: 'normal', strength: 'light' }), // bandal chagi (A1 hit 3)
    jab4: mv({ startup: 5, active: 3, recovery: 11, hitstun: 16, blockstun: 12, dmg: 7, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }), // dollyo chagi finisher (A1 hit 4)
    jab5: mv({ startup: 5, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }), // unreachable in the 4-hit string; defined for completeness
    kick1: mv({ startup: 6, active: 3, recovery: 11, hitstun: 15, blockstun: 10, dmg: 5, height: 'mid', reach: 125, kind: 'normal', strength: 'light' }), // mireo chagi push (A2 hit 1)
    kick2: mv({ startup: 7, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 6, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // mireo chagi push (A2 hit 2)
    kick3: mv({ startup: 7, active: 3, recovery: 13, hitstun: 17, blockstun: 11, dmg: 7, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // mireo chagi push (A2 hit 3)
    kick4: mv({ startup: 9, active: 4, recovery: 15, hitstun: 19, blockstun: 12, dmg: 10, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // dollyo finisher (A2 hit 4): NO knockdown — the A-string finishers are strikes, not KDs; the A3 chain's KD is atlas-only
    kick5: mv({ startup: 10, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 10, height: 'mid', reach: 125, kind: 'normal', strength: 'heavy' }), // unreachable in the 4-hit string; defined for completeness
    crouchPunch: mv({ startup: 6, active: 3, recovery: 12, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 105, kind: 'normal', strength: 'light', antiAir: true }), // S2 dip frame (03-2-1) as the cr. attack: a rising-knee dip, anti-air
    sweep: mv({ startup: 9, active: 3, recovery: 22, hitstun: 0, blockstun: 11, dmg: 8, height: 'low', reach: 120, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // low dollyo to the thigh (A3 frame 0): -13 on block, hard KD — the real knockdown
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 120, kind: 'normal', strength: 'medium' }), // ap chagi (A2 frame 1), body height, TAGGED high — the bible bans high kicks as normals, so the head kick (01-4-4) is never used here
    stepKick: mv({ startup: 8, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 130, kind: 'normal', strength: 'medium' }), // ap chagi advancing (S4 frame 1): dash-in kick
    uppercut: mv({ startup: 6, active: 3, recovery: 29, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 11 } }), // S2 Sky Rocket as the DP STRIKE: -20 on block, AA invuln 1-12f vs AIRBORNE ONLY, feet stay planted (a rising knee-to-kick, NOT a dragon punch)
    cyclone: mv({ startup: 14, active: 4, recovery: 24, hitstun: 24, blockstun: 14, dmg: 12, height: 'high', reach: 140, kind: 'special', strength: 'special', chip: true }), // S1 Dwi Huryeo Chagi as a STRIKE: spinning hook kick at head height (the bible's justified high-kick exception), -13 on block, big recovery — NOT a parry, NOT an evade, NOT a grab
    slam: mv({ startup: 13, active: 4, recovery: 24, hitstun: 24, blockstun: 14, dmg: 12, height: 'low', reach: 150, kind: 'special', strength: 'special', chip: true, knockdown: 'hard' }), // S3 Tornado Sweep as a LOW STRIKE: spinning low sweep, grounded, HARD KD — NOT a command grab, NOT a slam; -13 on block, KD on hit
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S4 Hunting Hawk, light: RUSH STRIKE, NOT a projectile (-8 on block)
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 14, height: 'mid', reach: 135, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S4 Hunting Hawk, heavy: RUSH STRIKE, NOT a projectile (-10 on block; blockstun 19, not the archetype 14, so adv() reports the bible's -10)
    airJab: mv({ startup: 4, active: 6, recovery: 0, hitstun: 13, blockstun: 9, dmg: 4, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 6, active: 99, recovery: 0, hitstun: 17, blockstun: 13, dmg: 8, height: 'high', reach: 120, kind: 'air', strength: 'medium' }), // active until landing; deep = more advantage, capped +8 on block; NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Hana — mix-up, Hapkido / knives and joint locks (characters/hana-lee.md).
  // HP 92, walk 190, dmg x0.90, jab 4f class, high/low + strike/throw
  // gates, parry into a command grab. NO projectile anywhere: her ->+L
  // is the advancing Dan Do Rekka (12f light / 14f heavy, rush strikes,
  // soft KD — the grappler/brawler rule, MECHANICS.md §1.3). NO air
  // dash, NO cross-up air kick. Slot mapping (MECHANICS.md §1.11):
  //   uppercut slot (L)      -> S4 Low Heel Spin (DP — a STRIKE in this
  //                            engine; a rising low spin, feet STAY
  //                            PLANTED, AA invuln 1-10f vs AIRBORNE ONLY,
  //                            -20 block, soft KD)
  //   cyclone slot (<-+L)    -> S2 Won Parry (kind 'parry' — the Mei-Lin
  //                            Chi Sao precedent: 8f startup, 12f catch
  //                            window, high/mid only, never vs lows/
  //                            throws/projectiles; success stuns the
  //                            attacker 30f; deals NO damage)
  //   slam slot (v+L)        -> S3 Viper Lock (a COMMAND GRAB, kind
  //                            'throw' — 14f startup, dmg 12, reach 85,
  //                            hard KD, 8f tech window, unblockable;
  //                            the 12 is a judgment call, her damage
  //                            engine, between Mei-Lin's 10 and Yuki's 14)
  //   blast slots (->+L)     -> S1 Dan Do Rekka RUSH STRIKES, light +
  //                            heavy (NOT a projectile, NOT split)
  //   A3/A4 are atlas-only, as with Sora/Akira/Kenji/Min-jun. The A3
  //   chain's knockdown-on-hit-3 is atlas-only too: the ↓+K sweep is
  //   the real hard KD. Damage-0 chain openers (v0.7.7 non-hit rule):
  //   A2 hit 1 (circular parry deflect) is dmg 0 — it connects, deals
  //   nothing, no stun, and the chain continues. B1 hit 1, B2 hits
  //   1-2 and B4 hit 1 are dmg 0 in the atlas the same way (finisher
  //   path skips 0-damage frames, the Kenji B1 precedent).
  const HANA_MOVES = {
    jab1: mv({ startup: 4, active: 2, recovery: 8, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Viper Bite hit 1 (A1): 4f class — knife thrust, fast/safe
    jab2: mv({ startup: 4, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Viper Bite hit 2 (A1)
    jab3: mv({ startup: 5, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Viper Bite hit 3 (A1, palm-heel — open lock hand, see atlas known_flaws)
    jab4: mv({ startup: 5, active: 3, recovery: 11, hitstun: 16, blockstun: 12, dmg: 7, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }), // Viper Bite hit 4 (A1, diagonal cut)
    jab5: mv({ startup: 5, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }), // unreachable in the 4-hit string; defined for completeness
    kick1: mv({ startup: 7, active: 3, recovery: 11, hitstun: 15, blockstun: 10, dmg: 0, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Kul Nut Key hit 1 (A2): circular parry deflect, dmg 0 — the v0.7.7 non-hit rule: it connects, deals nothing, no stun, and the chain continues
    kick2: mv({ startup: 8, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'medium' }), // Kul Nut Key hit 2 (A2, wrist press)
    kick3: mv({ startup: 8, active: 3, recovery: 13, hitstun: 17, blockstun: 11, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'medium' }), // Kul Nut Key hit 3 (A2)
    kick4: mv({ startup: 9, active: 4, recovery: 15, hitstun: 19, blockstun: 12, dmg: 7, height: 'mid', reach: 100, kind: 'normal', strength: 'medium' }), // Kul Nut Key hit 4 (A2): NO knockdown — the A-string finishers are strikes, not KDs; the A3 chain's KD is atlas-only
    kick5: mv({ startup: 10, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 8, height: 'mid', reach: 100, kind: 'normal', strength: 'heavy' }), // unreachable in the 4-hit string; defined for completeness
    crouchPunch: mv({ startup: 6, active: 3, recovery: 12, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 105, kind: 'normal', strength: 'light', antiAir: true }), // S4 dip frame (03-4-1) as the cr. attack: a deep knee dip, anti-air, 0/-4
    sweep: mv({ startup: 9, active: 3, recovery: 22, hitstun: 0, blockstun: 11, dmg: 8, height: 'low', reach: 115, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // low sweep to the ankle (A3 frame 2, 01-3-3): -13 on block, hard KD — the real knockdown
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 105, kind: 'normal', strength: 'medium' }), // diagonal cut (A1 hit 4, 01-1-4), TAGGED high, +2/-4
    stepKick: mv({ startup: 8, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 130, kind: 'normal', strength: 'medium' }), // thrust half-step (A1 hit 1, 01-1-1): +3/-3, the longest normal
    uppercut: mv({ startup: 6, active: 3, recovery: 29, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Low Heel Spin as the DP STRIKE: -20 on block, AA invuln 1-10f vs AIRBORNE ONLY, feet stay planted (a rising low spin, NOT a dragon punch)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'parry', strength: 'light' }), // S2 Won Parry: 12f catch window, high/mid only, never vs lows/throws/projectiles; success stuns the attacker 30f (see tryMeleeHit)
    slam: mv({ startup: 14, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 12, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S3 Viper Lock as the COMMAND GRAB: 14f startup, dmg 12 (judgment call — her damage engine), reach 85, hard KD, 8f tech window
    blastLight: mv({ startup: 12, active: 4, recovery: 20, hitstun: 23, blockstun: 15, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Dan Do Rekka, light: RUSH STRIKE, NOT a projectile (-8 on block)
    blastHeavy: mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 19, dmg: 14, height: 'mid', reach: 135, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true }), // S1 Dan Do Rekka, heavy: RUSH STRIKE, NOT a projectile (-10 on block; blockstun 19, not the archetype 14, so adv() reports the bible's -10)
    airJab: mv({ startup: 4, active: 6, recovery: 0, hitstun: 13, blockstun: 9, dmg: 4, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 6, active: 99, recovery: 0, hitstun: 17, blockstun: 13, dmg: 8, height: 'high', reach: 120, kind: 'air', strength: 'medium' }), // active until landing; deep = more advantage, capped +8 on block; NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 8, height: 'throw', reach: 70, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // Tae — grappler, Ssireum / boxing, weighted gloves
  // (characters/tae-kim.md). GRAPPLER, HP 115, walk 145, dmg x1.15,
  // jab 6f class. Slot mapping (MECHANICS.md §1.12):
  //   uppercut slot (L)      -> S4 Bull Uppercut (DP STRIKE, a real
  //                            boxing uppercut, feet planted, AA invuln
  //                            1-10f vs AIRBORNE ONLY, -20 block, soft KD)
  //   cyclone slot (<-+L)    -> S2 Bull Guard (kind 'armour' — NEW:
  //                            8f startup, 12f active, 24f recovery, 0
  //                            dmg; advances at walk speed 145 px/s
  //                            during the window, absorbs ONE high/mid
  //                            melee hit, then spent; NOT a parry)
  //   slam slot (v+L)        -> S3 Andari Sweep (LOW STRIKE, kind
  //                            'special': 13f startup, dmg 12, hard KD,
  //                            -13 block)
  //   blast slots (->+L)     -> S1 Deulbaejigi COMMAND GRAB, BOTH slots
  //                            the same single-form grab (14f startup,
  //                            dmg 14, reach 85, hard KD, 8f tech window)
  //   A3/A4 are atlas-only. The A3 chain's knockdown-on-hit-3 is
  //   atlas-only too: the ↓+K sweep is the real hard KD. Damage-0
  //   chain openers (v0.7.7 non-hit rule): A2 hit 1 (collar grip) is
  //   dmg 0 — it connects, deals nothing, no stun, and the chain
  //   continues. A2 hit 3 (baedjigi) is a REAL kind-'throw' chain hit
  //   (Yuki A-string precedent); hit 4 WHIFFS (foe down after the
  //   throw), so A2 deals 22 HP. B1 hits 3-4, B2 hit 4, B3 hit 4 are
  //   REAL kind-'throw' finisher frames (v0.7.6); B1 hit 4 whiffs
  //   (foe down after hit 3), so B1 deals 16 HP. B4 is ALL STRIKES
  //   (its hit-3 baedjigi staggers, it does not throw down).
  const TAE_MOVES = {
    jab1: mv({ startup: 6, active: 2, recovery: 9, hitstun: 12, blockstun: 8, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Bull Rush hit 1 (A1): jab, lead glove (opener, fastest, half-step in)
    jab2: mv({ startup: 6, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Bull Rush hit 2 (A1): cross, rear glove (link, straight punch)
    jab3: mv({ startup: 7, active: 2, recovery: 10, hitstun: 13, blockstun: 9, dmg: 6, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Bull Rush hit 3 (A1): hook, lead glove (link, hooks around the guard)
    jab4: mv({ startup: 7, active: 3, recovery: 11, hitstun: 16, blockstun: 11, dmg: 7, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }), // Bull Rush hit 4 (A1): uppercut, rear glove (finisher, rising punch to the chin, ends in guard)
    jab5: mv({ startup: 7, active: 3, recovery: 12, hitstun: 14, blockstun: 10, dmg: 8, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }), // unreachable in the 4-hit string; defined for completeness
    kick1: mv({ startup: 6, active: 3, recovery: 12, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }), // Satba Grip hit 1 (A2): collar grip, dmg 0 — the v0.7.7 non-hit rule: it connects, deals nothing, no stun, and the chain continues
    kick2: mv({ startup: 8, active: 3, recovery: 13, hitstun: 17, blockstun: 13, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'medium' }), // Satba Grip hit 2 (A2): jab, free glove while holding the collar (link)
    kick3: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // Satba Grip hit 3 (A2): baedjigi, hip lift-and-throw — a REAL kind-'throw' chain hit (Yuki A-string precedent: hold D between hits to stay in the 85px grab range)
    kick4: mv({ startup: 9, active: 3, recovery: 15, hitstun: 19, blockstun: 12, dmg: 8, height: 'mid', reach: 100, kind: 'normal', strength: 'medium' }), // Satba Grip hit 4 (A2): stomping forearm — WHIFFS by design (foe down after the hit-3 throw, downed invulnerability, the Yuki-B1 pattern)
    kick5: mv({ startup: 10, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 10, height: 'mid', reach: 100, kind: 'normal', strength: 'heavy' }), // unreachable in the 4-hit string; defined for completeness
    crouchPunch: mv({ startup: 9, active: 3, recovery: 14, hitstun: 22, blockstun: 13, dmg: 9, height: 'mid', reach: 105, kind: 'normal', strength: 'medium', antiAir: true }), // S4 dip frame (03-4-1) as the cr. attack: a deep knee dip, anti-air
    sweep: mv({ startup: 10, active: 3, recovery: 22, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 115, kind: 'normal', strength: 'medium', knockdown: 'hard' }), // low sweep to the ankle (A3 frame 1, 01-3-1): -12 on block, hard KD — the real knockdown
    overhead: mv({ startup: 20, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 105, kind: 'normal', strength: 'medium' }), // uppercut (A1 hit 4, 01-1-4), a REAL boxing uppercut, TAGGED high, +2/-4
    stepKick: mv({ startup: 9, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }), // jab stepping in (B3 frame 1, 02-3-1): +3/-3, the advancing normal
    uppercut: mv({ startup: 6, active: 3, recovery: 29, hitstun: 28, blockstun: 11, dmg: 12, height: 'high', reach: 120, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 9 } }), // S4 Bull Uppercut as the DP STRIKE: -20 on block, AA invuln 1-10f vs AIRBORNE ONLY, feet stay planted (rises on toes, does not jump)
    cyclone: mv({ startup: 8, active: 12, recovery: 24, hitstun: 0, blockstun: 0, dmg: 0, height: 'mid', reach: 0, kind: 'armour', strength: 'light', advance: 145 }), // S2 Bull Guard: 12f active window, advances at walk speed (145 px/s) and absorbs ONE high/mid melee hit (no damage, no hitstun, 7px pushback), then spent; NOT a parry (see tryMeleeHit)
    slam: mv({ startup: 13, active: 4, recovery: 24, hitstun: 24, blockstun: 14, dmg: 12, height: 'low', reach: 150, kind: 'special', strength: 'special', chip: true, knockdown: 'hard' }), // S3 Andari Sweep as the LOW STRIKE: two quick leg hooks at ankle height, -13 on block, HARD KD (the Min-jun S3 low-strike precedent — a strike, NOT a command grab)
    blastLight: mv({ startup: 14, active: 3, recovery: 24, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S1 Deulbaejigi as the COMMAND GRAB: 14f startup, dmg 14 (grappler archetype), reach 85, hard KD, 8f tech window
    blastHeavy: mv({ startup: 14, active: 3, recovery: 24, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }), // S1 Deulbaejigi, heavy slot — IDENTICAL to blastLight: S1 has a single form, so there is no light/heavy distinction (recorded in MECHANICS.md §1.12)
    airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
    airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 115, kind: 'air', strength: 'medium' }), // active until landing; the downward elbow drop at the apex; NO cross-up
    throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: 14, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
  };
  // structure, numbers from the archetype (jab/kick/sweep/overhead/DP
  // startups) with the standard advantage targets. A fighter's blast slot
  // is a projectile ('proj') or an advancing rush strike ('rush') per
  // their archetype — flavour names come from ROSTER.md.
  function buildArchetypeMoves(def) {
    const a = ARCHETYPES[def.archetype] || ARCHETYPES.balanced;
    const rush = a.blast === 'rush';
    return {
      jab1: mv({ startup: a.jab, active: 2, recovery: 9, hitstun: 13, blockstun: 9, dmg: 4, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
      jab2: mv({ startup: a.jab + 1, active: 2, recovery: 10, hitstun: 14, blockstun: 10, dmg: 5, height: 'mid', reach: 100, kind: 'normal', strength: 'light' }),
      jab3: mv({ startup: a.jab + 1, active: 2, recovery: 10, hitstun: 15, blockstun: 10, dmg: 6, height: 'mid', reach: 105, kind: 'normal', strength: 'light' }),
      jab4: mv({ startup: a.jab + 2, active: 3, recovery: 11, hitstun: 16, blockstun: 11, dmg: 7, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }),
      jab5: mv({ startup: a.jab + 2, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 105, kind: 'normal', strength: 'medium' }),
      kick1: mv({ startup: a.kick, active: 3, recovery: 12, hitstun: 16, blockstun: 11, dmg: 5, height: 'mid', reach: 115, kind: 'normal', strength: 'light' }),
      kick2: mv({ startup: a.kick + 1, active: 3, recovery: 13, hitstun: 17, blockstun: 12, dmg: 6, height: 'mid', reach: 115, kind: 'normal', strength: 'medium' }),
      kick3: mv({ startup: a.kick + 1, active: 3, recovery: 14, hitstun: 18, blockstun: 12, dmg: 7, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }),
      kick4: mv({ startup: a.kick + 2, active: 3, recovery: 15, hitstun: 19, blockstun: 12, dmg: 5, height: 'mid', reach: 120, kind: 'normal', strength: 'medium' }),
      kick5: mv({ startup: a.kick + 3, active: 4, recovery: 16, hitstun: 20, blockstun: 13, dmg: 10, height: 'mid', reach: 120, kind: 'normal', strength: 'heavy' }),
      crouchPunch: mv({ startup: a.dp + 3, active: 4, recovery: 14, hitstun: 22, blockstun: 13, dmg: 9, height: 'mid', reach: 110, kind: 'normal', strength: 'medium', antiAir: true }),
      sweep: mv({ startup: a.sweep, active: 3, recovery: 21, hitstun: 0, blockstun: 12, dmg: 9, height: 'low', reach: 115, kind: 'normal', strength: 'medium', knockdown: 'hard' }),
      overhead: mv({ startup: a.oh, active: 3, recovery: 15, hitstun: 19, blockstun: 13, dmg: 9, height: 'high', reach: 100, kind: 'normal', strength: 'medium' }),
      stepKick: mv({ startup: a.kick + 2, active: 3, recovery: 12, hitstun: 17, blockstun: 11, dmg: 8, height: 'mid', reach: 125, kind: 'normal', strength: 'medium' }),
      uppercut: mv({ startup: a.dp, active: 4, recovery: 30, hitstun: 28, blockstun: 12, dmg: 13, height: 'high', reach: 115, kind: 'special', strength: 'special', chip: true, antiAir: true, knockdown: 'soft', invuln: { vs: 'air', from: 0, to: 11 } }),
      cyclone: mv({ startup: 12, active: 6, recovery: 20, hitstun: 22, blockstun: 14, dmg: 12, height: 'high', reach: 140, kind: 'special', strength: 'special', chip: true }),
      slam: mv({ startup: 14, active: 4, recovery: 24, hitstun: 24, blockstun: 14, dmg: 18, height: 'low', reach: 150, kind: 'special', strength: 'special', chip: true, knockdown: 'soft' }),
      blastLight: rush
        ? mv({ startup: 12, active: 4, recovery: 20, hitstun: 22, blockstun: 14, dmg: 12, height: 'mid', reach: 130, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true })
        : mv({ startup: 14, active: 0, recovery: 20, hitstun: 16, blockstun: 14, dmg: 10, height: 'mid', reach: 0, kind: 'projectile', strength: 'special', chip: true, projSpeed: 320 }),
      blastHeavy: rush
        ? mv({ startup: 14, active: 4, recovery: 26, hitstun: 24, blockstun: 14, dmg: 14, height: 'mid', reach: 135, kind: 'special', strength: 'special', chip: true, knockdown: 'soft', rush: true })
        : mv({ startup: 12, active: 0, recovery: 32, hitstun: 18, blockstun: 14, dmg: 12, height: 'mid', reach: 0, kind: 'projectile', strength: 'special', chip: true, projSpeed: 480 }),
      airJab: mv({ startup: 5, active: 6, recovery: 0, hitstun: 14, blockstun: 10, dmg: 5, height: 'high', reach: 105, kind: 'air', strength: 'light', antiAir: true }),
      airKick: mv({ startup: 7, active: 99, recovery: 0, hitstun: 18, blockstun: 14, dmg: 9, height: 'high', reach: 115, kind: 'air', strength: 'medium', crossup: !!a.crossup }),
      throw: mv({ startup: 5, active: 3, recovery: 20, hitstun: 0, blockstun: 0, dmg: a.throwDmg, height: 'throw', reach: a.throwRange, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true }),
    };
  }
  // Per-fighter stats from archetype (Ember/Kage keep their exact values).
  function fighterStats(def) {
    if (def.key === 'ember') return { hp: 100, walk: 165, jumpV: -640, dmgMul: 1.0, airDash: false, crossup: false };
    if (def.key === 'kage') return { hp: 88, walk: 215, jumpV: -680, dmgMul: 0.85, airDash: true, crossup: true };
    if (def.key === 'mei-lin') return { hp: 88, walk: 215, jumpV: -680, dmgMul: 0.85, airDash: false, crossup: true };
    if (def.key === 'renji') return { hp: 100, walk: 175, jumpV: -660, dmgMul: 1.0, airDash: false, crossup: false };
    if (def.key === 'akira') return { hp: 105, walk: 170, jumpV: -660, dmgMul: 1.05, airDash: false, crossup: false };
    if (def.key === 'yuki') return { hp: 115, walk: 145, jumpV: -660, dmgMul: 1.15, airDash: false, crossup: false };
    if (def.key === 'daichi') return { hp: 120, walk: 140, jumpV: -660, dmgMul: 1.15, airDash: false, crossup: false };
    if (def.key === 'sora') return { hp: 88, walk: 215, jumpV: -680, dmgMul: 0.85, airDash: true, crossup: true };
    if (def.key === 'kenji') return { hp: 90, walk: 165, jumpV: -660, dmgMul: 0.90, airDash: false, crossup: false };
    if (def.key === 'min-jun') return { hp: 88, walk: 215, jumpV: -680, dmgMul: 0.85, airDash: false, crossup: false };
    if (def.key === 'hana') return { hp: 92, walk: 190, jumpV: -660, dmgMul: 0.90, airDash: false, crossup: false };
    if (def.key === 'tae') return { hp: 115, walk: 145, jumpV: -660, dmgMul: 1.15, airDash: false, crossup: false };
    if (def.key === 'soo-ah') return { hp: 88, walk: 215, jumpV: -680, dmgMul: 0.85, airDash: false, crossup: false };
    if (def.key === 'jae') return { hp: 105, walk: 170, jumpV: -660, dmgMul: 1.05, airDash: false, crossup: false };
    if (def.key === 'eun') return { hp: 85, walk: 220, jumpV: -680, dmgMul: 0.85, airDash: false, crossup: false }; // assassin stats, but NO air dash/cross-up (bible override)
    if (def.key === 'dong-hyuk') return { hp: 105, walk: 170, jumpV: -660, dmgMul: 1.05, airDash: false, crossup: false }; // brawler stats (Akira/Jae's); second-slowest walk in the faction after Tae
    if (def.key === 'rei') return { hp: 100, walk: 175, jumpV: -660, dmgMul: 1.0, airDash: false, crossup: false }; // shoto stats (Renji's), but NO fireball — the bible §1.3 override
    if (def.key === 'kazuo') return { hp: 90, walk: 165, jumpV: -660, dmgMul: 0.90, airDash: false, crossup: false }; // zoner stats (Kenji's), but NO projectile — karate pokes + one point-blank shot
    if (def.key === 'mika') return { hp: 88, walk: 215, jumpV: -680, dmgMul: 0.85, airDash: false, crossup: true }; // rushdown stats, cross-up air jab, but NO projectile and NO kicks — bible §1.3 override
    if (def.key === 'takeshi') return { hp: 115, walk: 145, jumpV: -660, dmgMul: 1.15, airDash: false, crossup: false }; // grappler row (bible pick over tank), NO projectile, staff reach
    const a = ARCHETYPES[def.archetype] || ARCHETYPES.balanced;
    return { hp: a.hp, walk: a.walk, jumpV: -660, dmgMul: a.dmgMul, airDash: !!a.airDash, crossup: !!a.crossup };
  }
  function fighterMoves(def) {
    if (def.key === 'ember') return EMBER_MOVES;
    if (def.key === 'kage') return KAGE_MOVES;
    if (def.key === 'mei-lin') return MEILIN_MOVES;
    if (def.key === 'renji') return RENJI_MOVES;
    if (def.key === 'akira') return AKIRA_MOVES;
    if (def.key === 'yuki') return YUKI_MOVES;
    if (def.key === 'daichi') return DAICHI_MOVES;
    if (def.key === 'sora') return SORA_MOVES;
    if (def.key === 'kenji') return KENJI_MOVES;
    if (def.key === 'min-jun') return MINJUN_MOVES;
    if (def.key === 'hana') return HANA_MOVES;
    if (def.key === 'tae') return TAE_MOVES;
    if (def.key === 'soo-ah') return SOOAH_MOVES;
    if (def.key === 'jae') return JAE_MOVES;
    if (def.key === 'eun') return EUN_MOVES;
    if (def.key === 'dong-hyuk') return DONGHYUK_MOVES;
    if (def.key === 'rei') return REI_MOVES;
    if (def.key === 'kazuo') return KAZUO_MOVES;
    if (def.key === 'mika') return MIKA_MOVES;
    if (def.key === 'takeshi') return TAKESHI_MOVES;
    return buildArchetypeMoves(def);
  }
  // Test hooks (headless verification reads these, never the UI).
  window.FG_ROSTER = ROSTER;
  window.FG_FACTIONS = FACTIONS;
  window.FG_ARCHETYPES = ARCHETYPES;
  window.FG_MOVES = { ember: EMBER_MOVES, kage: KAGE_MOVES, 'mei-lin': MEILIN_MOVES, renji: RENJI_MOVES, akira: AKIRA_MOVES, yuki: YUKI_MOVES, daichi: DAICHI_MOVES, sora: SORA_MOVES, kenji: KENJI_MOVES, 'min-jun': MINJUN_MOVES, hana: HANA_MOVES, tae: TAE_MOVES, 'soo-ah': SOOAH_MOVES, jae: JAE_MOVES, eun: EUN_MOVES, 'dong-hyuk': DONGHYUK_MOVES, rei: REI_MOVES, kazuo: KAZUO_MOVES, mika: MIKA_MOVES, takeshi: TAKESHI_MOVES };
  window.FG_MOVES_FOR = (key) => fighterMoves(FIGHTERS[key]);
  window.FG_STATS_FOR = (key) => fighterStats(FIGHTERS[key]);
  window.FG_ADV = adv;
  window.FG_CONSTS = { INPUT_BUFFER_F, PREJUMP_F, LAND_F, WAKE_INVULN_F, THROW_TECH_F, THROW_INVULN_F, KNOCKDOWN_SOFT_F, KNOCKDOWN_HARD_F, DELAYED_WAKE_F, DASH_F, DASH_CANCEL_F, HITSTOP, COMBO_WINDOW_MS };

  /* ------------------------------------------------------------ assets */
  const TEX = {};
  let assetsLoaded = false, assetsLoading = false;
  // v0.7.1 — startup loading screen: REAL progress, not a fake timer.
  // loadState tracks the actual files being fetched: 100 sprite sheets
  // (Ember + Kage + Mei-Lin + Renji + Akira + Yuki + Daichi + Sora + Kenji + Min-jun + Hana + Tae + Soo-ah + Jae + Eun + Dong-hyuk + Rei + Kazuo + Mika + Takeshi × 5) + 4 stage images = 104 assets. The 22
  // stand-in fighters are canvas-drawn at runtime — they are NOT loading
  // assets and never count toward the bar. Test hook: window.FG_LOAD.
  const loadState = { total: 0, done: 0, failed: [], current: '' };
  window.FG_LOAD = loadState;
  function updateLoadUI() {
    const fill = document.getElementById('load-fill');
    if (!fill) return; // overlay already gone (e.g. later loadAssets calls)
    const pctN = loadState.total ? Math.round(loadState.done / loadState.total * 100) : 0;
    fill.style.width = pctN + '%';
    const pct = document.getElementById('load-pct');
    if (pct) pct.textContent = 'Loading… ' + loadState.done + '/' + loadState.total + ' · ' + pctN + '%';
    const asset = document.getElementById('load-asset');
    if (asset) asset.textContent = loadState.current ? 'Loading ' + loadState.current + '…' : 'Starting up…';
    const fail = document.getElementById('load-fail');
    if (fail) fail.textContent = loadState.failed.length
      ? 'Couldn’t load: ' + loadState.failed.join(', ') + ' — continuing without them.'
      : '';
  }
  function loadAssets(cb, onProgress) {
    if (assetsLoaded) return cb();
    if (assetsLoading) { const t = setInterval(() => { if (assetsLoaded) { clearInterval(t); cb(); } }, 100); return; }
    assetsLoading = true;
    const jobs = [];
    const LOAD_LABELS = { ember: 'Ember', kage: 'Kage', 'mei-lin': 'Mei-Lin', renji: 'Renji', akira: 'Akira', yuki: 'Yuki', daichi: 'Daichi', sora: 'Sora', kenji: 'Kenji', 'min-jun': 'Min-jun', hana: 'Hana', tae: 'Tae', 'soo-ah': 'Soo-ah', jae: 'Jae', eun: 'Eun', 'dong-hyuk': 'Dong-hyuk', rei: 'Rei', kazuo: 'Kazuo', mika: 'Mika', takeshi: 'Takeshi' };
    ['ember', 'kage', 'mei-lin', 'renji', 'akira', 'yuki', 'daichi', 'sora', 'kenji', 'min-jun', 'hana', 'tae', 'soo-ah', 'jae', 'eun', 'dong-hyuk', 'rei', 'kazuo', 'mika', 'takeshi'].forEach((k) => ['01-simple-combos', '02-special-combos', '03-special-moves', '04-movement-defense', '05-walk']
      .forEach((s) => jobs.push({ name: k + '_' + s, url: FIGHTERS[k].dir + s + '.png', label: LOAD_LABELS[k] + ' ' + s + ' sprites' })));
    STAGES.forEach((s, i) => jobs.push({ name: 'stage_' + i, url: s.file, label: s.name + ' stage' }));
    loadState.total = jobs.length; loadState.done = 0; loadState.failed = [];
    loadState.current = jobs.length ? jobs[0].label : '';
    if (onProgress) onProgress();
    let left = jobs.length;
    const finishOne = (job) => {
      loadState.done++;
      loadState.current = job.label;
      if (onProgress) onProgress(); // render 100% BEFORE the callback moves on
      if (--left === 0) { assetsLoaded = true; cb(); }
    };
    jobs.forEach((job) => {
      // One retry, then give up and continue WITHOUT that asset — the
      // bar must never hang. A failed sheet lands as TEX[name] = null,
      // exactly as the old onerror path did; the failure is named on the
      // loading screen in plain words (updateLoadUI, above).
      const attempt = (retried) => {
        const img = new Image();
        img.onload = () => { TEX[job.name] = new Texture(img); finishOne(job); };
        img.onerror = () => {
          if (!retried) { attempt(true); return; }
          TEX[job.name] = null;
          loadState.failed.push(job.label);
          finishOne(job);
        };
        img.src = job.url;
      };
      attempt(false);
    });
  }
  function beep(game, freq, dur, type, slide, vol) {
    try { game.audio.beep({ freq: freq, dur: dur, type: type || 'square', slide: slide || 0, volume: vol === undefined ? 0.12 : vol }); } catch (e) { /* garnish */ }
  }
  function hpColor(hp, max) { const r = hp / max; return r > 0.5 ? '#4ade80' : r > 0.25 ? '#ffd23e' : '#ff4a4a'; }

  // Atlas lookup: animation name -> { frames: [{tex, sx, sy}], durations, damage }
  // Real fighters only (Ember/Kage). Stand-ins never touch the atlases.
  function buildAnims(fighter) {
    const out = {};
    const atlas = fighter.atlas;
    const frameByName = {};
    atlas.frames.forEach((f) => { frameByName[f.name] = f; });
    atlas.animations.forEach((a) => {
      out[a.name] = {
        name: a.name,
        frames: a.frames.map((fn, i) => {
          const f = frameByName[fn];
          // v0.7.15 EXTENSION RULE (FRAMEWORK.md §2.12): a frame may
          // carry an ext rect {w,h,dx,dy} — the source rect extends
          // past the nominal 512 cell so the body keeps full scale.
          // Absent/null ext = plain 512 cell, exactly as before.
          return { tex: TEX[fighter.key + '_' + f.sheet], sx: f.cell[0], sy: f.cell[1], ext: (a.ext && a.ext[i]) || null };
        }),
        durations: a.durations_ms, damage: a.damage, loop: !!a.loop, notes: a.notes || '',
        kinds: a.kinds || null, hitstun: a.hitstun || null,
        // v0.7.15: per-frame knockdown for finisher STRIKE frames
        // ('' = none, 'hard'/'soft' = knockdown), parallel to damage
        // like kinds. Only Soo-ah's B2 carries it.
        knockdowns: a.knockdowns || null,
      };
    });
    // Ember's atlas has no idle animation (17 entries); synthesize one from
    // the duck row's standing frame so the fighter is never invisible.
    if (!out.idle) {
      const f = frameByName['04-movement-defense-1-1'];
      if (f) out.idle = { name: 'idle', frames: [{ tex: TEX[fighter.key + '_04-movement-defense'], sx: f.cell[0], sy: f.cell[1] }], durations: [0], damage: null, loop: false, notes: 'Synthesized: duck-row stand frame.' };
    }
    return out;
  }

  // v0.7 — low/mid/high is WIRED UP (was a stub since v0.2). The move
  // table IS the height table now: every move carries its height, and
  // takeHit() resolves blocking against it. Heights:
  //   high — overheads, jump-ins, DPs: stand block beats it, crouch block loses.
  //   mid  — most punches/kicks, fireballs: blocked standing OR crouching.
  //   low  — sweeps, ground slams: crouch block beats it, stand block loses.
  //   throw — unblockable, short range, techable (see tryThrow).
  function resolveAttackHeight(move) { return move.height || 'mid'; }

  /* ------------------------------------------------------------ menu */
  // Menu flow: MODE (Arcade tournament / VS CPU single fight) ->
  // FIGHTER (all 42, grouped by faction) -> STAGE -> fight.
  // Tournament: a 5-opponent ladder, one from each of the other five
  // factions, difficulty ramping EASY -> NORMAL -> NORMAL -> HARD -> HARD.
  function ladderFor(playerKey) {
    const pf = FIGHTERS[playerKey].faction;
    const others = [0, 1, 2, 3, 4, 5].filter((f) => f !== pf);
    const picks = others.map((f) => {
      const members = ROSTER.filter((d) => d.faction === f);
      return members[Math.floor(Math.random() * members.length)].key;
    });
    return picks;
  }
  class MenuScene extends Scene {
    constructor() {
      super();
      this.kind = 'menu';
      this.fIdx = 0; this.sIdx = 0; this.dIdx = 1; this.step = 0; this.loading = false;
      this.showDiff = false; this.diffPick = 1;
      this.mode = null; // 'arcade' | 'versus'
      this.tourney = null; // { ladder: [keys], idx: 0, wins: 0 } while in arcade
      this._vsCpu = null; // versus opponent, picked once per fighter pick
      this._arcadeLadder = null; // arcade ladder, rolled once per fighter pick
    }
    enter() {
      this.uiEl = document.createElement('div');
      this.uiEl.className = 'ui-root';
      this.game.container.appendChild(this.uiEl);
      this.vroot = new Root(this.uiEl);
      window.__FG = this; // test hook: the current scene (menu or fight)
      this.sync();
    }
    exit() { if (this.uiEl) this.uiEl.remove(); window.__FG = null; }
    // Gamepad: poll every frame so a controller plugged in (or pulled
    // out) while sitting on the menu refreshes the status line at once.
    // Re-sync ONLY when the connection state changed — never every frame.
    update(dt) { if (Pad.poll()) this.sync(); }
    // Plain status line, shown on every menu step. Short on purpose —
    // the full mapping lives in README.md and the step-0 help block.
    padLine() {
      return h('p', { className: 'foot', style: { color: Pad.connected ? '#4ade80' : '#8a7a9e' } },
        Pad.connected
          ? '🎮 Controller connected — ' + Pad.shortId() + ' (P1). D-pad / left stick move · A jump · X punch · Y kick · RB special · LB dash · B throw · LT block · Start pause.'
          : 'No controller connected — keyboard (J/K/L) or touch controls. Plug in an Xbox controller and it just works.');
    }
    spriteStyle(k) {
      // Idle frame = 04-movement-defense R1C4. Show that cell as a CSS sprite.
      // The sheet path comes from the roster entry's dir, NOT from the key:
      // 'mei-lin' lives in assets/meilin/ (no hyphen), and building the
      // path from the key 404'd her select-screen sprite (v0.7.2 fix).
      const sheet = k === 'ember' ? { w: 2560, h: 2560 } : { w: 2048, h: 2560 };
      const s = 190 / CELL;
      return {
        backgroundImage: 'url(' + FIGHTERS[k].dir + '04-movement-defense.png)',
        backgroundSize: (sheet.w * s) + 'px ' + (sheet.h * s) + 'px',
        backgroundPosition: (-3 * CELL * s) + 'px 0px',
      };
    }
    diffPopup() {
      if (!this.showDiff) return null;
      return h('div', { className: 'popup-backdrop', onPointerDown: () => { this.showDiff = false; this.sync(); } },
        h('div', { className: 'popup', onPointerDown: (e) => e.stopPropagation() },
          h('h3', {}, 'CPU DIFFICULTY'),
          h('p', { className: 'sub' }, 'Pick a level, then APPLY.'),
          DIFFS.map((d, i) =>
            h('button', { className: 'diff-opt' + (i === this.diffPick ? ' sel' : ''), onPointerDown: () => { this.diffPick = i; this.sync(); } },
              h('b', {}, d.name), h('span', {}, DIFF_DESC[i]))),
          h('div', { className: 'row' },
            h('button', { className: 'ghost', onPointerDown: () => { this.showDiff = false; this.sync(); } }, 'CANCEL'),
            h('button', { className: 'big', onPointerDown: () => { this.dIdx = this.diffPick; this.showDiff = false; this.sync(); } }, 'APPLY'))));
    }
    fighterCard(d) {
      const st = fighterStats(d);
      const sel = ROSTER[this.fIdx].key === d.key;
      const real = d.sprite === 'real';
      return h('button', { className: 'fcard' + (sel ? ' sel' : '') + (real ? ' real' : ''), onPointerDown: () => { this.fIdx = ROSTER.indexOf(d); this.sync(); } },
        real
          ? h('span', { className: 'fsprite', style: this.spriteStyle(d.key) })
          : h('span', { className: 'fstandin', style: { background: d.color, borderColor: d.accent } }, h('span', { className: 'finit' }, d.name.slice(0, 2))),
        h('span', { className: 'fnm' }, d.name + (d.nick ? ' ' + d.nick : '')),
        h('span', { className: 'fti' }, d.style + ' · ' + d.weapon),
        h('span', { className: 'farch' }, d.archetype.toUpperCase() + ' · HP ' + st.hp + ' · ' + (real ? 'REAL SPRITES' : 'SPRITE COMING')),
        h('span', { className: 'fmv' }, d.desc));
    }
    sync() {
      const f = ROSTER[this.fIdx];
      let body;
      if (this.step === 0) {
        // MODE SELECT
        body = h('div', { className: 'menu-card' },
          h('h1', {}, h('span', { className: 'ember' }, 'FIGHTING'), ' ', h('span', { className: 'kage' }, 'UNIVERSE')),
          h('p', { className: 'tag' }, '42 FIGHTERS · 6 FACTIONS · EASTERN URBAN — HONG KONG / TOKYO / SEOUL'),
          h('div', { className: 'mode-row' },
            h('button', { className: 'mode-pick', onPointerDown: () => { this.mode = 'arcade'; this.step = 1; this.sync(); } },
              h('b', {}, 'ARCADE — TOURNAMENT'),
              h('span', {}, 'Fight a 5-opponent ladder across the factions. Gang vs gang, company vs company, everyone vs the cops. Best of 3 rounds, 99 seconds. Win all five and take the city.')),
            h('button', { className: 'mode-pick', onPointerDown: () => { this.mode = 'versus'; this.step = 1; this.sync(); } },
              h('b', {}, 'VS CPU — SINGLE FIGHT'),
              h('span', {}, 'One fight, your pick of fighter and stage. CPU plays the other one. Practice your wake-ups, mix-ups and anti-airs.'))),
          h('div', { className: 'help' },
            h('p', {}, h('b', {}, 'How to fight: '), 'A/D or ←/→ walk · W/Space jump (4f pre-jump) · S or ▼ duck — crouch while blocking for a LOW block (beats sweeps) · hold Back to block · Shift dash · J punch · K kick — one press = ONE hit: press J/K again quickly (within 0.3s) to continue the combo · ↓+J crouch attack (Ember\'s anti-air heavy) · ↓+K sweep (low, hard knockdown) · →+J overhead (beats crouch block) · →+K step kick · J+K together or T = throw (tech with your own throw) · L special (alone = uppercut, ↓+L ground slam, →+L blast, ↓→+L heavy blast, ←+L cyclone). Kage and Sora only: Shift in the air = air dash. Land a punch/kick chain, then press L while they reel for a special-combo finisher.'),
            h('p', {}, h('b', {}, 'Xbox controller: '), 'D-pad or left stick move · A jump · X punch · Y kick · RB special (hold a direction for slam / blast / cyclone) · LB dash (Kage and Sora: air dash) · B throw · LT block (hold) · Start pause. Right stick, RT and Back/View do nothing.'),
            h('p', {}, h('b', {}, 'The match: '), 'Best of 3 rounds, 99-second timer. Chip damage only from specials — and chip can never KO. Throws are unblockable but techable. Wake up blocking, delay-tech, backdash, jump, or eat the meaty.')),
          this.padLine(),
          h('p', { className: 'foot' }, 'v0.7.22 · Fighting Universe · traditional 2D fighting — flat ground, no platforms, no stocks'));
      } else if (this.step === 1) {
        // FIGHTER SELECT — all 42, grouped by faction
        body = h('div', { className: 'menu-card wide' },
          h('h1', {}, h('span', { className: 'ember' }, 'PICK'), ' ', h('span', { className: 'kage' }, 'YOUR FIGHTER')),
          h('p', { className: 'tag' }, (this.mode === 'arcade' ? 'ARCADE TOURNAMENT · ' : 'VS CPU · ') + 'CPU: ' + DIFFS[this.dIdx].name + ' — tap ⚙ to change. Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah and Jae have real sprite sheets; the other 28 are temporary stand-in drawings — real art comes one fighter at a time.'),
          FACTIONS.map((fac, fi) =>
            h('div', { className: 'faction-block' },
              h('h3', { style: { color: fac.color } }, fac.name + ' — ' + fac.sub),
              h('div', { className: 'fgrid' }, ROSTER.filter((d) => d.faction === fi).map((d) => this.fighterCard(d))))),
          h('div', { className: 'row' },
            h('button', { className: 'ghost', onPointerDown: () => { this.step = 0; this.sync(); } }, '← BACK'),
            h('button', { className: 'ghost', onPointerDown: () => { this.diffPick = this.dIdx; this.showDiff = true; this.sync(); } }, '⚙ CPU: ' + DIFFS[this.dIdx].name),
            h('button', { className: 'big', onPointerDown: () => { this.step = 2; this.sync(); } }, 'CHOOSE STAGE →')),
          this.padLine(),
          h('p', { className: 'foot' }, 'Selected: ' + f.name + ' ' + (f.nick || '') + ' — ' + f.style + ', ' + f.weapon + ', ' + f.archetype + '. HP ' + fighterStats(f).hp + '.'));
      } else if (this.step === 2) {
        // STAGE SELECT — the opponent is picked ONCE (versus: a random
        // fighter, not the player; arcade: the current ladder rung), so
        // the name on this screen is the fighter you actually fight.
        let cpuKey;
        if (this.mode === 'arcade') {
          const ladder = this.tourney ? this.tourney.ladder : (this._arcadeLadder || (this._arcadeLadder = ladderFor(f.key)));
          cpuKey = ladder[this.tourney ? this.tourney.idx : 0];
        } else {
          if (!this._vsCpu || this._vsCpu === f.key) {
            const pool = ROSTER.filter((d) => d.key !== f.key);
            this._vsCpu = pool[Math.floor(Math.random() * pool.length)].key;
          }
          cpuKey = this._vsCpu;
        }
        const cpu = FIGHTERS[cpuKey];
        body = h('div', { className: 'menu-card' },
          h('h1', {}, h('span', { className: 'ember' }, 'PICK'), ' ', h('span', { className: 'kage' }, 'A STAGE')),
          h('p', { className: 'tag' }, 'You are ' + f.name + ' · Opponent: ' + cpu.name + ' (' + cpu.style + ') · ' + DIFFS[this.dIdx].name + '.'),
          h('div', { className: 'stage-grid' }, STAGES.map((s, i) =>
            h('button', { className: 'stage-pick' + (i === this.sIdx ? ' sel' : ''), onPointerDown: () => { this.sIdx = i; this.sync(); } },
              h('img', { src: s.file, alt: s.name }),
              h('span', { className: 'sn' }, s.name + ' — ' + s.note)))),
          h('button', { className: 'big', disabled: this.loading, onPointerDown: () => {
            if (this.loading) return;
            this.loading = true; this.sync();
            if (this.mode === 'arcade' && !this.tourney) {
              this.tourney = { ladder: this._arcadeLadder || ladderFor(f.key), idx: 0, wins: 0, playerKey: f.key };
            }
            loadAssets(() => this.game.scenes.replace(new FightScene(f.key, cpuKey, this.sIdx, this.dIdx, this.mode === 'arcade' ? this.tourney : null)));
          } }, this.loading ? 'LOADING…' : 'FIGHT ON ' + STAGES[this.sIdx].name.toUpperCase()),
          h('button', { className: 'ghost', onPointerDown: () => { this.step = 1; this.sync(); } }, '← BACK TO FIGHTERS'),
          this.padLine());
      }
      this.vroot.render(h('div', { className: 'menu' }, body,
        h('button', { className: 'gear-btn', onPointerDown: () => { this.diffPick = this.dIdx; this.showDiff = true; this.sync(); } }, '⚙'),
        this.diffPopup()));
    }
  }

  /* ------------------------------------------------------------ fighter */
  class Fighter extends Entity {
    constructor(def, x, facing, isCPU) {
      super(x, 0);
      this.def = def; this.facing = facing; this.isCPU = isCPU;
      const st = fighterStats(def);
      this.stats = st;
      this.maxHp = st.hp; this.hp = st.hp; this.wins = 0;
      this.moves = fighterMoves(def);
      this.dmgMul = st.dmgMul; this.airDashOK = st.airDash; this.crossupOK = st.crossup;
      this.frame = 0; // v0.7: frame counter — one update() call = one frame (fixed 60Hz step)
      this.state = 'idle';
      this.move = null; this.moveName = null; this.moveF = 0; this.moveHitDone = false;
      this.anim = null; this.animIdx = 0; this.finisher = false; this.finisherIdx = 0;
      this.vy = 0; this.air = false; this.feetY = 0;
      this.stunF = 0; this.blockstunF = 0; this.invulnF = 0; this.throwInvulnF = 0;
      this.spCdF = 0; this.dashCdF = 0; this.dashF = 0; this.dashDir = 1; this.dashAnim = 'dash_forward';
      this.downF = 0; this.landF = 0; this.prejumpF = 0;
      this.comboCount = 0; this.lastHitAt = -9;
      this.ducking = false; this.blocking = false; this.walkAnimT = 0;
      this.buf = []; // v0.7 input buffer: [{action, frame}] — 6f window, see bufferPush
      this.lastThrowPressF = -999;
      this.airMove = null; this.airMoveF = 0; this.airAttackUsed = false; this.airDashUsed = false;
      this.jumpStartSide = 0; this.airDashF = 0;
      // v0.4 COMBO RULE state (unchanged in v0.7): comboStep = index of the
      // NEXT hit in the string (0 = no chain open); comboKind; comboWindowUntil
      // (game.time the chain window closes); comboQueue (presses queued mid-hit).
      this.comboStep = 0; this.comboKind = null; this.comboWindowUntil = 0;
      this.comboQueue = []; this.attackSingle = false; this.comboIsLast = false;
      // v0.7.13 FIGHT LOG bookkeeping (observation only — never read by
      // game logic): _walkDir = last logged walk direction ('toward' /
      // 'away' / 0), _downStartF = frame the current knockdown began,
      // _evadedName = moveName of a move already logged as evaded (so
      // its move-end whiff is not double-logged).
      this._walkDir = 0; this._downStartF = 0; this._evadedName = null; this.armourSpent = false; // v0.7.14 — Bull Guard: one absorb per use, reset in startMove
      this.anims = def.sprite === 'real' ? buildAnims(def) : null;
      this.input = { left: false, right: false, down: false, up: false, punch: false, kick: false, special: false, block: false, dash: false, throw: false };
      this.prev = { up: false, punch: false, kick: false, special: false, dash: false, throw: false };
      this.groundY = 0;
    }
    setGround(y) { this.groundY = y; this.feetY = y; this.y = y; }
    idleAnim() { return this.anims ? this.anims.idle : null; }
    // --- v0.7 input buffer (6f). A press made during blockstun, recovery,
    // hitstop or knockdown is remembered and fires on the first valid
    // frame — including reversals (a DP buffered during blockstun comes
    // out on the first frame after blockstun ends). Expired entries drop.
    bufferPush(action) {
      if (this.buf.length >= 3) return;
      if (this.buf.some((b) => b.action === action)) return;
      this.buf.push({ action: action, frame: this.frame });
    }
    bufferTry(foe, scene) {
      while (this.buf.length) {
        const b = this.buf[0];
        if (this.frame - b.frame > INPUT_BUFFER_F) { this.buf.shift(); continue; }
        this.buf.shift();
        if (this.doEdgeAction(b.action, foe, scene)) return true;
      }
      return false;
    }
    // --- frame-data helpers ---
    // Frame semantics (MECHAINCS.md §1): moveF counts attack updates since
    // startMove, starting at 1 on the first attack update. The hitbox is
    // present on frames [startup, startup+active) — i.e. the hitbox appears
    // ON the stated startup frame. The move occupies updates
    // 1..(startup+active+recovery-1): the last startup frame doubles as
    // the first active frame, so total updates = S+A+R-1 and the advantage
    // formula adv = stun - (recovery + active - 1) holds exactly.
    moveTotal(m) { return m.startup + m.active + m.recovery; }
    // --- actions ---
    // Map a generic move onto the real fighter's atlas animation.
    // No new poses: each new use reuses the closest existing frame
    // (MECHAINCS.md §8 lists every reuse; a move with no fitting frame
    // uses the closest frame and is flagged for a drawn frame later).
    atlasForMove(name) {
      const a = this.anims;
      if (!a) return null;
      const k = this.def.key;
      if (k === 'takeshi') {
        // Takeshi (characters/takeshi-ono.md): S1 Bo Rekka rush strikes
        // in both blast slots (NOT a projectile); S2 harai uke parry,
        // S3 arm-bar command grab, S4 furiage DP strike feet planted.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_takeshi_furiage_uchi, phase: true }; // S4 DP STRIKE
          case 'cyclone': return { anim: a.special_2_takeshi_harai_uke, phase: true }; // S2 PARRY
          case 'slam': return { anim: a.special_3_takeshi_arm_bar_takedown, phase: true }; // S3 grab reach 85
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_takeshi_bo_rekka, phase: true }; // S1 rush, NOT projectile
          case 'crouchPunch': return { anim: a.special_4_takeshi_furiage_uchi, idx: 0 }; // S4 dip frame
          case 'sweep': return { anim: a.simple_combo_3_takeshi_gedan_line, idx: 2 }; // gedan nuki tsuki hard KD
          case 'overhead': return { anim: a.simple_combo_1_takeshi_chudan_line, idx: 3 }; // jodan uchi tagged high
          case 'stepKick': return { anim: a.simple_combo_3_takeshi_gedan_line, idx: 0 }; // gedan uchi low stepping in
          case 'airJab': return { anim: a.jump, idx: 2 }; // ONE downward jodan uchi apex
          case 'airKick': return { anim: a.jump, idx: 2 }; // same apex strike, no cross-up
          case 'throw': return { anim: a.special_3_takeshi_arm_bar_takedown, idx: 0 }; // S3 reach pose — flagged
          default: return null;
        }
      }
      if (k === 'mika') {
        // Mika (characters/mika-ito.md): S1 Circuit Rekka rush strikes
        // in both blast slots (NOT a projectile — bible §1.3 override);
        // S2 slip parry, S3 clinch command grab, S4 rear uppercut DP
        // strike. NO KICKS: sweep/stepKick are low body punches.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_mika_rear_uppercut, phase: true }; // S4 Rear Uppercut DP STRIKE, feet planted
          case 'cyclone': return { anim: a.special_2_mika_slip_counter, phase: true }; // S2 Slip Counter PARRY
          case 'slam': return { anim: a.special_3_mika_clinch, phase: true }; // S3 Clinch (kind 'throw', reach 80)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_mika_circuit_rekka, phase: true }; // S1 Circuit Rekka rush strikes, NOT a projectile
          case 'crouchPunch': return { anim: a.special_4_mika_rear_uppercut, idx: 0 }; // S4 dip frame as cr. attack
          case 'sweep': return { anim: a.simple_combo_2_mika_hook_line, idx: 2 }; // rear hook to the body IS A2 hit 3 — low body punch, hard KD
          case 'overhead': return { anim: a.simple_combo_2_mika_hook_line, idx: 0 }; // lead hook, tagged high
          case 'stepKick': return { anim: a.simple_combo_3_mika_body_work, idx: 1 }; // cross to the body stepping in (A3 hit 2), low
          case 'airJab': return { anim: a.jump, idx: 2 }; // ONE jab at the apex
          case 'airKick': return { anim: a.jump, idx: 2 }; // cross-up jab — same apex frame, K is still a punch
          case 'throw': return { anim: a.special_3_mika_clinch, idx: 0 }; // S3 tie-up pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'kazuo') {
        // Kazuo (characters/kazuo-soryu.md): S1 Point-Blank is a close
        // melee strike in both blast slots (identical), NOT a projectile;
        // S2 parry, S3 command grab, S4 age zuki DP strike.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_kazuo_age_zuki, phase: true }; // S4 Age Zuki DP STRIKE, feet planted
          case 'cyclone': return { anim: a.special_2_kazuo_shuto_uke_parry, phase: true }; // S2 Shuto Uke PARRY
          case 'slam': return { anim: a.special_3_kazuo_collar_grab, phase: true }; // S3 Collar Grab (kind 'throw', reach 80)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_kazuo_point_blank, phase: true }; // S1 Point-Blank single shot, close melee, NOT a projectile
          case 'crouchPunch': return { anim: a.special_4_kazuo_age_zuki, idx: 0 }; // age zuki dip frame as cr. attack
          case 'sweep': return { anim: a.simple_combo_3_kazuo_gedan_line, idx: 2 }; // fumikomi stomp IS A3 hit 3
          case 'overhead': return { anim: a.simple_combo_2_kazuo_shuto_line, idx: 0 }; // shuto neck line, tagged high
          case 'stepKick': return { anim: a.simple_combo_3_kazuo_gedan_line, idx: 1 }; // mae geri shin poke stepping in
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 }; // ONE mae geri at the apex
          case 'throw': return { anim: a.special_3_kazuo_collar_grab, idx: 0 }; // S3 collar-reach pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'rei') {
        // Rei (characters/rei-amamiya.md): the four special slots map
        // onto her bible's S1-S4, NOT onto the generic shapes. See
        // REI_MOVES — the blast pair is NOT split and NOT a projectile
        // (bible §1.3 override: advancing nukitsuke rush strikes), the
        // DP slot (S4 Kiriage) is a STRIKE with feet planted, the
        // cyclone slot (S2 Uke Nagashi) is a PARRY, and the slam slot
        // (S3 Tsuka Ate) is a COMMAND GRAB with the blade off.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_rei_kiriage, phase: true }; // S4 Kiriage as the DP STRIKE (AA, feet planted — a rising cut, NOT a dragon punch)
          case 'cyclone': return { anim: a.special_2_rei_uke_nagashi, phase: true }; // S2 Uke Nagashi (kind 'parry', high/mid only, never a projectile reflect)
          case 'slam': return { anim: a.special_3_rei_tsuka_ate, phase: true }; // S3 Tsuka Ate (command grab, kind 'throw', blade OFF, 80px reach, hard KD)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_rei_nukitsuke_rekka, phase: true }; // S1 Nukitsuke Rekka (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.special_4_rei_kiriage, idx: 0 }; // kiriage dip frame (03-4-1) as the cr. attack
          case 'sweep': return { anim: a.simple_combo_3_rei_suriage, idx: 2 }; // gedan kesagiri low IS frame 2 of Suriage (A3 hit 3)
          case 'overhead': return { anim: a.simple_combo_1_rei_nukitsuke, idx: 3 }; // shomen giri vertical centre cut (A1 hit 4), tagged high
          case 'stepKick': return { anim: a.special_combo_4_rei_kiriage_turn, idx: 2 }; // fumikomi stomp stepping in (B4 hit 3), K is low only
          case 'airJab': return { anim: a.jump, idx: 2 };
          case 'airKick': return { anim: a.jump, idx: 1 }; // the ONE diagonal kesagiri at the apex
          case 'throw': return { anim: a.special_3_rei_tsuka_ate, idx: 0 }; // S3 hilt-reach pose as the grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'dong-hyuk') {
        // Dong-hyuk (characters/dong-hyuk-bae.md): the four special
        // slots map onto his bible's S1-S4, NOT onto the generic
        // uppercut/cyclone/slam/blast shapes. See DONGHYUK_MOVES for
        // the slot mapping — the blast pair is NOT split (light +
        // heavy are both S1 rush strikes), the DP slot (S4 Preacher's
        // Uppercut) is a STRIKE (real boxing uppercut, feet planted),
        // the cyclone slot (S2 Beads Guard) is PLANTED ARMOUR, not a
        // parry or strike, and the slam slot (S3 Collection) is a
        // COMMAND GRAB, not a strike.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_donghyuk_preachers_uppercut, phase: true }; // S4 Preacher's Uppercut as the DP STRIKE (AA, feet planted — a real boxing uppercut)
          case 'cyclone': return { anim: a.special_2_donghyuk_beads_guard, phase: true }; // S2 Beads Guard (kind 'armour', planted bat-bar block — NOT a parry)
          case 'slam': return { anim: a.special_3_donghyuk_collection, phase: true }; // S3 Collection (command grab, kind 'throw', 85px reach, hard KD)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_donghyuk_rompida_drop, phase: true }; // S1 Rompida Drop rekka (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.simple_combo_3_donghyuk_absolution, idx: 2 }; // uppercut (A3 hit 3) as the cr. attack
          case 'sweep': return { anim: a.simple_combo_4_donghyuk_collection_plate, idx: 0 }; // banda y banda low IS frame 0 of Collection Plate
          case 'overhead': return { anim: a.simple_combo_2_donghyuk_confession, idx: 3 }; // rompida overhead bat strike (A2 hit 4), tagged high
          case 'stepKick': return { anim: a.simple_combo_3_donghyuk_absolution, idx: 0 }; // low shin kick stepping in (A3 hit 1), K is low only
          case 'airJab': return { anim: a.jump, idx: 2 };
          case 'airKick': return { anim: a.jump, idx: 1 }; // the ONE downward rompida bat strike at the apex
          case 'throw': return { anim: a.special_3_donghyuk_collection, idx: 0 }; // S3 collar-reach pose as the grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'eun') {
        // Eun (characters/eun-jung.md): the four special slots map onto
        // her bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See EUN_MOVES for the slot mapping — the blast
        // pair is NOT split (light + heavy are both S1 rush strikes),
        // the DP slot (S4 Rising Claw) is a STRIKE (rising rake, feet
        // planted), the cyclone slot (S2 Kucing Evade) is a
        // height-gated EVADE, not a parry or strike, and the slam slot
        // (S3 Claw Snatch) is a COMMAND GRAB, not a strike.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_eun_rising_claw, phase: true }; // S4 Rising Claw as the DP STRIKE (AA, feet planted — NOT a dragon punch)
          case 'cyclone': return { anim: a.special_2_eun_kucing_evade, phase: true }; // S2 Kucing Evade (kind 'evade', lowProfile — high/mid whiffs, lows connect)
          case 'slam': return { anim: a.special_3_eun_claw_snatch, phase: true }; // S3 Claw Snatch (command grab, kind 'throw', 80px reach, hard KD)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_eun_harimau_rake, phase: true }; // S1 Harimau Rake rekka (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.simple_combo_4_eun_kucing_flow, idx: 1 }; // low raking cut (A4 hit 2) as the cr. attack
          case 'sweep': return { anim: a.simple_combo_2_eun_harimau_pounce, idx: 0 }; // the low sweep sapuan IS frame 0 of Harimau Pounce
          case 'overhead': return { anim: a.special_combo_2_eun_harimau_swap, idx: 0 }; // raking cut high (B2 hit 1), tagged high
          case 'stepKick': return { anim: a.simple_combo_4_eun_kucing_flow, idx: 0 }; // step-in low sweep (A4 hit 1), K is low only
          case 'airJab': return { anim: a.jump, idx: 2 };
          case 'airKick': return { anim: a.jump, idx: 1 }; // the ONE downward raking cut at the apex
          case 'throw': return { anim: a.special_3_eun_claw_snatch, idx: 0 }; // S3 hook pose as the grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'jae') {
        // Jae (characters/jae-shin.md): the four special slots map onto
        // his bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See JAE_MOVES for the slot mapping — the blast
        // pair is NOT split (light + heavy are both S3 rush strikes),
        // the DP slot (S1 Sok Ngat Rising) is a STRIKE (an uppercut
        // ELBOW, feet planted), the cyclone slot (S4 Khao Yiap) is an
        // advancing STRIKE, not a parry, and the slam slot (S2 Chap Kho
        // Clinch) is a COMMAND GRAB, not a strike.
        switch (name) {
          case 'uppercut': return { anim: a.special_1_jae_sok_ngat_rising, phase: true }; // S1 Sok Ngat Rising as the DP STRIKE (AA, feet planted — a rising uppercut elbow, NOT a dragon punch)
          case 'cyclone': return { anim: a.special_4_jae_khao_yiap, phase: true }; // S4 Khao Yiap step-up knee (advancing strike, rush)
          case 'slam': return { anim: a.special_2_jae_chap_kho_clinch, phase: true }; // S2 Chap Kho Clinch (command grab, kind 'throw', 85px reach, hard KD)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_3_jae_teep_rekka, phase: true }; // S3 Teep Rekka (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.special_1_jae_sok_ngat_rising, idx: 0 }; // S1 dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_4_jae_low_line, idx: 0 }; // the low roundhouse (te chiang) IS frame 0 of Low Line
          case 'overhead': return { anim: a.simple_combo_2_jae_plum_clinch, idx: 2 }; // uppercut elbow (A2 hit 3), tagged high
          case 'stepKick': return { anim: a.simple_combo_3_jae_teep_and_knee, idx: 0 }; // straight teep (A3 hit 1), the advancing normal
          case 'airJab': return { anim: a.jump, idx: 2 };
          case 'airKick': return { anim: a.jump, idx: 1 }; // the ONE flying knee (khao loi) at the apex
          case 'throw': return { anim: a.special_2_jae_chap_kho_clinch, idx: 0 }; // S2 open-arms tie pose as the grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'soo-ah') {
        // Soo-ah (characters/soo-ah-choi.md): the four special slots map
        // onto her bible's S1-S4, NOT onto the generic uppercut/cyclone/
        // slam/blast shapes. See SOOAH_MOVES for the slot mapping — the
        // blast pair is NOT split (light + heavy are both S1 rush
        // strikes) and the DP slot (S4 Rising Scoop) is a STRIKE, not a
        // grab; the cyclone slot (S2 Stop-Hit) is a PARRY, not a strike;
        // the slam slot (S3 Chain Trap) is a COMMAND GRAB, not a strike.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_sooah_rising_scoop, phase: true }; // S4 Rising Scoop as the DP STRIKE (AA, feet planted — a rising scoop, NOT a dragon punch)
          case 'cyclone': return { anim: a.special_2_sooah_stop_hit, phase: true }; // S2 Stop-Hit (kind 'parry')
          case 'slam': return { anim: a.special_3_sooah_chain_trap, phase: true }; // S3 Chain Trap (command grab, kind 'throw', 85px reach, hard KD)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_sooah_intercept_rekka, phase: true }; // S1 Intercept Rekka (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.special_4_sooah_rising_scoop, idx: 0 }; // S4 dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_3_sooah_stop_kick, idx: 2 }; // the low sweep IS frame 2 of Stop Kick
          case 'overhead': return { anim: a.simple_combo_1_sooah_straight_lead, idx: 3 }; // nunchaku straight strike (A1 hit 4), tagged high
          case 'stepKick': return { anim: a.simple_combo_1_sooah_straight_lead, idx: 0 }; // straight lead half-step (A1 hit 1)
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 };
          case 'throw': return { anim: a.special_3_sooah_chain_trap, idx: 0 }; // S3 chain-reach pose as the grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'tae') {
        // Tae (characters/tae-kim.md): the four special slots map onto
        // his bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See TAE_MOVES for the slot mapping — the blast
        // pair is NOT split (light + heavy are both the S1 Deulbaejigi
        // command grab) and the DP slot (S4 Bull Uppercut) is a STRIKE,
        // not a grab; the cyclone slot (S2 Bull Guard) is ARMOUR, not a
        // parry or a strike; the slam slot (S3 Andari Sweep) is a LOW
        // STRIKE, not a command grab.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_tae_bull_uppercut, phase: true }; // S4 Bull Uppercut as the DP STRIKE (AA, feet planted — a real boxing uppercut, NOT a dragon punch)
          case 'cyclone': return { anim: a.special_2_tae_bull_guard, phase: true }; // S2 Bull Guard (kind 'armour' — an armoured walk, NOT a parry)
          case 'slam': return { anim: a.special_3_tae_andari_sweep, phase: true }; // S3 Andari Sweep (low leg-hook string, grounded, HARD KD — a low strike, NOT a grab)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_tae_deulbaejigi, phase: true }; // S1 Deulbaejigi (command grab, kind 'throw', 85px reach, hard KD — BOTH slots the same single-form grab)
          case 'crouchPunch': return { anim: a.special_4_tae_bull_uppercut, idx: 0 }; // S4 dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_3_tae_andari_trip, idx: 0 }; // the low inside-leg hook IS frame 0 of Andari Trip
          case 'overhead': return { anim: a.simple_combo_1_tae_bull_rush, idx: 3 }; // uppercut (A1 hit 4), real boxing, tagged high
          case 'stepKick': return { anim: a.special_combo_3_tae_bull_charge, idx: 0 }; // jab stepping in (B3 frame 1)
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 };
          case 'throw': return { anim: a.special_1_tae_deulbaejigi, idx: 1 }; // S1 grip pose as the grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'hana') {
        // Hana (characters/hana-lee.md): the four special slots map onto
        // her bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See HANA_MOVES for the slot mapping — the blast
        // pair is NOT split (light + heavy are both S1 rush strikes) and
        // the DP slot (S4 Low Heel Spin) is a STRIKE, not a grab; the
        // cyclone slot (S2 Won Parry) is a PARRY, not a strike; the slam
        // slot (S3 Viper Lock) is a COMMAND GRAB, not a strike.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_hana_low_heel_spin, phase: true }; // S4 Low Heel Spin as the DP STRIKE (AA, feet planted — a rising low spin, NOT a dragon punch)
          case 'cyclone': return { anim: a.special_2_hana_won_parry, phase: true }; // S2 Won Parry (kind 'parry')
          case 'slam': return { anim: a.special_3_hana_viper_lock, phase: true }; // S3 Viper Lock (command grab, kind 'throw', 85px reach, hard KD)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_hana_dan_do_rekka, phase: true }; // S1 Dan Do Rekka (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.special_4_hana_low_heel_spin, idx: 0 }; // S4 dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_3_hana_gooseneck_drag, idx: 2 }; // the low sweep to the ankle IS frame 2 of Gooseneck Drag
          case 'overhead': return { anim: a.simple_combo_1_hana_viper_bite, idx: 3 }; // diagonal cut (A1 hit 4), tagged high
          case 'stepKick': return { anim: a.simple_combo_1_hana_viper_bite, idx: 0 }; // thrust half-step (A1 hit 1)
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 };
          case 'throw': return { anim: a.special_3_hana_viper_lock, idx: 0 }; // S3 reach pose as the grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'min-jun') {
        // Min-jun (characters/min-jun-park.md): the four special slots map onto
        // his bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See MINJUN_MOVES for the slot mapping — the blast
        // pair is NOT split (light + heavy are both S4 rush strikes) and
        // the DP slot (S2 Sky Rocket) is a STRIKE, not a grab; the
        // cyclone slot (S1 Dwi Huryeo Chagi) is a STRIKE, not a parry or
        // evade; the slam slot (S3 Tornado Sweep) is a LOW STRIKE, not a
        // command grab. The overhead →+J does NOT use the head kick
        // (01-4-4) — the bible bans high kicks as normals, so it uses
        // 01-2-2 (ap chagi, body height, tagged high).
        switch (name) {
          case 'uppercut': return { anim: a.special_2_minjun_sky_rocket, phase: true }; // S2 Sky Rocket as the DP STRIKE (AA, feet planted — a rising knee-to-kick, NOT a dragon punch)
          case 'cyclone': return { anim: a.special_1_minjun_dwi_huryeo, phase: true }; // S1 Dwi Huryeo Chagi (spinning hook kick at head height, the bible's justified high-kick exception)
          case 'slam': return { anim: a.special_3_minjun_tornado_sweep, phase: true }; // S3 Tornado Sweep (spinning low sweep, grounded, HARD KD — a low strike, NOT a grab)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_4_minjun_hunting_hawk, phase: true }; // S4 Hunting Hawk (advancing double kick, rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.special_2_minjun_sky_rocket, idx: 0 }; // Sky Rocket dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_3_minjun_huryeo_hook, idx: 0 }; // the low dollyo to the thigh IS frame 0 of Huryeo Hook
          case 'overhead': return { anim: a.simple_combo_2_minjun_mireo_push, idx: 1 }; // ap chagi (A2 frame 1), body height, tagged high — NOT the head kick
          case 'stepKick': return { anim: a.special_4_minjun_hunting_hawk, idx: 1 }; // ap chagi advancing (S4 frame 1)
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 };
          case 'throw': return { anim: a.simple_combo_1_minjun_bandal_barrage, idx: 0 }; // A1 bandal opener as the grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'kenji') {
        // Kenji (characters/kenji-watanabe.md): the four special slots map onto
        // his bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See KENJI_MOVES for the slot mapping — the blast
        // pair is NOT split (light + heavy are both S1 rush strikes) and
        // the DP slot (S4 Rising Dart) is a STRIKE, not a grab; the
        // cyclone slot (S2 Coil Guard) is a PARRY, not a strike.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_kenji_rising_dart, phase: true }; // S4 Rising Dart as the DP STRIKE (AA, feet planted — a rising dart strike, NOT a dragon punch)
          case 'cyclone': return { anim: a.special_2_kenji_coil_guard, phase: true }; // S2 Coil Guard parry (kind 'parry')
          case 'slam': return { anim: a.special_3_kenji_long_drag, phase: true }; // S3 Long Drag (command grab, kind 'throw', 200px reach, soft KD)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_kenji_nine_sections, phase: true }; // S1 Nine Sections rekka (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.special_4_kenji_rising_dart, idx: 0 }; // Rising Dart dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_3_kenji_low_sweep, idx: 0 }; // the chain sweep low IS frame 0 of Low Sweep
          case 'overhead': return { anim: a.simple_combo_1_kenji_long_line, idx: 2 }; // high thrust finisher
          case 'stepKick': return { anim: a.simple_combo_4_kenji_figure_eight, idx: 1 }; // slash from the circle
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 };
          case 'throw': return { anim: a.special_3_kenji_long_drag, idx: 0 }; // S3 long-drag reach as the grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'sora') {
        // Sora (characters/sora-hayashi.md): the four special slots map onto
        // her bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See SORA_MOVES for the slot mapping — the blast
        // pair is NOT split (light + heavy are both S1 rush strikes) and
        // the DP slot (S4 Rising Fang) is a STRIKE, not a grab; the
        // cyclone slot (S2 Smoke Veil) is an EVADE, not a parry.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_sora_rising_fang, phase: true }; // S4 Rising Fang as the DP STRIKE (AA, feet planted — a rising thrust, NOT a dragon punch)
          case 'cyclone': return { anim: a.special_2_sora_smoke_veil, phase: true }; // S2 Smoke Veil evade (kind 'evade', retreat: true)
          case 'slam': return { anim: a.special_3_sora_ring_drag, phase: true }; // S3 Ring Drag (command grab, kind 'throw')
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_sora_twin_fang, phase: true }; // S1 Twin Fang rekka (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.special_4_sora_rising_fang, idx: 0 }; // Rising Fang dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_3_sora_low_sweep, idx: 0 }; // the low sweep IS frame 0 of Low Sweep
          case 'overhead': return { anim: a.simple_combo_1_sora_twin_thrust, idx: 3 }; // high tsuki finisher
          case 'stepKick': return { anim: a.special_combo_1_sora_raven_flow, idx: 0 }; // raven flow dash-in
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 };
          case 'throw': return { anim: a.special_3_sora_ring_drag, idx: 0 }; // S3 ring-drag reach as the grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'daichi') {
        // Daichi (characters/daichi-ito.md): the four special slots map onto
        // his bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See DAICHI_MOVES for the slot mapping — the blast
        // pair is NOT split (light + heavy are both S1 rush strikes) and
        // the DP slot (S4 Koshinage) is a STRIKE, not a grab.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_daichi_koshinage, phase: true }; // S4 Koshinage as the DP STRIKE (AA, feet planted — NOT a grab)
          case 'cyclone': return { anim: a.special_2_daichi_hatakikomi, phase: true }; // S2 Hatakikomi parry (kind 'parry')
          case 'slam': return { anim: a.special_3_daichi_uwatenage, phase: true }; // S3 Uwatenage (command grab, kind 'throw')
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_daichi_oshidashi, phase: true }; // S1 Oshidashi rekka (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.special_4_daichi_koshinage, idx: 0 }; // Koshinage dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_4_daichi_kekaeshi, idx: 0 }; // the kekaeshi sweep IS frame 0 of Kekaeshi
          case 'overhead': return { anim: a.simple_combo_1_daichi_tsuppari, idx: 3 }; // oshidashi double-palm finisher
          case 'stepKick': return { anim: a.special_combo_1_daichi_tachiai, idx: 0 }; // tachiai charge step-in
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 };
          case 'throw': return { anim: a.special_1_daichi_oshidashi, idx: 0 }; // S1 open-hands reach as the grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'yuki') {
        // Yuki (characters/yuki-tanaka.md): the four special slots map onto
        // her bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See YUKI_MOVES for the slot mapping — note the
        // blast pair is SPLIT (light = rush strike, heavy = S1 grab) and
        // the DP slot (S4 Koshinage) is a STRIKE, not a grab.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_yuki_koshinage, phase: true }; // S4 Koshinage as the DP STRIKE (AA, feet planted — NOT a grab)
          case 'cyclone': return { anim: a.special_2_yuki_ukenagashi, phase: true }; // S2 Ukenagashi parry (kind 'parry')
          case 'slam': return { anim: a.special_3_yuki_shihonage, phase: true }; // S3 Shihonage (command grab, kind 'throw')
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_yuki_kotegaeshi, phase: true }; // S1 Kotegaeshi (light = advancing rush strike, heavy = command grab — same anim, different move data)
          case 'crouchPunch': return { anim: a.special_4_yuki_koshinage, idx: 0 }; // Koshinage dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_4_yuki_gedan_uke, idx: 0 }; // the de-ashi-barai sweep IS frame 0 of Gedan Uke
          case 'overhead': return { anim: a.simple_combo_2_yuki_kotegaeshi, idx: 1 }; // gyakute-mochi thrust
          case 'stepKick': return { anim: a.simple_combo_1_yuki_irimi, idx: 0 }; // irimi step-in
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 };
          case 'throw': return { anim: a.special_1_yuki_kotegaeshi, idx: 0 }; // S1 open-hands reach as the grab pose
          default: return null;
        }
      }
      if (k === 'akira') {
        // Akira (characters/akira-sato.md): the four special slots map onto
        // his bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See AKIRA_MOVES for the slot mapping.
        switch (name) {
          case 'uppercut': return { anim: a.special_4_akira_tsukiage_cannon, phase: true }; // S4 Tsukiage Cannon (AA, feet planted)
          case 'cyclone': return { anim: a.special_2_akira_soto_uke, phase: true }; // S2 Soto Uke parry (kind 'parry')
          case 'slam': return { anim: a.special_3_akira_kumite_grab, phase: true }; // S3 Kumite Grab (command grab, kind 'throw')
          case 'blastLight': case 'blastHeavy': return { anim: a.special_1_akira_gyaku_zuki_cannon, phase: true }; // S1 Gyaku Zuki Cannon rekka (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.special_4_akira_tsukiage_cannon, idx: 0 }; // Tsukiage dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_4_akira_ashi_barai, idx: 0 }; // the ashi-barai sweep IS frame 0 of Ashi Barai
          case 'overhead': return { anim: a.simple_combo_1_akira_sanbon_zuki, idx: 3 }; // mawashi zuki finisher
          case 'stepKick': return { anim: a.simple_combo_2_akira_gedan_barai, idx: 2 }; // mae geri body
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 };
          case 'throw': return { anim: a.simple_combo_1_akira_sanbon_zuki, idx: 0 }; // grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'renji') {
        // Renji (characters/renji-mori.md): the four special slots map onto
        // his bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See RENJI_MOVES for the slot mapping.
        switch (name) {
          case 'uppercut': return { anim: a.special_3_renji_kiriage, phase: true }; // S3 Kiriage rising cut (AA, feet planted)
          case 'cyclone': return { anim: a.special_2_renji_ukenagashi, phase: true }; // S2 Ukenagashi parry (kind 'parry')
          case 'slam': return { anim: a.special_1_renji_nukitsuke, phase: true }; // S1 Nukitsuke rekka (rush strike, NOT a projectile)
          case 'blastLight': case 'blastHeavy': return { anim: a.special_4_renji_oikakegiri, phase: true }; // S4 Oikakegiri thrust (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.special_3_renji_kiriage, idx: 0 }; // Kiriage dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_3_renji_tsuka_ate, idx: 2 }; // the ashi-barai sweep IS frame 2 of Tsuka-ate
          case 'overhead': return { anim: a.simple_combo_2_renji_men_kote_do, idx: 0 }; // men cut
          case 'stepKick': return { anim: a.simple_combo_4_renji_kesagiri_line, idx: 2 }; // morote-tsuki thrust
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 };
          case 'throw': return { anim: a.simple_combo_1_renji_shohatto, idx: 0 }; // grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      if (k === 'mei-lin') {
        // Mei-Lin (characters/meilin.md): the four special slots map onto
        // her bible's S1-S4, NOT onto the generic uppercut/cyclone/slam/
        // blast shapes. See MEILIN_MOVES for the slot mapping.
        switch (name) {
          case 'uppercut': return { anim: a.special_1_meilin_lau_cham, phase: true }; // S4 Lau Cham rising scoop (AA, feet planted)
          case 'cyclone': return { anim: a.special_2_meilin_chi_sao, phase: true }; // S2 Chi Sao parry (kind 'parry')
          case 'slam': return { anim: a.special_3_meilin_kop_cham, phase: true }; // S3 Kop Cham command grab (kind 'throw')
          case 'blastLight': case 'blastHeavy': return { anim: a.special_4_meilin_baat_cham_dao, phase: true }; // S1 Baat Cham Dao rekka (rush strikes, NOT a projectile)
          case 'crouchPunch': return { anim: a.special_1_meilin_lau_cham, idx: 0 }; // dip frame as the cr. attack
          case 'sweep': return { anim: a.simple_combo_3_lap_sao_drag, idx: 2 }; // the low stamp kick IS frame 2 of Lap Sao Drag
          case 'overhead': return { anim: a.simple_combo_1_chain_punch_cut, idx: 2 }; // Cham chop
          case 'stepKick': return { anim: a.simple_combo_4_gan_sao_low_line, idx: 3 }; // Biu double press
          case 'airJab': return { anim: a.jump, idx: 1 };
          case 'airKick': return { anim: a.jump, idx: 2 };
          case 'throw': return { anim: a.simple_combo_1_chain_punch_cut, idx: 0 }; // grab pose — flagged: needs a drawn throw frame later
          default: return null;
        }
      }
      const pre = k === 'ember' ? 'ember' : 'shadow';
      switch (name) {
        case 'uppercut': return { anim: a['special_1_' + pre + '_uppercut'], phase: true };
        case 'cyclone': return { anim: a['special_2_' + pre + (k === 'ember' ? '_cyclone_kick' : '_cyclone_slash')], phase: true };
        case 'slam': return { anim: a['special_3_' + pre + '_ground_slam'], phase: true };
        case 'blastLight': case 'blastHeavy': return { anim: a['special_4_' + pre + (k === 'ember' ? '_blast' : '_shuriken_blast')], phase: true };
        case 'crouchPunch': return { anim: a['special_1_' + pre + '_uppercut'], idx: 0 }; // crouch windup frame as the cr.HP
        case 'sweep': return { anim: a.simple_combo_3_palm_sweep, idx: 3 }; // the sweep IS frame 3 of palm sweep
        case 'overhead': return { anim: a[k === 'ember' ? 'simple_combo_1_jab_rush' : 'simple_combo_1_blade_rush'], idx: 2 }; // committed punch frame
        case 'stepKick': return { anim: a[k === 'ember' ? 'simple_combo_4_step_kick' : 'simple_combo_4_step_slash'], idx: 3 }; // step-kick frame
        case 'airJab': return { anim: a.jump, idx: 1 };
        case 'airKick': return { anim: a.jump, idx: 2 };
        case 'throw': return { anim: a[k === 'ember' ? 'simple_combo_1_jab_rush' : 'simple_combo_1_blade_rush'], idx: 0 }; // grab pose — flagged: needs a drawn throw frame later
        default: return null;
      }
    }
    startMove(name) {
      const m = this.moves[name];
      if (!m) return false;
      this.resetChain(); // a special / normal ends any simple chain
      this._evadedName = null; // v0.7.13 FIGHT LOG — new move, new evade record
      this.armourSpent = false; // v0.7.14 — new move, new Bull Guard absorb
      this.state = 'attack'; this.move = m; this.moveName = name; this.moveF = 0; this.moveHitDone = false;
      this.finisher = false;
      this.attackSingle = false;
      const map = this.atlasForMove(name);
      if (map) {
        this.anim = map.anim;
        this.animIdx = map.idx !== undefined ? map.idx : 0;
        this.animPhase = !!map.phase;
      } else { this.anim = null; this.animIdx = 0; this.animPhase = false; }
      // v0.7.13 FIGHT LOG — animation start (observation only).
      if (this.scene) this.scene.log('anim_start', { fighter: this.def.key, move: name, anim: this.anim ? this.anim.name : null, idx: this.animIdx });
      return true;
    }
    startAttack(animName) {
      // Finisher (legacy path): full special-combo animation, hits fire on
      // the atlas frames whose damage > 0, with finisher frame data.
      const a = this.anims ? this.anims[animName] : null;
      if (!a && this.def.sprite === 'real') return false;
      this.state = 'attack'; this.anim = a; this.animT = 0; this.animIdx = 0; this.animHitDone = {};
      this.finisher = true; this.attackSingle = false;
      this._evadedName = null; // v0.7.13 FIGHT LOG — new move, new evade record
      this.finisherStartDist = null; // v0.7.9 — captured on the first finisher tick, see below
      this.move = { startup: 8, active: 999, recovery: 20, hitstun: 20, blockstun: 14, dmg: 0, height: 'mid', reach: 140, kind: 'special', strength: 'special', chip: true };
      this.moveName = 'finisher'; this.moveF = 0; this.moveHitDone = false;
      this.comboCount = 0;
      this.resetChain();
      // v0.7.13 FIGHT LOG — finisher animation start (observation only).
      if (this.scene) this.scene.log('anim_start', { fighter: this.def.key, move: 'finisher', anim: animName, idx: 0 });
      return true;
    }
    resetChain() {
      this.comboStep = 0; this.comboKind = null; this.comboWindowUntil = 0; this.comboQueue = [];
    }
    // v0.4 COMBO RULE — press-per-hit chaining (UNCHANGED in v0.7). One
    // press plays ONE hit of the punch/kick string. Each hit is now a
    // frame-data move (jab1..5 / kick1..5) whose total frames are the
    // hit's duration; the hit lands during its active frames.
    tryChainHit(animName, kind, step) {
      const a = this.anims ? this.anims[animName] : null;
      const now = this.game.time;
      const inWindow = this.comboKind === kind && this.comboStep > 0 &&
        this.comboWindowUntil > 0 && now <= this.comboWindowUntil;
      if (step === undefined) {
        if (inWindow) step = this.comboStep;
        else { step = 0; this.comboCount = 0; }
      }
      const names = kind === 'punch' ? ['jab1', 'jab2', 'jab3', 'jab4', 'jab5'] : ['kick1', 'kick2', 'kick3', 'kick4', 'kick5'];
      const moveName = names[Math.min(step, names.length - 1)];
      const m = this.moves[moveName];
      if (!m) return;
      this._evadedName = null; // v0.7.13 FIGHT LOG — new move, new evade record
      this.state = 'attack'; this.anim = a; this.animT = 0; this.animIdx = step; this.animHitDone = {};
      this.move = m; this.moveName = moveName; this.moveF = 0; this.moveHitDone = false;
      this.finisher = false; this.attackSingle = true; this.animPhase = false;
      this.comboKind = kind;
      this.comboIsLast = (step >= names.length - 1) || (a && step >= a.frames.length - 1);
      this.comboStep = this.comboIsLast ? 0 : step + 1;
      this.comboWindowUntil = 0; // the window opens when this hit ends
      // v0.7.13 FIGHT LOG — chain-hit animation start (observation only).
      if (this.scene) this.scene.log('anim_start', { fighter: this.def.key, move: moveName, anim: a ? a.name : null, idx: step });
    }
    // One source of truth for which atlas animation a punch/kick chain
    // plays: Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah and Jae each have their own simple-combo
    // sheets; stand-ins pass null (no sprite animation, move data only).
    chainAnim(kind) {
      const k = this.def.key;
      if (kind === 'punch') {
        if (k === 'ember') return 'simple_combo_1_jab_rush';
        if (k === 'kage') return 'simple_combo_1_blade_rush';
        if (k === 'mei-lin') return 'simple_combo_1_chain_punch_cut';
        if (k === 'renji') return 'simple_combo_1_renji_shohatto';
        if (k === 'akira') return 'simple_combo_1_akira_sanbon_zuki';
        if (k === 'yuki') return 'simple_combo_1_yuki_irimi';
        if (k === 'daichi') return 'simple_combo_1_daichi_tsuppari';
        if (k === 'sora') return 'simple_combo_1_sora_twin_thrust';
        if (k === 'kenji') return 'simple_combo_1_kenji_long_line';
        if (k === 'min-jun') return 'simple_combo_1_minjun_bandal_barrage';
        if (k === 'hana') return 'simple_combo_1_hana_viper_bite';
        if (k === 'tae') return 'simple_combo_1_tae_bull_rush';
        if (k === 'soo-ah') return 'simple_combo_1_sooah_straight_lead';
        if (k === 'jae') return 'simple_combo_1_jae_eight_limbs';
        if (k === 'eun') return 'simple_combo_1_eun_tiger_claw';
        if (k === 'dong-hyuk') return 'simple_combo_1_donghyuk_sermon';
        if (k === 'rei') return 'simple_combo_1_rei_nukitsuke';
        if (k === 'kazuo') return 'simple_combo_1_kazuo_sanbon_zuki';
        if (k === 'mika') return 'simple_combo_1_mika_one_two';
        if (k === 'takeshi') return 'simple_combo_1_takeshi_chudan_line';
        return null;
      }
      if (k === 'ember') return 'simple_combo_2_hook_kick';
      if (k === 'kage') return 'simple_combo_2_kick_slash';
      if (k === 'mei-lin') return 'simple_combo_2_pak_sao_trap';
      if (k === 'renji') return 'simple_combo_2_renji_men_kote_do';
      if (k === 'akira') return 'simple_combo_2_akira_gedan_barai';
      if (k === 'yuki') return 'simple_combo_2_yuki_kotegaeshi';
      if (k === 'daichi') return 'simple_combo_2_daichi_yorikiri';
      if (k === 'sora') return 'simple_combo_2_sora_hook_pull';
      if (k === 'kenji') return 'simple_combo_2_kenji_wrap_pull';
      if (k === 'min-jun') return 'simple_combo_2_minjun_mireo_push';
      if (k === 'hana') return 'simple_combo_2_hana_kul_nut_key';
      if (k === 'tae') return 'simple_combo_2_tae_satba_grip';
      if (k === 'soo-ah') return 'simple_combo_2_sooah_pak_sao_trap';
      if (k === 'jae') return 'simple_combo_2_jae_plum_clinch';
      if (k === 'eun') return 'simple_combo_2_eun_harimau_pounce';
      if (k === 'dong-hyuk') return 'simple_combo_2_donghyuk_confession';
      if (k === 'rei') return 'simple_combo_2_rei_uke_nagashi';
      if (k === 'kazuo') return 'simple_combo_2_kazuo_shuto_line';
      if (k === 'mika') return 'simple_combo_2_mika_hook_line';
      if (k === 'takeshi') return 'simple_combo_2_takeshi_short_grip';
      return null;
    }
    tryPunch() {
      if (this.state !== 'idle' && this.state !== 'walk' && this.state !== 'duck' && this.state !== 'block') return false;
      if (this.input.down) return this.startMove('crouchPunch');
      const toward = (this.facing > 0 && this.input.right) || (this.facing < 0 && this.input.left);
      if (toward) return this.startMove('overhead');
      const name = this.chainAnim('punch');
      if (name) this.tryChainHit(name, 'punch');
      else this.tryChainHit(null, 'punch');
      return true;
    }
    tryKick() {
      if (this.state !== 'idle' && this.state !== 'walk' && this.state !== 'duck' && this.state !== 'block') return false;
      if (this.input.down) return this.startMove('sweep');
      const toward = (this.facing > 0 && this.input.right) || (this.facing < 0 && this.input.left);
      if (toward) return this.startMove('stepKick');
      const name = this.chainAnim('kick');
      if (name) this.tryChainHit(name, 'kick');
      else this.tryChainHit(null, 'kick');
      return true;
    }
    trySpecial(foe) {
      if (this.state !== 'idle' && this.state !== 'walk' && this.state !== 'duck' && this.state !== 'block') return false;
      if (this.spCdF > 0) return false;
      const inp = this.input;
      // Finisher: foe still reeling from your string, press L for a special combo.
      const foeReeling = foe && (foe.state === 'hurt' || foe.state === 'blockstun') &&
        (this.game.time - this.lastHitAt < 0.7) && this.comboCount >= 1;
      if (foeReeling && this.def.sprite === 'real') {
        const n = (this.finisherIdx % 4) + 1; this.finisherIdx++;
        const k = this.def.key;
        let pre, names;
        if (k === 'ember') { pre = 'special_combo_' + n + '_ember_'; names = { 1: 'rush', 2: 'cyclone', 3: 'slam', 4: 'flurry' }; }
        else if (k === 'mei-lin') { pre = 'special_combo_' + n + '_meilin_'; names = { 1: 'flow', 2: 'exchange', 3: 'cross', 4: 'turn' }; }
        else if (k === 'renji') { pre = 'special_combo_' + n + '_renji_'; names = { 1: 'nukiuchi', 2: 'sanpogiri', 3: 'morote_tsuki', 4: 'ukenagashi' }; }
        else if (k === 'akira') { pre = 'special_combo_' + n + '_akira_'; names = { 1: 'oi_zuki_rush', 2: 'empi_exchange', 3: 'ren_geri', 4: 'kokutsu_turn' }; }
        else if (k === 'yuki') { pre = 'special_combo_' + n + '_yuki_'; names = { 1: 'tenkan_flow', 2: 'shihonage', 3: 'tokushu_hook', 4: 'hanmi_turn' }; }
        else if (k === 'daichi') { pre = 'special_combo_' + n + '_daichi_'; names = { 1: 'tachiai', 2: 'shitatenage', 3: 'sukuinage', 4: 'kubinage' }; }
        else if (k === 'sora') { pre = 'special_combo_' + n + '_sora_'; names = { 1: 'raven_flow', 2: 'feather_exchange', 3: 'crow_cross', 4: 'hood_turn' }; }
        else if (k === 'kenji') { pre = 'special_combo_' + n + '_kenji_'; names = { 1: 'meteor_circle', 2: 'chain_exchange', 3: 'long_pull', 4: 'coat_turn' }; }
        else if (k === 'min-jun') { pre = 'special_combo_' + n + '_minjun_'; names = { 1: 'machine_gun', 2: 'switch_step', 3: 'back_kick', 4: 'chamber_feint' }; }
        else if (k === 'hana') { pre = 'special_combo_' + n + '_hana_'; names = { 1: 'won_circle', 2: 'hwa_blend', 3: 'twin_fang', 4: 'yu_flow_turn' }; }
        else if (k === 'tae') { pre = 'special_combo_' + n + '_tae_'; names = { 1: 'deulbaejigi_chain', 2: 'hook_hip_exchange', 3: 'bull_charge', 4: 'wrestlers_turn' }; }
        else if (k === 'soo-ah') { pre = 'special_combo_' + n + '_sooah_'; names = { 1: 'figure_eight_flow', 2: 'attack_by_drawing', 3: 'chain_wrap', 4: 'broken_rhythm' }; }
        else if (k === 'jae') { pre = 'special_combo_' + n + '_jae_'; names = { 1: 'clinch_flow', 2: 'sok_exchange', 3: 'khao_bomb', 4: 'clinch_turn' }; }
        else if (k === 'eun') { pre = 'special_combo_' + n + '_eun_'; names = { 1: 'pukulan_chain', 2: 'harimau_swap', 3: 'twin_claw_x', 4: 'tiger_turn' }; }
        else if (k === 'dong-hyuk') { pre = 'special_combo_' + n + '_donghyuk_'; names = { 1: 'litany', 2: 'two_hands', 3: 'long_coat', 4: 'turn_the_other_cheek' }; }
        else if (k === 'rei') { pre = 'special_combo_' + n + '_rei_'; names = { 1: 'so_giri', 2: 'shiho_giri', 3: 'nukiuchi', 4: 'kiriage_turn' }; }
        else if (k === 'kazuo') { pre = 'special_combo_' + n + '_kazuo_'; names = { 1: 'kumite_flow', 2: 'uchi_uke_exchange', 3: 'pistol_whip_line', 4: 'taisabaki_turn' }; }
        else if (k === 'mika') { pre = 'special_combo_' + n + '_mika_'; names = { 1: 'one_two_three_two', 2: 'weave', 3: 'double_jab', 4: 'pivot_line' }; }
        else if (k === 'takeshi') { pre = 'special_combo_' + n + '_takeshi_'; names = { 1: 'shiho_kon', 2: 'harai_flow', 3: 'riot_line', 4: 'taisabaki_turn' }; }
        else { pre = 'special_combo_' + n + '_shadow_'; names = { 1: 'rush', 2: 'cyclone', 3: 'slam', 4: 'flurry' }; }
        if (this.startAttack(pre + names[n])) { this.spCdF = Math.round(1.2 * 60); return true; }
      }
      if (foeReeling) {
        // Stand-ins have no special-combo finisher sheets yet: L while the
        // foe reels plays their cyclone special instead. The full finisher
        // comes with their drawn sheets (MECHAINCS.md §8).
        if (this.startMove('cyclone')) { this.spCdF = Math.round(1.2 * 60); return true; }
      }
      let name;
      const fwd = (this.facing > 0 && inp.right) || (this.facing < 0 && inp.left);
      const back = (this.facing > 0 && inp.left) || (this.facing < 0 && inp.right);
      if (inp.down && fwd) name = 'blastHeavy'; // ↓→+L = heavy blast: fast projectile, more recovery
      else if (inp.down) name = 'slam';
      else if (back) name = 'cyclone';
      else if (fwd) name = 'blastLight'; // →+L = light blast: slow projectile, fast recovery
      else name = 'uppercut';
      if (this.startMove(name)) { this.spCdF = Math.round(2.2 * 60); return true; }
      return false;
    }
    tryThrow(foe) {
      if (this.state !== 'idle' && this.state !== 'walk' && this.state !== 'duck' && this.state !== 'block') return false;
      this.lastThrowPressF = this.frame;
      const m = this.moves.throw;
      this.state = 'attack'; this.move = m; this.moveName = 'throw'; this.moveF = 0; this.moveHitDone = false;
      this.finisher = false; this.attackSingle = false;
      const map = this.atlasForMove('throw');
      if (map) { this.anim = map.anim; this.animIdx = map.idx || 0; this.animPhase = false; }
      // v0.7.13 FIGHT LOG — throw animation start (observation only).
      if (this.scene) this.scene.log('anim_start', { fighter: this.def.key, move: 'throw', anim: this.anim ? this.anim.name : null, idx: this.animIdx });
      return true;
    }
    tryJump() {
      if (this.state !== 'idle' && this.state !== 'walk' && this.state !== 'duck' && this.state !== 'block') return false;
      this.resetChain();
      this.state = 'prejump'; this.prejumpF = PREJUMP_F; // 4f pre-jump: grounded, throwable, cannot act
      this.jumpStartSide = this.foe ? Math.sign(this.x - this.foe.x) || 1 : 1;
      beep(this.game, 300, 0.08, 'sine', 200, 0.05);
      // v0.7.13 FIGHT LOG — jump (observation only).
      if (this.scene) this.scene.log('jump', { fighter: this.def.key, x: Math.round(this.x) });
      return true;
    }
    tryDash() {
      if (this.dashCdF > 0) return false;
      if (this.state !== 'idle' && this.state !== 'walk' && this.state !== 'duck' && this.state !== 'block') return false;
      this.resetChain();
      const dir = this.input.left ? -1 : this.input.right ? 1 : this.facing;
      this.state = 'dash'; this.dashF = DASH_F; this.dashCdF = Math.round(0.4 * 60); this.dashDir = dir;
      this.dashAnim = (dir === this.facing) ? 'dash_forward' : 'dash_back';
      if (dir !== this.facing) this.throwInvulnF = 8; // backdash: throw-invincible only, NOT strike-invincible
      // v0.7.13 FIGHT LOG — dash (observation only).
      if (this.scene) this.scene.log('dash', { fighter: this.def.key, dir: dir === this.facing ? 'forward' : 'back', anim: this.dashAnim, x: Math.round(this.x) });
      return true;
    }
    startAirDash() {
      if (!this.airDashOK || this.airDashUsed || !this.air) return false;
      this.airDashUsed = true; this.airDashF = 16; // 4f startup + 8f active + 4f recovery; cancel into air attack after frame 6
      // v0.7.13 FIGHT LOG — air dash (observation only).
      if (this.scene) this.scene.log('air_dash', { fighter: this.def.key, x: Math.round(this.x) });
      return true;
    }
    startAirMove(name) {
      if (!this.air || this.airAttackUsed) return false;
      // Air-dash cancel gate (MECHAINCS.md §6): an air attack can only
      // cancel an air dash after frame 6 (airDashF counts down from 16,
      // so elapsed >= 6 means airDashF <= 10). Attacking earlier whiffs
      // the cancel — the dash must be committed to first.
      if (this.airDashF > 10) return false;
      const m = this.moves[name];
      if (!m) return false;
      this.airAttackUsed = true;
      this.airMove = m; this.airMoveName = name; this.airMoveF = 0; this.airMoveHitDone = false;
      const map = this.atlasForMove(name);
      if (map) { this.anim = map.anim; this.animIdx = map.idx || 0; this.animPhase = false; }
      // v0.7.13 FIGHT LOG — air-attack animation start (observation only).
      if (this.scene) this.scene.log('anim_start', { fighter: this.def.key, move: name, anim: this.anim ? this.anim.name : null, idx: this.animIdx });
      return true;
    }
    // One entry point for buffered / immediate edge actions. Returns true
    // if the action started.
    doEdgeAction(action, foe, scene) {
      switch (action) {
        case 'punch': return this.tryPunch();
        case 'kick': return this.tryKick();
        case 'special': return this.trySpecial(foe);
        case 'jump': return this.tryJump();
        case 'dash': return this.tryDash();
        case 'throw': return this.tryThrow(foe);
        default: return false;
      }
    }
    // --- damage ---
    takeHit(move, att, scene) {
      if (this.state === 'ko' || this.state === 'down') return false;
      if (this.invulnF > 0) return false; // wake-up invulnerability (3f)
      // v0.7.7 — a dmg <= 0 hit is a NON-HIT (Daichi A2 Yorikiri grip):
      // it connects visually but deals no damage, no hitstun, no pushback,
      // no combo count, and does not drop the defender's chain. The only
      // dmg:0 moves today are non-hit links (the parry kind never reaches
      // here; finisher 0-damage frames are skipped by the finisher path),
      // so no existing move changes behaviour.
      if (move.dmg <= 0) return false;
      this.resetChain(); // getting hit (or blocking one) drops your chain
      const height = resolveAttackHeight(move);
      // Blocking is recomputed from the defender's CURRENT inputs and the
      // attacker's CURRENT position — so a cross-up (attacker now behind
      // you) is only blocked by holding the NEW away direction. BLK blocks
      // the facing side only; it does not auto-block a cross-up.
      const attLeft = att.x < this.x;
      const dirAway = (attLeft && this.input.right) || (!attLeft && this.input.left);
      const blkAway = this.input.block && ((attLeft && this.facing < 0) || (!attLeft && this.facing > 0));
      const awayHeld = dirAway || blkAway;
      const ducking = !!this.input.down || this.state === 'duck';
      const blocked = awayHeld && (
        (height === 'high' && !ducking) ||
        (height === 'mid') ||
        (height === 'low' && ducking));
      if (blocked) {
        // Chip ONLY from specials / projectiles (~10-25% of the hit) and
        // chip can NEVER KO — hp floors at 1.
        const chip = move.chip ? 2 : 0;
        const hpBefore = this.hp;
        if (chip) this.hp = Math.max(1, this.hp - chip);
        this.state = 'blockstun'; this.blockstunF = move.blockstun;
        this.x += (this.x < att.x ? -1 : 1) * 14;
        beep(this.game, 320, 0.05, 'square', 0, 0.07);
        scene.addSpark((this.x + att.x) / 2, this.feetY - 110, '#9fd8ff', 6);
        // v0.7.13 FIGHT LOG — block (observation only). Chip counts
        // toward the running damage totals, same as a hit.
        if (chip) scene.noteDamage(att, this, chip, true);
        scene.log('block', { att: att.def.key, def: this.def.key, move: att.moveName, kind: move.kind, height: height, chip: chip, hpBefore: hpBefore, hpAfter: this.hp, blockstun: move.blockstun, attX: Math.round(att.x), defX: Math.round(this.x), attAnim: att.anim ? att.anim.name : null, attIdx: att.animIdx });
        return true;
      }
      // Counter-hit: catching the defender during their attack startup —
      // +20% damage, +2f hitstun (SF6 rule).
      const counter = this.state === 'attack' && this.move && this.moveF <= this.move.startup;
      const hpBefore = this.hp;
      let dmg = Math.max(1, Math.round(move.dmg * att.dmgMul));
      let hitstun = move.hitstun;
      if (counter) {
        dmg = Math.round(dmg * 1.2); hitstun += 2;
      }
      this.hp = Math.max(0, this.hp - dmg);
      this.comboCount = 0;
      att.comboCount++;
      att.lastHitAt = this.game.time;
      this.stunF = hitstun;
      // Getting hit mid-air cancels your air attack: an anti-air that
      // connects beats the jump-in cleanly instead of trading with a
      // kick that comes out after your hitstun (the 6P's invuln had
      // already expired by then). MECHAINCS.md §7.
      if (this.air) { this.airMove = null; this.airMoveF = 0; this.airMoveHitDone = false; }
      const push = move.strength === 'heavy' ? 55 : move.strength === 'special' ? 45 : move.strength === 'medium' ? 30 : 22;
      this.x += (this.x < att.x ? -1 : 1) * push;
      this.state = 'hurt';
      beep(this.game, move.strength === 'heavy' ? 140 : 190, 0.09, 'square', -60, 0.14);
      scene.addSpark(this.x, this.feetY - 120, '#ffd23e', move.strength === 'heavy' ? 12 : 8);
      scene.hitstopF = HITSTOP[move.strength] || 8;
      // v0.7.13 FIGHT LOG — hit connect (observation only). totDealt is
      // the attacker's running damage total for the match so far.
      const totDealt = scene.noteDamage(att, this, dmg, false);
      scene.log('hit', { att: att.def.key, def: this.def.key, move: att.moveName, kind: move.kind, height: height, dmg: dmg, counter: counter, hitstun: hitstun, hpBefore: hpBefore, hpAfter: this.hp, combo: att.comboCount, knockdown: move.knockdown || null, attX: Math.round(att.x), defX: Math.round(this.x), attAnim: att.anim ? att.anim.name : null, attIdx: att.animIdx, totDealt: totDealt });
      if (move.knockdown) {
        this.state = 'down';
        this.downF = move.knockdown === 'hard' ? KNOCKDOWN_HARD_F : KNOCKDOWN_SOFT_F;
        // ONE delayed wake-up timing: hold down on knockdown -> +10f.
        // Quick rise (soft knockdown only): hold up on knockdown -> -8f.
        if (this.input.down) this.downF += DELAYED_WAKE_F;
        else if (this.input.up && move.knockdown === 'soft') this.downF -= 8;
        this._downStartF = this.frame;
        scene.log('knockdown', { fighter: this.def.key, kind: move.knockdown, downF: this.downF });
      }
      if (this.hp <= 0) { this.hp = 0; this.state = 'ko'; scene.log('ko', { fighter: this.def.key }); }
      return true;
    }
    update(dt, foe, scene) {
      this.frame++;
      this.foe = foe;
      if (this.spCdF > 0) this.spCdF--;
      if (this.dashCdF > 0) this.dashCdF--;
      if (this.invulnF > 0) this.invulnF--;
      if (this.throwInvulnF > 0) this.throwInvulnF--;
      if (this.state === 'ko') return;
      const inp = this.input;
      // Edge detection (one-step pulses, all states — the buffer needs them
      // even during blockstun / hitstop / knockdown).
      const e = {
        up: inp.up && !this.prev.up,
        punch: inp.punch && !this.prev.punch,
        kick: inp.kick && !this.prev.kick,
        special: inp.special && !this.prev.special,
        dash: inp.dash && !this.prev.dash,
        throw: (inp.throw && !this.prev.throw) || (inp.punch && inp.kick && !this.prev.punch && !this.prev.kick),
      };
      this.prev = { up: !!inp.up, punch: !!inp.punch, kick: !!inp.kick, special: !!inp.special, dash: !!inp.dash, throw: !!inp.throw };
      const actionable = this.state === 'idle' || this.state === 'walk' || this.state === 'duck' || this.state === 'block';
      if (this.state === 'attack' && this.attackSingle) {
        // v0.4: queue a punch/kick pressed mid-hit so mashing chains
        // smoothly (capped at COMBO_QUEUE_MAX). Throw on the same frame
        // as a chain press is ignored — the chain owns the press.
        if (e.punch && !e.throw) { if (this.comboQueue.length < COMBO_QUEUE_MAX) this.comboQueue.push('punch'); }
        else if (e.kick && !e.throw) { if (this.comboQueue.length < COMBO_QUEUE_MAX) this.comboQueue.push('kick'); }
      } else if (actionable) {
        if (e.throw) this.doEdgeAction('throw', foe, scene);
        else if (e.up) this.doEdgeAction('jump', foe, scene);
        else if (e.punch) this.doEdgeAction('punch', foe, scene);
        else if (e.kick) this.doEdgeAction('kick', foe, scene);
        else if (e.special) this.doEdgeAction('special', foe, scene);
        else if (e.dash) this.doEdgeAction('dash', foe, scene);
      } else if (this.state === 'jump') {
        // Air game: one air attack per jump; air dash (Kage only).
        if (e.punch && !this.airAttackUsed) this.startAirMove('airJab');
        else if (e.kick && !this.airAttackUsed) this.startAirMove('airKick');
        else if (e.dash) this.startAirDash();
      } else if (this.state === 'blockstun' || this.state === 'hurt' || this.state === 'down' || this.state === 'wake' || this.state === 'prejump' || this.state === 'land') {
        // v0.7 buffer: remember the press, fire it on the first valid frame.
        if (e.throw) this.bufferPush('throw');
        else if (e.up) this.bufferPush('jump');
        else if (e.punch) this.bufferPush('punch');
        else if (e.kick) this.bufferPush('kick');
        else if (e.special) this.bufferPush('special');
        else if (e.dash) this.bufferPush('dash');
      } else if (this.state === 'dash') {
        // Dash cancels into block/attack at a fixed frame (8f in).
        const elapsed = DASH_F - this.dashF;
        if (elapsed >= DASH_CANCEL_F) {
          if (e.throw) this.doEdgeAction('throw', foe, scene);
          else if (e.punch) this.doEdgeAction('punch', foe, scene);
          else if (e.kick) this.doEdgeAction('kick', foe, scene);
          else if (e.special) this.doEdgeAction('special', foe, scene);
        }
      }
      // face the foe
      if (this.state !== 'attack' && this.state !== 'ko' && this.state !== 'down') {
        this.facing = foe.x > this.x ? 1 : -1;
      }
      if (this.state === 'down') {
        this.downF--;
        if (this.downF <= 0) {
          this.state = 'wake'; this.invulnF = WAKE_INVULN_F; this.throwInvulnF = THROW_INVULN_F;
          // v0.7.13 FIGHT LOG — wake-up, with the ACTUAL frames spent
          // down (delayed wake-up / quick rise included, observation only).
          scene.log('wakeup', { fighter: this.def.key, downF: this.frame - this._downStartF });
        }
        return;
      }
      if (this.state === 'wake') {
        if (this.invulnF <= 0) { this.state = 'idle'; this.bufferTry(foe, scene); }
        return;
      }
      if (this.state === 'hurt') {
        if (this.stunF > 0) this.stunF--;
        if (this.stunF <= 0) { this.state = 'idle'; this.bufferTry(foe, scene); }
        return;
      }
      if (this.state === 'blockstun') {
        if (this.blockstunF > 0) this.blockstunF--;
        if (this.blockstunF <= 0) { this.state = 'idle'; this.throwInvulnF = THROW_INVULN_F; this.bufferTry(foe, scene); }
        return;
      }
      if (this.state === 'prejump') {
        this.prejumpF--;
        if (this.prejumpF <= 0) {
          this.state = 'jump'; this.air = true; this.vy = this.stats.jumpV;
          this.airAttackUsed = false; this.airDashUsed = false; this.airMove = null;
        }
        return;
      }
      if (this.state === 'land') {
        this.landF--;
        if (this.landF <= 0) { this.state = 'idle'; this.bufferTry(foe, scene); }
        return;
      }
      if (this.state === 'attack') {
        const m = this.move;
        if (this.finisher) {
          // Finisher: full animation, atlas durations, hits on the
          // atlas frames whose damage > 0. v0.7.6 — per-frame kind:
          // a frame whose atlas `kinds` entry is 'throw' resolves
          // through tryThrowHit (honest grab: 85px range, 8f tech
          // window, no damage on whiff), NOT as a strike. Frames with
          // no kind (every other fighter's finishers) are strikes,
          // exactly as before. A strike frame's hitstun comes from the
          // atlas `hitstun` array when present, else the 20f default.
          // v0.7.15 — per-frame knockdown: a strike frame whose atlas
          // `knockdowns` entry is 'hard'/'soft' knocks the foe down
          // through tryMeleeHit (Soo-ah's B2 low-sweep finisher) — a
          // STRIKE knockdown, no grab range, no tech window. Frames
          // with no knockdowns entry behave exactly as before.
          // v0.7.9 — the distance when this finisher began (first tick,
          // before any hit or step-in): the step-in bound for strike
          // frames, so the attacker never closes past where the
          // finisher started. Reset in startAttack, so every finisher
          // re-captures it.
          if (this.finisherStartDist == null) this.finisherStartDist = Math.abs(foe.x - this.x);
          const a = this.anim;
          const idx = this.animIdx;
          const dmg = (a && a.damage && a.damage[idx]) || 0;
          const kind = (a && a.kinds && a.kinds[idx]) || '';
          if (kind === 'throw' && dmg > 0 && !this.animHitDone[idx]) {
            // Throw frame: the entering step the animation depicts.
            // The step delivers the attacker to grab range (85px) by
            // the frame's final tick: at least dash speed (430 px/s),
            // faster when the gap needs it, never faster than 1.5x
            // dash — so a far foe is never magnet-dashed into range
            // (a whiff stays a whiff) and the step never overshoots
            // the grab-range edge or passes through the foe. Then the
            // grab is attempted on EVERY tick while the frame is
            // displayed, so it connects the moment the foe's hitstun
            // expires inside the frame (same per-active-frame attempts
            // as a chain throw). A failed attempt retries next tick; a
            // success or a tech spends the frame.
            const dist = Math.abs(foe.x - this.x);
            if (dist > 85) {
              const durS = (a && a.durations[idx] || 100) / 1000;
              const ticksLeft = Math.max(1, Math.ceil((durS - this.animT) / dt));
              const need = (dist - 85) / ticksLeft;
              let step = Math.min(Math.max(430 * dt, need), 645 * dt);
              step = Math.min(step, dist - 85);
              this.x += (foe.x > this.x ? 1 : -1) * step; this.clampX();
            }
            const tm = { startup: 0, active: 1, recovery: 0, hitstun: 0, blockstun: 0, dmg: dmg, height: 'throw', reach: 85, kind: 'throw', strength: 'medium', knockdown: 'hard', unblockable: true };
            if (scene.tryThrowHit(this, foe, tm)) this.animHitDone[idx] = true;
          } else if (dmg > 0 && !this.animHitDone[idx]) {
            const hs = (a && a.hitstun && a.hitstun[idx] != null) ? a.hitstun[idx] : 20;
            const kd = (a && a.knockdowns && a.knockdowns[idx]) || '';
            const fm = { startup: 0, active: 1, recovery: 0, hitstun: hs, blockstun: 14, dmg: dmg, height: 'mid', reach: 140, kind: 'special', strength: 'special', chip: true };
            if (kd) fm.knockdown = kd; // v0.7.15 knockdown finisher strike (Soo-ah B2 hit 4)
            if (scene.tryMeleeHit(this, foe, fm)) {
              // Connected (hit or blocked) — the frame is spent.
              this.animHitDone[idx] = true;
            } else {
              // v0.7.9 — STEP-IN: the frame is NOT spent on a miss; it
              // retries on the next tick while displayed. If the miss is
              // range AND the foe is farther than at finisher start —
              // i.e. pushed there by this finisher's own strikes — the
              // attacker steps toward the foe, same speed rules as the
              // throw frame above (at least dash 430 px/s, at most 1.5x
              // dash, never past the finisher-start distance, never
              // through the foe), so later strikes stay in range. A
              // genuine whiff (foe far at finisher start: dist is never
              // greater than finisherStartDist) never steps, and a
              // downed/KO'd foe is never stepped toward. Every other
              // finisher's strikes already connect on the first tick,
              // before any step, so they behave exactly as before.
              const dist = Math.abs(foe.x - this.x);
              const reachEdge = fm.reach + 34; // tryMeleeHit's allowance
              if (dist > reachEdge && dist > this.finisherStartDist && foe.state !== 'down' && foe.state !== 'ko') {
                const durS = (a && a.durations[idx] || 100) / 1000;
                const ticksLeft = Math.max(1, Math.ceil((durS - this.animT) / dt));
                const need = (dist - reachEdge) / ticksLeft;
                let step = Math.min(Math.max(430 * dt, need), 645 * dt);
                step = Math.min(step, dist - this.finisherStartDist);
                this.x += (foe.x > this.x ? 1 : -1) * step; this.clampX();
              }
            }
          }
          this.animT += dt;
          const dur = (a && a.durations[this.animIdx] || 100) / 1000;
          if (this.animT >= dur) {
            // v0.7.13 FIGHT LOG — a damaging finisher frame that never
            // connected whiffs exactly once, when the frame ends
            // (observation only; the frame retried every tick while shown).
            if (dmg > 0 && !this.animHitDone[idx]) {
              const dist = Math.abs(foe.x - this.x);
              let reason = 'other';
              if (kind === 'throw') reason = (foe.state === 'hurt' || foe.state === 'blockstun') ? 'foe reeling' : (dist > 95 ? 'range' : 'other');
              else if (dist > 174) reason = 'range';
              scene.log('whiff', { att: this.def.key, def: foe.def.key, move: 'finisher', kind: kind || 'special', anim: a ? a.name : null, idx: idx, dist: Math.round(dist), reason: reason });
            }
            this.animT = 0; this.animIdx++;
            if (!a || this.animIdx >= a.frames.length) {
              // v0.7.13 FIGHT LOG — finisher animation end (observation only).
              scene.log('anim_end', { fighter: this.def.key, move: 'finisher', anim: a ? a.name : null, why: 'done' });
              this.state = 'idle'; this.anim = null; this.finisher = false; this.bufferTry(foe, scene);
            }
          }
          return;
        }
        this.moveF++;
        // Projectile spawns at the end of startup.
        if (m.kind === 'projectile' && this.moveF === m.startup) scene.spawnProjectile(this, m);
        // Rush strikes advance during their active frames.
        if (m.rush && this.moveF >= m.startup && this.moveF < m.startup + m.active) {
          this.x += this.facing * 260 * dt; this.clampX();
        }
        // Evade retreats during its active frames (mirror of rush:
        // Smoke Veil steps back 260px/s — the step-back IS the evade,
        // see the kind-'evade' whiff in tryMeleeHit).
        if (m.retreat && this.moveF >= m.startup && this.moveF < m.startup + m.active) {
          this.x -= this.facing * 260 * dt; this.clampX();
        }
        // Armour advances during its active frames (mirror of rush:
        // Bull Guard walks forward at the move's numeric 'advance'
        // speed — walk speed, 145 px/s, NOT the 260 px/s rush speed;
        // the walk IS the armour, see the kind-'armour' absorb in
        // tryMeleeHit).
        if (m.advance && this.moveF >= m.startup && this.moveF < m.startup + m.active) {
          this.x += this.facing * m.advance * dt; this.clampX();
        }
        // Hit attempt on each active frame until it connects.
        // Throws are NOT melee hits — they resolve only in tryThrowHit
        // below (a throw going through tryMeleeHit dealt counter-hit
        // damage and skipped the tech window entirely). A parry has no
        // hitbox of its own — it catches the foe's strike inside
        // tryMeleeHit instead. An evade has no hitbox either.
        if (m.kind !== 'projectile' && m.kind !== 'throw' && m.kind !== 'parry' && m.kind !== 'evade' && m.kind !== 'armour' && this.moveF >= m.startup && this.moveF < m.startup + m.active && !this.moveHitDone) {
          if (scene.tryMeleeHit(this, foe, m)) this.moveHitDone = true;
        }
        // Throw resolution: active frames, tech window, strike-beats-throw.
        if (m.kind === 'throw' && this.moveF >= m.startup && this.moveF < m.startup + m.active && !this.moveHitDone) {
          if (scene.tryThrowHit(this, foe, m)) this.moveHitDone = true;
        }
        if (this.moveF >= this.moveTotal(m) - 1) {
          // v0.7.13 FIGHT LOG — move end (observation only): the
          // animation finished, and a hit that never connected is one
          // whiff (or one dmg-0 non-hit link) — logged once here, not
          // once per active frame. Projectile / parry / evade / armour /
          // throw moves resolve on their own paths and never whiff here;
          // a move already logged as evaded is not double-logged.
          scene.log('anim_end', { fighter: this.def.key, move: this.moveName, anim: this.anim ? this.anim.name : null, why: 'done' });
          if (!this.moveHitDone && m.kind !== 'projectile' && m.kind !== 'parry' && m.kind !== 'evade' && m.kind !== 'armour' && m.kind !== 'throw') {
            if (this._evadedName === this.moveName) this._evadedName = null;
            else {
              const dist = Math.abs(foe.x - this.x);
              const type = m.dmg <= 0 ? 'nonhit' : 'whiff';
              const reason = dist > m.reach + 34 ? 'range' : (foe.air ? 'air' : 'other');
              scene.log(type, { att: this.def.key, def: foe.def.key, move: this.moveName, kind: m.kind, anim: this.anim ? this.anim.name : null, idx: this.animIdx, dist: Math.round(dist), reason: reason });
            }
          }
          if (this.attackSingle) {
            // ONE hit played. Open the combo window (unless it was the
            // last hit of the string — then the chain is done).
            this.attackSingle = false;
            const animName = this.anim ? this.anim.name : null, kind = this.comboKind, queued = this.comboQueue.shift();
            const rest = this.comboQueue;
            if (this.comboIsLast) {
              this.resetChain();
              this.comboQueue = rest;
              this.state = 'idle'; this.anim = null; this.move = null;
            } else {
              this.comboWindowUntil = this.game.time + COMBO_WINDOW_MS / 1000;
              this.state = 'idle'; this.anim = null; this.move = null;
            }
            if (queued) {
              if (queued === kind) this.tryChainHit(animName, kind);
              else {
                const other = this.chainAnim(queued);
                this.tryChainHit(other, queued);
              }
            }
            return;
          }
          this.state = 'idle'; this.anim = null; this.move = null;
          this.bufferTry(foe, scene);
        }
        return;
      }
      // airborne physics
      if (this.air) {
        // Air dash: 4f startup, 8f active (fast horizontal), 4f recovery;
        // cancel into an air attack after frame 6.
        if (this.airDashF > 0) {
          this.airDashF--;
          const elapsed = 16 - this.airDashF;
          if (elapsed > 4 && elapsed <= 12) this.x += this.facing * 520 * dt;
          if (this.airDashF <= 0) { /* back to normal falling */ }
        }
        this.vy += 1500 * dt;
        this.feetY += this.vy * dt;
        // Air attack hit attempts (active until landing).
        if (this.airMove && !this.airMoveHitDone) {
          this.airMoveF++;
          const am = this.airMove;
          if (this.airMoveF >= am.startup) {
            if (scene.tryMeleeHit(this, foe, am)) this.airMoveHitDone = true;
          }
        }
        if (this.feetY >= this.groundY) {
          this.feetY = this.groundY; this.air = false; this.vy = 0;
          // v0.7.13 FIGHT LOG — an air attack that never connected
          // whiffs on landing (observation only).
          if (this.airMove && !this.airMoveHitDone && this.airMove.dmg > 0) {
            const dist = Math.abs(foe.x - this.x);
            scene.log('whiff', { att: this.def.key, def: foe.def.key, move: this.airMoveName, kind: 'air', anim: this.anim ? this.anim.name : null, idx: this.animIdx, dist: Math.round(dist), reason: dist > this.airMove.reach + 34 ? 'range' : 'other' });
          }
          this.airMove = null; this.airDashF = 0;
          this.state = 'land'; this.landF = LAND_F; // 2f landing recovery
        } else {
          this.state = 'jump';
          this.x += (this.input.right ? 1 : this.input.left ? -1 : 0) * 90 * dt;
          this.clampX();
        }
        return;
      }
      if (this.state === 'dash') {
        this.dashF--;
        this.x += this.dashDir * 430 * dt;
        this.clampX();
        if (this.dashF <= 0) { this.state = 'idle'; this.bufferTry(foe, scene); }
        return;
      }
      // grounded: movement + blocking + ducking
      const away = (this.facing > 0 && inp.left) || (this.facing < 0 && inp.right);
      const toward = (this.facing > 0 && inp.right) || (this.facing < 0 && inp.left);
      this.ducking = !!inp.down;
      this.blocking = false;
      if (inp.block) this.blocking = inp.down ? 'low' : 'high';
      else if (away && scene.phase === 'fight' && foe.state === 'attack') this.blocking = inp.down ? 'low' : 'high';
      if (this.blocking) { this.state = 'block'; }
      else if (this.ducking) { this.state = 'duck'; }
      else if (toward || away) {
        this.state = 'walk';
        this.walkAnimT += dt;
        const dir = toward ? this.facing : -this.facing;
        this.x += dir * this.stats.walk * dt; // walk starts frame 1 — no acceleration ramp
        this.clampX();
        // v0.7.13 FIGHT LOG — walk direction CHANGES only (observation
        // only): toward/away flips when the held direction or the
        // facing flips; steady walking is one event, not one per frame.
        // _walkDir is NOT reset on idle — a stop-start walk in the same
        // direction is still the same direction (the CPU's think cycle
        // pauses its walk every ~0.14s, which would otherwise spam one
        // event per approach burst).
        const wdir = toward ? 'toward' : 'away';
        if (this._walkDir !== wdir) {
          this._walkDir = wdir;
          scene.log('walk', { fighter: this.def.key, dir: wdir, x: Math.round(this.x) });
        }
      } else this.state = 'idle';
    }
    clampX() { this.x = Math.max(56, Math.min(VW - 56, this.x)); }
    curAnim() {
      if (this.state === 'attack' && this.anim) return this.anim;
      if (this.state === 'hurt' || this.state === 'down') return this.anims ? this.anims.hurt : null;
      if (this.state === 'block' || this.state === 'blockstun' || this.state === 'wake') return this.anims ? this.anims.block : null;
      if (this.state === 'duck') return this.anims ? this.anims.duck : null;
      if (this.state === 'jump' || this.state === 'prejump') return this.anims ? this.anims.jump : null;
      if (this.state === 'dash') return this.anims ? this.anims[this.dashAnim || 'dash_forward'] : null;
      if (this.state === 'walk') return this.anims ? (this.anims.walk || this.anims.dash_forward) : null;
      return this.anims ? this.anims.idle : null;
    }
    curFrame() {
      const a = this.curAnim();
      if (this.def.sprite === 'standin') return { standin: true };
      if (!a) return null;
      if (this.state === 'attack' && this.anim) {
        if (this.finisher) return a.frames[Math.min(this.animIdx, a.frames.length - 1)];
        if (this.animPhase) {
          // 3-frame specials: frame 0 = startup, frame 1 = active, frame 2 = recovery.
          const m = this.move;
          const idx = this.moveF < m.startup ? 0 : this.moveF < m.startup + Math.max(1, m.active) ? 1 : 2;
          return a.frames[Math.min(idx, a.frames.length - 1)];
        }
        return a.frames[Math.min(this.animIdx, a.frames.length - 1)];
      }
      if (this.state === 'walk') {
        const idx = Math.floor(this.walkAnimT / 0.18) % a.frames.length;
        return a.frames[idx];
      }
      if (this.state === 'jump' || this.state === 'prejump') {
        if (this.airMove) return a.frames[Math.min(this.animIdx, a.frames.length - 1)];
        if (this.vy < -200) return a.frames[0];
        if (this.vy > 200) return a.frames[3];
        return a.frames[1];
      }
      if (this.state === 'duck') return a.frames[Math.min(2, a.frames.length - 1)];
      if (this.state === 'block' || this.state === 'blockstun' || this.state === 'wake') return a.frames[this.blocking === 'low' ? 2 : 0];
      if (this.state === 'hurt' || this.state === 'down') return a.frames[0];
      return a.frames[0];
    }
    render(r) {
      if (this.def.sprite === 'standin') { drawStandin(r, this); return; }
      const f = this.curFrame();
      if (!f || !f.tex) return;
      let alpha = 1;
      if (this.state === 'ko') alpha = 0.85;
      if (!f.ext) {
        const w = CELL * SCALE, h = CELL * SCALE;
        r.drawImage(f.tex, f.sx, f.sy, CELL, CELL, this.x, this.feetY, w, h,
          { flipX: this.facing < 0, ax: PIVOT_X / CELL, ay: PIVOT_Y / CELL, alpha: alpha });
        return;
      }
      // v0.7.15 EXTENSION RULE (FRAMEWORK.md §2.12): the frame extends,
      // the body does not shrink. Source rect = cell origin + (dx, dy),
      // size (w, h) sheet px, drawn at the same SCALE; the pivot
      // (256,478) inside the extended rect maps to the same screen
      // point (this.x, this.feetY) in both facings. Pocket mirrors
      // flipX within the destination rect, so the flipped pivot lands
      // at drawX + (1 - 2*ax) * destW — shift drawX by that amount so
      // the pivot stays on this.x. Visual only.
      const e = f.ext;
      const dw = e.w * SCALE, dh = e.h * SCALE;
      const ax = (PIVOT_X - e.dx) / e.w, ay = (PIVOT_Y - e.dy) / e.h;
      const flip = this.facing < 0;
      const drawX = flip ? this.x - (1 - 2 * ax) * dw : this.x;
      r.drawImage(f.tex, f.sx + e.dx, f.sy + e.dy, e.w, e.h, drawX, this.feetY, dw, dh,
        { flipX: flip, ax: ax, ay: ay, alpha: alpha });
    }
  }

  /* ------------------------------------------------------------ stand-in renderer */
  // TEMPORARY stand-in fighters (v0.7): canvas-drawn humanoids matched to
  // each fighter's style / weapon / colours / silhouette from ROSTER.md.
  // These are NOT the finished art — real sheets are drawn one fighter at
  // a time later. Poses are procedural: idle bob, walk step, duck, block,
  // hurt lean, down (lying), jump tuck, dash lean, and per-move attack
  // poses (punch/kick/uppercut/cyclone/spin/slam/blast/throw).
  // Height ~175 screen px, same on-screen scale as the real sprites.
  function drawStandin(r, f) {
    const def = f.def;
    const x = f.x, gy = f.feetY;
    const dir = f.facing;
    const buildW = def.build === 'huge' ? 1.35 : def.build === 'wide' ? 1.2 : def.build === 'slim' ? 0.85 : 1;
    const buildH = def.build === 'huge' ? 1.12 : def.build === 'slim' ? 1.02 : 1;
    const H = 168 * buildH; // total height in screen px
    const skin = '#e8b48a';
    const pants = '#22222e';
    const col = def.color, acc = def.accent;
    const alpha = f.state === 'ko' ? 0.85 : 1;
    // Pose parameters from state / move.
    let lean = 0, crouch = 0, armF = 0, armB = 0, legF = 0, legB = 0, airY = 0, spin = 0;
    const t = f.frame;
    switch (f.state) {
      case 'idle': lean = Math.sin(t * 0.08) * 2; armF = 12; armB = -8; break;
      case 'walk': { const s = Math.sin(f.walkAnimT * 18); legF = s * 16; legB = -s * 16; armF = -s * 8; armB = s * 8; break; }
      case 'duck': crouch = 34; lean = 8; armF = 20; break;
      case 'block': armF = -38; armB = -30; lean = -4; break;
      case 'blockstun': armF = -38; armB = -30; lean = -10; break;
      case 'hurt': lean = -16; armF = -24; armB = 18; break;
      case 'down': crouch = 999; break; // lying — handled below
      case 'wake': armF = -30; armB = -24; break;
      case 'prejump': crouch = 14; break;
      case 'jump': airY = -14; legF = 18; legB = 26; armF = -20; armB = -14; break;
      case 'land': crouch = 18; break;
      case 'dash': lean = dir * 14; legF = 22; legB = -14; break;
      case 'attack': {
        const m = f.move;
        if (m) {
          const ph = f.moveF <= m.startup ? 0 : f.moveF <= m.startup + Math.max(1, m.active) ? 1 : 2;
          const n = f.moveName;
          if (n === 'uppercut') { armF = ph === 0 ? 20 : ph === 1 ? -70 : -20; lean = ph === 1 ? -8 : 4; crouch = ph === 0 ? 12 : 0; }
          else if (n === 'cyclone') { spin = ph * 120; armF = -50; armB = 50; }
          else if (n === 'slam') { armF = ph === 0 ? -40 : ph === 1 ? 60 : 20; crouch = ph === 1 ? 16 : 0; lean = ph === 1 ? 12 : 0; }
          else if (n === 'blastLight' || n === 'blastHeavy') { armF = ph === 1 ? 55 : 25; armB = -10; }
          else if (n === 'sweep') { crouch = 40; legF = 55; lean = 14; }
          else if (n === 'overhead') { armF = -60; lean = -6; }
          else if (n === 'stepKick' || n === 'crouchPunch') { legF = n === 'stepKick' ? 42 : 0; armF = n === 'crouchPunch' ? 45 : 10; crouch = n === 'crouchPunch' ? 18 : 0; }
          else if (n === 'throw') { armF = 48; armB = 40; lean = 6; }
          else if (n === 'finisher') { armF = 50; armB = -40; }
          else { // jab/kick strings
            const punch = f.comboKind === 'punch' || n.indexOf('jab') === 0;
            if (punch) { armF = 52; lean = 6; } else { legF = 48; lean = 8; }
          }
        }
        break;
      }
      default: break;
    }
    const hipY = gy - H * 0.52 + crouch * 0.7 - airY;
    const shoulderY = gy - H * 0.88 + crouch - airY;
    const headY = gy - H * 0.97 + crouch - airY;
    const hipX = x - lean * 0.4;
    const shX = x + lean * 0.5;
    if (f.state === 'down') {
      // Lying flat: body horizontal on the ground.
      r.fillRect(x - 62 * buildW, gy - 16, 124 * buildW, 16, col, { alpha: alpha });
      r.drawTexture(f.game.circle(11, skin), x - 68 * buildW, gy - 8, { ax: 0.5, ay: 0.5, alpha: alpha });
      r.line(x + 62 * buildW, gy - 8, x + 84 * buildW, gy - 4, 7, pants, { alpha: alpha });
      return;
    }
    // Legs (back leg, then front leg).
    const legLen = H * 0.5;
    r.line(hipX, hipY, hipX - dir * legB * 0.7, gy - 2, 9 * buildW, pants, { alpha: alpha });
    r.line(hipX, hipY, hipX + dir * legF * 0.7, gy - 2, 9 * buildW, pants, { alpha: alpha });
    // Torso.
    const torsoH = H * 0.38;
    r.fillRect(shX - 13 * buildW, shoulderY, 26 * buildW, torsoH, col, { alpha: alpha, rotation: (lean * 0.01) * dir, ax: 0.5, ay: 0 });
    r.fillRect(shX - 13 * buildW, shoulderY + torsoH * 0.55, 26 * buildW, 5, acc, { alpha: alpha });
    // Head.
    r.drawTexture(f.game.circle(12, skin), shX, headY, { ax: 0.5, ay: 0.5, alpha: alpha });
    // Hair / hat by build + weapon hint.
    r.drawTexture(f.game.circle(12, '#111111'), shX, headY - 4, { ax: 0.5, ay: 0.5, alpha: alpha * 0.9 });
    // Arms + weapon. Front arm first (weapon hand).
    const handFX = shX + dir * armF * 0.9, handFY = shoulderY + 22 + (armF < 0 ? armF * 0.5 : armF * 0.2);
    const handBX = shX - dir * armB * 0.7, handBY = shoulderY + 26;
    r.line(shX, shoulderY + 10, handBX, handBY, 8, col, { alpha: alpha });
    r.line(shX, shoulderY + 10, handFX, handFY, 8, col, { alpha: alpha });
    drawWeapon(r, f, def, handFX, handFY, dir, spin, alpha);
    // Belt / sash.
    r.fillRect(shX - 13 * buildW, hipY - 6, 26 * buildW, 6, acc, { alpha: alpha });
  }
  // Weapon drawing for stand-ins: a distinct silhouette per weapon type.
  function drawWeapon(r, f, def, hx, hy, dir, spin, alpha) {
    const w = def.weapon || '';
    const glow = def.accent;
    const rot = spin ? (spin * Math.PI) / 180 : 0;
    const L = (x1, y1, x2, y2, wd, c) => r.line(x1, y1, x2, y2, wd, c, { alpha: alpha });
    if (/laser sword/.test(w)) {
      L(hx, hy, hx + dir * 46, hy - 34, 5, glow);
      L(hx, hy, hx + dir * 46, hy - 34, 2, '#ffffff');
    } else if (/katana/.test(w)) {
      L(hx, hy, hx + dir * 44, hy - 30, 4, '#dfe6ee');
      L(hx, hy, hx + dir * 10, hy - 6, 6, '#5a4632');
    } else if (/butterfly knives|twin daggers|knives|kerambit|kunai|needles/.test(w)) {
      L(hx, hy, hx + dir * 18, hy - 10, 3, '#dfe6ee');
      L(hx, hy, hx - dir * 8, hy + 12, 3, '#dfe6ee');
    } else if (/bat wrapped/.test(w)) {
      L(hx, hy, hx + dir * 40, hy - 22, 8, '#8b5a2b');
      L(hx + dir * 14, hy - 8, hx + dir * 30, hy - 16, 2, '#c0c0c0');
    } else if (/tonfa/.test(w)) {
      L(hx, hy, hx + dir * 22, hy - 4, 6, '#5a4632');
      L(hx + dir * 8, hy - 2, hx + dir * 8, hy + 12, 5, '#5a4632');
    } else if (/war fans/.test(w)) {
      L(hx, hy, hx + dir * 20, hy - 18, 2, glow);
      L(hx, hy, hx + dir * 24, hy - 6, 2, glow);
      L(hx, hy, hx + dir * 14, hy - 24, 2, glow);
    } else if (/nunchaku/.test(w)) {
      L(hx, hy, hx + dir * 16, hy - 8, 5, '#5a4632');
      L(hx + dir * 16, hy - 8, hx + dir * 28, hy + 6, 4, '#8b5a2b');
    } else if (/chain whip|chain and wire|rope dart/.test(w)) {
      L(hx, hy, hx + dir * 20, hy - 14, 2, '#c0c0c0');
      L(hx + dir * 20, hy - 14, hx + dir * 38, hy - 2, 2, '#c0c0c0');
      L(hx + dir * 38, hy - 2, hx + dir * 48, hy - 12, 3, glow);
    } else if (/riot shield/.test(w)) {
      r.fillRect(hx, hy - 26, 10, 52, '#1a2a5e', { alpha: alpha, rotation: rot, ax: 0.5, ay: 0.5 });
    } else if (/pistol|sidearm|scoped/.test(w)) {
      L(hx, hy, hx + dir * 16, hy - 2, 5, '#222222');
    } else if (/electric baton|riot baton/.test(w)) {
      L(hx, hy, hx + dir * 30, hy - 12, 6, '#222222');
      L(hx, hy, hx + dir * 30, hy - 12, 2, glow);
    } else if (/staff/.test(w)) {
      L(hx - dir * 20, hy + 16, hx + dir * 20, hy - 26, 5, '#5a4632');
    } else if (/wine gourd/.test(w)) {
      L(hx, hy, hx + dir * 22, hy - 6, 2, '#c0c0c0');
    } else if (/fire fists|weighted gloves|electric gloves|gloves/.test(w)) {
      r.drawTexture(f.game.circle(8, glow), hx, hy, { ax: 0.5, ay: 0.5, alpha: alpha });
    } else if (/smoke/.test(w)) {
      r.drawTexture(f.game.circle(9, '#888888'), hx, hy - 6, { ax: 0.5, ay: 0.5, alpha: alpha * 0.7 });
    }
    // spin (cyclone): a horizontal arc around the fighter.
    if (spin) {
      L(hx - dir * 34, hy - 10, hx + dir * 34, hy - 10, 3, glow);
    }
  }

  /* ------------------------------------------------------------ fight log */
  // v0.7.13 FIGHT LOG — one plain-words line per log event, for the
  // results screen. Finisher hits/throws carry move 'finisher', so the
  // line names the finisher animation + frame instead.
  function fightLogName(key) {
    const d = FIGHTERS[key];
    return d ? d.name : key;
  }
  function fightLogMove(ev) {
    if (ev.move === 'finisher' && ev.attAnim) return ev.attAnim + ' f' + ev.attIdx;
    return ev.move || '';
  }
  function fightLogLine(ev) {
    const f = 'f' + ev.f;
    switch (ev.type) {
      case 'match_start': return f + ' — Match starts: ' + fightLogName(ev.p1) + ' vs ' + fightLogName(ev.p2) + ' on ' + ev.stage + ' (' + ev.diff + ')' + (ev.via && ev.via !== 'menu' ? ' · ' + ev.via : '');
      case 'round_start': return f + ' — Round ' + ev.round + ' starts';
      case 'round_end': {
        const w = ev.winner ? fightLogName(ev.winner) + ' takes it' : 'draw — no point';
        return f + ' — Round ' + ev.round + ' ends: ' + w + ' by ' + ev.reason + ' · score ' + ev.score[0] + '–' + ev.score[1];
      }
      case 'match_end': return f + ' — Match ends: ' + fightLogName(ev.winner) + ' wins ' + ev.score[0] + '–' + ev.score[1];
      case 'frame_stats': return f + ' — Round ' + ev.round + ' timing: ' + ev.frames + ' frames in ' + ev.elapsedS + 's · avg ' + ev.avgMs + 'ms · min ' + ev.minMs + 'ms · max ' + ev.maxMs + 'ms · ' + ev.hitches + ' hitches over 33ms';
      case 'anim_start': return f + ' — ' + fightLogName(ev.fighter) + ' starts ' + (ev.anim || ev.move) + (ev.move && ev.anim && ev.move !== ev.anim ? ' (' + ev.move + ')' : '') + ' · frame ' + ev.idx;
      case 'anim_end': return f + ' — ' + fightLogName(ev.fighter) + ' finishes ' + (ev.anim || ev.move) + (ev.why && ev.why !== 'done' ? ' (' + ev.why + ')' : '');
      case 'hit': return f + ' — ' + fightLogName(ev.att) + ' ' + fightLogMove(ev) + ' hits ' + fightLogName(ev.def) + ' for ' + ev.dmg + ' (' + ev.hpBefore + '→' + ev.hpAfter + ' HP, combo ' + ev.combo + ')' + (ev.counter ? ' · COUNTER' : '') + (ev.knockdown ? ' · knocks down (' + ev.knockdown + ')' : '');
      case 'block': return f + ' — ' + fightLogName(ev.def) + ' blocks ' + fightLogName(ev.att) + ' ' + fightLogMove(ev) + (ev.chip ? ' (chip ' + ev.chip + ', ' + ev.hpBefore + '→' + ev.hpAfter + ' HP)' : ' (no chip)');
      case 'whiff': return f + ' — ' + fightLogName(ev.att) + ' ' + fightLogMove(ev) + ' whiffs (' + ev.reason + ', foe ' + ev.dist + 'px away)';
      case 'nonhit': return f + ' — ' + fightLogName(ev.att) + ' ' + fightLogMove(ev) + ' connects but deals no damage (grip/feint)';
      case 'tech': return f + ' — ' + fightLogName(ev.def) + ' techs ' + fightLogName(ev.att) + '’s ' + fightLogMove(ev) + ' (pushed apart ' + ev.distBefore + '→' + ev.distAfter + 'px)';
      case 'throw': return f + ' — ' + fightLogName(ev.att) + ' ' + fightLogMove(ev) + ' grabs ' + fightLogName(ev.def) + ' for ' + ev.dmg + ' (' + ev.hpBefore + '→' + ev.hpAfter + ' HP) · knocks down (' + ev.knockdown + ')';
      case 'parry': return f + ' — ' + fightLogName(ev.def) + ' parries ' + fightLogName(ev.att) + ' ' + ev.move + ' (' + fightLogName(ev.att) + ' stunned ' + ev.stun + 'f)';
      case 'evade': return f + ' — ' + fightLogName(ev.def) + ' evades ' + fightLogName(ev.att) + ' ' + ev.move;
      case 'armour': return f + ' — ' + fightLogName(ev.def) + ' absorbs ' + fightLogName(ev.att) + ' ' + ev.move + (ev.def === 'dong-hyuk' ? ' on the Beads Guard (no damage, holds his ground)' : ' on the Bull Guard (no damage, keeps walking)');
      case 'knockdown': return f + ' — ' + fightLogName(ev.fighter) + ' knocked down (' + ev.kind + ', ' + ev.downF + 'f)';
      case 'wakeup': return f + ' — ' + fightLogName(ev.fighter) + ' gets up after ' + ev.downF + 'f down';
      case 'ko': return f + ' — ' + fightLogName(ev.fighter) + ' is KO’d';
      case 'dash': return f + ' — ' + fightLogName(ev.fighter) + ' dashes ' + ev.dir;
      case 'jump': return f + ' — ' + fightLogName(ev.fighter) + ' jumps';
      case 'air_dash': return f + ' — ' + fightLogName(ev.fighter) + ' air-dashes';
      case 'walk': return f + ' — ' + fightLogName(ev.fighter) + ' walks ' + ev.dir;
      case 'projectile': return f + ' — ' + fightLogName(ev.fighter) + ' throws ' + ev.move;
      default: return f + ' — ' + ev.type;
    }
  }

  /* ------------------------------------------------------------ fight */
  class FightScene extends Scene {
    constructor(pKey, cKey, sIdx, dIdx, tourney, via) {
      super();
      this.kind = 'fight';
      this.pKey = pKey; this.cKey = cKey; this.sIdx = sIdx; this.dIdx = dIdx;
      this.tourney = tourney || null; // arcade ladder context, or null for VS CPU
      this.via = via || 'menu'; // how this match started: menu / rematch / retry / next
      this.stage = STAGES[sIdx]; this.diff = DIFFS[dIdx];
      this.groundY = Math.round(VH * this.stage.ground);
      this.round = 1; this.timer = ROUND_TIME; this.phase = 'intro'; this.phaseT = 0;
      this.banner = ''; this.bannerSub = '';
      this.paused = false; this.matchOver = false; this.winner = null;
      this.hitstopF = 0; this.sparks = []; this.projectiles = [];
      this.cpuThink = 0; this.cpuBlockT = 0; this.cpuBlockLow = false;
      // v0.7.13 FIGHT LOG — structured, frame-numbered event log.
      // Observation only: log() reads state and appends to an array;
      // it never writes game state. Capped at the last 2000 events so
      // memory stays flat; exposed as window.__FG.fightLog (the scene
      // IS __FG) for the verify scripts, and shown on the results
      // screen. logFrame counts scene update() calls (one per loop
      // iteration, hitstop included); logTotals are per-match running
      // damage totals per fighter slot. _fs accumulates per-loop frame
      // timing for the current round's fight phase.
      this.fightLog = [];
      this.fightLogCap = 2000;
      this.logFrame = 0;
      this.logTotals = { p1: { dealt: 0, taken: 0, hits: 0, blocks: 0, techs: 0 }, p2: { dealt: 0, taken: 0, hits: 0, blocks: 0, techs: 0 } };
      this._fs = { frames: 0, time: 0, min: Infinity, max: 0, hitches: 0 };
      this.p1 = new Fighter(FIGHTERS[pKey], 330, 1, false);
      this.p2 = new Fighter(FIGHTERS[cKey], 630, -1, true);
      this.p1.setGround(this.groundY); this.p2.setGround(this.groundY);
      window.__FG = this;
    }
    // Append one fight-log event. data must be JSON-serializable
    // (numbers / strings / booleans / null / plain objects only) so the
    // verify scripts can read the log straight out of the page.
    log(type, data) {
      const ev = { f: this.logFrame, t: this.game ? Math.round(this.game.time * 1000) / 1000 : 0, type: type };
      if (data) for (const k in data) ev[k] = data[k];
      this.fightLog.push(ev);
      if (this.fightLog.length > this.fightLogCap) this.fightLog.shift();
    }
    // Running damage totals: att's slot gains dealt + a hit (or a
    // block, when isBlock), def's slot gains taken. Returns att's
    // running dealt total for the event that called it.
    noteDamage(att, def, dmg, isBlock) {
      const a = att === this.p1 ? 'p1' : 'p2';
      const d = a === 'p1' ? 'p2' : 'p1';
      this.logTotals[a].dealt += dmg;
      this.logTotals[d].taken += dmg;
      if (isBlock) this.logTotals[d].blocks++;
      else this.logTotals[a].hits++;
      return this.logTotals[a].dealt;
    }
    enter() {
      this.p1.game = this.game; this.p2.game = this.game;
      this.p1.scene = this; this.p2.scene = this;
      window.__FG = this;
      // v0.7.13 FIGHT LOG — match + round 1 start markers (observation only).
      this.log('match_start', { round: 1, p1: this.p1.def.key, p2: this.p2.def.key, stage: this.stage.name, diff: this.diff.name, via: this.via });
      this.log('round_start', { round: 1 });
      this.uiEl = document.createElement('div');
      this.uiEl.className = 'ui-root';
      this.game.container.appendChild(this.uiEl);
      this.vroot = new Root(this.uiEl);
      const g = this.game;
      const mk = (x, y, r, label, key) => {
        const b = new Button(g, { x: x, y: y, r: r, label: label, font: 'bold 15px system-ui, sans-serif' });
        b._key = key; this.addUI(b); return b;
      };
      this.btnLeft = mk(60, VH - 108, 34, '◀', 'left');
      this.btnRight = mk(160, VH - 108, 34, '▶', 'right');
      this.btnDown = mk(110, VH - 50, 26, '▼', 'down');
      this.btnJump = mk(230, VH - 62, 30, 'JMP', 'jump');
      this.btnPunch = mk(VW - 230, VH - 62, 32, 'P', 'punch');
      this.btnKick = mk(VW - 150, VH - 62, 32, 'K', 'kick');
      this.btnSpecial = mk(VW - 70, VH - 62, 32, 'S', 'special');
      this.btnBlock = mk(VW - 150, VH - 128, 30, 'BLK', 'block');
      this.btnDash = mk(VW - 70, VH - 128, 30, 'DSH', 'dash');
      this.btnThrow = mk(VW - 230, VH - 128, 30, 'THR', 'throw');
      this.sync();
    }
    exit() { if (this.uiEl) this.uiEl.remove(); window.__FG = null; }
    addSpark(x, y, color, n) {
      for (let i = 0; i < n; i++) {
        this.sparks.push({ x: x, y: y, vx: (Math.random() - 0.5) * 260, vy: -Math.random() * 200 - 40, t: 0.18, color: color });
      }
    }
    spawnProjectile(f, move) {
      const isEmber = f.def.key === 'ember';
      this.projectiles.push({
        x: f.x + f.facing * 70, y: f.feetY - 120, vx: f.facing * move.projSpeed, dmg: move.dmg,
        owner: f, color: isEmber ? '#ff7a3c' : f.def.accent, r: isEmber ? 16 : 12, spin: 0,
        move: move,
      });
      beep(this.game, isEmber ? 500 : 700, 0.12, 'sawtooth', -200, 0.1);
      // v0.7.13 FIGHT LOG — projectile spawn (observation only; the
      // hit itself logs through takeHit).
      this.log('projectile', { fighter: f.def.key, move: f.moveName, x: Math.round(f.x + f.facing * 70) });
    }
    tryMeleeHit(att, def, move) {
      if (def.state === 'ko' || def.state === 'down') return false;
      if (def.invulnF > 0) return false; // wake-up invulnerability
      // Defender's invulnerability: DP / 6P upper-body invuln vs air
      // attacks only (NOT vs grounded strikes — no meterless full invuln).
      if (def.state === 'attack' && def.move && def.move.invuln) {
        const iv = def.move.invuln;
        if (def.moveF >= iv.from && def.moveF <= iv.to && iv.vs === 'air' && (move.kind === 'air' || att.air)) return false;
      }
      const dx = def.x - att.x;
      const dist = Math.abs(dx);
      // A cross-up air normal (Kage's air kick) connects from either side:
      // the attacker has jumped over the defender, so the facing check
      // would wrongly whiff it. Blocking still uses the attacker's CURRENT
      // side (takeHit), so the defender must hold the NEW away direction.
      const facingOk = (move.crossup && att.air) ||
        ((att.facing > 0 && dx > 0) || (att.facing < 0 && dx < 0) || dist < 40);
      if (!facingOk) return false;
      if (dist > move.reach + 34) return false;
      if (def.air && move.kind !== 'air' && !move.antiAir) return false; // whiffs over a jumping foe
      if (att.air && move.kind !== 'air') return false;
      // v0.7 — air attacks only connect near the ground. A jump kick
      // started at the apex whiffs a grounded foe: that is what makes a
      // jump-in deep or shallow, and what lets anti-airs win. Air-vs-air
      // needs vertical overlap instead. Anti-air strikes reach up, but
      // not to the jump apex (200px).
      if (move.kind === 'air' && att.air) {
        if (def.air) { if (Math.abs(att.feetY - def.feetY) > 160) return false; }
        else if (att.feetY < att.groundY - 130) return false;
      }
      if (def.air && move.antiAir && def.feetY < def.groundY - 200) return false;
      // Jump-in advantage scales with depth and is CAPPED (+8 on block,
      // +10 on hit): the deeper the hit, the fewer fall frames remain
      // before the attacker lands (+2f landing recovery).
      let m = move;
      if (move.kind === 'air' && att.air) {
        const fallF = Math.max(0, Math.ceil(((att.groundY - att.feetY) / Math.max(att.vy, 200)) * 60));
        m = Object.assign({}, move, {
          blockstun: Math.min(move.blockstun, fallF + LAND_F + 8),
          hitstun: Math.min(move.hitstun, fallF + LAND_F + 10),
        });
      }
      // v0.7.2 — Chi Sao parry (Mei-Lin S2, kind 'parry'): while the
      // defender is inside the parry move's active window, a high/mid
      // melee strike that WOULD have connected is caught instead. The
      // attacker is stunned 30f (no damage, no combo), the defender
      // cancels to neutral with advantage. Never vs lows (height check
      // above), never vs throws or projectiles (those never reach here as
      // a parryable hit). A jump-in IS catchable (height 'high') — the
      // attacker is grounded first so nobody hangs frozen in the air.
      if (def.state === 'attack' && def.move && def.move.kind === 'parry' &&
          def.moveF >= def.move.startup && def.moveF < def.move.startup + def.move.active &&
          (move.height === 'high' || move.height === 'mid') &&
          move.kind !== 'projectile' && move.kind !== 'throw') {
        const attAnim = att.anim ? att.anim.name : null;
        const attMoveName = att.moveName;
        att.resetChain();
        att.move = null; att.anim = null; att.attackSingle = false; att.finisher = false;
        att.state = 'hurt'; att.stunF = 30; att.blockstunF = 0;
        if (att.air) { att.air = false; att.vy = 0; att.feetY = att.groundY; att.airMove = null; att.airMoveF = 0; att.airMoveHitDone = false; }
        def.resetChain();
        def.move = null; def.anim = null; def.attackSingle = false; def.finisher = false;
        def.state = 'idle'; def.stunF = 0; def.blockstunF = 0; def.comboCount = 0;
        this.addSpark((att.x + def.x) / 2, def.feetY - 110, '#f9d733', 10);
        beep(this.game, 520, 0.08, 'square', 0, 0.1);
        this.hitstopF = HITSTOP.special || 12;
        // v0.7.13 FIGHT LOG — parry catch (observation only).
        this.log('parry', { att: att.def.key, def: def.def.key, move: attMoveName, attAnim: attAnim, stun: 30 });
        this.log('anim_end', { fighter: att.def.key, move: attMoveName, anim: attAnim, why: 'parried' });
        return true;
      }
      // v0.7.10 — Smoke Veil evade (Sora S2, kind 'evade'): while the
      // defender is inside the evade move's active window, a melee
      // strike that WOULD have connected whiffs instead — the step-back
      // (retreat, in the attack update) puts her just out of the way.
      // NOT a parry: no catch, no stun on the attacker, no cancel to
      // neutral — the attacker just misses and their move keeps going,
      // so a strike whose active frames outlast the window can still
      // connect after it ends. NOT invulnerability either: the defender
      // is still there and still hittable outside the window, and the
      // whiff applies to melee only — throws and projectiles resolve on
      // their own paths and are unaffected.
      // v0.7.17 — Kucing Evade height gate (Eun S2, lowProfile): a
      // low-profile evade only slips HIGH/MID melee — the attack
      // passes over her crouch — while a LOW strike connects outright
      // (the bible's stated balance: she loses to lows). Moves without
      // lowProfile (Sora's Smoke Veil) keep whiffing every height.
      if (def.state === 'attack' && def.move && def.move.kind === 'evade' &&
          def.moveF >= def.move.startup && def.moveF < def.move.startup + def.move.active &&
          !(def.move.lowProfile && move.height === 'low') &&
          move.kind !== 'projectile' && move.kind !== 'throw') {
        // v0.7.13 FIGHT LOG — evade whiff, once per move (observation
        // only). The attacker's move keeps going and may still connect
        // after the window ends; its end is not double-logged as a
        // whiff (see Fighter.update's move-end branch, which clears
        // _evadedName; startMove clears it for the next move).
        if (att._evadedName !== att.moveName) {
          att._evadedName = att.moveName;
          this.log('evade', { att: att.def.key, def: def.def.key, move: att.moveName, attAnim: att.anim ? att.anim.name : null });
        }
        return false;
      }
      // v0.7.14 — Bull Guard armour (Tae S2, kind 'armour'): while the
      // defender is inside the armour move's active window, ONE high/mid
      // melee strike that WOULD have connected is absorbed instead — no
      // damage, no hitstun, reduced pushback (7px instead of 22/45),
      // and the defender keeps walking forward (the 'advance' flag, in
      // the attack update). NOT a parry: no catch, no stun on the
      // attacker, no cancel to neutral — the attacker's strike is spent
      // (moveHitDone, so it does not retry on later active frames) and
      // their move keeps going to recovery, so a chain can continue.
      // Lows connect fully (he cannot block low while it is active).
      // Throws and projectiles resolve on their own paths and are
      // unaffected. A second hit inside the window connects normally
      // (the armour is spent — armourSpent, reset in startMove).
      if (def.state === 'attack' && def.move && def.move.kind === 'armour' &&
          !def.armourSpent &&
          def.moveF >= def.move.startup && def.moveF < def.move.startup + def.move.active &&
          (move.height === 'high' || move.height === 'mid') &&
          move.kind !== 'projectile' && move.kind !== 'throw') {
        def.armourSpent = true;
        const attAnim = att.anim ? att.anim.name : null;
        const attMoveName = att.moveName;
        att.moveHitDone = true; // the strike is spent — it does not retry
        def.x += (def.x < att.x ? -1 : 1) * 7; def.clampX(); // reduced pushback, 7px
        this.addSpark((att.x + def.x) / 2, def.feetY - 110, '#f9d733', 6);
        beep(this.game, 300, 0.08, 'square', 0, 0.1);
        // v0.7.14 FIGHT LOG — armour absorb (observation only).
        this.log('armour', { att: att.def.key, def: def.def.key, move: attMoveName, attAnim: attAnim });
        return true;
      }
      return def.takeHit(m, att, this);
    }
    // Throw resolution: 5f startup, unblockable, very short range.
    // Tech window 8f — defender pressing throw in that window techs it.
    // Throw-invulnerable 5f after blockstun / wake-up. Strike wins if the
    // defender's attack is active on the connect frame. Throws whiff on a
    // defender in blockstun/hitstun or in the air.
    tryThrowHit(att, def, move) {
      const dist = Math.abs(def.x - att.x);
      if (dist > move.reach + 10) return false;
      if (def.air || def.state === 'ko' || def.state === 'down') return false;
      if (def.state === 'blockstun' || def.state === 'hurt') return false;
      if (def.throwInvulnF > 0) return false;
      if (def.state === 'attack' && def.move && def.moveF > def.move.startup && def.moveF <= def.move.startup + def.move.active) return false; // strike wins
      if (def.frame - def.lastThrowPressF <= THROW_TECH_F) {
        // Teched: both pushed apart, no damage, both neutral.
        const distBefore = Math.round(Math.abs(def.x - att.x));
        const attXBefore = Math.round(att.x), defXBefore = Math.round(def.x);
        def.x += (def.x < att.x ? -1 : 1) * 40; att.x += (att.x < def.x ? -1 : 1) * 40;
        def.clampX(); att.clampX();
        def.state = 'idle'; def.stunF = 0; def.blockstunF = 0;
        this.addSpark((att.x + def.x) / 2, def.feetY - 110, '#9fd8ff', 8);
        beep(this.game, 420, 0.06, 'square', 0, 0.08);
        // v0.7.13 FIGHT LOG — throw tech, with the push-apart in
        // positions (observation only; the old 2ms poll missed the
        // 80px jump in one frame — the log carries it exactly).
        this.logTotals[def === this.p1 ? 'p1' : 'p2'].techs++;
        this.log('tech', { att: att.def.key, def: def.def.key, move: att.moveName, attAnim: att.anim ? att.anim.name : null, attIdx: att.animIdx, distBefore: distBefore, distAfter: Math.round(Math.abs(def.x - att.x)), attXBefore: attXBefore, attXAfter: Math.round(att.x), defXBefore: defXBefore, defXAfter: Math.round(def.x) });
        return true;
      }
      def.resetChain();
      const hpBefore = def.hp;
      const dmg = Math.max(1, Math.round(move.dmg * att.dmgMul));
      def.hp = Math.max(0, def.hp - dmg);
      att.comboCount++; att.lastHitAt = this.game.time;
      // v0.7.11 — a throw's knockdown follows move.knockdown, like the
      // melee path already did: 'soft' -> KNOCKDOWN_SOFT_F (quick-rise
      // eligible), anything else -> KNOCKDOWN_HARD_F. Every existing
      // throw declares 'hard', so only Kenji's S3 Long Drag (soft — the
      // drag does not slam them) lands soft.
      def.state = 'down'; def.downF = move.knockdown === 'soft' ? KNOCKDOWN_SOFT_F : KNOCKDOWN_HARD_F;
      if (def.input.down) def.downF += DELAYED_WAKE_F;
      else if (def.input.up && move.knockdown === 'soft') def.downF -= 8;
      def.x += (def.x < att.x ? -1 : 1) * 60;
      this.addSpark(def.x, def.feetY - 110, '#ffd23e', 10);
      beep(this.game, 140, 0.12, 'square', -60, 0.14);
      this.hitstopF = HITSTOP[move.strength] || 10;
      // v0.7.13 FIGHT LOG — throw connect + knockdown + KO
      // (observation only). attIdx is the finisher frame index for a
      // finisher throw frame — the B4 evidence, straight from the log.
      const totDealt = this.noteDamage(att, def, dmg, false);
      this.log('throw', { att: att.def.key, def: def.def.key, move: att.moveName, dmg: dmg, hpBefore: hpBefore, hpAfter: def.hp, combo: att.comboCount, knockdown: move.knockdown || 'hard', attX: Math.round(att.x), defX: Math.round(def.x), attAnim: att.anim ? att.anim.name : null, attIdx: att.animIdx, totDealt: totDealt });
      def._downStartF = def.frame;
      this.log('knockdown', { fighter: def.def.key, kind: move.knockdown || 'hard', downF: def.downF });
      if (def.hp <= 0) { def.hp = 0; def.state = 'ko'; this.log('ko', { fighter: def.def.key }); }
      return true;
    }
    readPlayerInput() {
      const k = this.game.input;
      const p = this.p1;
      // Gamepad (v0.7.1): Pad.poll() already ran once this frame at the
      // top of update() — these are this frame's held/pressed states.
      // Keyboard, touch and pad are OR'd into the SAME p.input fields;
      // the 6f input buffer and Fighter.update()'s edge detection apply
      // to pad presses exactly as they do to keyboard presses.
      p.input.left = k.key('ArrowLeft') || k.key('KeyA') || this.btnLeft.held || Pad.held.left;
      p.input.right = k.key('ArrowRight') || k.key('KeyD') || this.btnRight.held || Pad.held.right;
      p.input.down = k.key('ArrowDown') || k.key('KeyS') || this.btnDown.held || Pad.held.down;
      p.input.up = k.key('ArrowUp') || k.key('KeyW') || k.key('Space') || this.btnJump.pressed || Pad.held.up;
      p.input.punch = k.keyPressed('KeyJ') || this.btnPunch.pressed || Pad.pressed.punch;
      p.input.kick = k.keyPressed('KeyK') || this.btnKick.pressed || Pad.pressed.kick;
      p.input.special = k.keyPressed('KeyL') || this.btnSpecial.pressed || Pad.pressed.special;
      p.input.block = this.btnBlock.held || Pad.held.block;
      p.input.dash = k.keyPressed('ShiftLeft') || k.keyPressed('ShiftRight') || this.btnDash.pressed || Pad.pressed.dash;
      p.input.throw = k.keyPressed('KeyT') || this.btnThrow.pressed || Pad.pressed.throw;
    }
    cpuInput(dt) {
      const c = this.p2, p = this.p1, d = this.diff;
      const inp = c.input;
      // Test hook: cpuManual freezes the CPU's decision-making WITHOUT
      // clearing its inputs, so a headless test can hold the CPU in a
      // block / walk / jump and drive it by hand. Normal play never sets it.
      if (this.cpuManual) return;
      inp.left = inp.right = inp.down = inp.up = inp.punch = inp.kick = inp.special = inp.block = inp.dash = inp.throw = false;
      if (d.idle) return;
      if (this.cpuBlockT > 0) {
        this.cpuBlockT -= dt;
        inp.block = true; inp.down = this.cpuBlockLow;
        inp.left = c.facing > 0; inp.right = c.facing < 0;
        return;
      }
      // Air attack / air dash while airborne.
      if (c.air) {
        if (!c.airAttackUsed && Math.abs(p.x - c.x) < 130) inp.kick = true;
        else if (c.airDashOK && !c.airDashUsed && Math.abs(p.x - c.x) > 200) inp.dash = true;
        this._cpuEdge = { punch: inp.punch, kick: inp.kick, special: inp.special, up: inp.up, dash: inp.dash, throw: inp.throw };
        return;
      }
      this.cpuThink -= dt;
      if (this.cpuThink > 0) return;
      this.cpuThink = d.react * (0.8 + Math.random() * 0.5);
      const dist = Math.abs(p.x - c.x);
      const r = Math.random();
      if (r < d.blunder) return; // whiff a decision
      // Reactive block — height-aware: crouch-block a low, stand-block a high.
      if (p.state === 'attack' && p.move && dist < 170 && Math.random() < d.block) {
        this.cpuBlockT = 0.4 + Math.random() * 0.4;
        this.cpuBlockLow = p.move.height === 'low' ? true : p.move.height === 'high' ? false : Math.random() < 0.5;
        return;
      }
      if (dist > 150) {
        if (r < 0.12) { inp.dash = true; inp.right = p.x > c.x; inp.left = p.x < c.x; }
        else if (r < 0.22) { inp.up = true; } // jump-in
        else { inp.right = p.x > c.x; inp.left = p.x < c.x; }
      } else {
        if (r < 0.30) inp.punch = true;
        else if (r < 0.48) inp.kick = true;
        else if (r < 0.56) { inp.down = true; inp.kick = true; } // sweep
        else if (r < 0.62) { inp.right = p.x > c.x; inp.left = p.x < c.x; inp.punch = true; } // overhead
        else if (r < 0.68 && dist < 80) { inp.throw = true; } // throw
        else if (r < 0.84 && c.spCdF <= 0) {
          if (p.air) { inp.special = true; } // uppercut vs airborne foe
          else if (dist > 110) { inp.right = p.x > c.x; inp.left = p.x < c.x; inp.special = true; } // blast
          else if (Math.random() < 0.5) { inp.down = true; inp.special = true; } // ground slam
          else inp.special = true; // uppercut
        }
        else if (r < 0.90) { inp.down = true; inp.block = true; }
        else if (r < 0.96) { inp.dash = true; inp.left = p.x > c.x; inp.right = p.x < c.x; } // dash back
        else inp.up = true;
      }
      this._cpuEdge = { punch: inp.punch, kick: inp.kick, special: inp.special, up: inp.up, dash: inp.dash, throw: inp.throw };
    }
    update(dt) {
      // Gamepad: poll ONCE per frame, here — readPlayerInput() runs later
      // in this same update and must reuse this frame's pressed edges.
      Pad.poll();
      // v0.7.13 FIGHT LOG — one loop iteration is one log frame, and
      // the fight phase accumulates per-loop timing (observation only;
      // hitstop frames count too — they are real loop iterations).
      this.logFrame++;
      if (this.phase === 'fight') {
        const fs = this._fs;
        fs.frames++; fs.time += dt;
        if (dt < fs.min) fs.min = dt;
        if (dt > fs.max) fs.max = dt;
        if (dt > 0.033) fs.hitches++;
      }
      if (Pad.pressed.start || this.game.input.keyPressed('KeyP') || this.game.input.keyPressed('Escape')) {
        this.paused = !this.paused;
        if (this.paused) this.game.pause(); else this.game.resume();
        this.sync();
        return;
      }
      if (this.paused || this.matchOver && this.phase === 'done') { this.sync(); return; }
      if (this.hitstopF > 0) {
        this.hitstopF--;
        // v0.4: hitstop freezes the fight, but it must NOT eat a chain
        // press — and v0.7: it must not eat a buffered input either.
        // Read the input and stash the press on the attacker; the CPU
        // stays frozen (only the human's presses are remembered).
        this.readPlayerInput();
        for (const f of [this.p1]) {
          if (f.attackSingle && f.state === 'attack') {
            if (f.input.punch && !f.prev.punch) { if (f.comboQueue.length < COMBO_QUEUE_MAX) f.comboQueue.push('punch'); }
            else if (f.input.kick && !f.prev.kick) { if (f.comboQueue.length < COMBO_QUEUE_MAX) f.comboQueue.push('kick'); }
          } else {
            if (f.input.throw && !f.prev.throw) f.bufferPush('throw');
            else if (f.input.up && !f.prev.up) f.bufferPush('jump');
            else if (f.input.punch && !f.prev.punch) f.bufferPush('punch');
            else if (f.input.kick && !f.prev.kick) f.bufferPush('kick');
            else if (f.input.special && !f.prev.special) f.bufferPush('special');
            else if (f.input.dash && !f.prev.dash) f.bufferPush('dash');
          }
          f.prev = { up: !!f.input.up, punch: !!f.input.punch, kick: !!f.input.kick, special: !!f.input.special, dash: !!f.input.dash, throw: !!f.input.throw };
        }
        return;
      }
      // sparks + projectiles always animate
      for (const s of this.sparks) { s.t -= dt; s.x += s.vx * dt; s.y += s.vy * dt; s.vy += 500 * dt; }
      this.sparks = this.sparks.filter((s) => s.t > 0);
      for (const pr of this.projectiles) { pr.x += pr.vx * dt; pr.spin += dt * 12; }
      // Two same-strength projectiles cancel each other (SFII rule).
      for (let i = 0; i < this.projectiles.length; i++) {
        for (let j = i + 1; j < this.projectiles.length; j++) {
          const a = this.projectiles[i], b = this.projectiles[j];
          if (a.owner !== b.owner && Math.abs(a.x - b.x) < 30 && Math.abs(a.y - b.y) < 40) {
            this.addSpark((a.x + b.x) / 2, (a.y + b.y) / 2, '#ffffff', 10);
            a.dead = b.dead = true;
          }
        }
      }
      this.projectiles = this.projectiles.filter((pr) => {
        if (pr.dead || pr.x < -40 || pr.x > VW + 40) return false;
        const foe = pr.owner === this.p1 ? this.p2 : this.p1;
        if (Math.abs(pr.x - foe.x) < 44 && Math.abs(pr.y - (foe.feetY - 110)) < 110 && foe.state !== 'ko' && foe.state !== 'down') {
          foe.takeHit(pr.move, pr.owner, this);
          this.addSpark(pr.x, pr.y, pr.color, 8);
          return false;
        }
        return true;
      });
      if (this.phase === 'intro') {
        this.phaseT += dt;
        this.banner = 'ROUND ' + this.round;
        this.bannerSub = this.round === 1 ? 'First to 2 rounds' : '';
        if (this.phaseT > 1.1) { this.phase = 'fight'; this.phaseT = 0; this.banner = 'FIGHT!'; this.bannerSub = ''; }
        this.sync();
        return;
      }
      if (this.phase === 'fight' && this.banner === 'FIGHT!') {
        this.phaseT += dt;
        if (this.phaseT > 0.6) { this.banner = ''; this.phaseT = 0; }
      }
      if (this.phase === 'fight') {
        this.timer -= dt;
        if (this.timer <= 0) { this.timer = 0; this.endRound(null); this.sync(); return; }
        this.readPlayerInput();
        this.cpuInput(dt);
        const c = this.p2;
        if (this._cpuEdge) {
          c.input.punch = c.input.punch || this._cpuEdge.punch;
          c.input.kick = c.input.kick || this._cpuEdge.kick;
          c.input.special = c.input.special || this._cpuEdge.special;
          c.input.up = c.input.up || this._cpuEdge.up;
          c.input.dash = c.input.dash || this._cpuEdge.dash;
          c.input.throw = c.input.throw || this._cpuEdge.throw;
          this._cpuEdge = null;
        }
        this.p1.update(dt, this.p2, this);
        this.p2.update(dt, this.p1, this);
        // push apart when bodies overlap
        const overlap = 56 - Math.abs(this.p1.x - this.p2.x);
        if (overlap > 0 && !this.p1.air && !this.p2.air) {
          const dir = this.p1.x < this.p2.x ? -1 : 1;
          this.p1.x += dir * overlap / 2; this.p2.x -= dir * overlap / 2;
          this.p1.clampX(); this.p2.clampX();
        }
        if (this.p1.hp <= 0 || this.p2.hp <= 0) this.endRound(this.p1.hp <= 0 ? this.p2 : this.p1);
      } else if (this.phase === 'roundEnd') {
        this.phaseT += dt;
        if (this.phaseT > 1.9) {
          if (this.p1.wins >= 2 || this.p2.wins >= 2) {
            this.phase = 'done'; this.matchOver = true;
            this.winner = this.p1.wins >= 2 ? this.p1 : this.p2;
            // v0.7.13 FIGHT LOG — match end marker (observation only).
            this.log('match_end', { winner: this.winner.def.key, score: [this.p1.wins, this.p2.wins], totals: JSON.parse(JSON.stringify(this.logTotals)) });
            if (this.tourney && this.winner === this.p1) {
              this.tourney.wins++;
              this.banner = 'LADDER ' + (this.tourney.idx + 1) + ' OF 5 CLEARED!';
            } else {
              this.banner = this.winner.def.name + ' WINS!';
            }
            this.bannerSub = '';
            const rec = this.game.save.get('record', { wins: 0, losses: 0 });
            if (this.winner === this.p1) rec.wins++; else rec.losses++;
            this.game.save.set('record', rec);
          } else {
            this.round++;
            this.resetRound();
            this.timer = ROUND_TIME;
            this.phase = 'intro'; this.phaseT = 0;
          }
        }
      }
      this.sync();
    }
    resetRound() {
      for (const f of [this.p1, this.p2]) {
        f.hp = f.maxHp; f.state = 'idle'; f.anim = null; f.move = null;
        f.stunF = 0; f.blockstunF = 0; f.invulnF = 0; f.throwInvulnF = 0;
        f.spCdF = 0; f.downF = 0; f.airMove = null; f.airDashF = 0; f.buf = [];
        f.resetChain();
        f.air = false; f.vy = 0;
      }
      this.p1.x = 330; this.p2.x = 630;
      this.p1.feetY = this.groundY; this.p2.feetY = this.groundY;
      // v0.7.13 FIGHT LOG — next round starts; the frame-timing
      // accumulator restarts per round (observation only).
      this._fs = { frames: 0, time: 0, min: Infinity, max: 0, hitches: 0 };
      this.log('round_start', { round: this.round });
    }
    endRound(winner) {
      // v0.7.13 FIGHT LOG — per-loop timing summary for the round just
      // ended, then the round-end marker with the running totals
      // (observation only).
      const fs = this._fs;
      this.log('frame_stats', { round: this.round, frames: fs.frames, elapsedS: Math.round(fs.time * 1000) / 1000, avgMs: fs.frames ? Math.round(fs.time / fs.frames * 10000) / 10 : 0, minMs: fs.frames ? Math.round(fs.min * 10000) / 10 : 0, maxMs: fs.frames ? Math.round(fs.max * 10000) / 10 : 0, hitches: fs.hitches });
      if (winner) {
        winner.wins++;
        this.banner = 'K.O.!';
        this.bannerSub = winner.def.name + ' takes round ' + this.round;
        beep(this.game, 90, 0.5, 'sawtooth', -40, 0.18);
        const loser = winner === this.p1 ? this.p2 : this.p1;
        loser.state = 'ko';
      } else {
        this.banner = 'TIME UP';
        const w = this.p1.hp === this.p2.hp ? null : (this.p1.hp > this.p2.hp ? this.p1 : this.p2);
        if (w) { w.wins++; this.bannerSub = w.def.name + ' takes round ' + this.round + ' on health'; }
        else this.bannerSub = 'Draw round — no point';
      }
      this.log('round_end', { round: this.round, winner: winner ? winner.def.key : (this.p1.hp === this.p2.hp ? null : (this.p1.hp > this.p2.hp ? this.p1.def.key : this.p2.def.key)), reason: winner ? 'KO' : 'time', score: [this.p1.wins, this.p2.wins], totals: JSON.parse(JSON.stringify(this.logTotals)) });
      this.phase = 'roundEnd'; this.phaseT = 0;
    }
    drawBack(r) {
      const tex = TEX['stage_' + this.sIdx];
      if (tex) r.drawTexture(tex, 0, 0, { w: VW, h: VH });
      else r.fillRect(0, 0, VW, VH, '#1a0f2e');
    }
    draw(r) {
      [this.p1, this.p2].forEach((f) => {
        if (f.state === 'ko') return;
        r.drawTexture(this.game.circle(24, 'rgba(0,0,0,0.45)'), f.x, this.groundY + 4, { ax: 0.5, ay: 0.5, w: 72, h: 12 });
      });
      const order = this.p1.hp <= 0 ? [this.p1, this.p2] : this.p2.hp <= 0 ? [this.p2, this.p1] : [this.p2, this.p1];
      order.forEach((f) => f.render(r));
      for (const s of this.sparks) {
        r.fillRect(s.x - 3, s.y - 3, 6, 6, s.color, { alpha: Math.max(0, s.t / 0.18) });
      }
      for (const pr of this.projectiles) {
        r.drawTexture(this.game.circle(pr.r, pr.color, '#ffffff'), pr.x, pr.y, { ax: 0.5, ay: 0.5, rotation: pr.spin });
        r.drawText(pr.owner.def.key === 'ember' ? '🔥' : '✦', pr.x, pr.y, { font: 'bold 16px system-ui', align: 'center', baseline: 'middle' });
      }
    }
    drawUI(r) {
      if (this.banner) {
        r.drawText(this.banner, VW / 2, 120, { font: '900 40px system-ui, sans-serif', color: '#f9d733', align: 'center', outline: 'rgba(0,0,0,0.7)', outlineWidth: 5 });
        if (this.bannerSub) r.drawText(this.bannerSub, VW / 2, 168, { font: 'bold 17px system-ui, sans-serif', color: '#fff', align: 'center', outline: 'rgba(0,0,0,0.7)', outlineWidth: 4 });
      }
      if (this.paused) {
        r.drawText('PAUSED', VW / 2, 220, { font: '900 30px system-ui, sans-serif', color: '#fff', align: 'center', outline: 'rgba(0,0,0,0.7)', outlineWidth: 5 });
      }
    }
    tourneyPanel() {
      // Arcade ladder panel after a match ends (or the champion screen).
      const t = this.tourney;
      const playerWon = this.winner === this.p1;
      const ladderRows = t.ladder.map((k, i) => {
        const d = FIGHTERS[k];
        const mark = i < t.idx + (playerWon ? 1 : 0) ? '✓ ' : i === t.idx ? '▶ ' : '· ';
        return h('p', { style: { color: i === t.idx ? '#f9d733' : '#c9b8d8' } }, mark + (i + 1) + '. ' + d.name + ' ' + (d.nick || '') + ' — ' + FACTIONS[d.faction].name);
      });
      if (playerWon && t.idx >= t.ladder.length - 1) {
        return h('div', { className: 'panel-wrap' },
          h('div', { className: 'panel wide' },
            h('h2', {}, 'CHAMPION OF THE CITY'),
            h('p', { className: 'big-score' }, this.p1.def.name + ' takes the ladder 5–0'),
            h('p', {}, 'Five factions, five fights, one winner. The grid is yours.'),
            h('div', { className: 'row' },
              h('button', { className: 'big', onPointerDown: () => this.game.scenes.replace(new MenuScene()) }, 'BACK TO MENU')),
            this.fightLogPanel()));
      }
      if (playerWon) {
        const nextKey = t.ladder[t.idx + 1];
        const next = FIGHTERS[nextKey];
        const nextDiff = [0, 1, 1, 2, 2][t.idx + 1];
        return h('div', { className: 'panel-wrap' },
          h('div', { className: 'panel wide' },
            h('h2', {}, 'LADDER ' + (t.idx + 1) + ' OF 5 CLEARED'),
            h('p', { className: 'big-score' }, this.p1.wins + ' — ' + this.p2.wins),
            h('p', {}, 'Next: ' + next.name + ' ' + (next.nick || '') + ' — ' + next.style + ', ' + next.weapon + ' (' + DIFFS[nextDiff].name + ').'),
            h('div', {}, ladderRows),
            h('div', { className: 'row' },
              h('button', { className: 'big', onPointerDown: () => {
                t.idx++;
                loadAssets(() => this.game.scenes.replace(new FightScene(t.playerKey, nextKey, this.sIdx, nextDiff, t, 'next')));
              } }, 'NEXT OPPONENT →'),
              h('button', { className: 'ghost', onPointerDown: () => this.game.scenes.replace(new MenuScene()) }, 'QUIT TO MENU')),
            this.fightLogPanel()));
      }
      return h('div', { className: 'panel-wrap' },
        h('div', { className: 'panel wide' },
          h('h2', {}, this.p2.def.name + ' WINS THE MATCH'),
          h('p', { className: 'big-score' }, this.p1.wins + ' — ' + this.p2.wins),
          h('p', {}, 'The ladder stops here — unless you run it back.'),
          h('div', {}, ladderRows),
          h('div', { className: 'row' },
            h('button', { className: 'big', onPointerDown: () => {
              loadAssets(() => this.game.scenes.replace(new FightScene(t.playerKey, t.ladder[t.idx], this.sIdx, this.dIdx, t, 'retry')));
            } }, 'RETRY OPPONENT'),
            h('button', { className: 'ghost', onPointerDown: () => this.game.scenes.replace(new MenuScene()) }, 'QUIT TO MENU')),
          this.fightLogPanel()));
    }
    // v0.7.13 FIGHT LOG — results-screen section (scrollable, plain
    // words). Last 500 events at most, so the panel stays light; the
    // full log (up to 2000 events) is still on window.__FG.fightLog.
    fightLogPanel() {
      const rows = this.fightLog.slice(-500).map((ev) => h('div', { className: 'fl-row' }, fightLogLine(ev)));
      return h('div', { className: 'fight-log-wrap' },
        h('h3', {}, 'FIGHT LOG'),
        h('div', { className: 'fight-log' }, rows));
    }
    sync() {
      const p1 = this.p1, p2 = this.p2;
      const finisherReady = (this.phase === 'fight') &&
        (p2.state === 'hurt' || p2.state === 'blockstun') &&
        (this.game.time - p1.lastHitAt < 0.7) && p1.comboCount >= 1;
      // v0.5: the CHAIN OPEN prompt was removed at the user's direction.
      // The chain mechanic is UNCHANGED — press-per-hit, 300 ms window —
      // it just has no on-screen prompt. FINISHER READY stays.
      const pips = (f) => '●'.repeat(f.wins) + '○'.repeat(Math.max(0, 2 - f.wins));
      let panel = null;
      if (this.matchOver) {
        panel = this.tourney ? this.tourneyPanel() : h('div', { className: 'panel-wrap' },
          h('div', { className: 'panel wide' },
            h('h2', {}, this.winner.def.name + ' WINS'),
            h('p', { className: 'big-score' }, p1.wins + ' — ' + p2.wins),
            h('p', {}, this.winner === p1 ? 'You beat the CPU on ' + this.diff.name + '.' : 'The CPU wins this one. Rematch?'),
            h('div', { className: 'row' },
              h('button', { className: 'big', onPointerDown: () => loadAssets(() => this.game.scenes.replace(new FightScene(this.pKey, this.cKey, this.sIdx, this.dIdx, null, 'rematch'))) }, 'REMATCH'),
              h('button', { className: 'ghost', onPointerDown: () => this.game.scenes.replace(new MenuScene()) }, 'CHANGE UP')),
            this.fightLogPanel()));
      } else if (this.paused) {
        panel = h('div', { className: 'panel-wrap' },
          h('div', { className: 'panel' },
            h('h2', {}, 'PAUSED'),
            h('p', {}, 'Tap RESUME to continue, or quit to the menu.'),
            h('div', { className: 'row' },
              h('button', { className: 'big', onPointerDown: () => { this.paused = false; this.game.resume(); this.sync(); } }, 'RESUME'),
              h('button', { className: 'ghost', onPointerDown: () => { this.paused = false; this.game.resume(); this.game.scenes.replace(new MenuScene()); } }, 'QUIT TO MENU'))));
      }
      const ladderTag = this.tourney ? ' · ARCADE ' + (this.tourney.idx + 1) + '/5' : '';
      this.vroot.render(h('div', { className: 'hud' },
        h('div', { className: 'hud-row' },
          h('div', { className: 'pcard' },
            h('span', { className: 'nm', style: { color: p1.def.color } }, 'P1 · ' + p1.def.name),
            h('div', { className: 'hpbar' }, h('i', { style: { width: (p1.hp / p1.maxHp * 100) + '%', background: hpColor(p1.hp, p1.maxHp) } })),
            h('div', { className: 'pips' }, pips(p1) + '  ' + Math.ceil(p1.hp) + ' HP')),
          h('div', { className: 'timer-box' },
            h('div', { className: 'tm' }, String(Math.ceil(this.timer))),
            h('div', { className: 'st' }, 'ROUND ' + this.round + ' · ' + this.diff.name + ladderTag),
            finisherReady ? h('div', { className: 'st', style: { color: '#f9d733', fontWeight: '800' } }, 'FINISHER READY — L') : null),
          h('div', { className: 'pcard right' },
            h('span', { className: 'nm', style: { color: p2.def.color } }, p2.def.name + ' · CPU'),
            h('div', { className: 'hpbar' }, h('i', { style: { width: (p2.hp / p2.maxHp * 100) + '%', background: hpColor(p2.hp, p2.maxHp) } })),
            h('div', { className: 'pips' }, Math.ceil(p2.hp) + ' HP  ' + pips(p2)))),
        h('div', { style: { textAlign: 'right' } },
          h('button', { className: 'pause-btn', onPointerDown: () => { this.paused = true; this.game.pause(); this.sync(); } }, 'II PAUSE')),
        Pad.connected ? h('div', { style: { textAlign: 'right', fontSize: '11px', color: '#c9b8d8', marginTop: '2px' } }, '🎮 ' + Pad.shortId() + ' — P1') : null,
        panel));
    }
  }

  /* ------------------------------------------------------------ boot */
  const params = new URLSearchParams(location.search);
  const game = new Game({
    width: VW, height: VH, mode: 'fit', background: '#0a0612',
    renderer: (location.protocol === 'file:' ? 'canvas' : 'auto'),
    orientation: 'landscape', pixelArt: true, id: 'ember-kage:',
  });
  // v0.7.1 — startup loading screen: the overlay in index.html is
  // already on screen (static HTML paints before any script runs).
  // Load the real assets with real progress, show a brief "Ready!"
  // beat at 100%, then move to the menu automatically. No click is
  // needed — there is no music / no audio autoplay to unlock.
  updateLoadUI();
  loadAssets(() => {
    const pct = document.getElementById('load-pct');
    if (pct) pct.textContent = 'Ready! 100%';
    const screen = document.getElementById('load-screen');
    setTimeout(() => {
      if (screen) { screen.classList.add('done'); setTimeout(() => screen.remove(), 320); }
      if (params.get('test') === '1') game.start(new FightScene('ember', 'kage', 0, 1, null));
      else game.start(new MenuScene());
    }, 350);
  }, updateLoadUI);
})();
