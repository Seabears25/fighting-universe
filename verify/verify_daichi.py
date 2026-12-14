#!/usr/bin/env python3
"""verify_daichi.py — headless verification for FIGHTING UNIVERSE v0.7.8
(Daichi Ito joins as a REAL fighter — the seventh real fighter after
Ember, Kage, Mei-Lin, Renji, Akira and Yuki, following their proof runs
exactly, BROWSER ONLY — no APK).

Runs against file://~/workspace/fighting-game/index.html in Chromium via
Playwright. Same driving notes as verify_yuki.py: p1 is the keyboard
player, p2 (CPU) is frozen with window.__FG.cpuManual = true and held
inputs; menu navigation is real clicks on the VDom buttons; the game runs
a fixed 60 Hz step, so 1 update = 1 frame.

Daichi-specific driving notes (see MECHANICS.md §1.7):
- A2 hit 1 is the Yorikiri GRIP (kick1, dmg 0 — the v0.7.7 non-hit
  rule): it connects but deals no damage, no hitstun, no pushback, no
  comboCount, and does not drop the defender's chain — and the chain
  still continues to kick2, because the combo window opens at the end
  of the move exactly as after any hit (tryChainHit sets comboStep
  itself). The grip is probed in section E2 with the same assertions
  as verify_dmg0.py (open hit, vs block, chain continues), but with
  NO mutation — kick1 is REALLY dmg 0 in DAICHI_MOVES.
- A1/A2 are all strikes (no chain throws, unlike Yuki): the driver
  still walks p1 forward between hits on the real keyboard, because
  knockback pushes the foe out of range for the later hits.
- S4 Koshinage is the DP STRIKE (not a grab): the S4 anti-air check
  jumps p2 and asserts the DP hits while p2 is airborne.
- The blast pair is SPLIT: blastLight AND blastHeavy are both S1
  Oshidashi RUSH strikes (light 12f/-8, heavy 14f/-10, chip, soft KD)
  — NOT projectiles, NOT grabs.
- B-string finishers: B1 is all strikes (kinds null), B2 hits 3-4,
  B3 hit 2, B4 hit 2 are REAL kind-'throw' grabs (v0.7.6). B2's hit-2
  strike hitstun is tuned 20f -> 10f and B4's hit-1 strike hitstun
  20f -> 10f in the atlas, so each stun ends inside the following
  throw frame (the Yuki-B2 pattern). The B2 tech press is RANGE-GATED
  (press throw only while a throw frame is showing and the foe is
  within 120px, defender idle) — a blind mash cannot tech B2's
  second throw: after teching the first throw the defender's press
  starts a 28f throw that locks them out, and the second throw
  frame's step-in (~13f after the tech, counting the +80px tech
  push-apart) lands after that press's 8f tech window expires.

Checks:
  A. load bar — 104 assets (100 sheets + 4 stages), 104/104 done, 0 failed,
     menu opens.
  B. roster — 42 cards, 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji,
     Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae), 22 SPRITE COMING, Daichi's card says REAL
     SPRITES.
  C. data — DAICHI_MOVES frame data (jab1 6f +2/-2, jab3 7f +2/-2,
     jab4 strike dmg 8 NOT a throw, kick1 dmg 0, kick4 strike dmg 10
     hard KD, sweep low hard KD -12 on block, overhead 20f reactable,
     S4 Koshinage DP AA invuln 1-10f -20 on block, cyclone kind
     'parry', slam S3 Uwatenage kind 'throw' reach 85, blastLight S1
     rush reach 130 -8 block, blastHeavy S1 rush reach 135 -10 block
     blockstun 19 — NO projectile anywhere in his table), stats
     (HP 120, walk 140, dmg x1.15, no air dash, no crossup), atlas
     68 frames / 20 animations all present, frame-fit margins >= 10px
     on every cell. B-string finishers carry per-frame kinds (B1
     none, B2 hits 3-4, B3 hit 2, B4 hit 2 are 'throw'), B2 hit-2
     and B4 hit-1 strike hitstun tuned 20f -> 10f, and NO other
     fighter's atlas carries kinds (their finishers stay strikes).
  D. fight start — VS CPU as Daichi, real sprite, all 20 atlas
     animations built with non-null textures.
  E. every move runs — A1 Tsuppari chain (4 hits, 27 HP), A2 Yorikiri
     chain (4 hits, 27 HP, foe down on the hard-KD kick4), A3 sweep,
     A4 step kick, S4 Koshinage (uppercut slot, AA anim, hits a
     JUMPING opponent), S1 Oshidashi rush light (blastLight slot,
     rushes forward, hits), S1 Oshidashi rush heavy (blastHeavy slot,
     rushes forward, hits), S3 Uwatenage grab (slam slot, command
     grab, hits), S2 Hatakikomi parry (catches a high strike:
     attacker stunned, no damage), B1-B4 finishers in order,
     crouch attack, overhead, throw. Each asserted on the real
     moveName / atlas animation name and the HP effect.
     E2: the A2 grip (kick1 dmg 0) is a non-hit — HP unchanged, no
     stun, no pushback, comboCount 0, defender's chain kept, no chip
     or blockstun vs block — and the chain continues to kick2 for
     real damage (same assertions as verify_dmg0.py, no mutation).
     v0.7.6: each B-string finisher throw is proven a REAL grab —
     in-range success (foe down on a throw frame, strikes + throw HP),
     B2 tech (press inside the 8f window: no knockdown, strikes-only
     HP, tech push-apart), B1 whiff (out of range: no damage, no
     knockdown). Expected HP is computed from the atlas, not hardcoded.
  F. full fight to KO as Daichi (round 1 mashed for real, round 2
     scripted), REMATCH panel, zero console/page errors, zero failed
     requests.
  G. pixels — zero pure-magenta pixels in his 5 sheets, idle sole on
     the ground (04 R1C4).

  KNOWN ANOMALY (Dec 5 2026, blocks the v0.7.8 join): B1 Tachiai's
  4th strike whiffs. B1 is all strikes (atlas [8, 6, 10, 12]) and a
  finisher strike pushes the foe 45px; from the finisher start the
  pushes put the foe at 123, 168, 213px, but a finisher strike only
  reaches 140 + 34 = 174px, so hit 4 whiffs and B1 deals 28 HP, not
  the atlas-computed 42. No atlas-side fix exists (pushback and reach
  are engine constants). The check below asserts the honest 42 and
  FAILS on it (28 observed) — the failure IS the anomaly, not a
  weakened test. See MECHANICS.md §1.7.

Usage: python3 verify/verify_daichi.py [--headed]
Screenshots land in verify/shots_daichi/.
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
SHOTS = os.path.join(HERE, "shots_daichi")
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
      daichi: [...document.querySelectorAll('.fcard')].map(c => c.textContent).find(t => t.includes('DAICHI')) || '',
    })""")
    check("42 fighter cards on select screen", menu["cards"] == 42, menu["cards"])
    check("6 faction blocks", menu["factions"] == 6, menu["factions"])
    check("exactly 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae, Eun, Dong-hyuk, Rei, Kazuo, Mika, Takeshi)", menu["real"] == 20, menu["real"])
    check("22 SPRITE COMING stand-ins", menu["coming"] == 22, menu["coming"])
    check("Daichi's card says REAL SPRITES", "REAL SPRITES" in menu["daichi"], menu["daichi"][:120])
    shot(pg, "b1-select-daichi-real")


