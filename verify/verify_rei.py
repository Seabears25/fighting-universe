#!/usr/bin/env python3
"""verify_rei.py — headless verification for FIGHTING UNIVERSE v0.7.19
(Rei "Unit-7" Amamiya joins as a REAL fighter — the seventeenth real
fighter after Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora,
Kenji, Min-jun, Hana, Tae, Soo-ah, Jae, Eun and Dong-hyuk, BROWSER
ONLY — no APK. NO new engine kind and NO engine change: every move is
expressible with existing kinds.)

Runs against file://~/workspace/fighting-game/index.html in Chromium via
Playwright. Same driving notes as verify_donghyuk.py: p1 keyboard, p2
CPU frozen, real menu clicks, fixed 60 Hz step. Fresh page per load
(85 sheets exhaust a reused headless renderer).

Rei-specific driving notes (see MECHANICS.md §1.17):
- Shoto: HP 100, walk 175, dmg x1.00, jab 4f, kenjutsu/iaido with a
  laser sword staged as a katana — blade OFF in idle/walk, ignites on
  the draw, BOTH hands on the hilt whenever ignited, NO projectile
  anywhere (the laser sword is not a fireball licence; she loses the
  fireball war and walks it down behind her parry). No
  spin/teleport/thrown blade, no kicks above the knee (one fumikomi
  stomp, low only), no air dash, no cross-up.
- Slot mapping: S4 Kiriage DP STRIKE (uppercut slot, feet planted,
  AA invuln, -21, soft KD, chip); S2 Uke Nagashi PARRY (cyclone slot,
  kind 'parry', high/mid only); S3 Tsuka Ate COMMAND GRAB (slam slot,
  kind 'throw', blade OFF, reach 80, hard KD); S1 Nukitsuke Rekka
  RUSH STRIKE pair (blast slots, the bible §1.3 OVERRIDE — NOT a
  projectile, NOT split).
- Dmg-0 openers: A2 hit 1 (uke nagashi), A3 hit 1 (suriage), B4
  hit 1 (pivot + uke nagashi). B finishers ALL STRIKES (no kinds, no
  knockdowns): B1 28 HP, B2 27, B3 28, B4 20 (dmg-0 opener), none
  knocks down (fight log E3).
- Parry probed three ways: mid jab caught (attacker stunned 30f, no
  damage, 'parry' logged), low sweep connects outright, post-window
  jab connects. Chip on blocked S1 AND S4 (both laser cuts).
- EXTENSION RULE: two ext rects (02-3-3 B3 kiriage dy-14, 03-1-2 S1
  draw cut dx-3); E4 ext renderer math both facings + plain idle;
  G body-scale (S1 ext frame robustH >= 90% of idle; A/B within
  0.80-1.10x idle except the named gedan-low frames 01-3-3/01-4-1
  at 0.74-0.81x and overhead-blade kiriage 02-2-3/02-3-3 at
  1.10-1.13x — blade overhead inflates robustH, shrinking would
  morph the body, stage-D skip). is_fx excludes saturated cyan only
  (white armour).

Checks:
  A. load bar — 104 assets (100 sheets + 4 stages), 104/104, 0 failed.
  B. roster — 42 cards, 20 REAL SPRITES, 22 SPRITE COMING, Rei REAL.
  C. data — REI_MOVES, cyclone kind 'parry', slam throw, blast rush
     pair + chip, S4 chip, no projectile/armour/evade, stats, atlas
     68/20, A/B damage, knockdowns ONLY on Soo-ah B2 and ext ONLY
     Soo-ah A1/S4 + Rei B3/S1 (17 atlases), margins.
  D. fight start as Rei. E. every bible move + parry three ways +
     chip. E2 sweep hard vs S4 soft KD. E3 B finishers fight log.
     E4 ext renderer math. F. KO + REMATCH. G. pixels.

Usage: python3 verify/verify_rei.py [--headed]
Screenshots land in verify/shots_rei/.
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
SHOTS = os.path.join(HERE, "shots_rei")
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
      rei: [...document.querySelectorAll('.fcard')].map(c => c.textContent).find(t => t.includes('REI')) || '',
    })""")
    check("42 fighter cards on select screen", menu["cards"] == 42, menu["cards"])
    check("6 faction blocks", menu["factions"] == 6, menu["factions"])
    check("exactly 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae, Eun, Dong-hyuk, Rei, Kazuo, Mika, Takeshi)", menu["real"] == 20, menu["real"])
    check("22 SPRITE COMING stand-ins", menu["coming"] == 22, menu["coming"])
    check("Rei's card says REAL SPRITES", "REAL SPRITES" in menu["rei"], menu["rei"][:120])
    shot(pg, "b1-select-rei-real")


