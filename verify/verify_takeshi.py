"""verify_takeshi.py — headless verification for FIGHTING UNIVERSE v0.7.22
(Takeshi "Wall" Ono joins as a REAL fighter — the twentieth real
fighter, BROWSER ONLY — no APK. NO new engine kind and NO engine
change: every move is expressible with existing kinds.)

Runs against file://~/workspace/fighting-game/index.html in Chromium via
Playwright. Fresh page per load (100 sheets exhaust a reused headless
renderer).

Takeshi-specific driving notes (see MECHANICS.md §1.20):
- Grappler row (bible pick over tank): HP 115, walk 145, dmg x1.15
  (dealt = round(dmg*1.15)), jab 6f, long riot staff two-handed
  (reach 125-155), short belt baton holstered never drawn, NO
  projectile, no cross-up, no air dash. K = low/short staff strike.
- Slot mapping: S4 Furiage Uchi DP STRIKE (uppercut slot, feet
  planted, AA invuln 1-10f airborne only, -23, soft KD, chip); S2
  Harai Uke PARRY (cyclone slot, kind 'parry', high/mid only, never
  a reflect); S3 Arm-Bar Takedown COMMAND GRAB (slam slot, kind
  'throw', dmg 14, reach 85, hard KD); S1 Bo Rekka RUSH STRIKES
  (blast slots light+heavy, grappler rush shape, NOT a projectile).
- Dmg-0 uke block openers in atlas (A3-2, A4-1/2, B2-1, B4-1);
  B2/B4 finisher attIdx [1,2,3]. B finishers ALL STRIKES (no
  kinds, no knockdowns), foe never down (fight log E3).
- Parry probed three ways; S1 probed connect light/heavy + soft KD,
  whiff at 300px, zero projectiles spawned, blocked chip 2, chip
  never KO.
- EXTENSION RULE: 4 ext rects (02-1-4 dx-3, 02-3-3 dx-11,
  03-4-2 dy-6 staff tip up, 04-4-3 dx-8 dash spearhead); E4 ext
  renderer math both facings + plain idle; G body-scale A/B within
  0.80-1.10x idle, no exception. is_fx excludes near-white flash.

Checks:
  A. load bar — 104 assets (100 sheets + 4 stages), 104/104, 0 failed.
  B. roster — 42 cards, 20 REAL SPRITES, 22 SPRITE COMING, Takeshi REAL.
  C. data — TAKESHI_MOVES, cyclone kind 'parry', slam throw, blast
     pair rush strikes + chip, S4 chip, no projectile/armour/evade,
     stats, atlas 68/20, A/B damage, knockdowns ONLY on Soo-ah B2
     and ext Soo-ah A1/S4 + Rei B3/S1 + Takeshi B1/B3/S4/dash
     (20 atlases), margins (tight = ext frames only).
  D. fight start as Takeshi. E. every bible move + parry three ways +
     S1 rush/projectile/chip probes. E2 sweep hard vs S4 soft KD.
     E3 B finishers fight log. E4 ext renderer math.
     F. KO + REMATCH. G. pixels.

Usage: python3 verify/verify_takeshi.py [--headed]
Screenshots land in verify/shots_takeshi/.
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
SHOTS = os.path.join(HERE, "shots_takeshi")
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
      takeshi: [...document.querySelectorAll('.fcard')].map(c => c.textContent).find(t => t.includes('TAKESHI')) || '',
    })""")
    check("42 fighter cards on select screen", menu["cards"] == 42, menu["cards"])
    check("6 faction blocks", menu["factions"] == 6, menu["factions"])
    check("exactly 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae, Eun, Dong-hyuk, Rei, Kazuo, Mika, Takeshi)", menu["real"] == 20, menu["real"])
    check("22 SPRITE COMING stand-ins", menu["coming"] == 22, menu["coming"])
    check("Takeshi's card says REAL SPRITES", "REAL SPRITES" in menu["takeshi"], menu["takeshi"][:120])
    shot(pg, "b1-select-takeshi-real")


