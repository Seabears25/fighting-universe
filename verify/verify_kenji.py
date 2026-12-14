#!/usr/bin/env python3
"""verify_kenji.py — headless verification for FIGHTING UNIVERSE v0.7.11
(Kenji "Wire" Watanabe joins as a REAL fighter — the ninth real fighter
after Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi and Sora,
following their proof runs exactly, BROWSER ONLY — no APK).

Runs against file://~/workspace/fighting-game/index.html in Chromium via
Playwright. Same driving notes as verify_sora.py: p1 is the keyboard
player, p2 (CPU) is frozen with window.__FG.cpuManual = true and held
inputs; menu navigation is real clicks on the VDom buttons; the game runs
a fixed 60 Hz step, so 1 update = 1 frame.

Kenji-specific driving notes (see MECHANICS.md §1.9):
- A1/A2 are all strikes (no chain throws, unlike Yuki): the driver
  still walks p1 forward between hits on the real keyboard, because
  knockback pushes the foe out of range for the later hits. His walk
  is 165 px/s (Ember speed), so the 170ms walk covers ~28px per gap —
  enough against 22px light / 30px medium pushback at his 170-180px
  chain reach.
- A2 hit 1 (wrap arm) is dmg 0 — the v0.7.7 non-hit rule (Daichi's A2
  grip precedent, no mutation: kick1 is REALLY dmg 0 in KENJI_MOVES).
  Probed in section E3 the verify_dmg0.py way: the wrap connects and
  does nothing (HP, stun, pushback, comboCount, defender's chain all
  unchanged), no chip/blockstun vs a blocking foe, and the chain still
  continues past it to kick2 for real damage.
- S4 Rising Dart is the DP STRIKE (not a grab, not a dragon punch):
  a rising dart strike, feet STAY PLANTED, AA invuln 1-12f vs AIRBORNE
  ONLY, -20 on block. The S4 anti-air check jumps p2 and asserts the
  DP hits while p2 is airborne.
- S2 Coil Guard is the PARRY (kind 'parry', the Mei-Lin v0.7.2 kind,
  reused — no new engine kind). Probed in section E2: a mid jab into
  the window is caught (Kenji takes no damage, the attacker is stunned
  30f, Kenji cancels to neutral), a LOW sweep into the window is NOT
  caught (high/mid only), the parry itself deals no damage, and the
  same jab after the window connects.
- S3 Long Drag is the COMMAND GRAB with 200px reach and SOFT
  knockdown (v0.7.11 engine fix in tryThrowHit — it used to hard-code
  KNOCKDOWN_HARD_F for every throw). Probed in section E4: the grab
  connects at ~190px and whiffs past ~210px, and the downed foe rises
  in soft-KD time (downF ~40, not ~52).
- The blast pair is NOT split: blastLight AND blastHeavy are both S1
  Nine Sections RUSH strikes (light 12f/-8, heavy 14f/-10, chip, soft
  KD) — NOT projectiles, NOT grabs.
- B-string finishers are ALL strikes (no kinds arrays — no finisher
  throws). Every B finisher exercises the v0.7.9 finisher-strike
  step-in: pushback puts the foe past the 174px finisher reach by the
  last hit, so B1/B2/B3/B4 only land their full atlas HP (17/18/18/16)
  if the step-in works. Expected HP is computed from the atlas, not
  hardcoded.
- Kenji has NO air dash (and no cross-up): the air check is the jump
  kick instead — one small tight hop, ONE downward dart strike at the
  apex (a game invention, flagged in the bible).

Checks:
  A. load bar — 104 assets (100 sheets + 4 stages), 104/104 done, 0 failed,
     menu opens.
  B. roster — 42 cards, 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji,
     Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae), 22 SPRITE COMING, Kenji's card
     says REAL SPRITES.
  C. data — KENJI_MOVES frame data (jab1 5f +2/-2, jab3 6f +2/-2,
     jab4 strike dmg 7 NOT a throw, kick1 8f dmg 0 hitstun 0 blockstun 0,
     kick4 strike dmg 10 NO knockdown, sweep low hard KD -12 on block,
     overhead 20f reactable, S4 Rising Dart DP AA invuln 1-12f -20 on
     block, cyclone kind 'parry' 12f window, slam S3 Long Drag kind
     'throw' reach 200 knockdown 'soft', blastLight S1 rush reach 130
     -8 block, blastHeavy S1 rush reach 135 -10 block blockstun 19 —
     NO projectile anywhere in his table), stats (HP 90, walk 165, dmg
     x0.90, no air dash, no crossup), atlas 68 frames / 20 animations
     all present, frame-fit margins >= 10px on every cell. NO B-string
     finisher carries kinds (all strikes), and Sora's + Daichi's B-kinds
     are unchanged (guard).
  D. fight start — VS CPU as Kenji, real sprite, all 20 atlas
     animations built with non-null textures.
  E. every move runs — A1 Long Line chain (4 hits, 20 HP), A2 Wrap and
     Pull chain (4 hits, 20 HP, NO knockdown on kick4), A3 sweep
     (8 HP, foe down), A4 step kick (7 HP), S4 Rising Dart (uppercut
     slot, AA anim, hits a JUMPING opponent, 11 HP), S1 Nine Sections
     rush light (blastLight slot, rushes forward, hits, 11 HP), S1 Nine
     Sections rush heavy (blastHeavy slot, rushes forward, hits, 13 HP),
     S3 Long Drag grab (slam slot, command grab, hits, 9 HP, foe down),
     B1-B4 finishers in order (atlas HP 17/18/18/16, no knockdown),
     crouch attack, overhead, throw, air kick (jump-in, 8 HP, no
     cross-up). Each asserted on the real moveName / atlas animation
     name and the HP effect. Expected HP is computed from the atlas,
     not hardcoded.
     E2: S2 Coil Guard is a PARRY — in-window mid jab is caught
     (Kenji takes no damage, attacker stunned 30f), a low sweep is NOT
     caught, the parry deals no damage, and the same jab after the
     window connects.
     E3: A2 kick1 (wrap arm) is dmg 0 — a non-hit (HP/stun/pushback/
     comboCount/defender's chain unchanged, no chip vs block, chain
     continues to kick2 for real damage).
     E4: S3 Long Drag range + soft KD — connects at ~190px, whiffs past
     ~210px, downF is soft-KD time (~40, not ~52).
  F. full fight to KO as Kenji (round 1 mashed for real, round 2
     scripted), REMATCH panel, zero console/page errors, zero failed
     requests.
  G. pixels — zero pure-magenta pixels in his 5 sheets, idle sole on
     the ground (04 R1C4).

Usage: python3 verify/verify_kenji.py [--headed]
Screenshots land in verify/shots_kenji/.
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
SHOTS = os.path.join(HERE, "shots_kenji")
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
      kenji: [...document.querySelectorAll('.fcard')].map(c => c.textContent).find(t => t.includes('KENJI')) || '',
    })""")
    check("42 fighter cards on select screen", menu["cards"] == 42, menu["cards"])
    check("6 faction blocks", menu["factions"] == 6, menu["factions"])
    check("exactly 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae, Eun, Dong-hyuk, Rei, Kazuo, Mika, Takeshi)", menu["real"] == 20, menu["real"])
    check("22 SPRITE COMING stand-ins", menu["coming"] == 22, menu["coming"])
    check("Kenji's card says REAL SPRITES", "REAL SPRITES" in menu["kenji"], menu["kenji"][:120])
    shot(pg, "b1-select-kenji-real")