# ---------------------------------------------------------------- C: data
def section_data(pg):
    print("\n== C. Rei move data ==")
    d = pg.evaluate("""() => {
      const M = window.FG_MOVES['rei'];
      const S = window.FG_STATS_FOR('rei');
      const kinds = [...new Set(Object.values(M).map(m => m.kind))];
      const atlas = window.REI_ATLAS;
      const margins = atlas.frames.map(f => {
        const [x, y, w, h] = f.trimmed_in_cell || [0, 0, 512, 512];
        return { name: f.name, m: Math.min(x, y, 512 - (x + w), 512 - (y + h)) };
      });
      const adv = window.FG_ADV;
      // Additivity guards: knockdowns ride ONLY on Soo-ah's B2 (Rei
      // added none) and ext ONLY on Soo-ah's A1/S4 + Rei's B3/S1,
      // across ALL 17 atlases.
      const atlases = { ember: window.EMBER_ATLAS, kage: window.KAGE_ATLAS,
        meilin: window.MEILIN_ATLAS, renji: window.RENJI_ATLAS,
        akira: window.AKIRA_ATLAS, yuki: window.YUKI_ATLAS,
        daichi: window.DAICHI_ATLAS, sora: window.SORA_ATLAS,
        kenji: window.KENJI_ATLAS, minjun: window.MINJUN_ATLAS,
        hana: window.HANA_ATLAS, tae: window.TAE_ATLAS,
        sooah: window.SOOAH_ATLAS, jae: window.JAE_ATLAS, eun: window.EUN_ATLAS,
        donghyuk: window.DONGHYUK_ATLAS, rei: window.REI_ATLAS };
      const kdCarriers = [];
      const extCarriers = [];
      for (const [who, at] of Object.entries(atlases)) {
        if (!at) { kdCarriers.push(who + ':MISSING-ATLAS'); continue; }
        for (const a of at.animations) {
          if (a.knockdowns) kdCarriers.push(who + ':' + a.name + '=' + JSON.stringify(a.knockdowns));
          if (a.ext) extCarriers.push(who + ':' + a.name + '=' + JSON.stringify(a.ext));
        }
      }
      const reiKinds = Object.fromEntries(
        atlas.animations.filter(a => a.name.startsWith('special_combo'))
          .map(a => [a.name, a.kinds || null]));
      const taeKinds = Object.fromEntries(
        window.TAE_ATLAS.animations.filter(a => a.name.startsWith('special_combo'))
          .map(a => [a.name, a.kinds || null]));
      return {
        jab1: M.jab1, jab2: M.jab2, jab3: M.jab3, jab4: M.jab4, kick1: M.kick1, kick4: M.kick4,
        sweep: M.sweep, uppercut: M.uppercut, cyclone: M.cyclone, stepKick: M.stepKick,
        slam: M.slam, blastLight: M.blastLight, blastHeavy: M.blastHeavy,
        overhead: M.overhead, throwM: M.throw, airKick: M.airKick, airJab: M.airJab,
        crouchPunch: M.crouchPunch,
        stats: S, kinds,
        frames: atlas.frames.length, anims: atlas.animations.map(a => a.name),
        tight: margins.filter(f => f.m < 10),
        advJab1Hit: adv(M.jab1, true), advJab1Block: adv(M.jab1, false),
        advSweepBlock: adv(M.sweep, false), advUppercutBlock: adv(M.uppercut, false),
        advCycloneBlock: adv(M.cyclone, false),
        advBlastLightBlock: adv(M.blastLight, false), advBlastHeavyBlock: adv(M.blastHeavy, false),
        advCrouchHit: adv(M.crouchPunch, true), advCrouchBlock: adv(M.crouchPunch, false),
        advOverheadHit: adv(M.overhead, true), advOverheadBlock: adv(M.overhead, false),
        advStepKickHit: adv(M.stepKick, true), advStepKickBlock: adv(M.stepKick, false),
        kdCarriers, extCarriers, reiKinds, taeKinds,
        bDamage: Object.fromEntries(atlas.animations.filter(a => a.name.startsWith('special_combo')).map(a => [a.name, a.damage])),
        aDamage: Object.fromEntries(atlas.animations.filter(a => a.name.startsWith('simple_combo')).map(a => [a.name, a.damage])),
        idleTrim: atlas.frames.find(f => f.name === '04-movement-defense-1-4').trimmed_in_cell,
        walkTrim: atlas.frames.find(f => f.name === '05-walk-1-1').trimmed_in_cell,
      };
    }""")
    check("jab1 (A1 Nukitsuke draw cut) is 4f startup, +3 hit / -1 block, reach 120 (shoto class, blade ignites)", d["jab1"]["startup"] == 4 and d["advJab1Hit"] == 3 and d["advJab1Block"] == -1 and d["jab1"]["reach"] == 120, (d["jab1"], d["advJab1Hit"], d["advJab1Block"]))
    check("jab2 (A1 kesagiri) is 5f, dmg 5, reach 125", d["jab2"]["startup"] == 5 and d["jab2"]["dmg"] == 5 and d["jab2"]["reach"] == 125, d["jab2"])
    check("jab3 (A1 kiriage launcher) is 6f, dmg 6, reach 120", d["jab3"]["startup"] == 6 and d["jab3"]["dmg"] == 6 and d["jab3"]["reach"] == 120, d["jab3"])
    check("jab4 (A1 shomen giri finisher) is a STRIKE, dmg 7, reach 125, NOT a throw, NO knockdown", d["jab4"]["kind"] != "throw" and d["jab4"]["dmg"] == 7 and d["jab4"]["reach"] == 125 and not d["jab4"].get("knockdown"), d["jab4"])
    check("kick1 (A2 uke nagashi opener) is 5f, dmg 0, reach 115, hitstun 0 — the dmg-0 non-hit opener", d["kick1"]["startup"] == 5 and d["kick1"]["dmg"] == 0 and d["kick1"]["reach"] == 115 and d["kick1"]["hitstun"] == 0, d["kick1"])
    check("kick4 (A2 yokogiri finisher) is a STRIKE, dmg 8, mid, reach 130, NO knockdown", d["kick4"]["kind"] != "throw" and d["kick4"]["dmg"] == 8 and d["kick4"]["height"] == "mid" and d["kick4"]["reach"] == 130 and not d["kick4"].get("knockdown"), d["kick4"])
    check("sweep (A3 gedan kesagiri) is low, hard knockdown, -12 on block, reach 130", d["sweep"]["height"] == "low" and d["sweep"]["knockdown"] == "hard" and d["advSweepBlock"] == -12 and d["sweep"]["reach"] == 130, (d["sweep"], d["advSweepBlock"]))
    check("overhead (shomen giri, A1 hit 4) is 20f, reactable, TAGGED high, +2/-4", d["overhead"]["startup"] == 20 and d["overhead"]["height"] == "high" and d["advOverheadHit"] == 2 and d["advOverheadBlock"] == -4, (d["overhead"], d["advOverheadHit"], d["advOverheadBlock"]))
    check("crouch attack (kiriage dip frame 03-4-1) is antiAir, +6/-4, dmg 9", d["crouchPunch"]["antiAir"] is True and d["advCrouchHit"] == 6 and d["advCrouchBlock"] == -4 and d["crouchPunch"]["dmg"] == 9, (d["crouchPunch"], d["advCrouchHit"], d["advCrouchBlock"]))
    check("step kick (fumikomi stomp, B4 hit 3) is LOW (K is low only, foot at ankle height), +2/-3, reach 115, NO knockdown", d["stepKick"]["height"] == "low" and d["advStepKickHit"] == 2 and d["advStepKickBlock"] == -3 and d["stepKick"]["reach"] == 115 and not d["stepKick"].get("knockdown"), (d["advStepKickHit"], d["advStepKickBlock"], d["stepKick"]))
    check("uppercut (S4 Kiriage DP strike, feet planted) is AA-invulnerable 1-10f vs AIRBORNE only, -21 on block (bible: -20 or worse), soft KD, dmg 12, reach 125, chips", d["uppercut"]["antiAir"] and d["uppercut"]["invuln"] == {"vs": "air", "from": 0, "to": 9} and d["advUppercutBlock"] == -21 and d["uppercut"]["knockdown"] == "soft" and d["uppercut"]["dmg"] == 12 and d["uppercut"]["reach"] == 125 and d["uppercut"]["chip"] is True, (d["uppercut"], d["advUppercutBlock"]))
    check("cyclone slot (S2 Uke Nagashi) is kind 'parry', 8f/12f/24f, dmg 0, reach 0 — high/mid only, never a projectile reflect", d["cyclone"]["kind"] == "parry" and d["cyclone"]["startup"] == 8 and d["cyclone"]["active"] == 12 and d["cyclone"]["recovery"] == 24 and d["cyclone"]["dmg"] == 0 and d["cyclone"]["reach"] == 0, d["cyclone"])
    check("slam slot (S3 Tsuka Ate) is a COMMAND GRAB, kind 'throw', 12f, dmg 12, reach 80, HARD knockdown, unblockable, blade OFF", d["slam"]["kind"] == "throw" and d["slam"]["startup"] == 12 and d["slam"]["dmg"] == 12 and d["slam"]["reach"] == 80 and d["slam"]["knockdown"] == "hard" and d["slam"]["unblockable"] is True, d["slam"])
    check("blastLight (S1 Nukitsuke Rekka) is a RUSH STRIKE per the bible §1.3 OVERRIDE, 12f/4f/20f, dmg 12, reach 140, soft KD, -8 on block — NOT a projectile", d["blastLight"].get("rush") is True and d["blastLight"]["startup"] == 12 and d["blastLight"]["active"] == 4 and d["blastLight"]["recovery"] == 20 and d["blastLight"]["dmg"] == 12 and d["blastLight"]["reach"] == 140 and d["blastLight"]["knockdown"] == "soft" and d["advBlastLightBlock"] == -8, (d["blastLight"], d["advBlastLightBlock"]))
    check("blastHeavy (S1 Nukitsuke Rekka) is a RUSH STRIKE, 14f, dmg 14, reach 145, soft KD, -10 on block", d["blastHeavy"].get("rush") is True and d["blastHeavy"]["startup"] == 14 and d["blastHeavy"]["dmg"] == 14 and d["blastHeavy"]["reach"] == 145 and d["blastHeavy"]["knockdown"] == "soft" and d["advBlastHeavyBlock"] == -10, (d["blastHeavy"], d["advBlastHeavyBlock"]))
    check("NO projectile kind anywhere in her move table (laser sword is never a projectile)", "projectile" not in d["kinds"], d["kinds"])
    check("NO armour/evade kind anywhere (S2 is a parry)", not ({"armour", "evade"} & set(d["kinds"])) and "parry" in d["kinds"], d["kinds"])
    check("chip on blocked laser cuts (S1 pair AND S4 Kiriage both chip)", d["blastLight"]["chip"] is True and d["blastHeavy"]["chip"] is True and d["uppercut"]["chip"] is True, None)
    check("stats: HP 100, walk 175, dmg x1.00, NO air dash, NO crossup (shoto)", d["stats"] == {"hp": 100, "walk": 175, "jumpV": -660, "dmgMul": 1.0, "airDash": False, "crossup": False}, d["stats"])
    check("atlas: 68 frames", d["frames"] == 68, d["frames"])
    check("atlas: 20 animations", len(d["anims"]) == 20, d["anims"])
    # 03-1-2's trimmed box sits at x=11 (margin 11 >= 10) yet still
    # carries ext dx-3 (content [11,501] breaks [14,498]); only
    # 02-3-3 (trimmed y=0) is under 10px.
    check("frame-fit margins >= 10px except ext frame 02-3-3 B3 kiriage (03-1-2 trimmed margin 11, ext dx-3)",
          sorted(f["name"] for f in d["tight"]) == ["02-special-combos-3-3"], d["tight"])
    check("walk frame 1 IS the idle cell (trimmed boxes identical)", d["walkTrim"] == d["idleTrim"], (d["walkTrim"], d["idleTrim"]))
    check("A/B damage arrays match the bible (A1 [4,5,6,7], A2 [0,6,7,8], A3 [0,6,8,8], A4 [6,6,7,8], B1 [6,6,7,9], B2 [6,6,7,8], B3 [5,7,7,9], B4 [0,6,6,8] — dmg-0 openers A2/A3/B4)",
          d["bDamage"] == {"special_combo_1_rei_so_giri": [6, 6, 7, 9],
                           "special_combo_2_rei_shiho_giri": [6, 6, 7, 8],
                           "special_combo_3_rei_nukiuchi": [5, 7, 7, 9],
                           "special_combo_4_rei_kiriage_turn": [0, 6, 6, 8]}
          and d["aDamage"] == {"simple_combo_1_rei_nukitsuke": [4, 5, 6, 7],
                               "simple_combo_2_rei_uke_nagashi": [0, 6, 7, 8],
                               "simple_combo_3_rei_suriage": [0, 6, 8, 8],
                               "simple_combo_4_rei_sanpo_giri": [6, 6, 7, 8]}, (d["bDamage"], d["aDamage"]))
    check("knockdowns ride ONLY on Soo-ah's B2 across all 17 atlases (Rei added none — additivity guard)",
          d["kdCarriers"] == ['sooah:special_combo_2_sooah_attack_by_drawing=["","","","hard"]'], d["kdCarriers"])
    check("ext rects ride ONLY on Soo-ah's A1/S4 and Rei's B3 kiriage (dy-14) + S1 draw cut (dx-3) across all 17 atlases",
          d["extCarriers"] == ['sooah:simple_combo_1_sooah_straight_lead=[null,{"w":529,"h":512,"dx":-9,"dy":0},null,null]',
                               'sooah:special_4_sooah_rising_scoop=[null,{"w":512,"h":519,"dx":0,"dy":-7},{"w":512,"h":521,"dx":0,"dy":-9}]',
                               'rei:special_combo_3_rei_nukiuchi=[null,null,{"w":512,"h":526,"dx":0,"dy":-14},null]',
                               'rei:special_1_rei_nukitsuke_rekka=[null,{"w":519,"h":512,"dx":-3,"dy":0},null]'], d["extCarriers"])
    check("Rei's B strings carry NO kinds (all strikes — the grab is S3, not a finisher frame)",
          all(v is None for v in d["reiKinds"].values()) and len(d["reiKinds"]) == 4, d["reiKinds"])
    check("Tae's B-kinds unchanged (guard against a shared-atlas edit)",
          d["taeKinds"] == {"special_combo_1_tae_deulbaejigi_chain": ["", "", "throw", "throw"],
                            "special_combo_2_tae_hook_hip_exchange": ["", "", "", "throw"],
                            "special_combo_3_tae_bull_charge": ["", "", "", "throw"],
                            "special_combo_4_tae_wrestlers_turn": None}, d["taeKinds"])
    check("airKick (ONE diagonal kesagiri at the apex) is NOT a cross-up, active until landing, dmg 9", d["airKick"].get("crossup") in (None, False) and d["airKick"]["active"] == 99 and d["airKick"]["dmg"] == 9, d["airKick"])
    check("airJab is anti-air capable, dmg 5", d["airJab"]["antiAir"] is True and d["airJab"]["dmg"] == 5, d["airJab"])