# ---------------------------------------------------------------- C: data
def section_data(pg):
    print("\n== C. Takeshi move data ==")
    d = pg.evaluate("""() => {
      const M = window.FG_MOVES['takeshi'];
      const S = window.FG_STATS_FOR('takeshi');
      const kinds = [...new Set(Object.values(M).map(m => m.kind))];
      const atlas = window.TAKESHI_ATLAS;
      const margins = atlas.frames.map(f => {
        const [x, y, w, h] = f.trimmed_in_cell || [0, 0, 512, 512];
        return { name: f.name, m: Math.min(x, y, 512 - (x + w), 512 - (y + h)) };
      });
      const adv = window.FG_ADV;
      // Additivity guards: knockdowns ride ONLY on Soo-ah's B2 (Takeshi
      // added none) and ext ONLY on Soo-ah's A1/S4 + Rei's B3/S1
      // (Takeshi added 4), across ALL 20 atlases.
      const atlases = { ember: window.EMBER_ATLAS, kage: window.KAGE_ATLAS,
        meilin: window.MEILIN_ATLAS, renji: window.RENJI_ATLAS,
        akira: window.AKIRA_ATLAS, yuki: window.YUKI_ATLAS,
        daichi: window.DAICHI_ATLAS, sora: window.SORA_ATLAS,
        kenji: window.KENJI_ATLAS, minjun: window.MINJUN_ATLAS,
        hana: window.HANA_ATLAS, tae: window.TAE_ATLAS,
        sooah: window.SOOAH_ATLAS, jae: window.JAE_ATLAS, eun: window.EUN_ATLAS,
        donghyuk: window.DONGHYUK_ATLAS, rei: window.REI_ATLAS,
        kazuo: window.KAZUO_ATLAS, mika: window.MIKA_ATLAS, takeshi: window.TAKESHI_ATLAS };
      const kdCarriers = [];
      const extCarriers = [];
      for (const [who, at] of Object.entries(atlases)) {
        if (!at) { kdCarriers.push(who + ':MISSING-ATLAS'); continue; }
        for (const a of at.animations) {
          if (a.knockdowns) kdCarriers.push(who + ':' + a.name + '=' + JSON.stringify(a.knockdowns));
          if (a.ext) extCarriers.push(who + ':' + a.name + '=' + JSON.stringify(a.ext));
        }
      }
      const takeshiKinds = Object.fromEntries(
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
        tight: margins.filter(f => f.m < 14),
        advJab1Hit: adv(M.jab1, true), advJab1Block: adv(M.jab1, false),
        advSweepBlock: adv(M.sweep, false), advUppercutBlock: adv(M.uppercut, false),
        advCycloneBlock: adv(M.cyclone, false),
        advBlastLightBlock: adv(M.blastLight, false), advBlastHeavyBlock: adv(M.blastHeavy, false),
        advCrouchHit: adv(M.crouchPunch, true), advCrouchBlock: adv(M.crouchPunch, false),
        advOverheadHit: adv(M.overhead, true), advOverheadBlock: adv(M.overhead, false),
        advStepKickHit: adv(M.stepKick, true), advStepKickBlock: adv(M.stepKick, false),
        kdCarriers, extCarriers, takeshiKinds, taeKinds,
        bDamage: Object.fromEntries(atlas.animations.filter(a => a.name.startsWith('special_combo')).map(a => [a.name, a.damage])),
        aDamage: Object.fromEntries(atlas.animations.filter(a => a.name.startsWith('simple_combo')).map(a => [a.name, a.damage])),
        idleTrim: atlas.frames.find(f => f.name === '04-movement-defense-1-4').trimmed_in_cell,
        walkTrim: atlas.frames.find(f => f.name === '05-walk-1-1').trimmed_in_cell,
      };
    }""")
    check("jab1 (A1 maede tsuki) is 6f startup (grappler class), +3 hit / -3 block, dmg 4, reach 150 (staff length)", d["jab1"]["startup"] == 6 and d["advJab1Hit"] == 3 and d["advJab1Block"] == -3 and d["jab1"]["dmg"] == 4 and d["jab1"]["reach"] == 150, (d["jab1"], d["advJab1Hit"], d["advJab1Block"]))
    check("jab2 (A1 nuki tsuki) is 7f, dmg 5, reach 155 (longest normal)", d["jab2"]["startup"] == 7 and d["jab2"]["dmg"] == 5 and d["jab2"]["reach"] == 155, d["jab2"])
    check("jab3 (A1 yoko uchi) is 9f, dmg 6, reach 145, NO knockdown (bible KD atlas-only)", d["jab3"]["startup"] == 9 and d["jab3"]["dmg"] == 6 and d["jab3"]["reach"] == 145 and not d["jab3"].get("knockdown"), d["jab3"])
    check("jab4 (A1 jodan uchi finisher) is a STRIKE, dmg 7, reach 140, NOT a throw, NO knockdown", d["jab4"]["kind"] != "throw" and d["jab4"]["dmg"] == 7 and d["jab4"]["reach"] == 140 and not d["jab4"].get("knockdown"), d["jab4"])
    check("kick1 (A2 short horizontal, choked grip) is 6f, dmg 5, reach 125 — K button is a staff strike, never a kick", d["kick1"]["startup"] == 6 and d["kick1"]["dmg"] == 5 and d["kick1"]["reach"] == 125 and d["kick1"]["kind"] == "normal", d["kick1"])
    check("kick4 (A2 gedan uchi finisher) is a STRIKE, dmg 7, LOW, reach 140, NO knockdown", d["kick4"]["kind"] != "throw" and d["kick4"]["dmg"] == 7 and d["kick4"]["height"] == "low" and d["kick4"]["reach"] == 140 and not d["kick4"].get("knockdown"), d["kick4"])
    check("sweep (gedan nuki tsuki, A3 frame 3) is LOW, hard knockdown, -14 on block, reach 155", d["sweep"]["height"] == "low" and d["sweep"]["knockdown"] == "hard" and d["advSweepBlock"] == -14 and d["sweep"]["reach"] == 155, (d["sweep"], d["advSweepBlock"]))
    check("overhead (jodan uchi, A1 hit 4) is 22f, reactable, TAGGED high, +2/-4", d["overhead"]["startup"] == 22 and d["overhead"]["height"] == "high" and d["advOverheadHit"] == 2 and d["advOverheadBlock"] == -4, (d["overhead"], d["advOverheadHit"], d["advOverheadBlock"]))
    check("crouch attack (S4 dip frame 03-4-1) is antiAir, +6/-3, dmg 9", d["crouchPunch"]["antiAir"] is True and d["advCrouchHit"] == 6 and d["advCrouchBlock"] == -3 and d["crouchPunch"]["dmg"] == 9, (d["crouchPunch"], d["advCrouchHit"], d["advCrouchBlock"]))
    check("stepKick (gedan uchi stepping in, A3 frame 1) is LOW staff, +2/-4, reach 150, NO knockdown", d["stepKick"]["height"] == "low" and d["advStepKickHit"] == 2 and d["advStepKickBlock"] == -4 and d["stepKick"]["reach"] == 150 and not d["stepKick"].get("knockdown"), (d["advStepKickHit"], d["advStepKickBlock"], d["stepKick"]))
    check("uppercut (S4 Furiage Uchi DP strike, feet planted) is AA-invulnerable 1-10f vs AIRBORNE only, -23 on block, soft KD, dmg 12, reach 140, chips", d["uppercut"]["antiAir"] and d["uppercut"]["invuln"] == {"vs": "air", "from": 0, "to": 9} and d["advUppercutBlock"] == -23 and d["uppercut"]["knockdown"] == "soft" and d["uppercut"]["dmg"] == 12 and d["uppercut"]["reach"] == 140 and d["uppercut"]["chip"] is True, (d["uppercut"], d["advUppercutBlock"]))
    check("cyclone slot (S2 Harai Uke) is kind 'parry', 8f/12f/26f, dmg 0, reach 0 — high/mid only, never a projectile reflect", d["cyclone"]["kind"] == "parry" and d["cyclone"]["startup"] == 8 and d["cyclone"]["active"] == 12 and d["cyclone"]["recovery"] == 26 and d["cyclone"]["dmg"] == 0 and d["cyclone"]["reach"] == 0, d["cyclone"])
    check("slam slot (S3 Arm-Bar Takedown) is a COMMAND GRAB, kind 'throw', 14f, dmg 14, reach 85, HARD knockdown, unblockable (grappler row)", d["slam"]["kind"] == "throw" and d["slam"]["startup"] == 14 and d["slam"]["dmg"] == 14 and d["slam"]["reach"] == 85 and d["slam"]["knockdown"] == "hard" and d["slam"]["unblockable"] is True, d["slam"])
    check("blastLight (S1 Bo Rekka light) is an advancing RUSH STRIKE, 12f/4f/20f, dmg 12, reach 145, -8 on block, soft KD, chips — NOT a projectile, no projSpeed (grappler rush shape)", d["blastLight"]["kind"] == "special" and d["blastLight"].get("rush") is True and not d["blastLight"].get("projSpeed") and d["blastLight"]["startup"] == 12 and d["blastLight"]["active"] == 4 and d["blastLight"]["recovery"] == 20 and d["blastLight"]["dmg"] == 12 and d["blastLight"]["reach"] == 145 and d["advBlastLightBlock"] == -8 and d["blastLight"]["knockdown"] == "soft" and d["blastLight"]["chip"] is True, (d["blastLight"], d["advBlastLightBlock"]))
    check("blastHeavy (S1 Bo Rekka heavy) is a RUSH STRIKE, 14f/4f/26f, dmg 14, reach 150, -10 on block, soft KD, chips — NOT a projectile", d["blastHeavy"]["kind"] == "special" and d["blastHeavy"].get("rush") is True and not d["blastHeavy"].get("projSpeed") and d["blastHeavy"]["startup"] == 14 and d["blastHeavy"]["recovery"] == 26 and d["blastHeavy"]["dmg"] == 14 and d["blastHeavy"]["reach"] == 150 and d["advBlastHeavyBlock"] == -10 and d["blastHeavy"]["knockdown"] == "soft" and d["blastHeavy"]["chip"] is True, (d["blastHeavy"], d["advBlastHeavyBlock"]))
    check("NO projectile kind anywhere in his move table (staff is melee only)", "projectile" not in d["kinds"], d["kinds"])
    check("NO armour/evade kind anywhere (S2 is a parry)", not ({"armour", "evade"} & set(d["kinds"])) and "parry" in d["kinds"], d["kinds"])
    check("chip on blocked S1 rekka AND S4 Furiage Uchi (both chip 2, never KO)", d["blastLight"]["chip"] is True and d["blastHeavy"]["chip"] is True and d["uppercut"]["chip"] is True, None)
    check("stats: HP 115, walk 145, dmg x1.15, NO air dash, crossup FALSE (grappler row)", d["stats"] == {"hp": 115, "walk": 145, "jumpV": -660, "dmgMul": 1.15, "airDash": False, "crossup": False}, d["stats"])
    check("atlas: 68 frames", d["frames"] == 68, d["frames"])
    check("atlas: 20 animations", len(d["anims"]) == 20, d["anims"])
    check("frame-fit margins >= 14px except exactly the 4 ext frames (02-1-4, 02-3-3, 03-4-2, 04-4-3 — EXTENSION RULE)",
          sorted(f["name"] for f in d["tight"]) == ["02-special-combos-1-4", "02-special-combos-3-3", "03-special-moves-4-2", "04-movement-defense-4-3"], d["tight"])
    check("walk frame 1 IS the idle cell (trimmed boxes identical)", d["walkTrim"] == d["idleTrim"], (d["walkTrim"], d["idleTrim"]))
    check("A/B damage arrays match the bible (A1 [4,5,6,7], A2 [5,5,7,7], A3 [5,0,7,8], A4 [0,0,7,6], B1 [6,6,7,9], B2 [0,6,7,8], B3 [6,6,7,9], B4 [0,6,7,8] — dmg-0 uke blocks)",
          d["bDamage"] == {"special_combo_1_takeshi_shiho_kon": [6, 6, 7, 9],
                           "special_combo_2_takeshi_harai_flow": [0, 6, 7, 8],
                           "special_combo_3_takeshi_riot_line": [6, 6, 7, 9],
                           "special_combo_4_takeshi_taisabaki_turn": [0, 6, 7, 8]}
          and d["aDamage"] == {"simple_combo_1_takeshi_chudan_line": [4, 5, 6, 7],
                               "simple_combo_2_takeshi_short_grip": [5, 5, 7, 7],
                               "simple_combo_3_takeshi_gedan_line": [5, 0, 7, 8],
                               "simple_combo_4_takeshi_uke_counter": [0, 0, 7, 6]}, (d["bDamage"], d["aDamage"]))
    check("knockdowns ride ONLY on Soo-ah's B2 across all 20 atlases (Takeshi added none — additivity guard)",
          d["kdCarriers"] == ['sooah:special_combo_2_sooah_attack_by_drawing=["","","","hard"]'], d["kdCarriers"])
    check("ext rects ride ONLY on Soo-ah A1/S4, Rei B3/S1 and Takeshi B1/B3/S4/dash across all 20 atlases",
          d["extCarriers"] == ['sooah:simple_combo_1_sooah_straight_lead=[null,{"w":529,"h":512,"dx":-9,"dy":0},null,null]',
                               'sooah:special_4_sooah_rising_scoop=[null,{"w":512,"h":519,"dx":0,"dy":-7},{"w":512,"h":521,"dx":0,"dy":-9}]',
                               'rei:special_combo_3_rei_nukiuchi=[null,null,{"w":512,"h":526,"dx":0,"dy":-14},null]',
                               'rei:special_1_rei_nukitsuke_rekka=[null,{"w":519,"h":512,"dx":-3,"dy":0},null]',
                               'takeshi:special_combo_1_takeshi_shiho_kon=[null,null,null,{"w":518,"h":512,"dx":-3,"dy":0}]',
                               'takeshi:special_combo_3_takeshi_riot_line=[null,null,{"w":533,"h":512,"dx":-11,"dy":0},null]',
                               'takeshi:special_4_takeshi_furiage_uchi=[null,{"w":512,"h":518,"dx":0,"dy":-6},null]',
                               'takeshi:dash_forward=[null,null,{"w":527,"h":512,"dx":-8,"dy":0},null]'], d["extCarriers"])
    check("Takeshi's B strings carry NO kinds (all strikes — the grab is S3, not a finisher frame)",
          all(v is None for v in d["takeshiKinds"].values()) and len(d["takeshiKinds"]) == 4, d["takeshiKinds"])
    check("Tae's B-kinds unchanged (guard against a shared-atlas edit)",
          d["taeKinds"] == {"special_combo_1_tae_deulbaejigi_chain": ["", "", "throw", "throw"],
                            "special_combo_2_tae_hook_hip_exchange": ["", "", "", "throw"],
                            "special_combo_3_tae_bull_charge": ["", "", "", "throw"],
                            "special_combo_4_tae_wrestlers_turn": None}, d["taeKinds"])
    check("airKick (downward jodan uchi at the apex) is NOT a cross-up, active until landing, dmg 9", not d["airKick"].get("crossup") and d["airKick"]["active"] == 99 and d["airKick"]["dmg"] == 9, d["airKick"])
    check("airJab is anti-air capable, dmg 5", d["airJab"]["antiAir"] is True and d["airJab"]["dmg"] == 5, d["airJab"])

