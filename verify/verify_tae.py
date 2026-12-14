#!/usr/bin/env python3
"""verify_tae.py — headless verification for FIGHTING UNIVERSE v0.7.14
(Tae "Bull" Kim joins as a REAL fighter — the twelfth real fighter
after Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji,
Min-jun and Hana, following their proof runs exactly, BROWSER ONLY — no APK).

Runs against file://~/workspace/fighting-game/index.html in Chromium via
Playwright. Same driving notes as verify_minjun.py: p1 is the keyboard
player, p2 (CPU) is frozen with window.__FG.cpuManual = true and held
inputs; menu navigation is real clicks on the VDom buttons; the game runs
a fixed 60 Hz step, so 1 update = 1 frame.

Tae-specific driving notes (see MECHANICS.md §1.12):
- Grappler archetype (reused — Yuki/Daichi's, MECHANICS.md §9): HP 115,
  walk 145 (the slowest in the Night Dogs by design), dmg x1.15, jab
  class 6f. No projectile, no long range, no air dash, no cross-up.
- The driver walks p1 forward between chain hits on the real keyboard,
  because knockback pushes the foe out of range for the later hits.
  His walk is 145 px/s, so the 200ms walk covers ~29px per gap — enough
  against 22px light / 30px medium pushback at his 100px chain reach.
- A2 hit 1 (collar grip) is dmg 0 — the v0.7.7 non-hit rule: it
  connects, deals nothing, no stun, and the chain continues (the combo
  window opens when the move ENDS, not when it hits — the attackSingle
  branch). A2 hit 3 (baedjigi) is a REAL kind-'throw' chain hit (the
  Yuki A-string precedent — the player holds D between hits to stay in
  the 85px grab range); hit 4 (stomping forearm) WHIFFS because the foe
  is already down (the Yuki-B1 pattern), so A2 lands 22 HP, not 30.
  Probed in section E: the A2 chain lands 22 HP across 4 hits and the
  hit-4 whiff is in the fight log.
- B1 hits 1-2 (parry, grip) and B4 hit 1 (pivot + grip) are ALSO dmg 0
  — three dmg-0 openers in total. Probed in section E3: the B1
  finisher (TWO leading 0s) lands 16 HP — only the hit-3 throw
  connects, the hit-4 throw whiffs (the foe is already down) — and the
  atlas damage arrays are asserted outright.
- S4 Bull Uppercut is the DP STRIKE (not a grab, not a dragon punch):
  a REAL boxing uppercut, feet STAY PLANTED, AA invuln 1-10f vs
  AIRBORNE ONLY, -20 on block. Probed in section E: it hits a grounded
  foe for 14 HP and a JUMPING opponent for 14 HP.
- S2 Bull Guard is ARMOUR (kind 'armour', NEW — the Mei-Lin parry /
  Sora evade precedent, same numbers: startup 8, active 12, recovery
  24, dmg 0): during the window he walks forward at walk speed (145
  px/s, the numeric 'advance' field) and ONE high/mid melee hit is
  absorbed (no damage, no hitstun, 7px pushback), then the armour is
  spent. NOT a parry: no catch, no attacker stun, no cancel. Probed in
  section E three ways — a mid jab INTO the window is absorbed (no
  damage either way, attacker NOT stunned, 'armour' in the fight log,
  p1 advances), a LOW sweep INTO the window is NOT absorbed (p1 takes
  the sweep, attacker not stunned, no 'armour' event), and a jab AFTER
  the window closes connects (p1 takes damage).
- S1 Deulbaejigi is a COMMAND GRAB (kind 'throw', the Yuki precedent):
  14f startup, dmg 14 (grappler archetype), reach 85, hard KD, 8f tech
  window. BOTH blast slots are this ONE grab — S1 has a single form,
  so there is no light/heavy distinction. Probed in section E:
  connects at close range for 16 HP with the foe down (both slots),
  and WHIFFS out of range (no damage, foe idle).
- S3 Andari Sweep is a LOW STRIKE (kind 'special', the Min-jun S3
  precedent): 13f startup, dmg 12, reach 150, hard KD, -13 on block.
  NOT a command grab. Probed in section E: connects at close range
  for 14 HP with the foe down, and WHIFFS out of range.
- B-string finishers: B1 hits 3-4, B2 hit 4 and B3 hit 4 are REAL
  kind-'throw' finisher frames (v0.7.6); only the first throw of a
  finisher ever connects — B1 hit 4 whiffs, so B1 lands 16 HP, not 32.
  B2/B3 land their full atlas HP (37 each). B4 is ALL STRIKES (its
  hit-3 baedjigi staggers the opponent sideways per the bible, it does
  not throw him down) and lands 22 HP, no knockdown. Every B finisher
  exercises the v0.7.9 finisher step-in. Expected HP is computed from
  the atlas, not hardcoded.
- Tae has NO air dash (and no cross-up): the air check is the jump
  kick instead — one heavy hop, ONE downward elbow drop at the apex
  (04-3-3), the bible's one jump attack.
- No frame-fit exception: the post-F2 audit found ONE foreign fragment
  (a 37x5px sliver above the glove in 02-3-3) — fix_tae_fragments.py
  erased exactly those 146px — and the min margin is 24px.

Checks:
  A. load bar — 104 assets (100 sheets + 4 stages), 104/104 done, 0 failed,
     menu opens.
  B. roster — 42 cards, 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji,
     Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae), 22 SPRITE COMING,
     Tae's card says REAL SPRITES.
  C. data — TAE_MOVES frame data (jab1 6f +2/-2, jab3 7f +2/-2,
     jab4 strike dmg 7 NOT a throw, kick1 (A2 hit 1) dmg 0 the collar
     grip, kick3 (A2 hit 3) REAL kind-'throw' chain hit 5f dmg 14
     reach 85 hard KD, kick4 strike dmg 8 NO knockdown, sweep low hard
     KD -12 on block, overhead 20f reactable, step kick reach 125
     +3/-3, S4 Bull Uppercut DP AA invuln 1-10f -20 on block, cyclone
     S2 kind 'armour' (12f window, dmg 0, reach 0, advance 145 — NOT a
     parry/strike/grab), slam S3 kind 'special' LOW STRIKE (13f, dmg
     12, reach 150, hard KD, chip — NOT a grab), blastLight/blastHeavy
     S1 command grab IDENTICAL (14f, dmg 14, reach 85, hard KD,
     unblockable — NO projectile anywhere in his table), stats (HP 115,
     walk 145, dmg x1.15, no air dash, no crossup), atlas 68 frames /
     20 animations all present, frame-fit margins >= 10px on every
     cell (no exception). B-kinds are exactly B1 ['', '', 'throw',
     'throw'], B2/B3 ['', '', '', 'throw'], B4 none, and Yuki's +
     Daichi's + Hana's B-kinds are unchanged (guards).
  D. fight start — VS CPU as Tae, real sprite, all 20 atlas
     animations built with non-null textures.
  E. every move runs — A1 Bull Rush chain (4 hits, 26 HP), A2 Satba
     Grip chain (4 hits, 22 HP, kick1 dmg-0 non-hit, hit-3 throw
     connects, hit-4 whiffs, foe down), A3 sweep (10 HP, foe down),
     A4 step kick (9 HP), S4 Bull Uppercut (uppercut slot, DP strike,
     hits a JUMPING opponent, 14 HP), S2 Bull Guard (cyclone slot,
     armour — absorbs a mid jab, does NOT absorb a low sweep,
     post-window jab connects, p1 advances), S1 Deulbaejigi (both
     blast slots, command grab, connects at close range, 16 HP, foe
     down hard KD; whiffs out of range), S3 Andari Sweep (slam slot,
     low strike, connects at close range, 14 HP, foe down hard KD;
     whiffs out of range), B1-B4 finishers in order (16/37/37/22),
     crouch attack, overhead (uppercut), throw, air kick (jump-in,
     10 HP, no cross-up). Each asserted on the real moveName / atlas
     animation name and the HP effect. Expected HP is computed from
     the atlas, not hardcoded.
     E2: S3 Andari Sweep is a HARD KD (downF ~52) while S4 Bull
     Uppercut is a SOFT KD (downF ~40) — the KD types differ, read the
     same way.
     E3: the dmg-0 openers — A2/B1/B4 atlas damage arrays
     ([0,5,14,8] / [0,0,14,14] / [0,5,7,7]) and the B1 finisher
     (TWO leading 0s) lands 16 HP.
  F. full fight to KO as Tae (round 1 mashed for real, round 2
     scripted), REMATCH panel, zero console/page errors, zero failed
     requests.
  G. pixels — zero pure-magenta pixels in his 5 sheets, idle sole on
     the ground (04 R1C4).

Usage: python3 verify/verify_tae.py [--headed]
Screenshots land in verify/shots_tae/.
"""
import glob
import json
import os
import sys
import time