# ---------------------------------------------------------------- C: data
def section_data(pg):
    print("\n== C. Kenji move data ==")
    d = pg.evaluate("""() => {
      const M = window.FG_MOVES['kenji'];
      const S = window.FG_STATS_FOR('kenji');
      const kinds = [...new Set(Object.values(M).map(m => m.kind))];
      const atlas = window.KENJI_ATLAS;
      const margins = atlas.frames.map(f => {
        const [x, y, w, h] = f.trimmed_in_cell || [0, 0, 512, 512];
        return Math.min(x, y, 512 - (x + w), 512 - (y + h));
      });
      const adv = window.FG_ADV;
      // v0.7.6 — per-frame kinds on the B-string finishers: Kenji has
      // NONE (every B finisher is a chain strike), and no other
      // fighter's atlas may gain one here. Sora's B-kinds are asserted
      // all-None and Daichi's unchanged below as guards.
      const kenjiKinds = atlas.animations.filter(a => a.kinds).map(a => a.name);
      const soraKinds = Object.fromEntries(
        window.SORA_ATLAS.animations.filter(a => a.name.startsWith('special_combo'))
          .map(a => [a.name, a.kinds || null]));
      const daichiKinds = Object.fromEntries(
        window.DAICHI_ATLAS.animations.filter(a => a.name.startsWith('special_combo'))
          .map(a => [a.name, a.kinds || null]));
      return {
        jab1: M.jab1, jab3: M.jab3, jab4: M.jab4, kick1: M.kick1, kick4: M.kick4,
        sweep: M.sweep, uppercut: M.uppercut, cyclone: M.cyclone,
        slam: M.slam, blastLight: M.blastLight, blastHeavy: M.blastHeavy,
        overhead: M.overhead, throwM: M.throw, airKick: M.airKick, airJab: M.airJab,
        stats: S, kinds,
        frames: atlas.frames.length, anims: atlas.animations.map(a => a.name),
        minMargin: Math.min(...margins),
        advJab1Hit: adv(M.jab1, true), advJab1Block: adv(M.jab1, false),
        advJab3Hit: adv(M.jab3, true), advJab3Block: adv(M.jab3, false),
        advKick1Hit: adv(M.kick1, true),
        advSweepBlock: adv(M.sweep, false), advUppercutBlock: adv(M.uppercut, false),
        advBlastLightBlock: adv(M.blastLight, false), advBlastHeavyBlock: adv(M.blastHeavy, false),
        advCrouchHit: adv(M.crouchPunch, true), advCrouchBlock: adv(M.crouchPunch, false),
        advOverheadHit: adv(M.overhead, true), advOverheadBlock: adv(M.overhead, false),
        advStepKickHit: adv(M.stepKick, true), advStepKickBlock: adv(M.stepKick, false),
        kenjiKinds, soraKinds, daichiKinds,
        bDamage: Object.fromEntries(atlas.animations.filter(a => a.name.startsWith('special_combo')).map(a => [a.name, a.damage])),
        aDamage: Object.fromEntries(atlas.animations.filter(a => a.name.startsWith('simple_combo')).map(a => [a.name, a.damage])),
        idleTrim: atlas.frames.find(f => f.name === '04-movement-defense-1-4').trimmed_in_cell,
        walkTrim: atlas.frames.find(f => f.name === '05-walk-1-1').trimmed_in_cell,
      };
    }""")
    check("jab1 is 5f startup, +2 hit / -2 block (dart thrust)", d["jab1"]["startup"] == 5 and d["advJab1Hit"] == 2 and d["advJab1Block"] == -2, (d["jab1"], d["advJab1Hit"], d["advJab1Block"]))
    check("jab3 is 6f startup, +2 hit / -2 block", d["jab3"]["startup"] == 6 and d["advJab3Hit"] == 2 and d["advJab3Block"] == -2, (d["jab3"], d["advJab3Hit"], d["advJab3Block"]))
    check("jab4 (retrieval pull finisher) is a STRIKE, dmg 7, NOT a throw", d["jab4"]["kind"] != "throw" and d["jab4"]["dmg"] == 7, d["jab4"])
    check("kick1 (wrap arm) is 8f, dmg 0, hitstun 0, blockstun 0 — the non-hit", d["kick1"]["startup"] == 8 and d["kick1"]["dmg"] == 0 and d["kick1"]["hitstun"] == 0 and d["kick1"]["blockstun"] == 0, d["kick1"])
    check("kick4 (release + retrieval) is a STRIKE, dmg 10, NO knockdown", d["kick4"]["kind"] != "throw" and d["kick4"]["dmg"] == 10 and not d["kick4"].get("knockdown"), d["kick4"])
    check("sweep is low, hard knockdown, -12 on block", d["sweep"]["height"] == "low" and d["sweep"]["knockdown"] == "hard" and d["advSweepBlock"] == -12, (d["sweep"], d["advSweepBlock"]))
    check("overhead (high thrust) is 20f, reactable, high, +2/-4", d["overhead"]["startup"] == 20 and d["overhead"]["height"] == "high" and d["advOverheadHit"] == 2 and d["advOverheadBlock"] == -4, (d["overhead"], d["advOverheadHit"], d["advOverheadBlock"]))
    check("crouch attack (S4 dip frame) is +6/-4, anti-air", d["advCrouchHit"] == 6 and d["advCrouchBlock"] == -4, (d["advCrouchHit"], d["advCrouchBlock"]))
    check("step kick (slash from the circle) is +2/-4", d["advStepKickHit"] == 2 and d["advStepKickBlock"] == -4, (d["advStepKickHit"], d["advStepKickBlock"]))
    check("uppercut (S4 Rising Dart DP strike) is AA-invulnerable 1-12f, -20 on block", d["uppercut"]["antiAir"] and d["uppercut"]["invuln"] == {"vs": "air", "from": 0, "to": 11} and d["advUppercutBlock"] == -20, (d["uppercut"], d["advUppercutBlock"]))
    check("cyclone slot (S2 Coil Guard) is kind 'parry', 12f window, dmg 0", d["cyclone"]["kind"] == "parry" and d["cyclone"]["active"] == 12 and d["cyclone"]["dmg"] == 0, d["cyclone"])
    check("slam slot (S3 Long Drag) is a command grab, kind 'throw', reach 200, SOFT knockdown", d["slam"]["kind"] == "throw" and d["slam"]["reach"] == 200 and d["slam"]["knockdown"] == "soft" and d["slam"]["unblockable"] is True, d["slam"])
    check("blastLight (S1 Nine Sections rush light) is a rush strike, reach 130, -8 on block", d["blastLight"]["kind"] == "special" and d["blastLight"]["rush"] is True and d["blastLight"]["reach"] == 130 and d["advBlastLightBlock"] == -8, d["blastLight"])
    check("blastHeavy (S1 Nine Sections rush heavy) is a rush strike, reach 135, -10 on block, blockstun 19", d["blastHeavy"]["kind"] == "special" and d["blastHeavy"]["rush"] is True and d["blastHeavy"]["reach"] == 135 and d["advBlastHeavyBlock"] == -10 and d["blastHeavy"]["blockstun"] == 19, (d["blastHeavy"], d["advBlastHeavyBlock"]))
    check("NO projectile kind anywhere in his move table", "projectile" not in d["kinds"], d["kinds"])
    check("chip on blocked specials (Rising Dart DP, Nine Sections rushes)", d["blastLight"]["chip"] is True and d["blastHeavy"]["chip"] is True and d["uppercut"]["chip"] is True, None)
    check("stats: HP 90, walk 165, dmg x0.90, no air dash, no crossup", d["stats"] == {"hp": 90, "walk": 165, "jumpV": -660, "dmgMul": 0.90, "airDash": False, "crossup": False}, d["stats"])
    check("atlas: 68 frames", d["frames"] == 68, d["frames"])
    check("atlas: 20 animations", len(d["anims"]) == 20, d["anims"])
    check("frame-fit margins >= 10px on every cell", d["minMargin"] >= 10, d["minMargin"])
    check("walk frame 1 IS the idle cell (trimmed boxes identical)", d["walkTrim"] == d["idleTrim"], (d["walkTrim"], d["idleTrim"]))
    check("A/B damage arrays match the bible (A1 [4,5,6,7], A2 [0,6,7,10], B1 [0,12,0,7], B2 [8,6,0,7], B3 [8,0,6,7], B4 [6,7,0,6])",
          d["bDamage"] == {"special_combo_1_kenji_meteor_circle": [0, 12, 0, 7],
                           "special_combo_2_kenji_chain_exchange": [8, 6, 0, 7],
                           "special_combo_3_kenji_long_pull": [8, 0, 6, 7],
                           "special_combo_4_kenji_coat_turn": [6, 7, 0, 6]}
          and d["aDamage"] == {"simple_combo_1_kenji_long_line": [4, 5, 6, 7],
                               "simple_combo_2_kenji_wrap_pull": [0, 6, 7, 10],
                               "simple_combo_3_kenji_low_sweep": [5, 6, 7, 8],
                               "simple_combo_4_kenji_figure_eight": [0, 6, 0, 8]}, (d["bDamage"], d["aDamage"]))
    check("no kinds arrays anywhere in Kenji's atlas (every B finisher is a strike)",
          d["kenjiKinds"] == [], d["kenjiKinds"])
    check("Sora's B-kinds unchanged (all None — guard against a shared-atlas edit)",
          d["soraKinds"] == {"special_combo_1_sora_raven_flow": None,
                             "special_combo_2_sora_feather_exchange": None,
                             "special_combo_3_sora_crow_cross": None,
                             "special_combo_4_sora_hood_turn": None}, d["soraKinds"])
    check("Daichi's B-kinds unchanged (guard against a shared-atlas edit)",
          d["daichiKinds"] == {"special_combo_1_daichi_tachiai": None,
                               "special_combo_2_daichi_shitatenage": ["", "", "throw", "throw"],
                               "special_combo_3_daichi_sukuinage": ["", "throw", "", ""],
                               "special_combo_4_daichi_kubinage": ["", "throw", "", ""]}, d["daichiKinds"])
    check("airKick is NOT a cross-up, active until landing, dmg 9", d["airKick"].get("crossup") in (None, False) and d["airKick"]["active"] == 99 and d["airKick"]["dmg"] == 9, d["airKick"])
    check("airJab is anti-air capable, dmg 5", d["airJab"]["antiAir"] is True and d["airJab"]["dmg"] == 5, d["airJab"])


