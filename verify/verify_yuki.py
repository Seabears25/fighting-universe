#!/usr/bin/env python3
"""verify_yuki.py — headless verification for FIGHTING UNIVERSE v0.7.6
(Yuki "Snow" Tanaka joins as a REAL fighter — the fourth real fighter
after Mei-Lin, Renji and Akira, following their proof runs exactly,
BROWSER ONLY — no APK).

Runs against file://~/workspace/fighting-game/index.html in Chromium via
Playwright. Same driving notes as verify_akira.py: p1 is the keyboard
player, p2 (CPU) is frozen with window.__FG.cpuManual = true and held
inputs; menu navigation is real clicks on the VDom buttons; the game runs
a fixed 60 Hz step, so 1 update = 1 frame.

Yuki-specific driving notes (see MECHAINCS.md §1.6):
- A1/A2 chain throws are REAL kind-'throw' grabs (jab4/kick4). Knockback
  pushes the foe out of the 85px grab range, so the driver walks p1
  forward (~150ms of held D) between hits, with input.right RELEASED
  before each press — tryPunch/tryKick read input.right as toward and
  would fire overhead/stepKick instead of the chain. Chains start at
  distance 60 (p2.x=460).
- S4 Koshinage is the DP STRIKE (not a grab): the S4 anti-air check
  jumps p2 and asserts the DP hits while p2 is airborne.
- The blast pair is SPLIT: blastLight is the advancing rush strike,
  blastHeavy is the S1 Kotegaeshi command grab — both use the S1 anim.

Checks:
  A. load bar — 104 assets (100 sheets + 4 stages), 104/104 done, 0 failed,
     menu opens.
  B. roster — 42 cards, 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji,
     Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae), 22 SPRITE COMING, Yuki's card says REAL SPRITES.
  C. data — YUKI_MOVES frame data (jab1 6f +2/-2, jab3 7f +2/-2, jab4
     kind 'throw' reach 85, kick4 kind 'throw' reach 85, sweep low
     hard KD -12 on block, overhead 20f reactable, S4 Koshinage DP
     AA invuln 1-10f -20 on block, cyclone kind 'parry', slam S3
     Shihonage kind 'throw' reach 85, blastLight S1 rush reach 130
     -8 block, blastHeavy S1 Kotegaeshi grab kind 'throw' reach 85 —
     NO projectile anywhere in her table), stats (HP 115, walk 145,
     dmg x1.15, no air dash, no crossup), atlas 68 frames / 20
     animations all present, frame-fit margins >= 10px on every cell.
     v0.7.6: the B-string finishers carry per-frame kinds (B1 hits 2-4,
     B2 hit 4, B3 hits 3-4, B4 hit 3 are 'throw'), B2's hit-3 strike
     hitstun is tuned 20f -> 10f, and NO other fighter's atlas carries
     kinds (their finishers stay strikes).
  D. fight start — VS CPU as Yuki, real sprite, all 20 atlas
     animations built with non-null textures.
  E. every move runs — A1 punch chain incl. the iriminage grab (4 hits,
     foe down, 14 dmg), A2 kick chain incl. the shihonage grab (4 hits,
     foe down, 14 dmg), A3 sweep, A4 step kick, S4 Koshinage (uppercut
     slot, AA anim, hits a JUMPING opponent), S1 Kotegaeshi grab
     (blastHeavy slot, command grab, hits), S1 rush light (blastLight
     slot, rushes forward, hits), S3 Shihonage grab (slam slot,
     command grab, hits), S2 Ukenagashi parry (catches a high strike:
     attacker stunned 30f, no damage), B1-B4 finishers in order,
     crouch attack, overhead, throw. Each asserted on the real
     moveName / atlas animation name and the HP effect.
     v0.7.6: each B-string finisher throw is proven a REAL grab —
     in-range success (foe down on a throw frame, strikes + throw HP),
     B2 tech (press inside the 8f window: no knockdown, strikes-only
     HP, tech push-apart), B1 whiff (out of range: no damage, no
     knockdown). Expected HP is computed from the atlas, not hardcoded.
  F. full fight to KO as Yuki (round 1 mashed for real, round 2
     scripted), REMATCH panel, zero console/page errors, zero failed
     requests.
  G. pixels — zero pure-magenta pixels in her 5 sheets, idle sole on
     the ground (04 R1C4).

Usage: python3 verify/verify_yuki.py [--headed]
Screenshots land in verify/shots_yuki/.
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
SHOTS = os.path.join(HERE, "shots_yuki")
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
      yuki: [...document.querySelectorAll('.fcard')].map(c => c.textContent).find(t => t.includes('YUKI')) || '',
    })""")
    check("42 fighter cards on select screen", menu["cards"] == 42, menu["cards"])
    check("6 faction blocks", menu["factions"] == 6, menu["factions"])
    check("exactly 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae, Eun, Dong-hyuk, Rei, Kazuo, Mika, Takeshi)", menu["real"] == 20, menu["real"])
    check("22 SPRITE COMING stand-ins", menu["coming"] == 22, menu["coming"])
    check("Yuki's card says REAL SPRITES", "REAL SPRITES" in menu["yuki"], menu["yuki"][:120])
    shot(pg, "b1-select-yuki-real")