from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright

_CHROME = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome"))
CHROME_EXE = _CHROME[0] if _CHROME else None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = "file://" + ROOT + "/index.html"
TEST = BASE + "?test=1"
SHOTS = os.path.join(HERE, "shots_tae")
os.makedirs(SHOTS, exist_ok=True)

HEADED = "--headed" in sys.argv
PASS = []
FAIL = []
ERRORS = []


def check(name, ok, detail=""):
    (PASS if ok else FAIL).append(name)
    print(("  PASS " if ok else "  FAIL ") + name + ((" — " + str(detail)) if detail else ""))


def shot(pg, name):
    p = os.path.join(SHOTS, name + ".png")
    pg.screenshot(path=p)
    return p


def press_key(pg, code, ms=50):
    pg.keyboard.down(code)
    pg.wait_for_timeout(ms)
    pg.keyboard.up(code)


def phase(pg):
    return pg.evaluate("() => window.__FG ? (window.__FG.phase || window.__FG.kind) : null")


def wait_phase(pg, want, timeout=8000):
    t0 = time.time()
    while time.time() - t0 < timeout / 1000.0:
        if phase(pg) == want:
            return True
        pg.wait_for_timeout(30)
    return False


def wait_phase_not(pg, want, timeout=8000):
    t0 = time.time()
    while time.time() - t0 < timeout / 1000.0:
        p = phase(pg)
        if p is not None and p != want:
            return p
        pg.wait_for_timeout(30)
    return phase(pg)


def state(pg):
    return pg.evaluate("""() => {
      const G = window.__FG, s = f => ({
        x: Math.round(f.x), hp: f.hp, maxHp: f.maxHp, state: f.state, move: f.moveName,
        frame: f.frame, stunF: f.stunF, blockstunF: f.blockstunF,
        invulnF: f.invulnF, downF: f.downF, y: Math.round(f.feetY),
      });
      return { p1: s(G.p1), p2: s(G.p2), timer: G.timer,
               phase: G.phase, round: G.round, wins: [G.p1.wins, G.p2.wins] };
    }""")


def freeze_reset(pg):
    pg.evaluate("""() => {
      const G = window.__FG;
      const r = f => {
        f.state = 'idle'; f.move = null; f.moveName = ''; f.moveF = 0;
        f.stunF = 0; f.blockstunF = 0; f.invulnF = 0; f.throwInvulnF = 0;
        f.spCdF = 0; f.dashCdF = 0; f.downF = 0; f.landF = 0; f.prejumpF = 0;
        f.hurtT = 0; f.hurtDir = 1; f.vy = 0; f.airMove = null; f.airMoveHitDone = false;
        f.buf = []; f.chainCount = 0; f.lastChainAt = -9999; f.canChain = false;
        f.airDashUsed = false; f.airAttackUsed = false; f.attackAirMove = false;
        f.wasDown = false; f.dashLen = 0; f.hitstopSelf = 0; f.jumped = false;
        f.input = { up:false, down:false, left:false, right:false };
      };
      G.cpuManual = true; G.cpuThink = 100000; G.timer = 99; G.phase = 'fight';
      G.hitstopF = 0; G.projectiles = []; G.matchOver = false; G.winner = null;
      r(G.p1); r(G.p2);
      G.p1.x = 400; G.p2.x = 500; G.p1.hp = G.p1.maxHp; G.p2.hp = G.p2.maxHp;
      G.p1.feetY = G.p1.groundY; G.p2.feetY = G.p2.groundY;
      G.p1.facing = 1; G.p2.facing = -1;
      return true;
    }""")


def mash_until_round_end(pg, timeout=40000):
    """Hold toward the foe and mash J until the round ends."""
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 430; G.p2.x = 500; }")
    pg.keyboard.down("KeyD")
    t0 = time.time()
    while time.time() - t0 < timeout / 1000.0:
        s = state(pg)
        if abs(s["p1"]["x"] - s["p2"]["x"]) <= 120:
            press_key(pg, "KeyJ", 40)
            pg.wait_for_timeout(120)
        else:
            pg.wait_for_timeout(120)
        if phase(pg) != "fight":
            break
    pg.keyboard.up("KeyD")
    return phase(pg)


def win_match_by_hp(pg):
    """Win the current match by scripting p2 to 0 HP each round."""
    for _ in range(6):
        if not wait_phase(pg, "fight", timeout=8000):
            return phase(pg) == "done"
        pg.evaluate("() => { const G = window.__FG; if (G && G.p2) G.p2.hp = 0; }")
        p = wait_phase_not(pg, "fight", timeout=5000)
        if p == "done":
            return True
    return phase(pg) == "done"


# ---------------------------------------------------------------- A: load bar
def section_load(pg):
    print("\n== A. load bar (104 assets) ==")
    pg.goto(BASE)
    t0 = time.time()
    load = None
    while time.time() - t0 < 30:
        load = pg.evaluate("() => window.FG_LOAD ? { total: window.FG_LOAD.total, done: window.FG_LOAD.done, failed: window.FG_LOAD.failed } : null")
        if load and load["total"] and load["done"] == load["total"]:
            break
        pg.wait_for_timeout(200)
    check("load bar counts 104 assets (100 sheets + 4 stages)", load and load["total"] == 104, load)
    check("load bar reaches 104/104", load and load["done"] == 104, load)
    check("zero failed assets", load and load["failed"] == [], load and load["failed"])
    pg.wait_for_timeout(800)
    check("menu opens after load (kind menu)", phase(pg) == "menu", phase(pg))
    shot(pg, "a0-mode-select")


# ---------------------------------------------------------------- B: roster
def section_menu(pg):
    print("\n== B. roster ==")
    pg.click(".mode-pick >> nth=1")  # VS CPU — SINGLE FIGHT
    pg.wait_for_timeout(400)
    menu = pg.evaluate("""() => ({
      cards: document.querySelectorAll('.fcard').length,
      factions: document.querySelectorAll('.faction-block').length,
      real: [...document.querySelectorAll('.fcard .farch')].filter(e => /REAL SPRITES/.test(e.textContent)).length,
      coming: [...document.querySelectorAll('.fcard .farch')].filter(e => /SPRITE COMING/.test(e.textContent)).length,
      tae: [...document.querySelectorAll('.fcard')].map(c => c.textContent).find(t => t.includes('TAE')) || '',
    })""")
    check("42 fighter cards on select screen", menu["cards"] == 42, menu["cards"])
    check("6 faction blocks", menu["factions"] == 6, menu["factions"])
    check("exactly 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae, Eun, Dong-hyuk, Rei, Kazuo, Mika, Takeshi)", menu["real"] == 20, menu["real"])
    check("22 SPRITE COMING stand-ins", menu["coming"] == 22, menu["coming"])
    check("Tae's card says REAL SPRITES", "REAL SPRITES" in menu["tae"], menu["tae"][:120])
    shot(pg, "b1-select-tae-real")