# ---------------------------------------------------------------- D: fight start
def start_kenji_fight(pg):
    """From the fighter-select screen (already on step 1), pick Kenji
    and start a VS CPU fight. The card index is found from the DOM,
    not hardcoded (the probe found nth=13, but the roster order is
    the source of truth). Returns True when phase == 'fight'."""
    idx = pg.evaluate("() => [...document.querySelectorAll('.fcard')].findIndex(c => c.textContent.includes('KENJI'))")
    pg.click(f".fcard >> nth={idx}")
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(400)
    pg.click("text=/FIGHT ON/")
    return wait_phase(pg, "fight", timeout=10000)


def section_fight_start(pg):
    print("\n== D. fight start as Kenji ==")
    ok = start_kenji_fight(pg)
    check("fight starts (phase fight)", ok, phase(pg))
    pg.wait_for_timeout(300)
    st = pg.evaluate("""() => {
      const G = window.__FG, p1 = G.p1;
      const anims = Object.keys(p1.anims || {});
      const texOk = anims.every(n => p1.anims[n].frames.every(fr => fr.tex));
      return { p1: p1.def.key, sprite: p1.def.sprite, anims: anims.length,
               texOk, idleTex: !!(p1.anims.idle && p1.anims.idle.frames[0] && p1.anims.idle.frames[0].tex) };
    }""")
    check("p1 is kenji, sprite real", st["p1"] == "kenji" and st["sprite"] == "real", st)
    check("all 20 atlas animations built", st["anims"] == 20, st["anims"])
    check("every animation frame has a loaded texture", st["texOk"] and st["idleTex"], st)
    shot(pg, "d1-kenji-fight-idle")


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

  // A3 — sweep (down + kick): uses simple_combo_3 frame 0 (chain sweep low).
  reset(); p1.input.down=true; p1.tryKick(); p1.input.down=false;
  await sleep(60); out.a3 = { ...snap(), anim: p1.anim && p1.anim.name };
  await sleep(700); out.a3hp = p2.hp; out.a3state = p2.state; await waitIdle();

  // A4 — step kick (toward + kick): uses simple_combo_4 frame 1 (figure-eight slash from the circle).
  reset(); p1.input.right=true; p1.tryKick(); p1.input.right=false;
  await sleep(60); out.a4 = { ...snap() };
  await sleep(700); out.a4hp = p2.hp; await waitIdle();

  // Crouch attack (down + punch) and overhead (toward + punch, high thrust).
  reset(); p1.input.down=true; p1.tryPunch(); p1.input.down=false;
  await sleep(60); out.crouch = { ...snap() };
  await sleep(700); out.crouchHp = p2.hp; await waitIdle();
  reset(); p1.input.right=true; p1.tryPunch(); p1.input.right=false;
  await sleep(60); out.overhead = { ...snap() };
  await sleep(700); out.overheadHp = p2.hp; await waitIdle();

  // S4 — Rising Dart (L alone, uppercut slot): the DP STRIKE. First check
  // it hits a GROUNDED foe (snapshot at 250ms: first active frame is
  // frame 7, ~117ms), then the anti-air check below vs a jumper.
  reset(); const hpS4 = p2.hp; p1.trySpecial(p2);
  await sleep(250); out.s4 = { ...snap(), hpLost: hpS4 - p2.hp };
  await sleep(900); await waitIdle();

  // S4 anti-air — p2 jumps; p1 DPs once p2 is airborne (4f prejump,
  // then vy -680, gravity 1500: ~0.9s total air time). The DP's active
  // frames (7-9, ~117-150ms after the press) must catch p2 mid-air.
  // tryThrowHit cannot hit airborne foes, so a hit here proves the DP
  // is the strike the bible's translation requires.
  reset(); const hpS4aa = p2.hp; p2.tryJump();
  let air=false;
  for (let i=0;i<120;i++){ if (p2.air) { air=true; break; } await sleep(3); }
  p1.trySpecial(p2);
  await sleep(250); out.s4aa = { ...snap(), hpLost: hpS4aa - p2.hp, p2wasAir: air };
  await sleep(900); await waitIdle();

  // S3 — Long Drag grab (down + L, slam slot): command grab.
  // p2 must be inside the grab's 200 reach: reset() leaves distance 60.
  reset(); p2.x=460; const hpS3 = p2.hp; p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
  await sleep(350); out.s3 = { ...snap(), hpLost: hpS3 - p2.hp };
  await sleep(900); await waitIdle();

  // S1 light — advancing Nine Sections rekka (toward + L,
  // blastLight slot): RUSH strike, not a projectile.
  reset(); const hpS1 = p2.hp, xS1 = p1.x; p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(250); out.s1light = { ...snap(), hpLost: hpS1 - p2.hp, advanced: Math.round(p1.x) - Math.round(xS1) };
  await sleep(900); await waitIdle();

  // S1 heavy — Nine Sections rush heavy (down + toward + L, blastHeavy
  // slot): the same S1 rush, slower, harder, more recovery.
  reset(); const hpS1h = p2.hp, xS1h = p1.x; p1.input.down=true; p1.input.right=true; p1.trySpecial(p2); p1.input.down=false; p1.input.right=false;
  await sleep(250); out.s1heavy = { ...snap(), hpLost: hpS1h - p2.hp, advanced: Math.round(p1.x) - Math.round(xS1h) };
  await sleep(900); await waitIdle();

  // Throw (J+K) — uses the S3 long-drag reach as the grab pose.
  reset(); p1.x=400; p2.x=460; p1.tryThrow();
  await sleep(250); out.throwM = { ...snap(), hpLost: p2.maxHp - p2.hp };
  await sleep(900); await waitIdle();

  // Air kick — the jump-in (one small tight hop, ONE downward dart
  // strike at the apex; a game invention, flagged in the bible).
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
  const finNames = ['special_combo_1_kenji_meteor_circle','special_combo_2_kenji_chain_exchange','special_combo_3_kenji_long_pull','special_combo_4_kenji_coat_turn'];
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
    held D (~170ms, ~28px at 165px/s): knockback pushes the foe 22px
    (light) / 30px (medium) per hit, so without the walk the later
    hits drift out of range. D is released and p1.input.right cleared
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
            pg.wait_for_timeout(170)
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