# ---------------------------------------------------------------- C: data
def section_data(pg):
    print("\n== C. Daichi move data ==")
    d = pg.evaluate("""() => {
      const M = window.FG_MOVES['daichi'];
      const S = window.FG_STATS_FOR('daichi');
      const kinds = [...new Set(Object.values(M).map(m => m.kind))];
      const atlas = window.DAICHI_ATLAS;
      const margins = atlas.frames.map(f => {
        const [x, y, w, h] = f.trimmed_in_cell || [0, 0, 512, 512];
        return Math.min(x, y, 512 - (x + w), 512 - (y + h));
      });
      const adv = window.FG_ADV;
      // v0.7.6 — per-frame kind on the B-string finishers: a frame whose
      // kinds entry is 'throw' resolves as a real grab. Every other
      // fighter's atlas must carry NO kinds entry (their finishers stay
      // strikes, exactly as before). Yuki's B-kinds are asserted
      // unchanged below as a guard.
      const bAnims = atlas.animations.filter(a => a.name.startsWith('special_combo'));
      const bKinds = Object.fromEntries(bAnims.map(a => [a.name, a.kinds || null]));
      const bHitstun = Object.fromEntries(bAnims.map(a => [a.name, a.hitstun || null]));
      const otherKinds = ['EMBER_ATLAS', 'KAGE_ATLAS', 'MEILIN_ATLAS', 'RENJI_ATLAS', 'AKIRA_ATLAS']
        .map(k => [k, (window[k].animations || []).filter(a => a.kinds).map(a => a.name)]);
      const yukiKinds = Object.fromEntries(
        window.YUKI_ATLAS.animations.filter(a => a.name.startsWith('special_combo'))
          .map(a => [a.name, a.kinds || null]));
      return {
        jab1: M.jab1, jab3: M.jab3, jab4: M.jab4, kick1: M.kick1, kick4: M.kick4,
        sweep: M.sweep, uppercut: M.uppercut, cyclone: M.cyclone,
        slam: M.slam, blastLight: M.blastLight, blastHeavy: M.blastHeavy,
        overhead: M.overhead, throwM: M.throw, airKick: M.airKick, stats: S, kinds,
        frames: atlas.frames.length, anims: atlas.animations.map(a => a.name),
        minMargin: Math.min(...margins),
        advJab1Hit: adv(M.jab1, true), advJab1Block: adv(M.jab1, false),
        advJab3Hit: adv(M.jab3, true), advJab3Block: adv(M.jab3, false),
        advSweepBlock: adv(M.sweep, false), advUppercutBlock: adv(M.uppercut, false),
        advBlastLightBlock: adv(M.blastLight, false), advBlastHeavyBlock: adv(M.blastHeavy, false),
        bKinds, bHitstun, otherKinds, yukiKinds,
        bDamage: Object.fromEntries(bAnims.map(a => [a.name, a.damage])),
        aDamage: Object.fromEntries(atlas.animations.filter(a => a.name.startsWith('simple_combo')).map(a => [a.name, a.damage])),
        idleTrim: atlas.frames.find(f => f.name === '04-movement-defense-1-4').trimmed_in_cell,
        walkTrim: atlas.frames.find(f => f.name === '05-walk-1-1').trimmed_in_cell,
      };
    }""")
    check("jab1 is 6f startup, +2 hit / -2 block (tsuppari)", d["jab1"]["startup"] == 6 and d["advJab1Hit"] == 2 and d["advJab1Block"] == -2, (d["jab1"], d["advJab1Hit"], d["advJab1Block"]))
    check("jab3 is 7f startup, +2 hit / -2 block", d["jab3"]["startup"] == 7 and d["advJab3Hit"] == 2 and d["advJab3Block"] == -2, (d["jab3"], d["advJab3Hit"], d["advJab3Block"]))
    check("jab4 (oshidashi double-palm) is a STRIKE, dmg 8, NOT a throw", d["jab4"]["kind"] != "throw" and d["jab4"]["dmg"] == 8, d["jab4"])
    check("kick1 (Yorikiri grip) is dmg 0 — the v0.7.7 non-hit", d["kick1"]["dmg"] == 0, d["kick1"])
    check("kick4 (standing over the fallen foe) is a STRIKE, dmg 10, hard KD", d["kick4"]["kind"] != "throw" and d["kick4"]["dmg"] == 10 and d["kick4"]["knockdown"] == "hard", d["kick4"])
    check("sweep is low, hard knockdown, -12 on block", d["sweep"]["height"] == "low" and d["sweep"]["knockdown"] == "hard" and d["advSweepBlock"] == -12, (d["sweep"], d["advSweepBlock"]))
    check("overhead (double-palm) is 20f, reactable, high", d["overhead"]["startup"] == 20 and d["overhead"]["height"] == "high", d["overhead"])
    check("uppercut (S4 Koshinage DP strike) is AA-invulnerable 1-10f, -20 on block", d["uppercut"]["antiAir"] and d["uppercut"]["invuln"] == {"vs": "air", "from": 0, "to": 9} and d["advUppercutBlock"] == -20, (d["uppercut"], d["advUppercutBlock"]))
    check("cyclone slot (S2 Hatakikomi) is kind 'parry', 12f window", d["cyclone"]["kind"] == "parry" and d["cyclone"]["active"] == 12, d["cyclone"])
    check("slam slot (S3 Uwatenage) is a command grab, kind 'throw', reach 85", d["slam"]["kind"] == "throw" and d["slam"]["reach"] == 85 and d["slam"]["unblockable"] is True, d["slam"])
    check("blastLight (S1 Oshidashi rush light) is a rush strike, reach 130, -8 on block", d["blastLight"]["kind"] == "special" and d["blastLight"]["rush"] is True and d["blastLight"]["reach"] == 130 and d["advBlastLightBlock"] == -8, d["blastLight"])
    check("blastHeavy (S1 Oshidashi rush heavy) is a rush strike, reach 135, -10 on block, blockstun 19", d["blastHeavy"]["kind"] == "special" and d["blastHeavy"]["rush"] is True and d["blastHeavy"]["reach"] == 135 and d["advBlastHeavyBlock"] == -10 and d["blastHeavy"]["blockstun"] == 19, (d["blastHeavy"], d["advBlastHeavyBlock"]))
    check("NO projectile kind anywhere in his move table", "projectile" not in d["kinds"], d["kinds"])
    check("chip on blocked specials (Koshinage DP, Oshidashi rushes)", d["blastLight"]["chip"] is True and d["blastHeavy"]["chip"] is True and d["uppercut"]["chip"] is True, None)
    check("stats: HP 120, walk 140, dmg x1.15, no air dash, no crossup", d["stats"] == {"hp": 120, "walk": 140, "jumpV": -660, "dmgMul": 1.15, "airDash": False, "crossup": False}, d["stats"])
    check("atlas: 68 frames", d["frames"] == 68, d["frames"])
    check("atlas: 20 animations", len(d["anims"]) == 20, d["anims"])
    check("frame-fit margins >= 10px on every cell", d["minMargin"] >= 10, d["minMargin"])
    check("walk frame 1 IS the idle cell (trimmed boxes identical)", d["walkTrim"] == d["idleTrim"], (d["walkTrim"], d["idleTrim"]))
    check("B-string finishers carry per-frame kinds (B1 none, B2 hits 3-4, B3 hit 2, B4 hit 2 are throws)",
          d["bKinds"] == {"special_combo_1_daichi_tachiai": None,
                          "special_combo_2_daichi_shitatenage": ["", "", "throw", "throw"],
                          "special_combo_3_daichi_sukuinage": ["", "throw", "", ""],
                          "special_combo_4_daichi_kubinage": ["", "throw", "", ""]}, d["bKinds"])
    check("B2 hit-2 strike hitstun tuned 20f -> 10f and B4 hit-1 strike hitstun tuned 20f -> 10f (Yuki-B2 pattern)",
          d["bHitstun"] == {"special_combo_1_daichi_tachiai": None,
                            "special_combo_2_daichi_shitatenage": [None, 10, None, None],
                            "special_combo_3_daichi_sukuinage": None,
                            "special_combo_4_daichi_kubinage": [10, None, None, None]}, d["bHitstun"])
    check("B damage arrays match the bible (A1 [4,5,6,8], A2 [0,6,7,10], B1 [8,6,10,12], B2 [0,12,14,14], B3 [0,14,10,12], B4 [7,14,10,8])",
          d["bDamage"] == {"special_combo_1_daichi_tachiai": [8, 6, 10, 12],
                           "special_combo_2_daichi_shitatenage": [0, 12, 14, 14],
                           "special_combo_3_daichi_sukuinage": [0, 14, 10, 12],
                           "special_combo_4_daichi_kubinage": [7, 14, 10, 8]}
          and d["aDamage"] == {"simple_combo_1_daichi_tsuppari": [4, 5, 6, 8],
                               "simple_combo_2_daichi_yorikiri": [0, 6, 7, 10],
                               "simple_combo_3_daichi_uwatenage": [6, 7, 14, 9],
                               "simple_combo_4_daichi_kekaeshi": [6, 6, 8, 10]}, (d["bDamage"], d["aDamage"]))
    check("no other fighter's atlas carries kinds (their finishers stay strikes)",
          all(len(names) == 0 for _, names in d["otherKinds"]), d["otherKinds"])
    check("Yuki's B-kinds unchanged (guard against a shared-atlas edit)",
          d["yukiKinds"] == {"special_combo_1_yuki_tenkan_flow": ["", "throw", "throw", "throw"],
                             "special_combo_2_yuki_shihonage": ["", "", "", "throw"],
                             "special_combo_3_yuki_tokushu_hook": ["", "", "throw", "throw"],
                             "special_combo_4_yuki_hanmi_turn": ["", "", "throw", ""]}, d["yukiKinds"])