# ---------------------------------------------------------------- C: data
def section_data(pg):
    print("\n== C. Tae move data ==")
    d = pg.evaluate("""() => {
      const M = window.FG_MOVES['tae'];
      const S = window.FG_STATS_FOR('tae');
      const kinds = [...new Set(Object.values(M).map(m => m.kind))];
      const atlas = window.TAE_ATLAS;
      const margins = atlas.frames.map(f => {
        const [x, y, w, h] = f.trimmed_in_cell || [0, 0, 512, 512];
        return { name: f.name, m: Math.min(x, y, 512 - (x + w), 512 - (y + h)) };
      });
      const adv = window.FG_ADV;
      // v0.7.6 — per-frame kinds on the B-string finishers: Tae's B1
      // hits 3-4, B2 hit 4 and B3 hit 4 are REAL throws (the Yuki
      // precedent); B4 is all strikes. Yuki's + Daichi's + Hana's
      // B-kinds are asserted below as guards.
      const taeKinds = Object.fromEntries(
        atlas.animations.filter(a => a.name.startsWith('special_combo'))
          .map(a => [a.name, a.kinds || null]));
      const hanaKinds = Object.fromEntries(
        window.HANA_ATLAS.animations.filter(a => a.name.startsWith('special_combo'))
          .map(a => [a.name, a.kinds || null]));
      const yukiKinds = Object.fromEntries(
        window.YUKI_ATLAS.animations.filter(a => a.name.startsWith('special_combo'))
          .map(a => [a.name, a.kinds || null]));
      const daichiKinds = Object.fromEntries(
        window.DAICHI_ATLAS.animations.filter(a => a.name.startsWith('special_combo'))
          .map(a => [a.name, a.kinds || null]));
      return {
        jab1: M.jab1, jab3: M.jab3, jab4: M.jab4, kick1: M.kick1, kick4: M.kick4,
        sweep: M.sweep, uppercut: M.uppercut, cyclone: M.cyclone, stepKick: M.stepKick, kick3: M.kick3,
        slam: M.slam, blastLight: M.blastLight, blastHeavy: M.blastHeavy,
        overhead: M.overhead, throwM: M.throw, airKick: M.airKick, airJab: M.airJab,
        stats: S, kinds,
        frames: atlas.frames.length, anims: atlas.animations.map(a => a.name),
        tight: margins.filter(f => f.m < 10),
        advJab1Hit: adv(M.jab1, true), advJab1Block: adv(M.jab1, false),
        advJab3Hit: adv(M.jab3, true), advJab3Block: adv(M.jab3, false),
        advSweepBlock: adv(M.sweep, false), advUppercutBlock: adv(M.uppercut, false),
        advCycloneHit: adv(M.cyclone, true), advCycloneBlock: adv(M.cyclone, false),
        advSlamBlock: adv(M.slam, false),
        advBlastLightBlock: adv(M.blastLight, false), advBlastHeavyBlock: adv(M.blastHeavy, false),
        advCrouchHit: adv(M.crouchPunch, true), advCrouchBlock: adv(M.crouchPunch, false),
        advOverheadHit: adv(M.overhead, true), advOverheadBlock: adv(M.overhead, false),
        advStepKickHit: adv(M.stepKick, true), advStepKickBlock: adv(M.stepKick, false),
        taeKinds, hanaKinds, yukiKinds, daichiKinds,
        bDamage: Object.fromEntries(atlas.animations.filter(a => a.name.startsWith('special_combo')).map(a => [a.name, a.damage])),
        aDamage: Object.fromEntries(atlas.animations.filter(a => a.name.startsWith('simple_combo')).map(a => [a.name, a.damage])),
        idleTrim: atlas.frames.find(f => f.name === '04-movement-defense-1-4').trimmed_in_cell,
        walkTrim: atlas.frames.find(f => f.name === '05-walk-1-1').trimmed_in_cell,
      };
    }""")
    check("jab1 is 6f startup, +2 hit / -2 block (Bull Rush — Grappler jab class)", d["jab1"]["startup"] == 6 and d["advJab1Hit"] == 2 and d["advJab1Block"] == -2, (d["jab1"], d["advJab1Hit"], d["advJab1Block"]))
    check("jab3 is 7f startup, +2 hit / -2 block", d["jab3"]["startup"] == 7 and d["advJab3Hit"] == 2 and d["advJab3Block"] == -2, (d["jab3"], d["advJab3Hit"], d["advJab3Block"]))
    check("jab4 (uppercut finisher) is a STRIKE, dmg 7, NOT a throw", d["jab4"]["kind"] != "throw" and d["jab4"]["dmg"] == 7, d["jab4"])
    check("kick1 (A2 hit 1, collar grip) is 6f, dmg 0 — the non-hit link", d["kick1"]["startup"] == 6 and d["kick1"]["dmg"] == 0, d["kick1"])
    check("kick3 (A2 hit 3, baedjigi) is a REAL kind-'throw' chain hit, 5f, dmg 14, reach 85, HARD knockdown, unblockable", d["kick3"]["kind"] == "throw" and d["kick3"]["startup"] == 5 and d["kick3"]["dmg"] == 14 and d["kick3"]["reach"] == 85 and d["kick3"]["knockdown"] == "hard" and d["kick3"]["unblockable"] is True, d["kick3"])
    check("kick4 (Satba Grip finisher, stomping forearm) is a STRIKE, dmg 8, NO knockdown", d["kick4"]["kind"] != "throw" and d["kick4"]["dmg"] == 8 and not d["kick4"].get("knockdown"), d["kick4"])
    check("sweep is low, hard knockdown, -12 on block", d["sweep"]["height"] == "low" and d["sweep"]["knockdown"] == "hard" and d["advSweepBlock"] == -12, (d["sweep"], d["advSweepBlock"]))
    check("overhead (uppercut, A1 hit 4) is 20f, reactable, high, +2/-4", d["overhead"]["startup"] == 20 and d["overhead"]["height"] == "high" and d["advOverheadHit"] == 2 and d["advOverheadBlock"] == -4, (d["overhead"], d["advOverheadHit"], d["advOverheadBlock"]))
    check("crouch attack (S4 dip frame) is +6/-3, anti-air", d["advCrouchHit"] == 6 and d["advCrouchBlock"] == -3, (d["advCrouchHit"], d["advCrouchBlock"]))
    check("step kick (jab stepping in, B3 frame 1) is +3/-3, reach 125", d["advStepKickHit"] == 3 and d["advStepKickBlock"] == -3 and d["stepKick"]["reach"] == 125, (d["advStepKickHit"], d["advStepKickBlock"], d["stepKick"]))
    check("uppercut (S4 Bull Uppercut DP strike) is AA-invulnerable 1-10f, -20 on block", d["uppercut"]["antiAir"] and d["uppercut"]["invuln"] == {"vs": "air", "from": 0, "to": 9} and d["advUppercutBlock"] == -20, (d["uppercut"], d["advUppercutBlock"]))
    check("cyclone slot (S2 Bull Guard) is kind 'armour', 8f/12f/24f, dmg 0, reach 0, advance 145 — NOT a parry/strike/grab", d["cyclone"]["kind"] == "armour" and d["cyclone"]["startup"] == 8 and d["cyclone"]["active"] == 12 and d["cyclone"]["recovery"] == 24 and d["cyclone"]["dmg"] == 0 and d["cyclone"]["reach"] == 0 and d["cyclone"].get("advance") == 145, d["cyclone"])
    check("slam slot (S3 Andari Sweep) is a LOW STRIKE, kind 'special', 13f, dmg 12, reach 150, HARD knockdown, chip — NOT a grab", d["slam"]["kind"] == "special" and d["slam"]["startup"] == 13 and d["slam"]["dmg"] == 12 and d["slam"]["height"] == "low" and d["slam"]["reach"] == 150 and d["slam"]["knockdown"] == "hard" and d["slam"]["chip"] is True, d["slam"])
    check("blastLight (S1 Deulbaejigi) is a COMMAND GRAB, kind 'throw', 14f, dmg 14, reach 85, HARD knockdown, unblockable", d["blastLight"]["kind"] == "throw" and d["blastLight"]["startup"] == 14 and d["blastLight"]["dmg"] == 14 and d["blastLight"]["reach"] == 85 and d["blastLight"]["knockdown"] == "hard" and d["blastLight"]["unblockable"] is True, d["blastLight"])
    check("blastHeavy (S1 Deulbaejigi) is IDENTICAL to blastLight — S1 has a single form, no light/heavy distinction", d["blastHeavy"] == d["blastLight"], (d["blastHeavy"], d["blastLight"]))
    check("NO projectile kind anywhere in his move table", "projectile" not in d["kinds"], d["kinds"])
    check("chip on blocked specials (Bull Uppercut DP, Andari Sweep low strike)", d["slam"]["chip"] is True and d["uppercut"]["chip"] is True, None)
    check("stats: HP 115, walk 145, dmg x1.15, no air dash, no crossup", d["stats"] == {"hp": 115, "walk": 145, "jumpV": -660, "dmgMul": 1.15, "airDash": False, "crossup": False}, d["stats"])
    check("atlas: 68 frames", d["frames"] == 68, d["frames"])
    check("atlas: 20 animations", len(d["anims"]) == 20, d["anims"])
    check("frame-fit margins >= 10px on every cell (no exception — min margin is 24px)",
          d["tight"] == [], d["tight"])
    check("walk frame 1 IS the idle cell (trimmed boxes identical)", d["walkTrim"] == d["idleTrim"], (d["walkTrim"], d["idleTrim"]))
    check("A/B damage arrays match the bible (A1 [4,5,6,7], A2 [0,5,14,8], B1 [0,0,14,14], B2 [5,6,7,14], B3 [5,6,7,14], B4 [0,5,7,7])",
          d["bDamage"] == {"special_combo_1_tae_deulbaejigi_chain": [0, 0, 14, 14],
                           "special_combo_2_tae_hook_hip_exchange": [5, 6, 7, 14],
                           "special_combo_3_tae_bull_charge": [5, 6, 7, 14],
                           "special_combo_4_tae_wrestlers_turn": [0, 5, 7, 7]}
          and d["aDamage"] == {"simple_combo_1_tae_bull_rush": [4, 5, 6, 7],
                               "simple_combo_2_tae_satba_grip": [0, 5, 14, 8],
                               "simple_combo_3_tae_andari_trip": [5, 6, 7, 8],
                               "simple_combo_4_tae_batdari_turn": [5, 6, 7, 8]}, (d["bDamage"], d["aDamage"]))
    check("Tae's B-kinds are exactly B1 ['', '', 'throw', 'throw'], B2/B3 ['', '', '', 'throw'], B4 none",
          d["taeKinds"] == {"special_combo_1_tae_deulbaejigi_chain": ["", "", "throw", "throw"],
                            "special_combo_2_tae_hook_hip_exchange": ["", "", "", "throw"],
                            "special_combo_3_tae_bull_charge": ["", "", "", "throw"],
                            "special_combo_4_tae_wrestlers_turn": None}, d["taeKinds"])
    check("Hana's B-kinds unchanged (guard against a shared-atlas edit)",
          d["hanaKinds"] == {"special_combo_1_hana_won_circle": None,
                             "special_combo_2_hana_hwa_blend": None,
                             "special_combo_3_hana_twin_fang": None,
                             "special_combo_4_hana_yu_flow_turn": None}, d["hanaKinds"])
    check("Yuki's B-kinds unchanged (guard against a shared-atlas edit)",
          d["yukiKinds"] == {"special_combo_1_yuki_tenkan_flow": ["", "throw", "throw", "throw"],
                             "special_combo_2_yuki_shihonage": ["", "", "", "throw"],
                             "special_combo_3_yuki_tokushu_hook": ["", "", "throw", "throw"],
                             "special_combo_4_yuki_hanmi_turn": ["", "", "throw", ""]}, d["yukiKinds"])
    check("Daichi's B-kinds unchanged (guard against a shared-atlas edit)",
          d["daichiKinds"] == {"special_combo_1_daichi_tachiai": None,
                               "special_combo_2_daichi_shitatenage": ["", "", "throw", "throw"],
                               "special_combo_3_daichi_sukuinage": ["", "throw", "", ""],
                               "special_combo_4_daichi_kubinage": ["", "throw", "", ""]}, d["daichiKinds"])
    check("airKick is NOT a cross-up, active until landing, dmg 9", d["airKick"].get("crossup") in (None, False) and d["airKick"]["active"] == 99 and d["airKick"]["dmg"] == 9, d["airKick"])
    check("airJab is anti-air capable, dmg 5", d["airJab"]["antiAir"] is True and d["airJab"]["dmg"] == 5, d["airJab"])