# ---------------------------------------------------------------- E2: S2 Coil Guard (kind 'parry')
# Proves the parry is NOT a strike and NOT invulnerability: while Kenji
# is inside the 12f active window a high/mid melee strike that WOULD
# have connected is caught instead (the attacker is stunned 30f, Kenji
# cancels to neutral); a LOW sweep is NOT caught (high/mid only); the
# parry itself deals no damage; and the same jab after the window ends
# connects for real damage. The jab is pressed early in the window
# (moveF 8-9), so its active frames land at moveF ~11-18, safely
# inside [8, 20) whatever p2's jab startup is (3-6f) — and at that
# moment the distance is ~60px against a ~134px jab reach, so the
# catch is proven to be the parry, not range.
PARRY_JS = """async () => {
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

  // In-window: parry, then p2 jabs early in the window.
  reset();
  p1.input.left=true; p1.trySpecial(p2); p1.input.left=false;
  let ok=false, animAtStart=null;
  for (let i=0;i<120;i++){ if (p1.moveF>=8 && p1.moveF<10){ ok=true; animAtStart=p1.anim && p1.anim.name; break; } await sleep(3); }
  const p1hpBefore = p1.hp, p2hpBefore = p2.hp;
  p2.tryPunch();
  let caught=false, stunSeen=0;
  for (let i=0;i<120;i++){
    if (p2.state==='hurt' && p2.stunF>0) { caught=true; stunSeen=p2.stunF; break; }
    await sleep(3);
  }
  await sleep(200);
  // NOTE: the anim is read BEFORE the catch (animAtStart): a successful
  // catch clears the defender's anim (def.anim = null in tryMeleeHit),
  // so reading p1.anim after the catch is always None — the parry
  // demonstrably played (moveName 'cyclone', caught, stun 30).
  out.parry = { inWindow: ok, p1move: p1.moveName,
                anim: animAtStart,
                p1hpLost: p1hpBefore - p1.hp, p2hpLost: p2hpBefore - p2.hp,
                caught, stunSeen, p1state: p1.state };
  await waitIdle();

  // Low into the parry: a sweep (height 'low') is NOT caught.
  reset();
  p1.input.left=true; p1.trySpecial(p2); p1.input.left=false;
  let ok2=false;
  for (let i=0;i<120;i++){ if (p1.moveF>=8 && p1.moveF<10){ ok2=true; break; } await sleep(3); }
  const p1hpLow = p1.hp;
  p2.input.down=true; p2.tryKick(); p2.input.down=false;  // sweep
  await sleep(500);
  out.low = { inWindow: ok2, p1move: p1.moveName, p1hpLost: p1hpLow - p1.hp,
              p2state: p2.state };
  await waitIdle();

  // Outside the window: parry fully, THEN p2 jabs at the same range.
  reset();
  p1.input.left=true; p1.trySpecial(p2); p1.input.left=false;
  await sleep(900);  // parry total is 44f (~733ms); p1 is idle again
  await waitIdle();
  const p1hp2 = p1.hp;
  p2.tryPunch();
  await sleep(400);
  out.after = { p1move: p1.moveName, p1hpLost: p1hp2 - p1.hp };
  await waitIdle();
  return out;
}"""