# ---------------------------------------------------------------- D: fight start
def start_daichi_fight(pg):
    """From the fighter-select screen (already on step 1), pick Daichi
    and start a VS CPU fight. The card index is found from the DOM,
    not hardcoded (the probe found nth=11, but the roster order is
    the source of truth). Returns True when phase == 'fight'."""
    idx = pg.evaluate("() => [...document.querySelectorAll('.fcard')].findIndex(c => c.textContent.includes('DAICHI'))")
    pg.click(f".fcard >> nth={idx}")
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(400)
    pg.click("text=/FIGHT ON/")
    return wait_phase(pg, "fight", timeout=10000)


def section_fight_start(pg):
    print("\n== D. fight start as Daichi ==")
    ok = start_daichi_fight(pg)
    check("fight starts (phase fight)", ok, phase(pg))
    pg.wait_for_timeout(300)
    st = pg.evaluate("""() => {
      const G = window.__FG, p1 = G.p1;
      const anims = Object.keys(p1.anims || {});
      const texOk = anims.every(n => p1.anims[n].frames.every(fr => fr.tex));
      return { p1: p1.def.key, sprite: p1.def.sprite, anims: anims.length,
               texOk, idleTex: !!(p1.anims.idle && p1.anims.idle.frames[0] && p1.anims.idle.frames[0].tex) };
    }""")
    check("p1 is daichi, sprite real", st["p1"] == "daichi" and st["sprite"] == "real", st)
    check("all 20 atlas animations built", st["anims"] == 20, st["anims"])
    check("every animation frame has a loaded texture", st["texOk"] and st["idleTex"], st)
    shot(pg, "d1-daichi-fight-idle")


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

  // A3 — sweep (down + kick): uses simple_combo_4 frame 0 (kekaeshi).
  reset(); p1.input.down=true; p1.tryKick(); p1.input.down=false;
  await sleep(60); out.a3 = { ...snap(), anim: p1.anim && p1.anim.name };
  await sleep(700); out.a3hp = p2.hp; out.a3state = p2.state; await waitIdle();

  // A4 — step kick (toward + kick): uses special_combo_1 frame 0 (tachiai charge).
  reset(); p1.input.right=true; p1.tryKick(); p1.input.right=false;
  await sleep(60); out.a4 = { ...snap() };
  await sleep(700); out.a4hp = p2.hp; await waitIdle();

  // Crouch attack (down + punch) and overhead (toward + punch, double-palm).
  reset(); p1.input.down=true; p1.tryPunch(); p1.input.down=false;
  await sleep(60); out.crouch = { ...snap() };
  await sleep(700); out.crouchHp = p2.hp; await waitIdle();
  reset(); p1.input.right=true; p1.tryPunch(); p1.input.right=false;
  await sleep(60); out.overhead = { ...snap() };
  await sleep(700); out.overheadHp = p2.hp; await waitIdle();

  // S4 — Koshinage (L alone, uppercut slot): the DP STRIKE. First check
  // it hits a GROUNDED foe (snapshot at 250ms: first active frame is
  // frame 7, ~117ms), then the anti-air check below vs a jumper.
  reset(); const hpS4 = p2.hp; p1.trySpecial(p2);
  await sleep(250); out.s4 = { ...snap(), hpLost: hpS4 - p2.hp };
  await sleep(900); await waitIdle();

  // S4 anti-air — p2 jumps; p1 DPs once p2 is airborne (4f prejump,
  // then vy -660, gravity 1500: ~0.88s total air time). The DP's active
  // frames (7-9, ~117-150ms after the press) must catch p2 mid-air.
  // tryThrowHit cannot hit airborne foes, so a hit here proves the DP
  // is the strike the bible's translation requires.
  reset(); const hpS4aa = p2.hp; p2.tryJump();
  let air=false;
  for (let i=0;i<120;i++){ if (p2.air) { air=true; break; } await sleep(3); }
  p1.trySpecial(p2);
  await sleep(250); out.s4aa = { ...snap(), hpLost: hpS4aa - p2.hp, p2wasAir: air };
  await sleep(900); await waitIdle();

  // S3 — Uwatenage grab (down + L, slam slot): command grab.
  // p2 must be inside the grab's 85 reach: reset() leaves distance 60.
  reset(); p2.x=460; const hpS3 = p2.hp; p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
  await sleep(350); out.s3 = { ...snap(), hpLost: hpS3 - p2.hp };
  await sleep(900); await waitIdle();

  // S1 light — advancing tachiai charge into oshidashi (toward + L,
  // blastLight slot): RUSH strike, not a projectile.
  reset(); const hpS1 = p2.hp, xS1 = p1.x; p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(250); out.s1light = { ...snap(), hpLost: hpS1 - p2.hp, advanced: Math.round(p1.x) - Math.round(xS1) };
  await sleep(900); await waitIdle();

  // S1 heavy — Oshidashi rush heavy (down + toward + L, blastHeavy
  // slot): the same S1 rush, slower, harder, more recovery.
  reset(); const hpS1h = p2.hp, xS1h = p1.x; p1.input.down=true; p1.input.right=true; p1.trySpecial(p2); p1.input.down=false; p1.input.right=false;
  await sleep(250); out.s1heavy = { ...snap(), hpLost: hpS1h - p2.hp, advanced: Math.round(p1.x) - Math.round(xS1h) };
  await sleep(900); await waitIdle();

  // Throw (J+K) — uses the S1 open-hands reach as the grab pose.
  reset(); p1.x=400; p2.x=460; p1.tryThrow();
  await sleep(250); out.throwM = { ...snap(), hpLost: p2.maxHp - p2.hp };
  await sleep(900); await waitIdle();

  // S2 — Hatakikomi parry (away + L): p2 punches into the active window.
  reset(); p1.x=400; p2.x=460;
  p1.input.left=true; p1.trySpecial(p2); p1.input.left=false;
  // wait until the parry is inside its active window [8, 20)
  let ok=false;
  for (let i=0;i<120;i++){ if (p1.moveF>=10 && p1.moveF<18){ ok=true; break; } await sleep(3); }
  const p1hpBefore = p1.hp, p2hpBefore = p2.hp;
  p2.tryPunch();
  await sleep(400);
  out.s2 = { inWindow: ok, p1move: p1.moveName, p1state: p1.state,
             p2state: p2.state, p2stunF: p2.stunF,
             p1hpLost: p1hpBefore - p1.hp, p2hpLost: p2hpBefore - p2.hp };
  await waitIdle();

  // B1-B4 — finishers: make p2 reel with a jab, then L, four times.
  // Frame-based, NOT wall-clock: the finisher window opens when p1's
  // jab ends (idle, ~13f) and closes when p2's 12f hitstun ends — about
  // 4 game frames. Poll the STATES.
  out.finishers = [];
  const finNames = ['special_combo_1_daichi_tachiai','special_combo_2_daichi_shitatenage','special_combo_3_daichi_sukuinage','special_combo_4_daichi_kubinage'];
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
    held D (~170ms, ~24px at 140px/s): knockback pushes the foe 22px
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