def start_tae_fight(pg):
    """From the fighter-select screen (already on step 1), pick Tae
    and start a VS CPU fight. The card index is found from the DOM,
    not hardcoded (the roster order is the source of truth; Tae
    is the 17th card, nth=16). Returns True when phase == 'fight'."""
    idx = pg.evaluate("() => [...document.querySelectorAll('.fcard')].findIndex(c => c.textContent.includes('TAE'))")
    pg.click(f".fcard >> nth={idx}")
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(400)
    pg.click("text=/FIGHT ON/")
    return wait_phase(pg, "fight", timeout=10000)


def section_fight_start(pg):
    print("\n== D. fight start as Tae ==")
    ok = start_tae_fight(pg)
    check("fight starts (phase fight)", ok, phase(pg))
    pg.wait_for_timeout(300)
    st = pg.evaluate("""() => {
      const G = window.__FG, p1 = G.p1;
      const anims = Object.keys(p1.anims || {});
      const texOk = anims.every(n => p1.anims[n].frames.every(fr => fr.tex));
      return { p1: p1.def.key, sprite: p1.def.sprite, anims: anims.length,
               texOk, idleTex: !!(p1.anims.idle && p1.anims.idle.frames[0] && p1.anims.idle.frames[0].tex) };
    }""")
    check("p1 is tae, sprite real", st["p1"] == "tae" and st["sprite"] == "real", st)
    check("all 20 atlas animations built", st["anims"] == 20, st["anims"])
    check("every animation frame has a loaded texture", st["texOk"] and st["idleTex"], st)
    shot(pg, "d1-tae-fight-idle")