# ---------------------------------------------------------------- C: data
def section_data(pg):
    print("\n== C. Yuki move data ==")
    d = pg.evaluate("""() => {
      const M = window.FG_MOVES['yuki'];
      const S = window.FG_STATS_FOR('yuki');
      const kinds = [...new Set(Object.values(M).map(m => m.kind))];
      const atlas = window.YUKI_ATLAS;
      const margins = atlas.frames.map(f => {
        const [x, y, w, h] = f.trimmed_in_cell || [0, 0, 512, 512];
        return Math.min(x, y, 512 - (x + w), 512 - (y + h));
      });
      const adv = window.FG_ADV;
      // v0.7.6 — per-frame kind on the B-string finishers: a frame whose
      // kinds entry is 'throw' resolves as a real grab. Every other
      // fighter's atlas must carry NO kinds entry (their finishers stay
      // strikes, exactly as before).
      const bAnims = atlas.animations.filter(a => a.name.startsWith('special_combo'));
      const bKinds = Object.fromEntries(bAnims.map(a => [a.name, a.kinds || null]));
      const bHitstun = Object.fromEntries(bAnims.map(a => [a.name, a.hitstun || null]));
      const otherKinds = ['EMBER_ATLAS', 'KAGE_ATLAS', 'MEILIN_ATLAS', 'RENJI_ATLAS', 'AKIRA_ATLAS']
        .map(k => [k, (window[k].animations || []).filter(a => a.kinds).map(a => a.name)]);
      return {
        jab1: M.jab1, jab3: M.jab3, jab4: M.jab4, kick4: M.kick4, sweep: M.sweep, uppercut: M.uppercut, cyclone: M.cyclone,
        slam: M.slam, blastLight: M.blastLight, blastHeavy: M.blastHeavy,
        overhead: M.overhead, throwM: M.throw, airKick: M.airKick, stats: S, kinds,
        frames: atlas.frames.length, anims: atlas.animations.map(a => a.name),
        minMargin: Math.min(...margins),
        advJab1Hit: adv(M.jab1, true), advJab1Block: adv(M.jab1, false),
        advJab3Hit: adv(M.jab3, true), advJab3Block: adv(M.jab3, false),
        advSweepBlock: adv(M.sweep, false), advUppercutBlock: adv(M.uppercut, false),
        advBlastLightBlock: adv(M.blastLight, false),
        bKinds, bHitstun, otherKinds,
        bDamage: Object.fromEntries(bAnims.map(a => [a.name, a.damage])),
      };
    }""")
    check("jab1 is 6f startup, +2 hit / -2 block (irimi step-in)", d["jab1"]["startup"] == 6 and d["advJab1Hit"] == 2 and d["advJab1Block"] == -2, (d["jab1"], d["advJab1Hit"], d["advJab1Block"]))
    check("jab3 (kotegaeshi wrist turn) is 7f startup, +2 hit / -2 block", d["jab3"]["startup"] == 7 and d["advJab3Hit"] == 2 and d["advJab3Block"] == -2, (d["jab3"], d["advJab3Hit"], d["advJab3Block"]))
    check("jab4 (iriminage) is a REAL kind-'throw' grab, reach 85, 14 dmg, hard KD", d["jab4"]["kind"] == "throw" and d["jab4"]["reach"] == 85 and d["jab4"]["dmg"] == 14 and d["jab4"]["knockdown"] == "hard" and d["jab4"]["unblockable"] is True, d["jab4"])
    check("kick4 (shihonage) is a REAL kind-'throw' grab, reach 85, 14 dmg, hard KD", d["kick4"]["kind"] == "throw" and d["kick4"]["reach"] == 85 and d["kick4"]["dmg"] == 14 and d["kick4"]["knockdown"] == "hard" and d["kick4"]["unblockable"] is True, d["kick4"])
    check("sweep is low, hard knockdown, -12 on block", d["sweep"]["height"] == "low" and d["sweep"]["knockdown"] == "hard" and d["advSweepBlock"] == -12, (d["sweep"], d["advSweepBlock"]))
    check("overhead (gyakute-mochi thrust) is 20f, reactable, high", d["overhead"]["startup"] == 20 and d["overhead"]["height"] == "high", d["overhead"])
    check("uppercut (S4 Koshinage DP strike) is AA-invulnerable 1-10f, -20 on block", d["uppercut"]["antiAir"] and d["uppercut"]["invuln"] == {"vs": "air", "from": 0, "to": 9} and d["advUppercutBlock"] == -20, (d["uppercut"], d["advUppercutBlock"]))
    check("cyclone slot (S2 Ukenagashi) is kind 'parry', 12f window", d["cyclone"]["kind"] == "parry" and d["cyclone"]["active"] == 12, d["cyclone"])
    check("slam slot (S3 Shihonage) is a command grab, kind 'throw', reach 85", d["slam"]["kind"] == "throw" and d["slam"]["reach"] == 85 and d["slam"]["unblockable"] is True, d["slam"])
    check("blastLight (advancing irimi step into kotegaeshi) is a rush strike, reach 130, -8 on block", d["blastLight"]["kind"] == "special" and d["blastLight"]["rush"] is True and d["blastLight"]["reach"] == 130 and d["advBlastLightBlock"] == -8, d["blastLight"])
    check("blastHeavy (S1 Kotegaeshi) is a command grab, kind 'throw', reach 85", d["blastHeavy"]["kind"] == "throw" and d["blastHeavy"]["reach"] == 85 and d["blastHeavy"]["unblockable"] is True, d["blastHeavy"])
    check("NO projectile kind anywhere in her move table", "projectile" not in d["kinds"], d["kinds"])
    check("chip on blocked specials (Koshinage DP, irimi rush)", d["blastLight"]["chip"] is True and d["uppercut"]["chip"] is True, None)
    check("stats: HP 115, walk 145, dmg x1.15, no air dash, no crossup", d["stats"] == {"hp": 115, "walk": 145, "jumpV": -660, "dmgMul": 1.15, "airDash": False, "crossup": False}, d["stats"])
    check("atlas: 68 frames", d["frames"] == 68, d["frames"])
    check("atlas: 20 animations", len(d["anims"]) == 20, d["anims"])
    check("frame-fit margins >= 10px on every cell", d["minMargin"] >= 10, d["minMargin"])
    # v0.7.6 — per-frame kind data (the engine fix): only Yuki's B-strings
    # carry kinds, and only B2 carries a hitstun override.
    check("B-string finishers carry per-frame kinds (B1 hits 2-4, B2 hit 4, B3 hits 3-4, B4 hit 3 are throws)",
          d["bKinds"] == {"special_combo_1_yuki_tenkan_flow": ["", "throw", "throw", "throw"],
                          "special_combo_2_yuki_shihonage": ["", "", "", "throw"],
                          "special_combo_3_yuki_tokushu_hook": ["", "", "throw", "throw"],
                          "special_combo_4_yuki_hanmi_turn": ["", "", "throw", ""]}, d["bKinds"])
    check("B2 hit-3 strike hitstun tuned 20f -> 10f so the hitstun ends inside the hit-4 throw frame",
          d["bHitstun"] == {"special_combo_1_yuki_tenkan_flow": None,
                            "special_combo_2_yuki_shihonage": [None, None, 10, None],
                            "special_combo_3_yuki_tokushu_hook": None,
                            "special_combo_4_yuki_hanmi_turn": None}, d["bHitstun"])
    check("no other fighter's atlas carries kinds (their finishers stay strikes)",
          all(len(names) == 0 for _, names in d["otherKinds"]), d["otherKinds"])