# ---------------------------------------------------------------- E2: the A2 grip (v0.7.7)
# Same assertions as verify_dmg0.py, but NO mutation: kick1 is REALLY
# dmg 0 in DAICHI_MOVES. A. the grip connects and does nothing (HP,
# stun, pushback, comboCount, defender's chain all unchanged). A2. vs
# a blocking foe: no chip, no blockstun. B. the chain continues past
# the zero-damage link to kick2 for real damage.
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
    print("\n== E2. the A2 grip (kick1 dmg 0 is a non-hit) ==")
    # --- A. grip does nothing ---
    info = grip_reset(pg, p2_chain=True)
    check("kick1 has real dmg 0 in DAICHI_MOVES (no mutation needed)", info["kick1dmg"] == 0, info)
    s0 = grip_snap(pg)
    pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryKick(); return true; }")
    pg.wait_for_timeout(500)
    grip_wait_idle(pg)
    s1 = grip_snap(pg)
    check("grip leaves foe HP unchanged", s1["p2"]["hp"] == s0["p2"]["hp"], (s0["p2"]["hp"], s1["p2"]["hp"]))
    check("grip applies no hitstun (foe stays idle)", s1["p2"]["state"] == "idle" and s1["p2"]["stunF"] == 0, (s1["p2"]["state"], s1["p2"]["stunF"]))
    check("grip applies no pushback (foe x unchanged)", s1["p2"]["x"] == s0["p2"]["x"], (s0["p2"]["x"], s1["p2"]["x"]))
    check("grip does not increment attacker comboCount", s1["p1"]["comboCount"] == 0, s1["p1"]["comboCount"])
    check("grip does not drop defender's chain (count/step/kind/window/queue kept)",
          s1["p2"]["comboCount"] == 2 and s1["p2"]["comboStep"] == 2 and
          s1["p2"]["comboKind"] == "punch" and s1["p2"]["win"] and s1["p2"]["queue"] == 1,
          (s1["p2"]["comboCount"], s1["p2"]["comboStep"], s1["p2"]["comboKind"], s1["p2"]["win"], s1["p2"]["queue"]))

    # --- A2. grip vs a blocking foe: no blockstun, no chip ---
    grip_reset(pg, p2_block=True)
    s0 = grip_snap(pg)
    pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryKick(); return true; }")
    pg.wait_for_timeout(500)
    grip_wait_idle(pg)
    s1 = grip_snap(pg)
    check("grip vs block leaves HP unchanged (no chip)", s1["p2"]["hp"] == s0["p2"]["hp"], (s0["p2"]["hp"], s1["p2"]["hp"]))
    check("grip vs block applies no blockstun (foe stays in guard stance, blockstunF 0)", s1["p2"]["state"] in ("idle", "block") and s1["p2"]["blockstunF"] == 0, (s1["p2"]["state"], s1["p2"]["blockstunF"]))

    # --- B. chain continues past the zero-damage link ---
    grip_reset(pg)
    pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryKick(); return true; }")
    # wait for kick1 to end and the 300ms window to open, then chain kick2
    ok = False
    t1 = time.time()
    while time.time() - t1 < 2.0:
        s = grip_snap(pg)
        if s["p1"]["state"] == "idle" and s["p1"]["win"]:
            ok = True
            break
        pg.wait_for_timeout(5)
    check("combo window opens after the grip link", ok, grip_snap(pg)["p1"])
    hp_before_kick2 = grip_snap(pg)["p2"]["hp"]
    pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryKick(); return true; }")
    pg.wait_for_timeout(500)
    grip_wait_idle(pg)
    s2 = grip_snap(pg)
    check("chain continues: second press plays kick2", s2["p1"]["move"] == "kick2" or s2["p1"]["comboStep"] >= 2, (s2["p1"]["move"], s2["p1"]["comboStep"]))
    check("kick2 after the grip deals real damage (6 x1.15 = 7 HP)", s2["p2"]["hp"] == hp_before_kick2 - 7, (hp_before_kick2, s2["p2"]["hp"]))
    check("kick2 after the grip increments comboCount to 1", s2["p1"]["comboCount"] == 1, s2["p1"]["comboCount"])