# ---------------------------------------------------------------- E: moves
# One in-page driver runs every bible move through the real input path
# (tryPunch / tryKick / trySpecial read this.input exactly like the
# keyboard handler does) and records moveName / atlas anim / HP effect.
MOVES_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, p1 = G.p1, p2 = G.p2;
  G.cpuManual = true; G.cpuThink = 100000;
  const out = {};
  const reset = (p2hp) => {
    p1.state='idle'; p1.move=null; p1.moveName=''; p1.moveF=0; p1.stunF=0;
    p1.blockstunF=0; p1.spCdF=0; p1.dashCdF=0; p1.buf=[]; p1.chainCount=0;
    p1.lastChainAt=-9999; p1.canChain=false; p1.anim=null; p1.finisher=false;
    p2.state='idle'; p2.move=null; p2.moveName=''; p2.moveF=0; p2.stunF=0;
    p2.blockstunF=0; p2.spCdF=0; p2.buf=[]; p2.hp = (p2hp === undefined ? p2.maxHp : p2hp);
    p1.x=400; p2.x=460; p1.facing=1; p2.facing=-1;
    p1.feetY=p1.groundY; p2.feetY=p2.groundY; p1.air=false; p2.air=false;
    p1.input={up:false,down:false,left:false,right:false};
    p2.input={up:false,down:false,left:false,right:false};
  };
  const waitIdle = async () => { for (let i=0;i<200;i++){ if (p1.state==='idle') return true; await sleep(10); } return p1.state==='idle'; };
  const snap = () => ({ move: p1.moveName, anim: p1.anim && p1.anim.name, p2hp: p2.hp, p2max: p2.maxHp, p2state: p2.state, p1x: Math.round(p1.x), p2x: Math.round(p2.x), dist: Math.round(Math.abs(p2.x - p1.x)) });

  // NOTE: A1/A2 are NOT driven here. Their later hits need p1 to walk
  // forward between hits — and the walk needs the REAL keyboard:
  // readPlayerInput() overwrites p1.input every frame from the physical
  // key state, so an in-page input.right = true is clobbered before the
  // next update and p1 never walks (first run of the Yuki proof: p1x
  // stayed 400, foe pushed out of range). The Python driver walks with
  // pg.keyboard D (see run_chain) and fills out.a1 / out.a2 before
  // this script runs; the checks below read them from the merged
  // result. The game code is unchanged.

  // A3 — sweep (down + kick): uses simple_combo_3 frame 0 (low inside-leg hook).
  reset(); p1.input.down=true; p1.tryKick(); p1.input.down=false;
  await sleep(60); out.a3 = { ...snap(), anim: p1.anim && p1.anim.name };
  await sleep(700); out.a3hp = p2.hp; out.a3state = p2.state; await waitIdle();

  // A4 — step kick (toward + kick): uses special_combo_3 frame 0 (jab stepping in).
  reset(); p1.input.right=true; p1.tryKick(); p1.input.right=false;
  await sleep(60); out.a4 = { ...snap() };
  await sleep(700); out.a4hp = p2.hp; await waitIdle();

  // Crouch attack (down + punch) and overhead (toward + punch, uppercut — A1 hit 4).
  reset(); p1.input.down=true; p1.tryPunch(); p1.input.down=false;
  await sleep(60); out.crouch = { ...snap() };
  await sleep(700); out.crouchHp = p2.hp; await waitIdle();
  reset(); p1.input.right=true; p1.tryPunch(); p1.input.right=false;
  await sleep(60); out.overhead = { ...snap() };
  await sleep(700); out.overheadHp = p2.hp; await waitIdle();

  // S4 — Bull Uppercut (L alone, uppercut slot): the DP STRIKE. First check
  // it hits a GROUNDED foe (snapshot at 250ms: first active frame is
  // frame 7, ~117ms), then the anti-air check below vs a jumper.
  reset(); const hpS4 = p2.hp; p1.trySpecial(p2);
  await sleep(250); out.s4 = { ...snap(), hpLost: hpS4 - p2.hp };
  await sleep(900); await waitIdle();

  // S4 anti-air — p2 jumps; p1 DPs once p2 is airborne (4f prejump,
  // then vy -660, gravity 1500: ~0.9s total air time). The DP's active
  // frames (7-9, ~117-150ms after the press) must catch p2 mid-air.
  // tryThrowHit cannot hit airborne foes, so a hit here proves the DP
  // is the strike the bible's translation requires.
  reset(); const hpS4aa = p2.hp; p2.tryJump();
  let air=false;
  for (let i=0;i<120;i++){ if (p2.air) { air=true; break; } await sleep(3); }
  p1.trySpecial(p2);
  await sleep(250); out.s4aa = { ...snap(), hpLost: hpS4aa - p2.hp, p2wasAir: air };
  await sleep(900); await waitIdle();

  // S2 — Bull Guard (away + L, cyclone slot): the ARMOURED WALK, NOT a
  // parry. THREE probes.
  // (a) ABSORB — p2 jabs into the active window [8, 20): the hit is
  // absorbed (no damage, no hitstun, the attacker's strike is spent),
  // p1 keeps walking forward, and the fight log carries an 'armour'
  // event. The attacker is NOT stunned (unlike a parry).
  reset(); p1.x=400; p2.x=480;
  p1.input.left=true; p1.trySpecial(p2); p1.input.left=false;
  let ok=false;
  for (let i=0;i<120;i++){ if (p1.moveF>=10 && p1.moveF<18){ ok=true; break; } await sleep(3); }
  const p1hpBefore = p1.hp, p2hpBefore = p2.hp, p1xBefore = p1.x;
  const armourBefore = G.fightLog.filter(e => e.type === 'armour').length;
  p2.tryPunch();
  await sleep(400);
  const s2mid = { inWindow: ok, p1move: p1.moveName, p1state: p1.state,
             p2state: p2.state, p2stunF: p2.stunF,
             p1hpLost: p1hpBefore - p1.hp, p2hpLost: p2hpBefore - p2.hp,
             armourLogged: G.fightLog.filter(e => e.type === 'armour').length - armourBefore };
  await waitIdle();
  out.s2absorb = { ...s2mid, advanced: Math.round(p1.x) - Math.round(p1xBefore) };
  // (b) LOW NOT ABSORBED — p2 sweeps at the same moment p1 guards, so
  // the sweep's active frames (9-11f, ~150-180ms) land squarely inside
  // the guard window (8-20f, ~133-333ms). A low must NOT be absorbed:
  // p1 takes the sweep, p2 is NOT stunned, no 'armour' event.
  reset(); p1.x=400; p2.x=470;
  const p1hpLow = p1.hp, p2hpLow = p2.hp;
  const armourLowBefore = G.fightLog.filter(e => e.type === 'armour').length;
  p1.input.left=true; p1.trySpecial(p2); p1.input.left=false;
  p2.input.down=true; p2.tryKick(); p2.input.down=false;
  await sleep(500);
  out.s2low = { p1move: p1.moveName, p2move: p2.moveName, p2state: p2.state,
                p2stunF: p2.stunF, p1hpLost: p1hpLow - p1.hp, p2hpLost: p2hpLow - p2.hp,
                armourLogged: G.fightLog.filter(e => e.type === 'armour').length - armourLowBefore };
  await waitIdle();
  // (c) POST-WINDOW — p1 guards, waits until the guard is fully over
  // (p1 idle again), THEN p2 jabs: the jab must connect (p1 takes damage).
  reset(); p1.x=400; p2.x=480;
  p1.input.left=true; p1.trySpecial(p2); p1.input.left=false;
  await waitIdle();
  const p1hpLate = p1.hp;
  p2.tryPunch();
  await sleep(400);
  out.s2late = { p1state: p1.state, p2state: p2.state, p1hpLost: p1hpLate - p1.hp };
  await waitIdle();

  // S1 — Deulbaejigi (toward + L, blastLight slot): the COMMAND GRAB.
  // Connect at close range (dist 60 < reach 85): 16 HP, foe down hard KD.
  // BOTH blast slots are this ONE grab — S1 has a single form.
  reset(); const hpS1 = p2.hp; p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(350); out.s1light = { ...snap(), hpLost: hpS1 - p2.hp };
  await sleep(900); await waitIdle();

  // S1 heavy — Deulbaejigi (down + toward + L, blastHeavy slot): the
  // SAME single-form grab, not a heavier variant.
  reset(); const hpS1h = p2.hp; p1.input.down=true; p1.input.right=true; p1.trySpecial(p2); p1.input.down=false; p1.input.right=false;
  await sleep(350); out.s1heavy = { ...snap(), hpLost: hpS1h - p2.hp };
  await sleep(900); await waitIdle();

  // S1 whiff — the same grab from dist 200 (reach 85 + 10 = 95): the
  // grab must whiff — no damage, foe stays idle, p1 just recovers.
  reset(); p1.x=400; p2.x=600; const hpS1w = p2.hp; p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(350); out.s1whiff = { ...snap(), hpLost: hpS1w - p2.hp };
  await sleep(900); await waitIdle();

  // S3 — Andari Sweep (down + L, slam slot): the LOW STRIKE. Connect
  // at close range: 14 HP, foe down HARD KD. A strike, NOT a grab.
  reset(); p2.x=460; const hpS3 = p2.hp; p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
  await sleep(350); out.s3 = { ...snap(), hpLost: hpS3 - p2.hp };
  await sleep(900); await waitIdle();

  // S3 whiff — the same low strike from dist 200 (reach 150 + 34 =
  // 184): the strike must whiff — no damage, foe stays idle.
  reset(); p1.x=400; p2.x=600; const hpS3w = p2.hp; p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
  await sleep(350); out.s3whiff = { ...snap(), hpLost: hpS3w - p2.hp };
  await sleep(900); await waitIdle();

  // Throw (J+K) — uses the S1 grip pose (special_1 frame 1) as the grab pose.
  reset(); p1.x=400; p2.x=460; p1.tryThrow();
  await sleep(250); out.throwM = { ...snap(), hpLost: p2.maxHp - p2.hp };
  await sleep(900); await waitIdle();

  // Air kick — the jump-in (one heavy hop, ONE downward elbow drop at the apex, 04-3-3).
  // Jump, start the air kick at once: its active frames (7-99) keep
  // attempting while p1 descends, and connect once p1 is low enough
  // (feetY > groundY - 130). No air dash, no cross-up.
  reset(); const hpAir = p2.hp; p1.tryJump();
  let airNow=false;
  for (let i=0;i<120;i++){ if (p1.air) { airNow=true; break; } await sleep(3); }
  const airStarted = p1.startAirMove('airKick');
  await sleep(1100);
  out.airkick = { airNow, airStarted, airMove: p1.airMoveName,
                  anim: p1.anim && p1.anim.name, hpLost: hpAir - p2.hp };
  await waitIdle();

  // B1-B4 — finishers: make p2 reel with a jab, then L, four times.
  // Frame-based, NOT wall-clock: the finisher window opens when p1's
  // jab ends (idle, ~13f) and closes when p2's 12f hitstun ends — about
  // 4 game frames. Poll the STATES.
  out.finishers = [];
  const finNames = ['special_combo_1_tae_deulbaejigi_chain','special_combo_2_tae_hook_hip_exchange','special_combo_3_tae_bull_charge','special_combo_4_tae_wrestlers_turn'];
  for (let n=0;n<4;n++){
    reset(); p1.spCdF=0;
    p1.tryPunch();
    let reeling=false;
    for (let i=0;i<200;i++){ if (p1.state==='idle' && (p2.state==='hurt' || p2.state==='blockstun')){ reeling=true; break; } await sleep(3); }
    p1.spCdF=0; p1.trySpecial(p2);
    await sleep(120);
    out.finishers.push({ n: n+1, reeling, finisher: p1.finisher,
                         anim: p1.anim && p1.anim.name, expect: finNames[n],
                         p2hp: p2.hp });
    await sleep(1200); await waitIdle();
  }
  return out;
}"""



def chain_reset(pg):
    """Same reset as the in-page driver's reset(), but callable from
    Python between keyboard steps. Returns p2's HP (full)."""
    return pg.evaluate("""() => {
      const G = window.__FG, p1 = G.p1, p2 = G.p2;
      const r = f => {
        f.state='idle'; f.move=null; f.moveName=''; f.moveF=0; f.stunF=0;
        f.blockstunF=0; f.spCdF=0; f.dashCdF=0; f.buf=[]; f.chainCount=0;
        f.lastChainAt=-9999; f.canChain=false; f.anim=null; f.finisher=false;
        f.vy=0; f.airMove=null; f.airMoveHitDone=false; f.air=false;
        f.downF=0; f.landF=0; f.prejumpF=0; f.hurtT=0; f.vy=0;
        f.input={up:false,down:false,left:false,right:false};
      };
      G.cpuManual = true; G.cpuThink = 100000;
      r(p1); r(p2);
      p1.x=400; p2.x=460; p1.facing=1; p2.facing=-1;
      p1.feetY=p1.groundY; p2.feetY=p2.groundY;
      p2.hp = p2.maxHp;
      return p2.hp;
    }""")