def start_rei_fight(pg):
    """From the fighter-select screen (already on step 1), pick Rei
    and start a VS CPU fight. The card index is found from the DOM,
    not hardcoded. Returns True when phase == 'fight'."""
    idx = pg.evaluate("() => [...document.querySelectorAll('.fcard')].findIndex(c => c.textContent.includes('REI'))")
    pg.click(f".fcard >> nth={idx}")
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(400)
    pg.click("text=/FIGHT ON/")
    return wait_phase(pg, "fight", timeout=10000)


def section_fight_start(pg):
    print("\n== D. fight start as Rei ==")
    ok = start_rei_fight(pg)
    check("fight starts (phase fight)", ok, phase(pg))
    pg.wait_for_timeout(300)
    st = pg.evaluate("""() => {
      const G = window.__FG, p1 = G.p1;
      const anims = Object.keys(p1.anims || {});
      const texOk = anims.every(n => p1.anims[n].frames.every(fr => fr.tex));
      return { p1: p1.def.key, sprite: p1.def.sprite, anims: anims.length,
               texOk, idleTex: !!(p1.anims.idle && p1.anims.idle.frames[0] && p1.anims.idle.frames[0].tex) };
    }""")
    check("p1 is rei, sprite real", st["p1"] == "rei" and st["sprite"] == "real", st)
    check("all 20 atlas animations built", st["anims"] == 20, st["anims"])
    check("every animation frame has a loaded texture", st["texOk"] and st["idleTex"], st)
    shot(pg, "d1-rei-fight-idle")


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

  // NOTE: A1/A2 are NOT driven here (real-keyboard walk needed — see
  // run_chain). The Python driver fills out.a1 / out.a2.

  // Sweep (down + kick): gedan kesagiri, A3 frame 2.
  reset(); p1.input.down=true; p1.tryKick(); p1.input.down=false;
  await sleep(60); out.a3 = { ...snap(), anim: p1.anim && p1.anim.name };
  await sleep(700); out.a3hp = p2.hp; out.a3state = p2.state; await waitIdle();

  // Step kick (toward + kick): fumikomi stomp, B4 frame 2.
  reset(); p1.input.right=true; p1.tryKick(); p1.input.right=false;
  await sleep(60); out.a4 = { ...snap() };
  await sleep(700); out.a4hp = p2.hp; await waitIdle();

  // Crouch attack (down + punch, kiriage dip frame) and overhead
  // (toward + punch, shomen giri A1 hit 4).
  reset(); p1.input.down=true; p1.tryPunch(); p1.input.down=false;
  await sleep(60); out.crouch = { ...snap() };
  await sleep(700); out.crouchHp = p2.hp; await waitIdle();
  reset(); p1.input.right=true; p1.tryPunch(); p1.input.right=false;
  await sleep(60); out.overhead = { ...snap() };
  await sleep(700); out.overheadHp = p2.hp; await waitIdle();

  // S4 — Kiriage (L alone, uppercut slot): the DP STRIKE
  // (rising cut, feet STAY PLANTED).
  reset(); const hpS1 = p2.hp; p1.trySpecial(p2);
  await sleep(250); out.s1 = { ...snap(), hpLost: hpS1 - p2.hp };
  await sleep(900); await waitIdle();

  // S4 anti-air — p2 jumps; p1 rises once p2 is airborne.
  reset(); const hpS1aa = p2.hp; p2.tryJump();
  let air=false;
  for (let i=0;i<120;i++){ if (p2.air) { air=true; break; } await sleep(3); }
  p1.trySpecial(p2);
  await sleep(250); out.s1aa = { ...snap(), hpLost: hpS1aa - p2.hp, p2wasAir: air };
  await sleep(900); await waitIdle();

  // S2 — Uke Nagashi (away + L, cyclone slot): the PARRY.
  // THREE probes. (a) CATCH — p2 jabs into the active window
  // [8, 20): the attacker is stunned 30f, no damage either way,
  // 'parry' in the log. High/mid only, never a projectile reflect.
  reset(); p1.x=400; p2.x=480;
  p1.input.left=true; p1.trySpecial(p2); p1.input.left=false;
  let ok=false;
  for (let i=0;i<120;i++){ if (p1.moveF>=10 && p1.moveF<18){ ok=true; break; } await sleep(3); }
  const p1hpBefore = p1.hp, p2hpBefore = p2.hp;
  const p1animBefore = p1.anim && p1.anim.name;
  const parryBefore = G.fightLog.filter(e => e.type === 'parry').length;
  p2.tryPunch();
  await sleep(400);
  out.s2catch = { inWindow: ok, p1move: p1.moveName, p1anim: p1animBefore,
             p2state: p2.state, p2stunF: p2.stunF,
             p1hpLost: p1hpBefore - p1.hp, p2hpLost: p2hpBefore - p2.hp,
             parryLogged: G.fightLog.filter(e => e.type === 'parry').length - parryBefore };
  await waitIdle();
  // (b) LOW NOT CAUGHT — p2 sweeps as p1 parries: a low must NOT be
  // caught (the bible's balance: weak against lows).
  reset(); p1.x=400; p2.x=470;
  const p1hpLow = p1.hp;
  const parryLowBefore = G.fightLog.filter(e => e.type === 'parry').length;
  p1.input.left=true; p1.trySpecial(p2); p1.input.left=false;
  p2.input.down=true; p2.tryKick(); p2.input.down=false;
  await sleep(500);
  out.s2low = { p1hpLost: p1hpLow - p1.hp, p2stunF: p2.stunF,
                parryLogged: G.fightLog.filter(e => e.type === 'parry').length - parryLowBefore };
  await waitIdle();
  // (c) POST-WINDOW — parry fully over, THEN p2 jabs: must connect.
  reset(); p1.x=400; p2.x=480;
  p1.input.left=true; p1.trySpecial(p2); p1.input.left=false;
  await waitIdle();
  const p1hpLate = p1.hp;
  p2.tryPunch();
  await sleep(400);
  out.s2late = { p1hpLost: p1hpLate - p1.hp };
  await waitIdle();

  // S1 — Nukitsuke Rekka light (toward + L, blastLight slot): RUSH strike (bible §1.3 override).
  reset(); const hpS3 = p2.hp; p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(450); out.s3light = { ...snap(), hpLost: hpS3 - p2.hp };
  await sleep(900); await waitIdle();

  // S1 heavy (down + toward + L, blastHeavy slot): RUSH strike.
  reset(); const hpS3h = p2.hp; p1.input.down=true; p1.input.right=true; p1.trySpecial(p2); p1.input.down=false; p1.input.right=false;
  await sleep(450); out.s3heavy = { ...snap(), hpLost: hpS3h - p2.hp };
  await sleep(900); await waitIdle();

  // S1 whiff — from dist 300: must whiff.
  reset(); p1.x=300; p2.x=600; const hpS3w = p2.hp; p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(450); out.s3whiff = { ...snap(), hpLost: hpS3w - p2.hp };
  await sleep(900); await waitIdle();

  // S3 — Tsuka Ate (down + L, slam slot): the COMMAND GRAB (blade OFF).
  reset(); p2.x=460; const hpS2 = p2.hp; p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
  await sleep(450); out.s2 = { ...snap(), hpLost: hpS2 - p2.hp };
  await sleep(900); await waitIdle();

  // S3 whiff — from dist 200 (reach 80 + 10 = 90): must whiff.
  reset(); p1.x=400; p2.x=600; const hpS2w = p2.hp; p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
  await sleep(450); out.s2whiff = { ...snap(), hpLost: hpS2w - p2.hp };
  await sleep(900); await waitIdle();

  // Throw (J+K) — uses the S3 hilt-reach pose as the grab pose.
  reset(); p1.x=400; p2.x=460; p1.tryThrow();
  await sleep(250); out.throwM = { ...snap(), hpLost: p2.maxHp - p2.hp };
  await sleep(900); await waitIdle();

  // Air kick — the ONE diagonal kesagiri at the apex.
  reset(); const hpAir = p2.hp; p1.tryJump();
  let airNow=false;
  for (let i=0;i<120;i++){ if (p1.air) { airNow=true; break; } await sleep(3); }
  const airStarted = p1.startAirMove('airKick');
  await sleep(1100);
  out.airkick = { airNow, airStarted, airMove: p1.airMoveName,
                  anim: p1.anim && p1.anim.name, hpLost: hpAir - p2.hp };
  await waitIdle();

  // Chip: blocked laser cuts chip — S1 light chips 2 and S4
  // Kiriage chips 2.
  reset(); p2.x=470; const hpChip1 = p2.hp;
  p2.input={up:false,down:false,left:false,right:false,block:true};
  p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(500); out.chipS1 = { hpLost: hpChip1 - p2.hp, p2state: p2.state };
  await waitIdle();
  reset(); p2.x=460; const hpChip4 = p2.hp;
  p2.input={up:false,down:false,left:false,right:false,block:true};
  p1.trySpecial(p2);
  await sleep(500); out.chipS4 = { hpLost: hpChip4 - p2.hp, p2state: p2.state };
  await waitIdle();

  // B1-B4 — finishers: make p2 reel with a jab, then L, four times.
  out.finishers = [];
  const finNames = ['special_combo_1_rei_so_giri','special_combo_2_rei_shiho_giri','special_combo_3_rei_nukiuchi','special_combo_4_rei_kiriage_turn'];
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
    held D (120ms, ~21px at 175px/s): knockback pushes the foe 22px
    (light) / 30px (medium) per hit and her sword reach is long
    (115-130). D is released and
    p1.input.right cleared explicitly before each press, because
    tryPunch/tryKick read a held toward-direction as
    overhead/stepKick. The combo window is 300ms; poll + 120ms walk
    + press lands inside it. A2 hit 1 is dmg 0 (the parry opener)."""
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
            pg.wait_for_timeout(120)
            pg.keyboard.up("KeyD")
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


# ---------------------------------------------------------------- E2: sweep hard KD vs S4 soft KD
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
  // Sweep (down + kick): HARD KD.
  reset();
  p1.input.down=true; p1.tryKick(); p1.input.down=false;
  out.sweep = { move: p1.moveName, anim: p1.anim && p1.anim.name, downF: await downFOf() };
  await sleep(1200); await waitIdle();
  // S4 Kiriage (L alone): SOFT KD.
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
    print("\n== E2. sweep hard KD vs S4 soft KD ==")
    r = pg.evaluate(KD_JS)
    check("sweep plays (gedan kesagiri, A3 frame 2), foe down in HARD-KD time (downF ~52)",
          r["sweep"]["move"] == "sweep" and r["sweep"]["anim"] == "simple_combo_3_rei_suriage" and r["sweep"]["downF"] is not None and 45 <= r["sweep"]["downF"] <= 54, r["sweep"])
    check("S4 Kiriage plays (uppercut slot, DP strike), foe down in SOFT-KD time (downF ~40)",
          r["s4"]["move"] == "uppercut" and r["s4"]["anim"] == "special_4_rei_kiriage" and r["s4"]["downF"] is not None and 30 <= r["s4"]["downF"] <= 44, r["s4"])
    check("control: the normal throw is HARD (downF ~52) read the same way",
          r["throwCtl"]["downF"] is not None and 45 <= r["throwCtl"]["downF"] <= 54, r["throwCtl"])
    shot(pg, "e2-rei-kd")


# ---------------------------------------------------------------- E3: B finishers + B2 knockdown strike (fight log)
# All four B finishers are strikes; B2 hit 4 knocks down via the
# per-frame knockdowns array. The proof is the FIGHT LOG slice for
# each finisher: hit events (kind/knockdown/attIdx), knockdown
# events, and the absence of tech/throw events for B2.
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
    const logStart = G.fightLog.length;
    p1.spCdF = 0;
    const started = p1.trySpecial(p2);
    const anim = p1.anim && p1.anim.name;
    const knockdowns = p1.anim && p1.anim.knockdowns;
    let downDuring = false;
    for (let i = 0; i < 1500; i++) {
      if (p2.state === 'down') downDuring = true;
      if (!p1.finisher && p1.state === 'idle') break;
      await sleep(2);
    }
    const ev = G.fightLog.slice(logStart);
    return { n, ok: true, started, anim, knockdowns,
             hpLost: hpAfterJab - p2.hp, downDuring,
             hits: ev.filter(e => e.type === 'hit').map(e => ({ kind: e.kind, knockdown: e.knockdown, attAnim: e.attAnim, attIdx: e.attIdx, dmg: e.dmg })),
             kdEvents: ev.filter(e => e.type === 'knockdown').map(e => ({ kind: e.kind, downF: e.downF })),
             techEvents: ev.filter(e => e.type === 'tech').length,
             throwEvents: ev.filter(e => e.type === 'throw').length,
             whiffs: ev.filter(e => e.type === 'whiff').map(e => ({ anim: e.anim, idx: e.idx, reason: e.reason })) };
  };
  const out = [];
  for (const n of [1, 2, 3, 4]) out.push(await runCase(n));
  return out;
}"""