def section_parry(pg):
    print("\n== E2. S2 Coil Guard parry ==")
    r = pg.evaluate(PARRY_JS)
    check("S2 Coil Guard plays (cyclone slot, parry anim)",
          r["parry"]["p1move"] == "cyclone" and r["parry"]["anim"] == "special_2_kenji_coil_guard", r["parry"])
    check("in-window mid jab is CAUGHT (attacker stunned 30f, Kenji takes no damage)",
          r["parry"]["inWindow"] and r["parry"]["caught"] and r["parry"]["stunSeen"] >= 20 and r["parry"]["p1hpLost"] == 0, r["parry"])
    check("Kenji cancels to neutral after the catch (idle, no stun)",
          r["parry"]["p1state"] == "idle", r["parry"])
    check("the parry itself deals no damage", r["parry"]["p2hpLost"] == 0, r["parry"])
    check("a LOW sweep into the parry is NOT caught (high/mid only)",
          r["low"]["inWindow"] and r["low"]["p1hpLost"] > 0 and r["low"]["p2state"] != "hurt", r["low"])
    check("the same jab AFTER the window connects (no invuln — he is still there)",
          r["after"]["p1hpLost"] > 0, r["after"])
    shot(pg, "e2-kenji-parry")


# ---------------------------------------------------------------- E3: A2 kick1 (wrap arm, dmg 0 — the non-hit)
# Same assertions as verify_dmg0.py / verify_daichi.py §E2, but NO
# mutation: kick1 is REALLY dmg 0 in KENJI_MOVES. A. the wrap connects
# and does nothing (HP, stun, pushback, comboCount, defender's chain
# all unchanged). A2. vs a blocking foe: no chip, no blockstun. B. the
# chain continues past the zero-damage link to kick2 for real damage.
def grip_snap(pg):
    return pg.evaluate("""() => {
      const G = window.__FG, p1 = G.p1, p2 = G.p2;
      return {
        p1: { x: Math.round(p1.x), hp: p1.hp, state: p1.state, move: p1.moveName,
              comboCount: p1.comboCount, comboStep: p1.comboStep, comboKind: p1.comboKind,
              win: p1.comboWindowUntil > G.game.time, stunF: p1.stunF },
        p2: { x: Math.round(p2.x), hp: p2.hp, state: p2.state, move: p2.moveName,
              comboCount: p2.comboCount, comboStep: p2.comboStep, comboKind: p2.comboKind,
              win: p2.comboWindowUntil > G.game.time, queue: (p2.comboQueue || []).length,
              stunF: p2.stunF, blockstunF: p2.blockstunF },
        time: G.game.time,
      };
    }""")