# ---------------------------------------------------------------- E3: B-finisher grabs (v0.7.6)
# Proves each B-string finisher throw is a REAL grab through the honest
# tryThrowHit path: in-range success deals throw damage + knockdown (the
# foe goes 'down' on a throw frame — finisher strikes can never knock
# down, so 'down' during a finisher proves the throw); out-of-range
# whiffs with no damage; a throw press inside the 8f window techs it.
# Trigger: jab from dist 30 (the 56px body separation + the jab's 22px
# push put the finisher start at dist 78 — the real in-play distance).
FINISHERS_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, p1 = G.p1, p2 = G.p2;
  G.cpuManual = true; G.cpuThink = 100000;
  const runCase = async (n, mode) => {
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
    if (!reeling) return { n, mode, ok: false, why: 'no reeling window', p1state: p1.state, p2state: p2.state };
    if (mode === 'whiff') p2.x = 900;  // teleport far AFTER the jab lands, BEFORE pressing L
    const hpAfterJab = p2.hp;
    p1.spCdF = 0;
    const started = p1.trySpecial(p2);
    const anim = p1.anim && p1.anim.name;
    const kinds = p1.anim && p1.anim.kinds;  // the BUILT anim: proves buildAnims passes kinds through
    // TECH: press throw only while a throw frame is showing and the foe
    // is within 120px (defender idle). A blind mash cannot tech B2's
    // second throw: after teching the first throw the defender's press
    // starts a 28f throw that locks them out, and the second throw
    // frame's step-in (~13f after the tech, counting the +80px tech
    // push-apart) lands after that press's 8f tech window expires. A
    // range-gated press refreshes the window at the moment each throw
    // frame closes in — the same press a real player makes when they
    // see the grab coming. (Proven in probe_daichi_fin.py: blind mash
    // 2ms and 50ms both tech only the first throw, 30 HP + down on
    // frame 3; range-gated at 120px techs both, 14 HP, no down.)
    // The 120px gate (not 100px): the throw step is 7.17px/tick, so
    // the distance jumps from 101 to 94 in one tick — the same tick
    // the grab attempt connects — and a 100px gate never fires before
    // the attempt. At 120px the press lands 2-4 ticks before the
    // attempt, inside the 8f window with the defender's throw still
    // in startup (not its active frames, where 'strike wins' would
    // reject the grab instead of teching it).
    let mash = null;
    if (mode === 'tech') {
      mash = setInterval(() => {
        const idx = p1.animIdx;
        if ((kinds || [])[idx] === 'throw' && Math.abs(p2.x - p1.x) <= 120 && p2.state === 'idle') p2.tryThrow();
      }, 2);
    }
    // v0.7.13: the finisher's evidence comes from the FIGHT LOG, not
    // from a 2ms poll — the same poll that missed Yuki's B4 throw
    // frame and B2 tech push-apart. The log records the throw connect
    // with its finisher frame index, each tech with positions
    // before/after, and the knockdown. This loop only WAITS for the
    // finisher to end (a long window — no short-lived moment to miss);
    // all evidence is read from the log afterwards.
    const logStart = G.fightLog.length;
    for (let i = 0; i < 1500; i++) {
      if (!p1.finisher && p1.state === 'idle') break;
      await sleep(2);
    }
    if (mash) clearInterval(mash);
    p2.input.throw = false;
    const log = G.fightLog.slice(logStart);
    const throwHits = log.filter(e => e.type === 'throw' && e.attAnim === anim);
    const techEvts = log.filter(e => e.type === 'tech');
    const whiffs = log.filter(e => e.type === 'whiff' && e.anim === anim);
    return { n, mode, ok: true, started, anim, kinds,
             hpLost: hpAfterJab - p2.hp,
             downDuring: log.some(e => e.type === 'knockdown'),
             downIdx: throwHits.length ? throwHits[0].attIdx : null,
             techHappened: techEvts.length > 0,
             techCount: techEvts.length,
             techJump: techEvts.length ? techEvts[0].distAfter - techEvts[0].distBefore : 0,
             logWhiffs: whiffs.length };
  };
  const out = [];
  for (const n of [1, 2, 3, 4]) out.push(await runCase(n, 'success'));
  out.push(await runCase(2, 'tech'));
  out.push(await runCase(1, 'whiff'));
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
    # A1: 4+5+6+8 dmg x1.15 -> 5+6+7+9 = 27 HP, all strikes, no knockdown.
    check("A1 Tsuppari chain plays (4 hits, 27 HP: 5+6+7+9)", r["a1"]["anim"] == "simple_combo_1_daichi_tsuppari" and r["a1"]["hits"] == 4 and r["a1"]["hpLost"] == 27 and r["a1"]["p2state"] != "down", r["a1"])
    # A2: 0+6+7+10 dmg x1.15 -> 0+7+8+12 = 27 HP, kick4 hard KD.
    check("A2 Yorikiri chain plays (4 hits, 27 HP, foe down on the hard-KD kick4)", r["a2"]["anim"] == "simple_combo_2_daichi_yorikiri" and r["a2"]["hits"] == 4 and r["a2"]["hpLost"] == 27 and r["a2"]["p2state"] == "down", r["a2"])
    check("A3 Kekaeshi sweep plays (frame 0), 10 HP, foe down", r["a3"]["move"] == "sweep" and r["a3"]["anim"] == "simple_combo_4_daichi_kekaeshi" and r["a3state"] == "down" and (r["a3"]["p2max"] - r["a3hp"]) == 10, (r["a3"], r["a3hp"], r["a3state"]))
    check("A4 Tachiai step kick plays (frame 0), 9 HP, no knockdown", r["a4"]["move"] == "stepKick" and r["a4"]["anim"] == "special_combo_1_daichi_tachiai" and (r["a4"]["p2max"] - r["a4hp"]) == 9, (r["a4"], r["a4hp"]))
    check("crouch attack plays (S4 dip frame), 10 HP", r["crouch"]["move"] == "crouchPunch" and r["crouch"]["anim"] == "special_4_daichi_koshinage" and (r["crouch"]["p2max"] - r["crouchHp"]) == 10, (r["crouch"], r["crouchHp"]))
    check("overhead plays (double-palm frame), 10 HP", r["overhead"]["move"] == "overhead" and r["overhead"]["anim"] == "simple_combo_1_daichi_tsuppari" and (r["overhead"]["p2max"] - r["overheadHp"]) == 10, (r["overhead"], r["overheadHp"]))
    check("S4 Koshinage plays (uppercut slot, DP anim), hits grounded foe for 14 HP", r["s4"]["move"] == "uppercut" and r["s4"]["anim"] == "special_4_daichi_koshinage" and r["s4"]["hpLost"] == 14, r["s4"])
    check("S4 Koshinage hits a JUMPING opponent (anti-air — the DP strike, not a grab)", r["s4aa"]["move"] == "uppercut" and r["s4aa"]["p2wasAir"] and r["s4aa"]["hpLost"] == 14, r["s4aa"])
    check("S3 Uwatenage grab plays (slam slot, command grab), hits for 16 HP, foe down", r["s3"]["move"] == "slam" and r["s3"]["anim"] == "special_3_daichi_uwatenage" and r["s3"]["hpLost"] == 16 and r["s3"]["p2state"] == "down", r["s3"])
    check("S1 Oshidashi rush light plays (blastLight slot), rushes forward, hits for 14 HP", r["s1light"]["move"] == "blastLight" and r["s1light"]["anim"] == "special_1_daichi_oshidashi" and r["s1light"]["hpLost"] == 14 and r["s1light"]["advanced"] > 0, r["s1light"])
    check("S1 Oshidashi rush heavy plays (blastHeavy slot), rushes forward, hits for 16 HP", r["s1heavy"]["move"] == "blastHeavy" and r["s1heavy"]["anim"] == "special_1_daichi_oshidashi" and r["s1heavy"]["hpLost"] == 16 and r["s1heavy"]["advanced"] > 0, r["s1heavy"])
    check("throw plays (S1 open-hands reach as the grab pose), 16 HP, foe down", r["throwM"]["move"] == "throw" and r["throwM"]["anim"] == "special_1_daichi_oshidashi" and r["throwM"]["hpLost"] == 16 and r["throwM"]["p2state"] == "down", r["throwM"])
    check("S2 Hatakikomi parry catches the strike (attacker stunned, no damage either way)",
          r["s2"]["inWindow"] and r["s2"]["p2state"] == "hurt" and r["s2"]["p2stunF"] > 0 and r["s2"]["p1hpLost"] == 0 and r["s2"]["p2hpLost"] == 0, r["s2"])
    for i, f in enumerate(r["finishers"]):
        check(f"B{i+1} finisher plays ({f['expect'].split('_')[-1]})",
              f["reeling"] and f["finisher"] and f["anim"] == f["expect"], f)
    # v0.7.6 — B-finisher throws are REAL grabs (FINISHERS_JS). Expected
    # HP is computed from the atlas (JS Math.round semantics: int(x+0.5)):
    # strikes before the first damaging throw frame + that throw; later
    # throw frames find the foe down and deal nothing. A strike can never
    # knock down (the finisher strike move has no knockdown), so 'down'
    # on a throw frame proves the grab. B1 has kinds=null (all strikes):
    # the same computation gives the strikes-only total and first_throw
    # None — it must NOT go down.
    fin = pg.evaluate(FINISHERS_JS)
    bdata = pg.evaluate("() => { const a = window.DAICHI_ATLAS.animations.filter(x => x.name.startsWith('special_combo')); return Object.fromEntries(a.map(x => [x.name, { damage: x.damage, kinds: x.kinds || null }])); }")
    jround = lambda x: int(x + 0.5)
    MUL = 1.15
    fin_names = {1: "special_combo_1_daichi_tachiai", 2: "special_combo_2_daichi_shitatenage",
                 3: "special_combo_3_daichi_sukuinage", 4: "special_combo_4_daichi_kubinage"}

    def expected_success(name):
        dmg = bdata[name]["damage"]; kinds = bdata[name]["kinds"] or [""] * len(dmg)
        total = 0; first_throw = None
        for i, (dd, k) in enumerate(zip(dmg, kinds)):
            if k == "throw" and dd > 0:
                total += jround(dd * MUL); first_throw = i; break
            if dd > 0:
                total += jround(dd * MUL)
        return total, first_throw

    def expected_strikes_only(name):
        dmg = bdata[name]["damage"]; kinds = bdata[name]["kinds"] or [""] * len(dmg)
        return sum(jround(dd * MUL) for dd, k in zip(dmg, kinds) if k != "throw" and dd > 0)

    for c in fin[:4]:
        exp, first_throw = expected_success(fin_names[c["n"]])
        if first_throw is None:
            # B1: all strikes — no throw frame, so no knockdown; the
            # atlas-computed strikes-only total is the honest expectation.
            # ANOMALY: this FAILS (28 observed, 42 expected) — hit 4
            # whiffs on finisher-strike pushback (see the header and
            # MECHANICS.md §1.7). Do NOT weaken it to 28.
            check(f"B{c['n']} finisher is all strikes (no throw frame, no knockdown, {exp} HP)",
                  c["ok"] and c["started"] and c["anim"] == fin_names[c["n"]]
                  and c["kinds"] is None
                  and not c["downDuring"] and c["hpLost"] == exp, c)
        else:
            check(f"B{c['n']} finisher throw is a REAL grab (foe down on throw frame {first_throw}, {exp} HP: strikes + throw x1.15)",
                  c["ok"] and c["started"] and c["anim"] == fin_names[c["n"]]
                  and c["kinds"] == bdata[fin_names[c["n"]]]["kinds"]
                  and c["downDuring"] and c["downIdx"] == first_throw and c["hpLost"] == exp, c)
    tech = fin[4]
    check("B2 finisher throw TECHS (press inside the 8f window: no knockdown, strikes-only 14 HP, both throws teched — log shows 2 techs with the 80px push-apart)",
          tech["ok"] and tech["started"] and not tech["downDuring"] and tech["techHappened"]
          and tech["techCount"] == 2 and tech["techJump"] >= 70
          and tech["hpLost"] == expected_strikes_only(fin_names[2]), tech)
    whiff = fin[5]
    check("B1 finisher WHIFFS out of range (no damage, no knockdown, log shows the finisher frames whiffing)",
          whiff["ok"] and whiff["started"] and not whiff["downDuring"] and whiff["hpLost"] == 0 and whiff["logWhiffs"] >= 1, whiff)
    shot(pg, "e1-daichi-moves-done")