def section_finishers(pg):
    print("\n== E3. B finishers all strikes, no knockdown (fight log) ==")
    fin = pg.evaluate(FINISHERS_JS)
    jround = lambda x: int(x + 0.5)
    MUL = 1.0
    fin_names = {1: "special_combo_1_rei_so_giri", 2: "special_combo_2_rei_shiho_giri",
                 3: "special_combo_3_rei_nukiuchi", 4: "special_combo_4_rei_kiriage_turn"}
    fin_dmg = {1: [6, 6, 7, 9], 2: [6, 6, 7, 8], 3: [5, 7, 7, 9], 4: [0, 6, 6, 8]}
    fin_idx = {1: [0, 1, 2, 3], 2: [0, 1, 2, 3], 3: [0, 1, 2, 3], 4: [1, 2, 3]}
    for c in fin:
        exp = sum(jround(dd * MUL) for dd in fin_dmg[c["n"]] if dd > 0)
        check(f"B{c['n']} finisher lands {exp} HP (all damaging hits connect, foe NEVER down)",
              c["ok"] and c["started"] and c["anim"] == fin_names[c["n"]]
              and c["downDuring"] is False and c["hpLost"] == exp, c)
    for c in fin:
        check(f"B{c['n']} hits are plain strikes in the fight log (kind 'special', no knockdown, attIdx {fin_idx[c['n']]})",
              [h["attIdx"] for h in c["hits"]] == fin_idx[c["n"]]
              and all(h["kind"] == "special" and h["knockdown"] is None
                      and h["attAnim"] == fin_names[c["n"]] for h in c["hits"]), c["hits"])
        check(f"B{c['n']} produces NO knockdown event, NO tech/throw event, no knockdowns array",
              c["kdEvents"] == [] and c["techEvents"] == 0 and c["throwEvents"] == 0
              and c["knockdowns"] is None, c)
    shot(pg, "e3-rei-b-finishers")