def grip_reset(pg, p2_block=False, p2_chain=False):
    """Idle both fighters at close range (dist 60), full HP, CPU frozen.
    Optionally hold p2 blocking away, and/or give p2 an in-progress chain
    (comboCount 2, step 2, window far in the future, one queued press)."""
    return pg.evaluate("""(opts) => {
      const G = window.__FG, p1 = G.p1, p2 = G.p2;
      const r = f => {
        f.state = 'idle'; f.move = null; f.moveName = ''; f.moveF = 0;
        f.stunF = 0; f.blockstunF = 0; f.invulnF = 0; f.throwInvulnF = 0;
        f.spCdF = 0; f.dashCdF = 0; f.downF = 0; f.landF = 0; f.prejumpF = 0;
        f.vy = 0; f.airMove = null; f.airMoveHitDone = false; f.air = false;
        f.buf = []; f.chainCount = 0; f.lastChainAt = -9999; f.canChain = false;
        f.anim = null; f.finisher = false; f.attackSingle = false;
        f.comboCount = 0; f.comboStep = 0; f.comboKind = null;
        f.comboWindowUntil = 0; f.comboQueue = [];
        f.input = { up: false, down: false, left: false, right: false,
                    punch: false, kick: false, special: false, throw: false,
                    block: false, dash: false };
      };
      G.cpuManual = true; G.cpuThink = 100000; G.timer = 99; G.phase = 'fight';
      G.hitstopF = 0; G.projectiles = []; G.matchOver = false; G.winner = null;
      r(p1); r(p2);
      p1.x = 400; p2.x = 460; p1.facing = 1; p2.facing = -1;
      p1.feetY = p1.groundY; p2.feetY = p2.groundY;
      p1.hp = p1.maxHp; p2.hp = p2.maxHp;
      if (opts.p2_block) { p2.input.right = true; p2.input.block = true; }
      if (opts.p2_chain) {
        p2.comboCount = 2; p2.comboStep = 2; p2.comboKind = 'punch';
        p2.comboWindowUntil = G.game.time + 10; p2.comboQueue = ['punch'];
      }
      return { kick1dmg: G.p1.moves.kick1.dmg, kick2dmg: G.p1.moves.kick2.dmg,
               p2max: p2.maxHp };
    }""", {"p2_block": p2_block, "p2_chain": p2_chain})


def grip_wait_idle(pg, timeout=2000):
    t0 = time.time()
    while time.time() - t0 < timeout / 1000.0:
        if grip_snap(pg)["p1"]["state"] == "idle":
            return True
        pg.wait_for_timeout(10)
    return False


def section_grip(pg):
    print("\n== E3. the A2 wrap (kick1 dmg 0 is a non-hit) ==")
    # --- A. wrap does nothing ---
    info = grip_reset(pg, p2_chain=True)
    check("kick1 has real dmg 0 in KENJI_MOVES (no mutation needed)", info["kick1dmg"] == 0, info)
    s0 = grip_snap(pg)
    pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryKick(); return true; }")
    pg.wait_for_timeout(500)
    grip_wait_idle(pg)
    s1 = grip_snap(pg)
    check("wrap leaves foe HP unchanged", s1["p2"]["hp"] == s0["p2"]["hp"], (s0["p2"]["hp"], s1["p2"]["hp"]))
    check("wrap applies no hitstun (foe stays idle)", s1["p2"]["state"] == "idle" and s1["p2"]["stunF"] == 0, (s1["p2"]["state"], s1["p2"]["stunF"]))
    check("wrap applies no pushback (foe x unchanged)", s1["p2"]["x"] == s0["p2"]["x"], (s0["p2"]["x"], s1["p2"]["x"]))
    check("wrap does not increment attacker comboCount", s1["p1"]["comboCount"] == 0, s1["p1"]["comboCount"])
    check("wrap does not drop defender's chain (count/step/kind/window/queue kept)",
          s1["p2"]["comboCount"] == 2 and s1["p2"]["comboStep"] == 2 and
          s1["p2"]["comboKind"] == "punch" and s1["p2"]["win"] and s1["p2"]["queue"] == 1,
          (s1["p2"]["comboCount"], s1["p2"]["comboStep"], s1["p2"]["comboKind"], s1["p2"]["win"], s1["p2"]["queue"]))

    # --- A2. wrap vs a blocking foe: no blockstun, no chip ---
    grip_reset(pg, p2_block=True)
    s0 = grip_snap(pg)
    pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryKick(); return true; }")
    pg.wait_for_timeout(500)
    grip_wait_idle(pg)
    s1 = grip_snap(pg)
    check("wrap vs block: no chip damage", s1["p2"]["hp"] == s0["p2"]["hp"], (s0["p2"]["hp"], s1["p2"]["hp"]))
    check("wrap vs block: no blockstun", s1["p2"]["blockstunF"] == 0 and s1["p2"]["state"] in ("idle", "block"), (s1["p2"]["blockstunF"], s1["p2"]["state"]))

    # --- B. the chain continues past the wrap to kick2 for real damage ---
    grip_reset(pg)
    pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryKick(); return true; }")
    grip_wait_idle(pg)
    hp_before = grip_snap(pg)["p2"]["hp"]
    pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryKick(); return true; }")
    pg.wait_for_timeout(500)
    grip_wait_idle(pg)
    s2 = grip_snap(pg)
    check("chain continues past the wrap: kick2 plays and deals real damage (5 HP)",
          s2["p1"]["move"] == "kick2" and hp_before - s2["p2"]["hp"] == 5, (s2["p1"]["move"], hp_before - s2["p2"]["hp"]))
    check("kick2 increments attacker comboCount", s2["p1"]["comboCount"] == 1, s2["p1"]["comboCount"])
    shot(pg, "e3-kenji-wrap")