# ---------------------------------------------------------------- D: fight start
def start_yuki_fight(pg):
    """From the fighter-select screen (already on step 1), pick Yuki
    and start a VS CPU fight. Returns True when phase == 'fight'."""
    pg.click(".fcard >> nth=10")  # Yuki (11th card: Akira is nth=9, Yuki next in the roster)
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(400)
    pg.click("text=/FIGHT ON/")
    return wait_phase(pg, "fight", timeout=10000)


def section_fight_start(pg):
    print("\n== D. fight start as Yuki ==")
    ok = start_yuki_fight(pg)
    check("fight starts (phase fight)", ok, phase(pg))
    pg.wait_for_timeout(300)
    st = pg.evaluate("""() => {
      const G = window.__FG, p1 = G.p1;
      const anims = Object.keys(p1.anims || {});
      const texOk = anims.every(n => p1.anims[n].frames.every(fr => fr.tex));
      return { p1: p1.def.key, sprite: p1.def.sprite, anims: anims.length,
               texOk, idleTex: !!(p1.anims.idle && p1.anims.idle.frames[0] && p1.anims.idle.frames[0].tex) };
    }""")
    check("p1 is yuki, sprite real", st["p1"] == "yuki" and st["sprite"] == "real", st)
    check("all 20 atlas animations built", st["anims"] == 20, st["anims"])
    check("every animation frame has a loaded texture", st["texOk"] and st["idleTex"], st)
    shot(pg, "d1-yuki-fight-idle")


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
  const snap = () => ({ move: p1.moveName, anim: p1.anim && p1.anim.name, p2hp: p2.hp, p2state: p2.state, p1x: Math.round(p1.x), p2x: Math.round(p2.x), dist: Math.round(Math.abs(p2.x - p1.x)) });

  // NOTE: A1/A2 are NOT driven here. Their 4th hits are REAL kind-'throw'
  // grabs, so p1 must walk forward between hits — and the walk needs the
  // REAL keyboard: readPlayerInput() overwrites p1.input every frame
  // from the physical key state, so an in-page input.right = true is
  // clobbered before the next update and p1 never walks (first run:
  // p1x stayed 400, foe pushed to dist 126/142, both throws whiffed).
  // The Python driver walks with pg.keyboard D (see run_chain) and
  // fills out.a1 / out.a2 before this script runs; the checks below
  // read them from the merged result. The game code is unchanged.

  // A3 — sweep (down + kick): uses simple_combo_4 frame 0 (de-ashi-barai).
  reset(); p1.input.down=true; p1.tryKick(); p1.input.down=false;
  await sleep(60); out.a3 = { ...snap(), anim: p1.anim && p1.anim.name };
  await sleep(700); await waitIdle();

  // A4 — step kick (toward + kick): uses simple_combo_1 frame 0 (irimi step-in).
  reset(); p1.input.right=true; p1.tryKick(); p1.input.right=false;
  await sleep(60); out.a4 = { ...snap() };
  await sleep(700); await waitIdle();

  // Crouch attack (down + punch) and overhead (toward + punch, gyakute-mochi thrust).
  reset(); p1.input.down=true; p1.tryPunch(); p1.input.down=false;
  await sleep(60); out.crouch = { ...snap() };
  await sleep(700); await waitIdle();
  reset(); p1.input.right=true; p1.tryPunch(); p1.input.right=false;
  await sleep(60); out.overhead = { ...snap() };
  await sleep(700); await waitIdle();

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

  // S3 — Shihonage grab (down + L, slam slot): command grab.
  // p2 must be inside the grab's 85 reach: reset() leaves distance 60.
  reset(); p2.x=460; const hpS3 = p2.hp; p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
  await sleep(350); out.s3 = { ...snap(), hpLost: hpS3 - p2.hp };
  await sleep(900); await waitIdle();

  // S1 light — advancing irimi step into kotegaeshi (toward + L,
  // blastLight slot): RUSH strike, not a projectile.
  reset(); const hpS1 = p2.hp, xS1 = p1.x; p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(250); out.s1light = { ...snap(), hpLost: hpS1 - p2.hp, advanced: Math.round(p1.x) - Math.round(xS1) };
  await sleep(900); await waitIdle();

  // S1 heavy — Kotegaeshi grab (down + toward + L, blastHeavy slot):
  // command grab, same S1 animation as the light rush.
  reset(); p2.x=460; const hpS1h = p2.hp; p1.input.down=true; p1.input.right=true; p1.trySpecial(p2); p1.input.down=false; p1.input.right=false;
  await sleep(350); out.s1heavy = { ...snap(), hpLost: hpS1h - p2.hp };
  await sleep(900); await waitIdle();

  // Throw (J+K) — uses the S1 open-hands reach as the grab pose.
  reset(); p1.x=400; p2.x=460; p1.tryThrow();
  await sleep(250); out.throwM = { ...snap() };
  await sleep(900); await waitIdle();

  // S2 — Ukenagashi parry (away + L): p2 punches into the active window.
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
  const finNames = ['special_combo_1_yuki_tenkan_flow','special_combo_2_yuki_shihonage','special_combo_3_yuki_tokushu_hook','special_combo_4_yuki_hanmi_turn'];
  for (let n=0;n<4;n++){
    let reeling=false;
    // The finisher window is ~4 game frames; under headless load the
    // wall-clock poll can miss it once (starved event loop — tripped
    // on B4 in the v0.7.13 confirmation run, while the identical
    // FINISHERS_JS probe passed B4 in the same run). Retry the
    // punch+poll up to 3 times; a miss is still recorded honestly if
    // all attempts miss, so this cannot hide a real engine bug.
    for (let attempt=0; attempt<3 && !reeling; attempt++){
      reset(); p1.spCdF=0;
      p1.tryPunch();
      for (let i=0;i<200;i++){ if (p1.state==='idle' && (p2.state==='hurt' || p2.state==='blockstun')){ reeling=true; break; } await sleep(3); }
    }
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
    held D (~170ms, ~25px at 145px/s): knockback pushes the foe 22px
    (light) / 30px (medium) per hit, so without the walk the 4th hit —
    a REAL kind-'throw' grab at 85px reach — whiffs out of range.
    D is released and p1.input.right cleared explicitly before each
    press, because tryPunch/tryKick read a held toward-direction as
    overhead/stepKick. The combo window is 300ms; poll + 170ms walk +
    press lands at ~190ms. Returns the snap dict with anim/hits/hpLost."""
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


# ---------------------------------------------------------------- E2: B-finisher grabs (v0.7.6)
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
    // v0.7.13: the finisher's evidence comes from the FIGHT LOG, not
    // from a 2ms poll — the poll missed the ~4-frame throw window
    // (B4: the foe went down on the throw frame between two samples)
    // and the single-frame 80px tech push-apart (B2), while the game
    // behaved correctly every time. The log records the throw connect
    // with its finisher frame index, the tech with positions
    // before/after, and the knockdown. The loop below only WAITS for
    // the finisher to end (a long window — no short-lived moment to
    // miss); all evidence is read from the log afterwards.
    const logStart = G.fightLog.length;
    p1.spCdF = 0;
    const started = p1.trySpecial(p2);
    const anim = p1.anim && p1.anim.name;
    const kinds = p1.anim && p1.anim.kinds;  // the BUILT anim: proves buildAnims passes kinds through
    // TECH: mash throw only once the attacker is closing in during the
    // throw frame (animIdx 3, dist <= 130 — ~4 ticks from grab range).
    // Mashing from the finisher's start lets p2 throw-attack p1 in the
    // 0-damage f1 gap (honest gap counterplay, not a tech); mashing from
    // f3 presses 9 ticks before the throw reaches range, outside the 8f
    // tech window. Pressing as the throw arrives is the real tech.
    let mash = null;
    if (mode === 'tech') {
      for (let i = 0; i < 800; i++) {
        if (p1.animIdx >= 3 && Math.abs(p2.x - p1.x) <= 130) break;
        await sleep(2);
      }
      mash = setInterval(() => {
        p2.input.throw = !p2.input.throw;
        if (p2.state === 'idle') p2.tryThrow();
      }, 2);
    }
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
    check("A1 Irimi chain plays (4 hits) and hit 4 iriminage GRABS (foe down, 14 dmg x1.15 = 16 HP)", r["a1"]["anim"] == "simple_combo_1_yuki_irimi" and r["a1"]["hits"] == 4 and r["a1"]["p2state"] == "down" and r["a1"]["hpLost"] >= 30, r["a1"])
    check("A2 Kotegaeshi chain plays (4 hits) and hit 4 shihonage GRABS (foe down, 14 dmg x1.15 = 16 HP)", r["a2"]["anim"] == "simple_combo_2_yuki_kotegaeshi" and r["a2"]["hits"] == 4 and r["a2"]["p2state"] == "down" and r["a2"]["hpLost"] >= 30, r["a2"])
    check("A3 de-ashi-barai sweep plays (Gedan Uke frame 0)", r["a3"]["move"] == "sweep" and r["a3"]["anim"] == "simple_combo_4_yuki_gedan_uke", r["a3"])
    check("A4 step kick plays (irimi step-in frame)", r["a4"]["move"] == "stepKick" and r["a4"]["anim"] == "simple_combo_1_yuki_irimi", r["a4"])
    check("crouch attack plays (Koshinage dip frame)", r["crouch"]["move"] == "crouchPunch", r["crouch"])
    check("overhead plays (gyakute-mochi thrust)", r["overhead"]["move"] == "overhead", r["overhead"])
    check("S4 Koshinage plays (uppercut slot, DP anim), hits grounded foe", r["s4"]["move"] == "uppercut" and r["s4"]["anim"] == "special_4_yuki_koshinage" and r["s4"]["hpLost"] > 0, r["s4"])
    check("S4 Koshinage hits a JUMPING opponent (anti-air — the DP strike, not a grab)", r["s4aa"]["move"] == "uppercut" and r["s4aa"]["p2wasAir"] and r["s4aa"]["hpLost"] > 0, r["s4aa"])
    check("S3 Shihonage grab plays (slam slot, command grab), hits", r["s3"]["move"] == "slam" and r["s3"]["anim"] == "special_3_yuki_shihonage" and r["s3"]["hpLost"] > 0, r["s3"])
    check("S1 irimi rush light plays (blastLight slot), rushes forward, hits", r["s1light"]["move"] == "blastLight" and r["s1light"]["anim"] == "special_1_yuki_kotegaeshi" and r["s1light"]["hpLost"] > 0 and r["s1light"]["advanced"] > 0, r["s1light"])
    check("S1 Kotegaeshi grab heavy plays (blastHeavy slot, command grab), hits", r["s1heavy"]["move"] == "blastHeavy" and r["s1heavy"]["anim"] == "special_1_yuki_kotegaeshi" and r["s1heavy"]["hpLost"] > 0, r["s1heavy"])
    check("throw plays (S1 open-hands reach as the grab pose)", r["throwM"]["move"] == "throw" and r["throwM"]["p2state"] == "down", r["throwM"])
    check("S2 Ukenagashi parry catches the strike (attacker stunned, no damage either way)",
          r["s2"]["inWindow"] and r["s2"]["p2state"] == "hurt" and r["s2"]["p2stunF"] > 0 and r["s2"]["p1hpLost"] == 0 and r["s2"]["p2hpLost"] == 0, r["s2"])
    for i, f in enumerate(r["finishers"]):
        check(f"B{i+1} finisher plays ({f['expect'].split('_')[-1]})",
              f["reeling"] and f["finisher"] and f["anim"] == f["expect"], f)
    # v0.7.6 — B-finisher throws are REAL grabs (FINISHERS_JS). Expected
    # HP is computed from the atlas (JS Math.round semantics: int(x+0.5)):
    # strikes before the first damaging throw frame + that throw; later
    # throw frames find the foe down and deal nothing. A strike can never
    # knock down (the finisher strike move has no knockdown), so 'down'
    # on a throw frame proves the grab.
    fin = pg.evaluate(FINISHERS_JS)
    bdata = pg.evaluate("() => { const a = window.YUKI_ATLAS.animations.filter(x => x.name.startsWith('special_combo')); return Object.fromEntries(a.map(x => [x.name, { damage: x.damage, kinds: x.kinds || null }])); }")
    jround = lambda x: int(x + 0.5)
    MUL = 1.15
    fin_names = {1: "special_combo_1_yuki_tenkan_flow", 2: "special_combo_2_yuki_shihonage",
                 3: "special_combo_3_yuki_tokushu_hook", 4: "special_combo_4_yuki_hanmi_turn"}

    def expected_success(name):
        dmg = bdata[name]["damage"]; kinds = bdata[name]["kinds"]
        total = 0; first_throw = None
        for i, (dd, k) in enumerate(zip(dmg, kinds)):
            if k == "throw" and dd > 0:
                total += jround(dd * MUL); first_throw = i; break
            if dd > 0:
                total += jround(dd * MUL)
        return total, first_throw

    def expected_strikes_only(name):
        dmg = bdata[name]["damage"]; kinds = bdata[name]["kinds"]
        return sum(jround(dd * MUL) for dd, k in zip(dmg, kinds) if k != "throw" and dd > 0)

    for c in fin[:4]:
        exp, first_throw = expected_success(fin_names[c["n"]])
        check(f"B{c['n']} finisher throw is a REAL grab (foe down on throw frame {first_throw}, {exp} HP: strikes + throw x1.15)",
              c["ok"] and c["started"] and c["anim"] == fin_names[c["n"]]
              and c["kinds"] == bdata[fin_names[c["n"]]]["kinds"]
              and c["downDuring"] and c["downIdx"] == first_throw and c["hpLost"] == exp, c)
    tech = fin[4]
    check("B2 finisher throw TECHS (press inside the 8f window: no knockdown, strikes-only 26 HP, tech push-apart seen in the log)",
          tech["ok"] and tech["started"] and not tech["downDuring"] and tech["techHappened"]
          and tech["techJump"] >= 70
          and tech["hpLost"] == expected_strikes_only(fin_names[2]), tech)
    whiff = fin[5]
    check("B1 finisher throw WHIFFS out of range (no damage, no knockdown, log shows the finisher frames whiffing)",
          whiff["ok"] and whiff["started"] and not whiff["downDuring"] and whiff["hpLost"] == 0 and whiff["logWhiffs"] >= 1, whiff)
    shot(pg, "e1-yuki-moves-done")


# ---------------------------------------------------------------- F: fight to KO
def section_ko(browser, pg):
    print("\n== F. fight to KO as Yuki ==")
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
    ok = start_yuki_fight(pg)
    check("second fight starts (phase fight)", ok, phase(pg))
    pg.evaluate("() => { const G = window.__FG; G.cpuManual = true; G.cpuThink = 100000; }")
    mash_until_round_end(pg)
    pg.wait_for_timeout(300)
    s = state(pg)
    check("round 1 won for real (p2 KO'd by Yuki chains)", s["p2"]["hp"] == 0 or s["wins"][0] == 1, (s["p2"]["hp"], s["wins"]))
    shot(pg, "f1-yuki-ko")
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
        img = Image.open(os.path.join(ROOT, "assets/yuki", s + ".png")).convert("RGBA")
        arr = np.array(img)
        # Only VISIBLE magenta counts: stray (255,0,255) pixels with
        # alpha 0-1 (fully transparent, generator residue) are invisible
        # on screen. alpha > 10 = would show.
        mag = int(((arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255) & (arr[:, :, 3] > 10)).sum())
        total_magenta += mag
    check("zero pure-magenta pixels in her 5 sheets", total_magenta == 0, total_magenta)
    # Idle cell = 04-movement-defense R1C4 (cols 0-3, row 0): sole on ground.
    img = Image.open(os.path.join(ROOT, "assets/yuki/04-movement-defense.png")).convert("RGBA")
    cell = img.crop((3 * 512, 0, 4 * 512, 512))
    arr = np.array(cell)
    mask = arr[:, :, 3] > 10
    band = mask[:, 100:412]
    rows = np.where(band.any(axis=1))[0]
    sole = int(rows.max()) if len(rows) else -1
    check("Yuki idle sole sits on the ground (y >= 470, atlas: 473)", sole >= 470, sole)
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