def start_takeshi_fight(pg):
    """From the fighter-select screen (already on step 1), pick Takeshi
    and start a VS CPU fight. The card index is found from the DOM,
    not hardcoded. Returns True when phase == 'fight'."""
    idx = pg.evaluate("() => [...document.querySelectorAll('.fcard')].findIndex(c => c.textContent.includes('TAKESHI'))")
    pg.click(f".fcard >> nth={idx}")
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(400)
    pg.click("text=/FIGHT ON/")
    return wait_phase(pg, "fight", timeout=10000)


def section_fight_start(pg):
    print("\n== D. fight start as Takeshi ==")
    ok = start_takeshi_fight(pg)
    check("fight starts (phase fight)", ok, phase(pg))
    pg.wait_for_timeout(300)
    st = pg.evaluate("""() => {
      const G = window.__FG, p1 = G.p1;
      const anims = Object.keys(p1.anims || {});
      const texOk = anims.every(n => p1.anims[n].frames.every(fr => fr.tex));
      return { p1: p1.def.key, sprite: p1.def.sprite, anims: anims.length,
               texOk, idleTex: !!(p1.anims.idle && p1.anims.idle.frames[0] && p1.anims.idle.frames[0].tex) };
    }""")
    check("p1 is takeshi, sprite real", st["p1"] == "takeshi" and st["sprite"] == "real", st)
    check("all 20 atlas animations built", st["anims"] == 20, st["anims"])
    check("every animation frame has a loaded texture", st["texOk"] and st["idleTex"], st)
    shot(pg, "d1-takeshi-fight-idle")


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

  // Sweep (down + kick): rear hook to the body, A2 frame 3 (low body punch).
  reset(); p1.input.down=true; p1.tryKick(); p1.input.down=false;
  await sleep(60); out.a3 = { ...snap(), anim: p1.anim && p1.anim.name };
  await sleep(700); out.a3hp = p2.hp; out.a3state = p2.state; await waitIdle();

  // StepKick (toward + kick): cross to the body stepping in, A3 frame 2.
  reset(); p1.input.right=true; p1.tryKick(); p1.input.right=false;
  await sleep(60); out.a4 = { ...snap() };
  await sleep(700); out.a4hp = p2.hp; await waitIdle();

  // Crouch attack (down + punch, S4 dip frame) and overhead
  // (toward + punch, lead hook A2 hit 1).
  reset(); p1.input.down=true; p1.tryPunch(); p1.input.down=false;
  await sleep(60); out.crouch = { ...snap() };
  await sleep(700); out.crouchHp = p2.hp; await waitIdle();
  reset(); p1.input.right=true; p1.tryPunch(); p1.input.right=false;
  await sleep(60); out.overhead = { ...snap() };
  await sleep(700); out.overheadHp = p2.hp; await waitIdle();

  // S4 — Rear Uppercut (L alone, uppercut slot): the DP STRIKE
  // (rising punch, feet STAY PLANTED).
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

  // S2 — Slip Counter (away + L, cyclone slot): the PARRY.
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

  // S1 — Circuit Rekka light (toward + L, blastLight slot):
  // advancing RUSH STRIKE, reach 120, soft KD, NO projectile spawned.
  reset(); p2.x=500; const hpS3 = p2.hp; const projBefore = G.projectiles.length; p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(450); out.s3light = { ...snap(), hpLost: hpS3 - p2.hp, projSpawned: G.projectiles.length - projBefore };
  await sleep(900); await waitIdle();

  // S1 heavy (down + toward + L, blastHeavy slot): heavier rekka.
  reset(); p2.x=500; const hpS3h = p2.hp; p1.input.down=true; p1.input.right=true; p1.trySpecial(p2); p1.input.down=false; p1.input.right=false;
  await sleep(450); out.s3heavy = { ...snap(), hpLost: hpS3h - p2.hp };
  await sleep(900); await waitIdle();

  // S1 whiff — from dist 300 (reach 120 + 34 + rush advance ~17):
  // must whiff, no damage, foe stays idle.
  reset(); p1.x=300; p2.x=600; const hpS3w = p2.hp; p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(450); out.s3whiff = { ...snap(), hpLost: hpS3w - p2.hp };
  await sleep(900); await waitIdle();

  // S3 — Clinch (down + L, slam slot): the COMMAND GRAB.
  reset(); p2.x=460; const hpS2 = p2.hp; p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
  await sleep(450); out.s2 = { ...snap(), hpLost: hpS2 - p2.hp };
  await sleep(900); await waitIdle();

  // S3 whiff — from dist 200 (reach 80 + 10 = 90): must whiff.
  reset(); p1.x=400; p2.x=600; const hpS2w = p2.hp; p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
  await sleep(450); out.s2whiff = { ...snap(), hpLost: hpS2w - p2.hp };
  await sleep(900); await waitIdle();

  // Throw (J+K) — uses the S3 clinch tie-up pose as the grab pose.
  reset(); p1.x=400; p2.x=460; p1.tryThrow();
  await sleep(250); out.throwM = { ...snap(), hpLost: p2.maxHp - p2.hp };
  await sleep(900); await waitIdle();

  // Air kick — cross-up jab at the apex (K is still a punch).
  reset(); const hpAir = p2.hp; p1.tryJump();
  let airNow=false;
  for (let i=0;i<120;i++){ if (p1.air) { airNow=true; break; } await sleep(3); }
  const airStarted = p1.startAirMove('airKick');
  await sleep(1100);
  out.airkick = { airNow, airStarted, airMove: p1.airMoveName,
                  anim: p1.anim && p1.anim.name, hpLost: hpAir - p2.hp };
  await waitIdle();

  // Chip: blocked S1 rekka chips 2 and S4 Rear Uppercut chips 2;
  // chip NEVER KOs (p2 at 2 HP blocked S1 stays alive).
  reset(); p2.x=500; const hpChip1 = p2.hp;
  p2.input={up:false,down:false,left:false,right:false,block:true};
  p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(500); out.chipS1 = { hpLost: hpChip1 - p2.hp, p2state: p2.state };
  await waitIdle();
  reset(); p2.x=460; const hpChip4 = p2.hp;
  p2.input={up:false,down:false,left:false,right:false,block:true};
  p1.trySpecial(p2);
  await sleep(500); out.chipS4 = { hpLost: hpChip4 - p2.hp, p2state: p2.state };
  await waitIdle();
  reset(2); p2.x=500;
  p2.input={up:false,down:false,left:false,right:false,block:true};
  p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(500); out.chipNoKo = { p2hp: p2.hp, p2state: p2.state };
  await waitIdle();

  // B1-B4 — finishers: make p2 reel with a jab, then L, four times.
  out.finishers = [];
  const finNames = ['special_combo_1_takeshi_shiho_kon','special_combo_2_takeshi_harai_flow','special_combo_3_takeshi_riot_line','special_combo_4_takeshi_taisabaki_turn'];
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
    held D (120ms, ~17px at 145px/s): knockback pushes the foe 22px
    (light) / 30px (medium) per hit and his staff reach is LONG
    (125-155), so knockback never strands a hit. D is released and
    p1.input.right cleared explicitly before each press, because
    tryPunch/tryKick read a held toward-direction as
    overhead/stepKick. The combo window is 300ms; poll + 120ms walk
    + press lands inside it."""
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
  // S4 Rear Uppercut (L alone): SOFT KD.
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
    check("sweep plays (gedan nuki tsuki, A3 frame 3), foe down in HARD-KD time (downF ~52)",
          r["sweep"]["move"] == "sweep" and r["sweep"]["anim"] == "simple_combo_3_takeshi_gedan_line" and r["sweep"]["downF"] is not None and 45 <= r["sweep"]["downF"] <= 54, r["sweep"])
    check("S4 Furiage Uchi plays (uppercut slot, DP strike), foe down in SOFT-KD time (downF ~40)",
          r["s4"]["move"] == "uppercut" and r["s4"]["anim"] == "special_4_takeshi_furiage_uchi" and r["s4"]["downF"] is not None and 30 <= r["s4"]["downF"] <= 44, r["s4"])
    check("control: the normal throw is HARD (downF ~52) read the same way",
          r["throwCtl"]["downF"] is not None and 45 <= r["throwCtl"]["downF"] <= 54, r["throwCtl"])
    shot(pg, "e2-takeshi-kd")


# ---------------------------------------------------------------- E3: B finishers + B2 knockdown strike (fight log)
# All four B finishers are strikes, none knocks down. The proof is
# the FIGHT LOG slice for each finisher: hit events
# (kind/knockdown/attIdx), and the absence of knockdown/tech/throw
# events. No dmg-0 openers — all four hits land, attIdx [0,1,2,3].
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
    MUL = 1.15
    fin_names = {1: "special_combo_1_takeshi_shiho_kon", 2: "special_combo_2_takeshi_harai_flow",
                 3: "special_combo_3_takeshi_riot_line", 4: "special_combo_4_takeshi_taisabaki_turn"}
    fin_dmg = {1: [6, 6, 7, 9], 2: [0, 6, 7, 8], 3: [6, 6, 7, 9], 4: [0, 6, 7, 8]}
    fin_idx = {1: [0, 1, 2, 3], 2: [1, 2, 3], 3: [0, 1, 2, 3], 4: [1, 2, 3]}
    for c in fin:
        exp = sum(jround(dd * MUL) for dd in fin_dmg[c["n"]] if dd > 0)
        check(f"B{c['n']} finisher lands {exp} HP (all damaging hits connect, foe NEVER down)",
              c["ok"] and c["started"] and c["anim"] == fin_names[c["n"]]
              and c["downDuring"] is False and c["hpLost"] == exp, c)
    for c in fin:
        check(f"B{c['n']} hits are plain strikes in the fight log (kind 'special', no knockdown, attIdx {fin_idx[c['n']]})",
              [h["attIdx"] for h in c.get("hits", [])] == fin_idx[c["n"]]
              and all(h["kind"] == "special" and h["knockdown"] is None
                      and h["attAnim"] == fin_names[c["n"]] for h in c.get("hits", [])), c.get("hits"))
        check(f"B{c['n']} produces NO knockdown event, NO tech/throw event, no knockdowns array",
              c.get("kdEvents") == [] and c.get("techEvents") == 0 and c.get("throwEvents") == 0
              and c.get("knockdowns") is None, c)
    shot(pg, "e3-takeshi-b-finishers")


# ---------------------------------------------------------------- E4: Extension Rule renderer math
# Four Takeshi frames carry ext rects: 02-1-4 B1 thrust (dx-3),
# 02-3-3 B3 thrust (dx-11), 03-4-2 S4 staff tip (dy-6, up),
# 04-4-3 dash spearhead (dx-8). Assert ext math both facings for
# the B3 thrust, the up-extension pivot, and plain idle unchanged.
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
    extRight: grab('special_combo_3_takeshi_riot_line', 2, 1),
    extLeft: grab('special_combo_3_takeshi_riot_line', 2, -1),
    extUp: grab('special_4_takeshi_furiage_uchi', 1, 1),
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
        check(f"ext frame (B3 thrust 02-3-3) facing {facing:+d}: source rect = cell + (-11,0), 533x512; dest = ext x SCALE; pivot on fighter x",
              c["ext"] == {"w": 533, "h": 512, "dx": -11, "dy": 0}
              and c["sx"] == c["cellSx"] - 11 and c["sy"] == c["cellSy"]
              and c["sw"] == 533 and c["sh"] == 512
              and abs(c["dw"] - 533 * SCALE) < 0.01 and abs(c["dh"] - 512 * SCALE) < 0.01
              and abs(c["ax"] - 267 / 533) < 1e-9 and abs(c["ay"] - 478 / 512) < 1e-9
              and abs(pivot_x - c["x"]) < 0.01 and c["drawY"] == c["feetY"]
              and c["flipX"] == (facing < 0), (c, pivot_x))
    c = r["extUp"]
    check("ext frame (S4 furiage 03-4-2, extends up): source rect = cell + (0,-6), 512x518; pivot ay = 484/518",
          c["ext"] == {"w": 512, "h": 518, "dx": 0, "dy": -6}
          and c["sx"] == c["cellSx"] and c["sy"] == c["cellSy"] - 6
          and c["sw"] == 512 and c["sh"] == 518
          and abs(c["dh"] - 518 * SCALE) < 0.01
          and abs(c["ay"] - 484 / 518) < 1e-9 and c["drawY"] == c["feetY"], c)
    for key, facing in (("plainRight", 1), ("plainLeft", -1)):
        c = r[key]
        check(f"plain frame (idle) facing {facing:+d}: exact old 512-cell math (no ext, dest 512xSCALE, ax 0.5, ay 478/512)",
              c["ext"] is None and c["sx"] == c["cellSx"] and c["sy"] == c["cellSy"]
              and c["sw"] == 512 and c["sh"] == 512
              and abs(c["dw"] - 512 * SCALE) < 0.01 and abs(c["dh"] - 512 * SCALE) < 0.01
              and c["ax"] == 0.5 and abs(c["ay"] - 478 / 512) < 1e-9
              and c["drawX"] == c["x"] and c["drawY"] == c["feetY"]
              and c["flipX"] == (facing < 0), c)
    shot(pg, "e4-takeshi-ext")


def section_moves(pg):
    print("\n== E. every bible move runs ==")
    freeze_reset(pg)
    a1 = run_chain(pg, "tryPunch")
    a2 = run_chain(pg, "tryKick")
    r = pg.evaluate(MOVES_JS)
    r["a1"] = a1
    r["a2"] = a2
    # Expected HP from the atlas (JS Math.round: int(x+0.5)), x1.15.
    # A1: 5+6+7+8 = 26. A2: 6+6+8+8 = 28.
    jround = lambda x: int(x + 0.5)
    expA1 = sum(jround(dd * 1.15) for dd in [4, 5, 6, 7])
    expA2 = sum(jround(dd * 1.15) for dd in [5, 5, 7, 7])
    check(f"A1 Chudan Line chain plays (4 hits, {expA1} HP: maede/nuki/yoko/jodan, no knockdown)", r["a1"]["anim"] == "simple_combo_1_takeshi_chudan_line" and r["a1"]["hits"] == 4 and r["a1"]["hpLost"] == expA1 and r["a1"]["p2state"] != "down", r["a1"])
    check(f"A2 Short Grip chain plays (4 hits, {expA2} HP: short horizontal/short thrust/furiage/gedan — K is staff, no knockdown)", r["a2"]["anim"] == "simple_combo_2_takeshi_short_grip" and r["a2"]["hits"] == 4 and r["a2"]["hpLost"] == expA2 and r["a2"]["p2state"] != "down", r["a2"])
    check("sweep plays (gedan nuki tsuki, A3 frame 3), 10 HP, foe down", r["a3"]["move"] == "sweep" and r["a3"]["anim"] == "simple_combo_3_takeshi_gedan_line" and r["a3state"] == "down" and (r["a3"]["p2max"] - r["a3hp"]) == 10, (r["a3"], r["a3hp"], r["a3state"]))
    check("stepKick plays (gedan uchi stepping in, A3 frame 1), 9 HP, no knockdown", r["a4"]["move"] == "stepKick" and r["a4"]["anim"] == "simple_combo_3_takeshi_gedan_line" and (r["a4"]["p2max"] - r["a4hp"]) == 9, (r["a4"], r["a4hp"]))
    check("crouch attack plays (S4 dip frame), 10 HP", r["crouch"]["move"] == "crouchPunch" and r["crouch"]["anim"] == "special_4_takeshi_furiage_uchi" and (r["crouch"]["p2max"] - r["crouchHp"]) == 10, (r["crouch"], r["crouchHp"]))
    check("overhead plays (jodan uchi, A1 hit 4), 12 HP", r["overhead"]["move"] == "overhead" and r["overhead"]["anim"] == "simple_combo_1_takeshi_chudan_line" and (r["overhead"]["p2max"] - r["overheadHp"]) == 12, (r["overhead"], r["overheadHp"]))
    check("S4 Furiage Uchi plays (uppercut slot, DP strike, feet planted), hits grounded foe for 14 HP", r["s1"]["move"] == "uppercut" and r["s1"]["anim"] == "special_4_takeshi_furiage_uchi" and r["s1"]["hpLost"] == 14, r["s1"])
    check("S4 Furiage Uchi hits a JUMPING opponent (anti-air — the DP strike, not a grab)", r["s1aa"]["move"] == "uppercut" and r["s1aa"]["p2wasAir"] and r["s1aa"]["hpLost"] == 14, r["s1aa"])
    check("S2 Harai Uke CATCHES the mid jab (attacker stunned, no damage either way, 'parry' logged)",
          r["s2catch"]["inWindow"] and r["s2catch"]["p1move"] == "cyclone" and r["s2catch"]["p1anim"] == "special_2_takeshi_harai_uke"
          and r["s2catch"]["p1hpLost"] == 0 and r["s2catch"]["p2hpLost"] == 0
          and r["s2catch"]["parryLogged"] == 1 and r["s2catch"]["p2stunF"] > 0, r["s2catch"])
    check("S2 Harai Uke does NOT catch a low sweep (p1 takes it, no 'parry' event — weak against lows)",
          r["s2low"]["p1hpLost"] > 0 and r["s2low"]["parryLogged"] == 0, r["s2low"])
    check("S2 Harai Uke is over after its window (a later jab connects, p1 takes damage)",
          r["s2late"]["p1hpLost"] > 0, r["s2late"])
    check("S1 Bo Rekka light plays (blastLight slot, rush strike) at 100px, 14 HP, foe down (soft KD), ZERO projectiles spawned", r["s3light"]["move"] == "blastLight" and r["s3light"]["anim"] == "special_1_takeshi_bo_rekka" and r["s3light"]["hpLost"] == 14 and r["s3light"]["p2state"] == "down" and r["s3light"]["projSpawned"] == 0, r["s3light"])
    check("S1 Bo Rekka heavy plays (blastHeavy slot, heavier rekka), 16 HP, foe down (soft KD)", r["s3heavy"]["move"] == "blastHeavy" and r["s3heavy"]["anim"] == "special_1_takeshi_bo_rekka" and r["s3heavy"]["hpLost"] == 16 and r["s3heavy"]["p2state"] == "down", r["s3heavy"])
    check("S1 Bo Rekka WHIFFS at 300px (no damage, foe stays idle, no projectile)", r["s3whiff"]["move"] == "blastLight" and r["s3whiff"]["hpLost"] == 0 and r["s3whiff"]["p2state"] == "idle", r["s3whiff"])
    check("S3 Arm-Bar Takedown plays (slam slot, COMMAND GRAB), connects at close range, 16 HP, foe down", r["s2"]["move"] == "slam" and r["s2"]["anim"] == "special_3_takeshi_arm_bar_takedown" and r["s2"]["hpLost"] == 16 and r["s2"]["p2state"] == "down", r["s2"])
    check("S3 Arm-Bar Takedown WHIFFS out of range (no damage, foe stays idle)", r["s2whiff"]["move"] == "slam" and r["s2whiff"]["hpLost"] == 0 and r["s2whiff"]["p2state"] == "idle", r["s2whiff"])
    check("blocked S1 Bo Rekka chips 2", r["chipS1"]["hpLost"] == 2, r["chipS1"])
    check("blocked S4 Furiage Uchi chips 2", r["chipS4"]["hpLost"] == 2, r["chipS4"])
    check("S1 chip NEVER KOs (blocked at 2 HP, foe stays alive)", r["chipNoKo"]["p2hp"] >= 1 and r["chipNoKo"]["p2state"] != "down", r["chipNoKo"])
    check("throw plays (S3 arm-bar reach pose as the grab pose), 16 HP, foe down", r["throwM"]["move"] == "throw" and r["throwM"]["anim"] == "special_3_takeshi_arm_bar_takedown" and r["throwM"]["hpLost"] == 16 and r["throwM"]["p2state"] == "down", r["throwM"])
    check("air kick works (downward jodan uchi at the apex, 10 HP)",
          r["airkick"]["airNow"] and r["airkick"]["airStarted"] and r["airkick"]["airMove"] == "airKick" and r["airkick"]["hpLost"] == 10, r["airkick"])
    for i, f in enumerate(r["finishers"]):
        check(f"B{i+1} finisher plays ({f['expect'].split('_takeshi_')[-1]})",
              f["reeling"] and f["finisher"] and f["anim"] == f["expect"], f)
    shot(pg, "e1-takeshi-moves-done")

# ---------------------------------------------------------------- F: fight to KO
def section_ko(browser, pg):
    print("\n== F. fight to KO as Takeshi ==")
    # Fresh page for the second load: at 100 sheets, reloading in the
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
    ok = start_takeshi_fight(pg)
    check("second fight starts (phase fight)", ok, phase(pg))
    pg.evaluate("() => { const G = window.__FG; G.cpuManual = true; G.cpuThink = 100000; }")
    mash_until_round_end(pg)
    pg.wait_for_timeout(300)
    s = state(pg)
    check("round 1 won for real (p2 KO'd by Takeshi chains)", s["p2"]["hp"] == 0 or s["wins"][0] == 1, (s["p2"]["hp"], s["wins"]))
    shot(pg, "f1-takeshi-ko")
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
    # Takeshi is_fx: near-white flash/shimmer only (armour trim blue).
    fx = (rgb[:, :, 0] > 210) & (rgb[:, :, 1] > 210) & (rgb[:, :, 2] > 210)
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
    for s in sheets:
        img = Image.open(os.path.join(ROOT, "assets/takeshi", s + ".png")).convert("RGBA")
        arr = np.array(img).astype(int)
        vis = arr[:, :, 3] > 10
        total_magenta += int(((arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255) & vis).sum())
        # His sheets are on pure black (no keying); FILL check is
        # magenta-only (stage never shows through).
    check("zero pure-magenta pixels in his 5 sheets", total_magenta == 0, total_magenta)
    # Idle cell = 04-movement-defense R1C4: sole on ground.
    img04 = np.array(Image.open(os.path.join(ROOT, "assets/takeshi/04-movement-defense.png")).convert("RGBA"))
    idle = img04[0:512, 3 * 512:4 * 512]
    mask = idle[:, :, 3] > 10
    rows = np.where(mask[:, 100:412].any(axis=1))[0]
    sole = int(rows.max()) if len(rows) else -1
    check("Takeshi idle sole sits on the ground (y >= 470)", sole >= 470, sole)
    # Walk frame 1 pixel-identical to idle.
    img05 = np.array(Image.open(os.path.join(ROOT, "assets/takeshi/05-walk.png")).convert("RGBA"))
    walk1 = img05[0:512, 0:512]
    check("walk frame 1 is pixel-identical to the idle cell", bool((walk1 == idle).all()), int((walk1 != idle).sum()))
    # Extension Rule body scale: robust heights vs idle.
    idle_rh = robust_h(idle)
    img01 = np.array(Image.open(os.path.join(ROOT, "assets/takeshi/01-simple-combos.png")).convert("RGBA"))
    img02 = np.array(Image.open(os.path.join(ROOT, "assets/takeshi/02-special-combos.png")).convert("RGBA"))
    img03 = np.array(Image.open(os.path.join(ROOT, "assets/takeshi/03-special-moves.png")).convert("RGBA"))
    shot_rh = robust_h(img03[0:512, 1 * 512:2 * 512])  # 03-1-2, S1 rekka swing at full extension
    check("S1 swing frame 03-1-2 body is near idle-sized (robustH >= 80% of idle — staff extended, body not shrunk; crouched rekka pose)",
          shot_rh >= 0.80 * idle_rh, (shot_rh, idle_rh))
    # Measured at build (idle robustH 347): every A/B frame within
    # 0.86-1.07x idle, no exception needed.
    bad = []
    for img, tag in ((img01, "01"), (img02, "02")):
        for r_ in range(4):
            for c_ in range(4):
                name = f"{tag}-{r_+1}-{c_+1}"
                rh = robust_h(img[r_ * 512:(r_ + 1) * 512, c_ * 512:(c_ + 1) * 512])
                if not (0.80 * idle_rh <= rh <= 1.10 * idle_rh):
                    bad.append((name, rh))
    check("every A/B strike frame robustH within 0.80-1.10x idle (body-scale consistency, no exception)",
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