def run_chain(pg, fn):
    """Drive one 4-hit A-string (fn = 'tryPunch' or 'tryKick') through
    the REAL keyboard path. Between hits p1 walks forward on a real
    held D (~200ms, ~29px at 145px/s — Tae is the slowest walker in
    the faction): knockback pushes the foe 22px (light) / 30px
    (medium) per hit, so without the walk the later hits drift out
    of range. D is released and p1.input.right cleared
    explicitly before each press, because tryPunch/tryKick read a held
    toward-direction as overhead/stepKick. The combo window is 300ms;
    poll + 170ms walk + press lands at ~190ms. Returns the snap dict
    with anim/hits/hpLost."""
    hp0 = chain_reset(pg)
    anim = None
    hits = 0
    for i in range(4):
        ok = False
        t0 = time.time()
        while time.time() - t0 < 2.0:
            s = pg.evaluate("() => { const G = window.__FG, p1 = G.p1; return { state: p1.state, win: p1.comboWindowUntil > G.game.time }; }")
            if s["state"] == "idle" and (i == 0 or s["win"]):
                ok = True
                break
            pg.wait_for_timeout(5)
        if not ok:
            break
        if i > 0:
            pg.keyboard.down("KeyD")
            pg.wait_for_timeout(200)
            pg.keyboard.up("KeyD")
            # Clear the stale held direction synchronously: the next
            # game update would re-read the (now released) key, but the
            # press below must not see a leftover input.right.
            pg.evaluate("() => { window.__FG.p1.input.right = false; return true; }")
        pg.evaluate("() => window.__FG.p1." + fn + "()")
        hits += 1
        pg.wait_for_timeout(30)
        a = pg.evaluate("() => window.__FG.p1.anim && window.__FG.p1.anim.name")
        if a:
            anim = a
        pg.wait_for_timeout(30)
    pg.wait_for_timeout(600)
    snap = pg.evaluate("""() => { const G = window.__FG, p1 = G.p1, p2 = G.p2;
      return { move: p1.moveName, p2hp: p2.hp, p2state: p2.state,
               p1x: Math.round(p1.x), p2x: Math.round(p2.x),
               dist: Math.round(Math.abs(p2.x - p1.x)) }; }""")
    return {**snap, "anim": anim, "hits": hits, "hpLost": hp0 - snap["p2hp"]}


# ---------------------------------------------------------------- E2: S3 Andari Sweep is a HARD KD, S4 Bull Uppercut is a SOFT KD
# Tae's S3 is a low strike (not a grab), so the proof is the knockdown
# TIMING. S3 (slam slot, low strike, hard KD) must put the foe down in
# hard-KD time (downF ~52); S4 (uppercut slot, DP strike, soft KD)
# must put the foe down in soft-KD time (downF ~40). Both are read the
# same way — poll for the down state and read downF at once, since it
# counts down 1f per update. The control is the normal throw (hard KD,
# downF ~52) read the same way.
KD_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, p1 = G.p1, p2 = G.p2;
  G.cpuManual = true; G.cpuThink = 100000;
  const out = {};
  const reset = () => {
    const r = f => {
      f.state='idle'; f.move=null; f.moveName=''; f.moveF=0; f.stunF=0;
      f.blockstunF=0; f.spCdF=0; f.dashCdF=0; f.buf=[]; f.chainCount=0;
      f.lastChainAt=-9999; f.canChain=false; f.anim=null; f.finisher=false;
      f.vy=0; f.airMove=null; f.airMoveHitDone=false; f.air=false;
      f.downF=0; f.landF=0; f.prejumpF=0; f.hurtT=0;
      f.input={up:false,down:false,left:false,right:false};
    };
    r(p1); r(p2);
    p1.x=400; p2.x=460; p1.facing=1; p2.facing=-1;
    p1.feetY=p1.groundY; p2.feetY=p2.groundY;
    p1.hp=p1.maxHp; p2.hp=p2.maxHp;
  };
  const waitIdle = async () => { for (let i=0;i<200;i++){ if (p1.state==='idle') return true; await sleep(10); } return p1.state==='idle'; };
  const downFOf = async () => {
    let downF=null;
    for (let i=0;i<200;i++){
      if (p2.state==='down') { downF=p2.downF; break; }
      await sleep(2);
    }
    return downF;
  };
  // S3 — Andari Sweep (down + L, slam slot): low strike, HARD KD.
  reset();
  p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
  out.s3 = { move: p1.moveName, anim: p1.anim && p1.anim.name, downF: await downFOf() };
  await sleep(1200); await waitIdle();
  // S4 — Bull Uppercut (L alone, uppercut slot): DP strike, SOFT KD.
  reset();
  p1.trySpecial(p2);
  out.s4 = { move: p1.moveName, anim: p1.anim && p1.anim.name, downF: await downFOf() };
  await sleep(1200); await waitIdle();
  // Control: the normal throw (hard KD) read the same way.
  reset();
  p1.tryThrow();
  out.throwCtl = { move: p1.moveName, downF: await downFOf() };
  await waitIdle();
  return out;
}"""


def section_kd(pg):
    print("\n== E2. S3 hard KD vs S4 soft KD ==")
    r = pg.evaluate(KD_JS)
    check("S3 Andari Sweep plays (slam slot, low strike), foe down in HARD-KD time (downF ~52)",
          r["s3"]["move"] == "slam" and r["s3"]["anim"] == "special_3_tae_andari_sweep" and r["s3"]["downF"] is not None and 45 <= r["s3"]["downF"] <= 54, r["s3"])
    check("S4 Bull Uppercut plays (uppercut slot, DP strike), foe down in SOFT-KD time (downF ~40)",
          r["s4"]["move"] == "uppercut" and r["s4"]["anim"] == "special_4_tae_bull_uppercut" and r["s4"]["downF"] is not None and 30 <= r["s4"]["downF"] <= 44, r["s4"])
    check("control: the normal throw is HARD (downF ~52) read the same way",
          r["throwCtl"]["downF"] is not None and 45 <= r["throwCtl"]["downF"] <= 54, r["throwCtl"])
    shot(pg, "e2-tae-kd")


# ---------------------------------------------------------------- E3b: B-finisher HP (throws + strikes)
# Three of Tae's B-string finishers end in a REAL throw (kinds arrays),
# so the proof is the atlas HP minus the throws that whiff: B1's hit-4
# throw whiffs (the foe is already down after the hit-3 throw — the
# Yuki-B1 pattern), so B1 lands 16 HP, not 32; B2/B3 land their full
# atlas HP (37 each); B4 is all strikes and lands 22 HP. Every
# finisher exercises the v0.7.9 finisher step-in — pushback puts the
# foe past the finisher reach by the last hit, so the full total only
# lands if the step-in works. Trigger: jab from dist 30 (the 56px
# body separation + the jab's 22px push put the finisher start at
# dist 78 — the real in-play distance).
FINISHERS_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, p1 = G.p1, p2 = G.p2;
  G.cpuManual = true; G.cpuThink = 100000;
  const runCase = async (n) => {
    const r = f => {
      f.state='idle'; f.move=null; f.moveName=''; f.moveF=0; f.stunF=0;
      f.blockstunF=0; f.invulnF=0; f.throwInvulnF=0; f.spCdF=0; f.dashCdF=0;
      f.downF=0; f.landF=0; f.prejumpF=0; f.buf=[]; f.chainCount=0;
      f.lastChainAt=-9999; f.canChain=false; f.anim=null; f.finisher=false;
      f.vy=0; f.airMove=null; f.airMoveHitDone=false; f.air=false;
      f.input={up:false,down:false,left:false,right:false,punch:false,kick:false,special:false,throw:false,block:false,dash:false};
    };
    r(p1); r(p2);
    p1.x=400; p2.x=430; p1.facing=1; p2.facing=-1;
    p1.feetY=p1.groundY; p2.feetY=p2.groundY;
    p1.hp=p1.maxHp; p2.hp=p2.maxHp;
    p1.finisherIdx = n - 1; p1.comboCount = 0;
    G.hitstopF = 0; G.projectiles = [];
    p1.tryPunch();
    let reeling = false;
    for (let i = 0; i < 200; i++) {
      if (p1.state === 'idle' && (p2.state === 'hurt' || p2.state === 'blockstun')) { reeling = true; break; }
      await sleep(3);
    }
    if (!reeling) return { n, ok: false, why: 'no reeling window', p1state: p1.state, p2state: p2.state };
    const hpAfterJab = p2.hp;
    p1.spCdF = 0;
    const started = p1.trySpecial(p2);
    const anim = p1.anim && p1.anim.name;
    const kinds = p1.anim && p1.anim.kinds;
    let downDuring = false;
    for (let i = 0; i < 1500; i++) {
      if (p2.state === 'down') downDuring = true;
      if (!p1.finisher && p1.state === 'idle') break;
      await sleep(2);
    }
    return { n, ok: true, started, anim, kinds,
             hpLost: hpAfterJab - p2.hp, downDuring };
  };
  const out = [];
  for (const n of [1, 2, 3, 4]) out.push(await runCase(n));
  return out;
}"""