# ---------------------------------------------------------------- E4: Extension Rule renderer math
# Two Rei frames carry ext rects: 02-3-3 B3 kiriage (extends UP,
# dy-14) and 03-1-2 S1 draw cut (extends LEFT, dx-3). Assert the
# ext renderer math both facings for the draw cut, the up-extension
# pivot, and plain idle math unchanged.
EXT_JS = """() => {
  const G = window.__FG, p1 = G.p1;
  const calls = [];
  const fakeR = { drawImage: (...args) => calls.push(args) };
  const grab = (animName, idx, facing) => {
    calls.length = 0;
    p1.state = 'attack'; p1.finisher = false; p1.animPhase = false;
    p1.anim = p1.anims[animName]; p1.animIdx = idx;
    p1.x = 400; p1.feetY = p1.groundY; p1.facing = facing;
    p1.render(fakeR);
    const a = calls[0];
    return { sx: a[1], sy: a[2], sw: a[3], sh: a[4], drawX: a[5], drawY: a[6],
             dw: a[7], dh: a[8], flipX: a[9].flipX, ax: a[9].ax, ay: a[9].ay,
             cellSx: p1.anims[animName].frames[idx].sx,
             cellSy: p1.anims[animName].frames[idx].sy,
             ext: p1.anims[animName].frames[idx].ext, x: p1.x, feetY: p1.feetY };
  };
  const out = {
    extRight: grab('special_1_rei_nukitsuke_rekka', 1, 1),
    extLeft: grab('special_1_rei_nukitsuke_rekka', 1, -1),
    extUp: grab('special_combo_3_rei_nukiuchi', 2, 1),
    plainRight: grab('idle', 0, 1),
    plainLeft: grab('idle', 0, -1),
  };
  p1.state = 'idle'; p1.anim = null;
  return out;
}"""