# ---------------------------------------------------------------- E4: S3 Long Drag (200px reach, SOFT knockdown)
# v0.7.11 engine fix in tryThrowHit: it used to hard-code
# KNOCKDOWN_HARD_F for every throw. The grab connects at ~190px
# (reach 200 + 10 allowance = 210) and whiffs past ~210px, and the
# downed foe rises in soft-KD time (downF ~40, not ~52). The control
# is the normal throw (hard KD, downF ~52) read the same way.
GRAB_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, p1 = G.p1, p2 = G.p2;
  G.cpuManual = true; G.cpuThink = 100000;
  const out = {};
  const resetAt = (dist) => {
    const r = f => {
      f.state='idle'; f.move=null; f.moveName=''; f.moveF=0; f.stunF=0;
      f.blockstunF=0; f.spCdF=0; f.dashCdF=0; f.buf=[]; f.chainCount=0;
      f.lastChainAt=-9999; f.canChain=false; f.anim=null; f.finisher=false;
      f.vy=0; f.airMove=null; f.airMoveHitDone=false; f.air=false;
      f.downF=0; f.landF=0; f.prejumpF=0; f.hurtT=0;
      f.input={up:false,down:false,left:false,right:false};
    };
    r(p1); r(p2);
    p1.x=400; p2.x=400+dist; p1.facing=1; p2.facing=-1;
    p1.feetY=p1.groundY; p2.feetY=p2.groundY;
    p1.hp=p1.maxHp; p2.hp=p2.maxHp;
  };
  const waitIdle = async () => { for (let i=0;i<200;i++){ if (p1.state==='idle') return true; await sleep(10); } return p1.state==='idle'; };
  // Poll for the down state and read downF at once — it counts down
  // 1f per update, so a soft KD reads ~40 and a hard KD ~52.
  const grabAt = async (dist) => {
    resetAt(dist);
    const hpBefore = p2.hp;
    p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
    let downF=null;
    for (let i=0;i<200;i++){
      if (p2.state==='down') { downF=p2.downF; break; }
      await sleep(2);
    }
    await sleep(400);
    return { dist, move: p1.moveName, hpLost: hpBefore - p2.hp,
             down: p2.state==='down', downF };
  };
  out.near = await grabAt(190);
  await waitIdle();
  out.far = await grabAt(220);
  await waitIdle();
  // Control: the normal throw (hard KD) read the same way.
  resetAt(60);
  const hpT = p2.hp;
  p1.tryThrow();
  let downFT=null;
  for (let i=0;i<200;i++){
    if (p2.state==='down') { downFT=p2.downF; break; }
    await sleep(2);
  }
  await sleep(400);
  out.throwCtl = { hpLost: hpT - p2.hp, down: p2.state==='down', downF: downFT };
  await waitIdle();
  return out;
}"""


def section_grab(pg):
    print("\n== E4. S3 Long Drag range + soft KD ==")
    r = pg.evaluate(GRAB_JS)
    check("S3 Long Drag connects at ~190px (the chain's reach, not arm's length)",
          r["near"]["move"] == "slam" and r["near"]["hpLost"] == 9 and r["near"]["down"], r["near"])
    check("S3 Long Drag whiffs past ~210px (220px: no damage, foe stays up)",
          r["far"]["hpLost"] == 0 and not r["far"]["down"], r["far"])
    check("S3 knockdown is SOFT (downF ~40, not hard ~52)",
          r["near"]["downF"] is not None and 30 <= r["near"]["downF"] <= 44, r["near"])
    check("control: the normal throw is HARD (downF ~52) read the same way",
          r["throwCtl"]["downF"] is not None and 45 <= r["throwCtl"]["downF"] <= 54, r["throwCtl"])
    shot(pg, "e4-kenji-long-drag")


# ---------------------------------------------------------------- E3b: B-finisher HP (all strikes)
# Every B-string finisher is a chain strike (no kinds arrays), so there
# is no throw to prove and no tech/whiff case: the proof is the atlas
# HP. Each finisher exercises the v0.7.9 finisher-strike step-in —
# pushback puts the foe past the 174px finisher reach by the last hit,
# so the full atlas total only lands if the step-in works. Trigger: jab
# from dist 30 (the 56px body separation + the jab's 22px push put the
# finisher start at dist 78 — the real in-play distance).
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


def section_moves(pg):
    print("\n== E. every bible move runs ==")
    freeze_reset(pg)
    # A1/A2 first, via the real keyboard walk (see run_chain).
    a1 = run_chain(pg, "tryPunch")
    a2 = run_chain(pg, "tryKick")
    r = pg.evaluate(MOVES_JS)
    r["a1"] = a1
    r["a2"] = a2
    # A1: 4+5+6+7 dmg x0.90 -> 4+5+5+6 = 20 HP, all strikes, no knockdown.
    check("A1 Long Line chain plays (4 hits, 20 HP: 4+5+5+6)", r["a1"]["anim"] == "simple_combo_1_kenji_long_line" and r["a1"]["hits"] == 4 and r["a1"]["hpLost"] == 20 and r["a1"]["p2state"] != "down", r["a1"])
    # A2: 0+6+7+10 dmg x0.90 -> 0+5+6+9 = 20 HP, kick4 NO knockdown.
    check("A2 Wrap and Pull chain plays (4 hits, 20 HP, NO knockdown on kick4)", r["a2"]["anim"] == "simple_combo_2_kenji_wrap_pull" and r["a2"]["hits"] == 4 and r["a2"]["hpLost"] == 20 and r["a2"]["p2state"] != "down", r["a2"])
    check("A3 Low Sweep plays (frame 0), 8 HP, foe down", r["a3"]["move"] == "sweep" and r["a3"]["anim"] == "simple_combo_3_kenji_low_sweep" and r["a3state"] == "down" and (r["a3"]["p2max"] - r["a3hp"]) == 8, (r["a3"], r["a3hp"], r["a3state"]))
    check("A4 Figure Eight step kick plays (frame 1, slash from the circle), 7 HP, no knockdown", r["a4"]["move"] == "stepKick" and r["a4"]["anim"] == "simple_combo_4_kenji_figure_eight" and (r["a4"]["p2max"] - r["a4hp"]) == 7, (r["a4"], r["a4hp"]))
    check("crouch attack plays (S4 dip frame), 8 HP", r["crouch"]["move"] == "crouchPunch" and r["crouch"]["anim"] == "special_4_kenji_rising_dart" and (r["crouch"]["p2max"] - r["crouchHp"]) == 8, (r["crouch"], r["crouchHp"]))
    check("overhead plays (high thrust frame), 8 HP", r["overhead"]["move"] == "overhead" and r["overhead"]["anim"] == "simple_combo_1_kenji_long_line" and (r["overhead"]["p2max"] - r["overheadHp"]) == 8, (r["overhead"], r["overheadHp"]))
    check("S4 Rising Dart plays (uppercut slot, DP anim), hits grounded foe for 11 HP", r["s4"]["move"] == "uppercut" and r["s4"]["anim"] == "special_4_kenji_rising_dart" and r["s4"]["hpLost"] == 11, r["s4"])
    check("S4 Rising Dart hits a JUMPING opponent (anti-air — the DP strike, not a grab)", r["s4aa"]["move"] == "uppercut" and r["s4aa"]["p2wasAir"] and r["s4aa"]["hpLost"] == 11, r["s4aa"])
    check("S3 Long Drag grab plays (slam slot, command grab), hits for 9 HP, foe down", r["s3"]["move"] == "slam" and r["s3"]["anim"] == "special_3_kenji_long_drag" and r["s3"]["hpLost"] == 9 and r["s3"]["p2state"] == "down", r["s3"])
    check("S1 Nine Sections rush light plays (blastLight slot), rushes forward, hits for 11 HP", r["s1light"]["move"] == "blastLight" and r["s1light"]["anim"] == "special_1_kenji_nine_sections" and r["s1light"]["hpLost"] == 11 and r["s1light"]["advanced"] > 0, r["s1light"])
    check("S1 Nine Sections rush heavy plays (blastHeavy slot), rushes forward, hits for 13 HP", r["s1heavy"]["move"] == "blastHeavy" and r["s1heavy"]["anim"] == "special_1_kenji_nine_sections" and r["s1heavy"]["hpLost"] == 13 and r["s1heavy"]["advanced"] > 0, r["s1heavy"])
    check("throw plays (S3 long-drag reach as the grab pose), 7 HP, foe down", r["throwM"]["move"] == "throw" and r["throwM"]["anim"] == "special_3_kenji_long_drag" and r["throwM"]["hpLost"] == 7 and r["throwM"]["p2state"] == "down", r["throwM"])
    check("air kick works (jump-in, downward dart at the apex, 8 HP, no cross-up)",
          r["airkick"]["airNow"] and r["airkick"]["airStarted"] and r["airkick"]["airMove"] == "airKick" and r["airkick"]["hpLost"] == 8, r["airkick"])
    for i, f in enumerate(r["finishers"]):
        check(f"B{i+1} finisher plays ({f['expect'].split('_')[-1]})",
              f["reeling"] and f["finisher"] and f["anim"] == f["expect"], f)
    # v0.7.9 — every B finisher is all strikes, so the full atlas total
    # only lands if the finisher-strike step-in works: pushback puts
    # the foe past the 174px finisher reach by the last hit. Expected
    # HP is computed from the atlas (JS Math.round semantics:
    # int(x+0.5)), x0.90. A strike can never knock down (the finisher
    # strike move has no knockdown), so no B finisher may put the foe
    # down.
    fin = pg.evaluate(FINISHERS_JS)
    bdata = pg.evaluate("() => { const a = window.KENJI_ATLAS.animations.filter(x => x.name.startsWith('special_combo')); return Object.fromEntries(a.map(x => [x.name, { damage: x.damage, kinds: x.kinds || null }])); }")
    jround = lambda x: int(x + 0.5)
    MUL = 0.90
    fin_names = {1: "special_combo_1_kenji_meteor_circle", 2: "special_combo_2_kenji_chain_exchange",
                 3: "special_combo_3_kenji_long_pull", 4: "special_combo_4_kenji_coat_turn"}

    def expected_strikes(name):
        dmg = bdata[name]["damage"]
        return sum(jround(dd * MUL) for dd in dmg if dd > 0)

    for c in fin:
        exp = expected_strikes(fin_names[c["n"]])
        check(f"B{c['n']} finisher lands the full atlas HP ({exp}, step-in works, no knockdown)",
              c["ok"] and c["started"] and c["anim"] == fin_names[c["n"]]
              and c["kinds"] is None
              and not c["downDuring"] and c["hpLost"] == exp, c)
    shot(pg, "e1-kenji-moves-done")


# ---------------------------------------------------------------- F: fight to KO
def section_ko(browser, pg):
    print("\n== F. fight to KO as Kenji ==")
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
    ok = start_kenji_fight(pg)
    check("second fight starts (phase fight)", ok, phase(pg))
    pg.evaluate("() => { const G = window.__FG; G.cpuManual = true; G.cpuThink = 100000; }")
    mash_until_round_end(pg)
    pg.wait_for_timeout(300)
    s = state(pg)
    check("round 1 won for real (p2 KO'd by Kenji chains)", s["p2"]["hp"] == 0 or s["wins"][0] == 1, (s["p2"]["hp"], s["wins"]))
    shot(pg, "f1-kenji-ko")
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
        img = Image.open(os.path.join(ROOT, "assets/kenji", s + ".png")).convert("RGBA")
        arr = np.array(img)
        # Only VISIBLE magenta counts: stray (255,0,255) pixels with
        # alpha 0-1 (fully transparent, generator residue) are invisible
        # on screen. alpha > 10 = would show.
        mag = int(((arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255) & (arr[:, :, 3] > 10)).sum())
        total_magenta += mag
    check("zero pure-magenta pixels in his 5 sheets", total_magenta == 0, total_magenta)
    # Idle cell = 04-movement-defense R1C4 (cols 0-3, row 0): sole on ground.
    img = Image.open(os.path.join(ROOT, "assets/kenji/04-movement-defense.png")).convert("RGBA")
    cell = img.crop((3 * 512, 0, 4 * 512, 512))
    arr = np.array(cell)
    mask = arr[:, :, 3] > 10
    band = mask[:, 100:412]
    rows = np.where(band.any(axis=1))[0]
    sole = int(rows.max()) if len(rows) else -1
    check("Kenji idle sole sits on the ground (y >= 470, atlas: 478)", sole >= 470, sole)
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
            section_parry(pg)
            section_grip(pg)
            section_grab(pg)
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