# ---------------------------------------------------------------- E3: the dmg-0 openers (A2 hit 1, B1 hits 1-2, B4 hit 1)
# Three of Tae's chain hits are dmg 0 — the v0.7.7 non-hit rule: they
# connect, deal nothing, and the chain continues. The proof is the
# totals: the atlas damage arrays are asserted outright, and the B1
# finisher (TWO leading 0s) lands 16 HP — only the hit-3 throw
# connects, the hit-4 throw whiffs (the foe is already down).
# If a 0-damage hit dealt damage, the total would be higher; if it
# broke the chain, the total would be lower. The finisher is driven
# the FINISHERS_JS way (jab from dist 30, then L while the foe reels).
def section_feint(pg):
    print("\n== E3. the dmg-0 openers (A2 hit 1, B1 hits 1-2, B4 hit 1) ==")
    bdata = pg.evaluate("() => { const a = window.TAE_ATLAS.animations.filter(x => x.name.startsWith('special_combo') || x.name === 'simple_combo_2_tae_satba_grip'); return Object.fromEntries(a.map(x => [x.name, { damage: x.damage, kinds: x.kinds || null }])); }")
    check("A2 atlas damage array is [0, 5, 14, 8] (hit 1 is the collar grip, dmg 0; hit 3 is the baedjigi throw)",
          bdata["simple_combo_2_tae_satba_grip"]["damage"] == [0, 5, 14, 8], bdata["simple_combo_2_tae_satba_grip"])
    check("B1/B4 atlas damage arrays are [0,0,14,14] / [0,5,7,7] (grip openers, dmg 0)",
          bdata["special_combo_1_tae_deulbaejigi_chain"]["damage"] == [0, 0, 14, 14]
          and bdata["special_combo_4_tae_wrestlers_turn"]["damage"] == [0, 5, 7, 7], bdata)
    check("B1's dmg-0 openers are throw frames (kinds ['', '', 'throw', 'throw']), B4's opener is a strike frame (no kinds)",
          bdata["special_combo_1_tae_deulbaejigi_chain"]["kinds"] == ["", "", "throw", "throw"]
          and bdata["special_combo_4_tae_wrestlers_turn"]["kinds"] is None, bdata)
    fin = pg.evaluate(FINISHERS_JS)
    b1 = [c for c in fin if c["n"] == 1][0]
    jround = lambda x: int(x + 0.5)
    exp = sum(jround(dd * 1.15) for dd in [0, 0, 14] if dd > 0)
    check(f"B1 finisher lands 16 HP — TWO leading 0s deal nothing, only the hit-3 throw connects, the hit-4 throw whiffs (foe down)",
          b1["ok"] and b1["started"] and b1["anim"] == "special_combo_1_tae_deulbaejigi_chain"
          and b1["kinds"] == ["", "", "throw", "throw"] and b1["downDuring"] and b1["hpLost"] == exp, b1)
    shot(pg, "e3-tae-dmg0")


def section_moves(pg):
    print("\n== E. every bible move runs ==")
    freeze_reset(pg)
    # A1/A2 first, via the real keyboard walk (see run_chain).
    a1 = run_chain(pg, "tryPunch")
    a2 = run_chain(pg, "tryKick")
    # The A2 throw's hard KD lasts 52f (~867ms) but the snapshot is
    # taken 600ms after the kick4 press — the foe has legitimately
    # woken up by then, so the snapshot state cannot prove the KD.
    # The fight log carries it instead (v0.7.13: assert from the log,
    # not short-lived state). A1 is all strikes, so any knockdown in
    # the log at this point is A2's hit-3 throw.
    kd_a2 = pg.evaluate("() => window.__FG.fightLog.filter(e => e.type === 'knockdown').length")
    r = pg.evaluate(MOVES_JS)
    r["a1"] = a1
    r["a2"] = a2
    # Expected HP is computed from the atlas (JS Math.round semantics:
    # int(x+0.5)), x1.15. A1: 4+5+6+7 -> 5+6+7+8 = 26 HP.
    # A2: 0+5+14+8 -> 0+6+16 = 22 HP (hit 1 is the dmg-0 grip, hit 4
    # WHIFFS — the foe is down after the hit-3 throw).
    jround = lambda x: int(x + 0.5)
    expA1 = sum(jround(dd * 1.15) for dd in [4, 5, 6, 7])
    expA2 = sum(jround(dd * 1.15) for dd in [0, 5, 14] if dd > 0)
    check(f"A1 Bull Rush chain plays (4 hits, {expA1} HP: 5+6+7+8)", r["a1"]["anim"] == "simple_combo_1_tae_bull_rush" and r["a1"]["hits"] == 4 and r["a1"]["hpLost"] == expA1 and r["a1"]["p2state"] != "down", r["a1"])
    check(f"A2 Satba Grip chain plays (4 hits, {expA2} HP, kick1 dmg-0 non-hit, hit-3 throw connects, hit-4 whiffs, foe knocked down)", r["a2"]["anim"] == "simple_combo_2_tae_satba_grip" and r["a2"]["hits"] == 4 and r["a2"]["hpLost"] == expA2 and kd_a2 >= 1, (r["a2"], kd_a2))
    # The A2 hit-4 whiff is in the fight log: a 'whiff' event for kick4
    # (the stomp) — the foe was already down from the hit-3 throw.
    whiff4 = pg.evaluate("() => window.__FG.fightLog.filter(e => e.type === 'whiff' && e.move === 'kick4' && e.att === 'tae').length")
    check("A2 hit-4 stomp whiffs in the fight log (foe already down from the hit-3 throw)", whiff4 >= 1, whiff4)
    check("A3 Andari Trip sweep plays (frame 0, low inside-leg hook), 10 HP, foe down", r["a3"]["move"] == "sweep" and r["a3"]["anim"] == "simple_combo_3_tae_andari_trip" and r["a3state"] == "down" and (r["a3"]["p2max"] - r["a3hp"]) == 10, (r["a3"], r["a3hp"], r["a3state"]))
    check("A4 Batdari Turn step kick plays (B3 frame 1, jab stepping in), 9 HP, no knockdown", r["a4"]["move"] == "stepKick" and r["a4"]["anim"] == "special_combo_3_tae_bull_charge" and (r["a4"]["p2max"] - r["a4hp"]) == 9, (r["a4"], r["a4hp"]))
    check("crouch attack plays (S4 dip frame), 10 HP", r["crouch"]["move"] == "crouchPunch" and r["crouch"]["anim"] == "special_4_tae_bull_uppercut" and (r["crouch"]["p2max"] - r["crouchHp"]) == 10, (r["crouch"], r["crouchHp"]))
    check("overhead plays (uppercut, A1 hit 4), 10 HP", r["overhead"]["move"] == "overhead" and r["overhead"]["anim"] == "simple_combo_1_tae_bull_rush" and (r["overhead"]["p2max"] - r["overheadHp"]) == 10, (r["overhead"], r["overheadHp"]))
    check("S4 Bull Uppercut plays (uppercut slot, DP strike, feet planted), hits grounded foe for 14 HP", r["s4"]["move"] == "uppercut" and r["s4"]["anim"] == "special_4_tae_bull_uppercut" and r["s4"]["hpLost"] == 14, r["s4"])
    check("S4 Bull Uppercut hits a JUMPING opponent (anti-air — the DP strike, not a grab)", r["s4aa"]["move"] == "uppercut" and r["s4aa"]["p2wasAir"] and r["s4aa"]["hpLost"] == 14, r["s4aa"])
    check("S2 Bull Guard absorbs the mid jab (no damage either way, attacker NOT stunned, 'armour' in the log, p1 advances)",
          r["s2absorb"]["inWindow"] and r["s2absorb"]["p2state"] != "hurt" and r["s2absorb"]["p2stunF"] == 0 and r["s2absorb"]["p1hpLost"] == 0 and r["s2absorb"]["p2hpLost"] == 0 and r["s2absorb"]["armourLogged"] == 1 and r["s2absorb"]["advanced"] > 10, r["s2absorb"])
    check("S2 Bull Guard does NOT absorb a low sweep (p1 takes the sweep, attacker not stunned, no 'armour' event)",
          r["s2low"]["p1hpLost"] > 0 and r["s2low"]["p2stunF"] == 0 and r["s2low"]["p2state"] != "hurt" and r["s2low"]["armourLogged"] == 0, r["s2low"])
    check("S2 Bull Guard is over after its window (a later jab connects, p1 takes damage)",
          r["s2late"]["p1hpLost"] > 0, r["s2late"])
    check("S1 Deulbaejigi plays (blastLight slot, COMMAND GRAB), connects at close range, 16 HP, foe down, p1 does not advance", r["s1light"]["move"] == "blastLight" and r["s1light"]["anim"] == "special_1_tae_deulbaejigi" and r["s1light"]["hpLost"] == 16 and r["s1light"]["p2state"] == "down" and r["s1light"]["p1x"] == 400, r["s1light"])
    check("S1 Deulbaejigi heavy plays (blastHeavy slot, SAME single-form grab), 16 HP, foe down", r["s1heavy"]["move"] == "blastHeavy" and r["s1heavy"]["anim"] == "special_1_tae_deulbaejigi" and r["s1heavy"]["hpLost"] == 16 and r["s1heavy"]["p2state"] == "down", r["s1heavy"])
    check("S1 Deulbaejigi WHIFFS out of range (no damage, foe stays idle)", r["s1whiff"]["move"] == "blastLight" and r["s1whiff"]["hpLost"] == 0 and r["s1whiff"]["p2state"] == "idle", r["s1whiff"])
    check("S3 Andari Sweep plays (slam slot, LOW STRIKE), connects at close range, 14 HP, foe down", r["s3"]["move"] == "slam" and r["s3"]["anim"] == "special_3_tae_andari_sweep" and r["s3"]["hpLost"] == 14 and r["s3"]["p2state"] == "down", r["s3"])
    check("S3 Andari Sweep WHIFFS out of range (no damage, foe stays idle)", r["s3whiff"]["move"] == "slam" and r["s3whiff"]["hpLost"] == 0 and r["s3whiff"]["p2state"] == "idle", r["s3whiff"])
    check("throw plays (S1 grip pose as the grab pose), 16 HP, foe down", r["throwM"]["move"] == "throw" and r["throwM"]["anim"] == "special_1_tae_deulbaejigi" and r["throwM"]["hpLost"] == 16 and r["throwM"]["p2state"] == "down", r["throwM"])
    check("air kick works (jump-in, one heavy hop, ONE elbow drop at the apex, 10 HP, no cross-up)",
          r["airkick"]["airNow"] and r["airkick"]["airStarted"] and r["airkick"]["airMove"] == "airKick" and r["airkick"]["hpLost"] == 10, r["airkick"])
    for i, f in enumerate(r["finishers"]):
        check(f"B{i+1} finisher plays ({f['expect'].split('_')[-1]})",
              f["reeling"] and f["finisher"] and f["anim"] == f["expect"], f)
    # v0.7.9 — every B finisher exercises the finisher step-in:
    # pushback puts the foe past the finisher reach by the last hit.
    # Expected HP is computed from the atlas (JS Math.round semantics:
    # int(x+0.5)), x1.15. B1 lands 16 (only the hit-3 throw connects —
    # the hit-4 throw whiffs, the foe is down); B2/B3 land their full
    # atlas HP (37 each — three strikes + the throw); B4 is all
    # strikes and lands 22, no knockdown.
    fin = pg.evaluate(FINISHERS_JS)
    bdata = pg.evaluate("() => { const a = window.TAE_ATLAS.animations.filter(x => x.name.startsWith('special_combo')); return Object.fromEntries(a.map(x => [x.name, { damage: x.damage, kinds: x.kinds || null }])); }")
    jround = lambda x: int(x + 0.5)
    MUL = 1.15
    fin_names = {1: "special_combo_1_tae_deulbaejigi_chain", 2: "special_combo_2_tae_hook_hip_exchange",
                 3: "special_combo_3_tae_bull_charge", 4: "special_combo_4_tae_wrestlers_turn"}
    fin_kinds = {1: ["", "", "throw", "throw"], 2: ["", "", "", "throw"],
                 3: ["", "", "", "throw"], 4: None}
    fin_down = {1: True, 2: True, 3: True, 4: False}

    def expected_tae(n):
        dmg = bdata[fin_names[n]]["damage"]
        if n == 1:
            # Only the hit-3 throw connects (hit 4 whiffs — foe down).
            return sum(jround(dd * MUL) for dd in dmg[:3] if dd > 0)
        return sum(jround(dd * MUL) for dd in dmg if dd > 0)

    for c in fin:
        exp = expected_tae(c["n"])
        check(f"B{c['n']} finisher lands {exp} HP (step-in works, kinds {fin_kinds[c['n']]}, knockdown {fin_down[c['n']]})",
              c["ok"] and c["started"] and c["anim"] == fin_names[c["n"]]
              and c["kinds"] == fin_kinds[c["n"]]
              and c["downDuring"] == fin_down[c["n"]] and c["hpLost"] == exp, c)
    shot(pg, "e1-tae-moves-done")