def section_ext(pg):
    print("\n== E4. Extension Rule renderer math ==")
    r = pg.evaluate(EXT_JS)
    SCALE = 0.46
    for key, facing in (("extRight", 1), ("extLeft", -1)):
        c = r[key]
        pivot_x = c["drawX"] if facing > 0 else c["drawX"] + (1 - 2 * c["ax"]) * c["dw"]
        check(f"ext frame (S1 draw cut 03-1-2) facing {facing:+d}: source rect = cell + (-3,0), 519x512; dest = ext x SCALE; pivot on fighter x",
              c["ext"] == {"w": 519, "h": 512, "dx": -3, "dy": 0}
              and c["sx"] == c["cellSx"] - 3 and c["sy"] == c["cellSy"]
              and c["sw"] == 519 and c["sh"] == 512
              and abs(c["dw"] - 519 * SCALE) < 0.01 and abs(c["dh"] - 512 * SCALE) < 0.01
              and abs(c["ax"] - 259 / 519) < 1e-9 and abs(c["ay"] - 478 / 512) < 1e-9
              and abs(pivot_x - c["x"]) < 0.01 and c["drawY"] == c["feetY"]
              and c["flipX"] == (facing < 0), (c, pivot_x))
    c = r["extUp"]
    check("ext frame (B3 kiriage 02-3-3, extends up): source rect = cell + (0,-14), 512x526; pivot ay = 492/526",
          c["ext"] == {"w": 512, "h": 526, "dx": 0, "dy": -14}
          and c["sx"] == c["cellSx"] and c["sy"] == c["cellSy"] - 14
          and c["sw"] == 512 and c["sh"] == 526
          and abs(c["dh"] - 526 * SCALE) < 0.01
          and abs(c["ay"] - 492 / 526) < 1e-9 and c["drawY"] == c["feetY"], c)
    for key, facing in (("plainRight", 1), ("plainLeft", -1)):
        c = r[key]
        check(f"plain frame (idle) facing {facing:+d}: exact old 512-cell math (no ext, dest 512xSCALE, ax 0.5, ay 478/512)",
              c["ext"] is None and c["sx"] == c["cellSx"] and c["sy"] == c["cellSy"]
              and c["sw"] == 512 and c["sh"] == 512
              and abs(c["dw"] - 512 * SCALE) < 0.01 and abs(c["dh"] - 512 * SCALE) < 0.01
              and c["ax"] == 0.5 and abs(c["ay"] - 478 / 512) < 1e-9
              and c["drawX"] == c["x"] and c["drawY"] == c["feetY"]
              and c["flipX"] == (facing < 0), c)
    shot(pg, "e4-rei-ext")