# ---------------------------------------------------------------- F: fight to KO
def section_ko(browser, pg):
    print("\n== F. fight to KO as Daichi ==")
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
    ok = start_daichi_fight(pg)
    check("second fight starts (phase fight)", ok, phase(pg))
    pg.evaluate("() => { const G = window.__FG; G.cpuManual = true; G.cpuThink = 100000; }")
    mash_until_round_end(pg)
    pg.wait_for_timeout(300)
    s = state(pg)
    check("round 1 won for real (p2 KO'd by Daichi chains)", s["p2"]["hp"] == 0 or s["wins"][0] == 1, (s["p2"]["hp"], s["wins"]))
    shot(pg, "f1-daichi-ko")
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
        img = Image.open(os.path.join(ROOT, "assets/daichi", s + ".png")).convert("RGBA")
        arr = np.array(img)
        # Only VISIBLE magenta counts: stray (255,0,255) pixels with
        # alpha 0-1 (fully transparent, generator residue) are invisible
        # on screen. alpha > 10 = would show.
        mag = int(((arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255) & (arr[:, :, 3] > 10)).sum())
        total_magenta += mag
    check("zero pure-magenta pixels in his 5 sheets", total_magenta == 0, total_magenta)
    # Idle cell = 04-movement-defense R1C4 (cols 0-3, row 0): sole on ground.
    img = Image.open(os.path.join(ROOT, "assets/daichi/04-movement-defense.png")).convert("RGBA")
    cell = img.crop((3 * 512, 0, 4 * 512, 512))
    arr = np.array(cell)
    mask = arr[:, :, 3] > 10
    band = mask[:, 100:412]
    rows = np.where(band.any(axis=1))[0]
    sole = int(rows.max()) if len(rows) else -1
    check("Daichi idle sole sits on the ground (y >= 470, atlas: 487)", sole >= 470, sole)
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
            section_grip(pg)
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