# ---------------------------------------------------------------- F: fight to KO
def section_ko(browser, pg):
    print("\n== F. fight to KO as Tae ==")
    # Fresh page for the second load (v0.7.15): at 65 sheets,
    # reloading in the same renderer exhausts headless Chromium
    # memory (page crash / ERR_FAILED). Closing the page frees
    # the first load's decoded sheets. Probe infrastructure only.
    pg.close()
    pg = make_page(browser)
    pg.goto(BASE)
    pg.wait_for_timeout(800)
    pg.click(".mode-pick >> nth=1")  # VS CPU
    pg.wait_for_timeout(400)
    ok = start_tae_fight(pg)
    check("second fight starts (phase fight)", ok, phase(pg))
    pg.evaluate("() => { const G = window.__FG; G.cpuManual = true; G.cpuThink = 100000; }")
    mash_until_round_end(pg)
    pg.wait_for_timeout(300)
    s = state(pg)
    check("round 1 won for real (p2 KO'd by Tae chains)", s["p2"]["hp"] == 0 or s["wins"][0] == 1, (s["p2"]["hp"], s["wins"]))
    shot(pg, "f1-tae-ko")
    if not win_match_by_hp(pg):
        check("match ends (phase done)", False, phase(pg))
    else:
        check("match ends (phase done)", True)
    pg.wait_for_timeout(400)
    rematch = pg.evaluate("() => /REMATCH/.test(document.body.textContent)")
    check("match-end panel offers REMATCH", rematch)
    pg.click(".panel .big")  # REMATCH
    wait_phase(pg, "fight", timeout=10000)
    pg.wait_for_timeout(300)
    s = state(pg)
    check("rematch restarts the fight (HP full, phase fight)",
          s["p1"]["hp"] == s["p1"]["maxHp"] and s["p2"]["hp"] == s["p2"]["maxHp"] and s["phase"] == "fight", s)
    return pg


# ---------------------------------------------------------------- G: pixels
def section_pixels(pg):
    print("\n== G. pixel checks (sheets on disk) ==")
    sheets = ["01-simple-combos", "02-special-combos", "03-special-moves", "04-movement-defense", "05-walk"]
    total_magenta = 0
    for s in sheets:
        img = Image.open(os.path.join(ROOT, "assets/tae", s + ".png")).convert("RGBA")
        arr = np.array(img)
        # Only VISIBLE magenta counts: stray (255,0,255) pixels with
        # alpha 0-1 (fully transparent, generator residue) are invisible
        # on screen. alpha > 10 = would show.
        mag = int(((arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255) & (arr[:, :, 3] > 10)).sum())
        total_magenta += mag
    check("zero pure-magenta pixels in his 5 sheets", total_magenta == 0, total_magenta)
    # Idle cell = 04-movement-defense R1C4 (cols 0-3, row 0): sole on ground.
    img = Image.open(os.path.join(ROOT, "assets/tae/04-movement-defense.png")).convert("RGBA")
    cell = img.crop((3 * 512, 0, 4 * 512, 512))
    arr = np.array(cell)
    mask = arr[:, :, 3] > 10
    band = mask[:, 100:412]
    rows = np.where(band.any(axis=1))[0]
    sole = int(rows.max()) if len(rows) else -1
    check("Tae idle sole sits on the ground (y >= 470, atlas: 478)", sole >= 470, sole)
    shot(pg, "g1-final")


# ---------------------------------------------------------------- main
def make_page(browser):
    pg = browser.new_page(viewport={"width": 1280, "height": 800})
    pg.on("console", lambda m: ERRORS.append("console." + m.type + ": " + m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: ERRORS.append("pageerror: " + str(e)))
    pg.on("requestfailed", lambda r: ERRORS.append("requestfailed: " + r.url))
    return pg


def main():
    t0 = time.time()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=not HEADED, args=["--no-sandbox"],
                                     executable_path=CHROME_EXE)
        pg = make_page(browser)
        try:
            section_load(pg)
            section_menu(pg)
            section_data(pg)
            section_fight_start(pg)
            section_moves(pg)
            section_kd(pg)
            section_feint(pg)
            pg = section_ko(browser, pg)
            section_pixels(pg)
        finally:
            browser.close()
    print("\n================ RESULT ================")
    print(f"PASS: {len(PASS)}   FAIL: {len(FAIL)}   ({time.time() - t0:.1f}s)")
    if FAIL:
        print("FAILED CHECKS:")
        for f in FAIL:
            print("  - " + f)
    print(f"Console/page errors: {len(ERRORS)}")
    for e in ERRORS[:20]:
        print("  ! " + e)
    check("zero console/page errors during the whole run", len(ERRORS) == 0, ERRORS[:3])
    print(f"\nFINAL: {len(PASS)} passed, {len(FAIL)} failed")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