def section_moves(pg):
    print("\n== E. every bible move runs ==")
    freeze_reset(pg)
    a1 = run_chain(pg, "tryPunch")
    a2 = run_chain(pg, "tryKick")
    r = pg.evaluate(MOVES_JS)
    r["a1"] = a1
    r["a2"] = a2
    # Expected HP from the atlas (JS Math.round: int(x+0.5)), x1.00.
    # A1: 4+5+6+7 = 22. A2: 0+6+7+8 = 21 (dmg-0 parry opener).
    jround = lambda x: int(x + 0.5)
    expA1 = sum(jround(dd * 1.0) for dd in [4, 5, 6, 7])
    expA2 = sum(jround(dd * 1.0) for dd in [0, 6, 7, 8])
    check(f"A1 Nukitsuke chain plays (4 hits, {expA1} HP: 4+5+6+7, draw/kesagiri/kiriage/shomen, no knockdown)", r["a1"]["anim"] == "simple_combo_1_rei_nukitsuke" and r["a1"]["hits"] == 4 and r["a1"]["hpLost"] == expA1 and r["a1"]["p2state"] != "down", r["a1"])
    check(f"A2 Uke Nagashi chain plays (4 hits, {expA2} HP: 0+6+7+8, dmg-0 parry opener/tsuki/gyaku kesagiri/yokogiri, no knockdown)", r["a2"]["anim"] == "simple_combo_2_rei_uke_nagashi" and r["a2"]["hits"] == 4 and r["a2"]["hpLost"] == expA2 and r["a2"]["p2state"] != "down", r["a2"])
    check("sweep plays (gedan kesagiri, A3 frame 2), 9 HP, foe down", r["a3"]["move"] == "sweep" and r["a3"]["anim"] == "simple_combo_3_rei_suriage" and r["a3state"] == "down" and (r["a3"]["p2max"] - r["a3hp"]) == 9, (r["a3"], r["a3hp"], r["a3state"]))
    check("step kick plays (fumikomi stomp, B4 frame 2), 7 HP, no knockdown", r["a4"]["move"] == "stepKick" and r["a4"]["anim"] == "special_combo_4_rei_kiriage_turn" and (r["a4"]["p2max"] - r["a4hp"]) == 7, (r["a4"], r["a4hp"]))
    check("crouch attack plays (kiriage dip frame), 9 HP", r["crouch"]["move"] == "crouchPunch" and r["crouch"]["anim"] == "special_4_rei_kiriage" and (r["crouch"]["p2max"] - r["crouchHp"]) == 9, (r["crouch"], r["crouchHp"]))
    check("overhead plays (shomen giri, A1 hit 4), 9 HP", r["overhead"]["move"] == "overhead" and r["overhead"]["anim"] == "simple_combo_1_rei_nukitsuke" and (r["overhead"]["p2max"] - r["overheadHp"]) == 9, (r["overhead"], r["overheadHp"]))
    check("S4 Kiriage plays (uppercut slot, DP strike, feet planted), hits grounded foe for 12 HP", r["s1"]["move"] == "uppercut" and r["s1"]["anim"] == "special_4_rei_kiriage" and r["s1"]["hpLost"] == 12, r["s1"])
    check("S4 Kiriage hits a JUMPING opponent (anti-air — the DP strike, not a grab)", r["s1aa"]["move"] == "uppercut" and r["s1aa"]["p2wasAir"] and r["s1aa"]["hpLost"] == 12, r["s1aa"])
    check("S2 Uke Nagashi CATCHES the mid jab (attacker stunned, no damage either way, 'parry' logged)",
          r["s2catch"]["inWindow"] and r["s2catch"]["p1move"] == "cyclone" and r["s2catch"]["p1anim"] == "special_2_rei_uke_nagashi"
          and r["s2catch"]["p1hpLost"] == 0 and r["s2catch"]["p2hpLost"] == 0
          and r["s2catch"]["parryLogged"] == 1 and r["s2catch"]["p2stunF"] > 0, r["s2catch"])
    check("S2 Uke Nagashi does NOT catch a low sweep (p1 takes it, no 'parry' event — weak against lows)",
          r["s2low"]["p1hpLost"] > 0 and r["s2low"]["parryLogged"] == 0, r["s2low"])
    check("S2 Uke Nagashi is over after its window (a later jab connects, p1 takes damage)",
          r["s2late"]["p1hpLost"] > 0, r["s2late"])
    check("S1 Nukitsuke Rekka light plays (blastLight slot, RUSH strike, bible §1.3 override), advances, 12 HP, foe down (soft KD)", r["s3light"]["move"] == "blastLight" and r["s3light"]["anim"] == "special_1_rei_nukitsuke_rekka" and r["s3light"]["hpLost"] == 12 and r["s3light"]["p2state"] == "down" and r["s3light"]["p1x"] > 400, r["s3light"])
    check("S1 Nukitsuke Rekka heavy plays (blastHeavy slot, RUSH strike), 14 HP, foe down", r["s3heavy"]["move"] == "blastHeavy" and r["s3heavy"]["anim"] == "special_1_rei_nukitsuke_rekka" and r["s3heavy"]["hpLost"] == 14 and r["s3heavy"]["p2state"] == "down", r["s3heavy"])
    check("S1 Nukitsuke Rekka WHIFFS out of range (no damage, foe stays idle)", r["s3whiff"]["move"] == "blastLight" and r["s3whiff"]["hpLost"] == 0 and r["s3whiff"]["p2state"] == "idle", r["s3whiff"])
    check("S3 Tsuka Ate plays (slam slot, COMMAND GRAB, blade OFF), connects at close range, 12 HP, foe down", r["s2"]["move"] == "slam" and r["s2"]["anim"] == "special_3_rei_tsuka_ate" and r["s2"]["hpLost"] == 12 and r["s2"]["p2state"] == "down", r["s2"])
    check("S3 Tsuka Ate WHIFFS out of range (no damage, foe stays idle)", r["s2whiff"]["move"] == "slam" and r["s2whiff"]["hpLost"] == 0 and r["s2whiff"]["p2state"] == "idle", r["s2whiff"])
    check("blocked S1 Nukitsuke Rekka chips 2 (laser cut)", r["chipS1"]["hpLost"] == 2, r["chipS1"])
    check("blocked S4 Kiriage chips 2 (laser cut)", r["chipS4"]["hpLost"] == 2, r["chipS4"])
    check("throw plays (S3 hilt-reach pose as the grab pose), 8 HP, foe down", r["throwM"]["move"] == "throw" and r["throwM"]["anim"] == "special_3_rei_tsuka_ate" and r["throwM"]["hpLost"] == 8 and r["throwM"]["p2state"] == "down", r["throwM"])
    check("air kick works (small hop, ONE diagonal kesagiri, 9 HP, no cross-up)",
          r["airkick"]["airNow"] and r["airkick"]["airStarted"] and r["airkick"]["airMove"] == "airKick" and r["airkick"]["hpLost"] == 9, r["airkick"])
    for i, f in enumerate(r["finishers"]):
        check(f"B{i+1} finisher plays ({f['expect'].split('_rei_')[-1]})",
              f["reeling"] and f["finisher"] and f["anim"] == f["expect"], f)
    shot(pg, "e1-rei-moves-done")


# ---------------------------------------------------------------- F: fight to KO
def section_ko(browser, pg):
    print("\n== F. fight to KO as Rei ==")
    # Fresh page for the second load: at 85 sheets, reloading in the
    # same renderer exhausts headless Chromium memory (page crash /
    # ERR_FAILED asset loads, observed runs 1-4). Closing the page
    # frees the first load's decoded sheets. Probe infrastructure
    # only — the game and the checks are unchanged.
    pg.close()
    pg = make_page(browser)
    pg.goto(BASE)
    pg.wait_for_timeout(800)
    pg.click(".mode-pick >> nth=1")  # VS CPU
    pg.wait_for_timeout(400)
    ok = start_rei_fight(pg)
    check("second fight starts (phase fight)", ok, phase(pg))
    pg.evaluate("() => { const G = window.__FG; G.cpuManual = true; G.cpuThink = 100000; }")
    mash_until_round_end(pg)
    pg.wait_for_timeout(300)
    s = state(pg)
    check("round 1 won for real (p2 KO'd by Rei chains)", s["p2"]["hp"] == 0 or s["wins"][0] == 1, (s["p2"]["hp"], s["wins"]))
    shot(pg, "f1-rei-ko")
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
def robust_h(cell):
    """Pipeline measure: rows whose longest non-FX body run exceeds 25px."""
    rgb = cell[:, :, :3].astype(int)
    # Rei is_fx: saturated cyan only (her armour is near-white; a
    # near-white rule would erase her body — Yuki precedent).
    fx = (rgb[:, :, 2] > 140) & (rgb[:, :, 1] > 100) & (rgb[:, :, 0] < 140) & \
         (rgb[:, :, 2] - rgb[:, :, 0] > 60)
    body = (cell[:, :, 3] > 128) & ~fx
    rows = []
    for y in range(body.shape[0]):
        best = cur = 0
        for v in body[y]:
            cur = cur + 1 if v else 0
            best = max(best, cur)
        if best > 25:
            rows.append(y)
    return (max(rows) - min(rows) + 1) if rows else 0


def section_pixels(pg):
    print("\n== G. pixel checks (sheets on disk) ==")
    sheets = ["01-simple-combos", "02-special-combos", "03-special-moves", "04-movement-defense", "05-walk"]
    total_magenta = 0
    total_blue = 0
    for s in sheets:
        img = Image.open(os.path.join(ROOT, "assets/rei", s + ".png")).convert("RGBA")
        arr = np.array(img).astype(int)
        vis = arr[:, :, 3] > 10
        total_magenta += int(((arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255) & vis).sum())
        # Her sheets are on pure black (no keying). The blade is cyan
        # by design, so the background-blue check excludes saturated
        # cyan (the is_fx rule): no OTHER visible pixel may read blue.
        # Blade-family = cyan hue (green well above red), incl. the
        # dark glow edge; a background-blue key pixel (pure blue,
        # green ~ red) would still be caught.
        cyan = (arr[:, :, 2] > arr[:, :, 0] + 40) & (arr[:, :, 1] > arr[:, :, 0] + 20)
        total_blue += int((vis & ~cyan & (arr[:, :, 2] > arr[:, :, 1] + 40) & (arr[:, :, 2] > arr[:, :, 0] + 40)).sum())
    check("zero pure-magenta pixels in her 5 sheets", total_magenta == 0, total_magenta)
    check("zero visible background-blue pixels in her 5 sheets (cyan blade excluded)", total_blue == 0, total_blue)
    # Idle cell = 04-movement-defense R1C4: sole on ground.
    img04 = np.array(Image.open(os.path.join(ROOT, "assets/rei/04-movement-defense.png")).convert("RGBA"))
    idle = img04[0:512, 3 * 512:4 * 512]
    mask = idle[:, :, 3] > 10
    rows = np.where(mask[:, 100:412].any(axis=1))[0]
    sole = int(rows.max()) if len(rows) else -1
    check("Rei idle sole sits on the ground (y >= 470)", sole >= 470, sole)
    # Walk frame 1 pixel-identical to idle.
    img05 = np.array(Image.open(os.path.join(ROOT, "assets/rei/05-walk.png")).convert("RGBA"))
    walk1 = img05[0:512, 0:512]
    check("walk frame 1 is pixel-identical to the idle cell", bool((walk1 == idle).all()), int((walk1 != idle).sum()))
    # Extension Rule body scale: robust heights vs idle.
    idle_rh = robust_h(idle)
    img01 = np.array(Image.open(os.path.join(ROOT, "assets/rei/01-simple-combos.png")).convert("RGBA"))
    img02 = np.array(Image.open(os.path.join(ROOT, "assets/rei/02-special-combos.png")).convert("RGBA"))
    img03 = np.array(Image.open(os.path.join(ROOT, "assets/rei/03-special-moves.png")).convert("RGBA"))
    ext_rh = robust_h(img03[0:512, 1 * 512:2 * 512])  # 03-1-2, S1 draw cut at full extension (ext frame)
    check("extended frame 03-1-2 (S1 draw cut, blade at full extension) body is idle-sized (robustH >= 90% of idle — limb extended, body not shrunk)",
          ext_rh >= 0.90 * idle_rh, (ext_rh, idle_rh))
    # Named exceptions, measured at build (idle robustH 353):
    # - overhead-blade kiriage 02-2-3 (390, 1.10x) / 02-3-3 (399,
    #   1.13x): blade + raised arms legitimately extend above the
    #   head; shrinking to the band would morph the body to fit the
    #   blade (Extension Rule), so they skip stage D and get a named
    #   <= 1.15x bound.
    # - gedan-low frames 01-3-3 (261, 0.74x) / 01-4-1 (287, 0.81x):
    #   deep crouch, blade at shin height — the body is folded, not
    #   shrunk (uniform sheet scale); named >= 0.70x bound.
    # Every other A/B frame must be within 0.80-1.10x.
    overhead_blade = {"02-2-3", "02-3-3"}
    gedan_low = {"01-3-3", "01-4-1"}
    bad = []
    for img, tag in ((img01, "01"), (img02, "02")):
        for r_ in range(4):
            for c_ in range(4):
                name = f"{tag}-{r_+1}-{c_+1}"
                rh = robust_h(img[r_ * 512:(r_ + 1) * 512, c_ * 512:(c_ + 1) * 512])
                hi = 1.15 * idle_rh if name in overhead_blade else 1.10 * idle_rh
                lo = 0.70 * idle_rh if name in gedan_low else 0.80 * idle_rh
                if not (lo <= rh <= hi):
                    bad.append((name, rh))
    check("every A/B strike frame robustH within 0.80-1.10x idle (named overhead-blade kiriage 02-2-3/02-3-3 <= 1.15x, gedan-low 01-3-3/01-4-1 >= 0.70x — body-scale consistency)",
          bad == [], (bad, idle_rh))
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
            section_finishers(pg)
            section_ext(pg)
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
