#!/usr/bin/env python3
"""verify_akira.py — headless verification for FIGHTING UNIVERSE v0.7.4
(Akira "Fist" Sato joins as a REAL fighter — the third real fighter
after Mei-Lin and Renji, following their proof runs exactly, BROWSER
ONLY — no APK).

Runs against file://~/workspace/fighting-game/index.html in Chromium via
Playwright. Same driving notes as verify_renji.py: p1 is the keyboard
player, p2 (CPU) is frozen with window.__FG.cpuManual = true and held
inputs; menu navigation is real clicks on the VDom buttons; the game runs
a fixed 60 Hz step, so 1 update = 1 frame.

Checks:
  A. load bar — 104 assets (100 sheets + 4 stages), 104/104 done, 0 failed, [counts updated v0.7.21 — they track the CURRENT roster, not the v0.7.4 join]
     menu opens.
  B. roster — 42 cards, 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae), 22 SPRITE COMING,
     Akira's card says REAL SPRITES.
  C. data — AKIRA_MOVES frame data (jab1 5f +3/-1, gyaku zuki 6f
     +2/-2, mawashi geri body 9f -4 block, sweep low hard KD -12 on
     block, overhead 20f reactable, Tsukiage DP AA invuln 1-12f -20 on
     block, cyclone kind 'parry', slam S3 Kumite Grab kind 'throw'
     reach 85, blast slots S1 Gyaku Zuki Cannon rush reach 130/135
     -8 block — NO projectile anywhere in his table), stats (HP 105,
     walk 170, dmg x1.05, no air dash, no crossup), atlas 68 frames /
     20 animations all present, frame-fit margins >= 10px on every cell.
  D. fight start — VS CPU as Akira, real sprite, all 20 atlas
     animations built with non-null textures.
  E. every move runs — A1 punch chain, A2 kick chain, A3 sweep, A4
     step kick, S4 Tsukiage Cannon (uppercut slot, AA anim), S1 Gyaku
     Zuki Cannon light + heavy (blast slots, rush forward, hit),
     S3 Kumite Grab (slam slot, command grab, hits), S2 Soto Uke
     parry (catches a high strike: attacker stunned 30f, no damage),
     B1-B4 finishers in order, crouch attack, overhead, throw. Each
     asserted on the real moveName / atlas animation name and the HP
     effect.
  F. full fight to KO as Akira (round 1 mashed for real, round 2
     scripted), REMATCH panel, zero console/page errors, zero failed
     requests.
  G. pixels — zero pure-magenta pixels in his 5 sheets, idle sole on
     the ground (04 R1C4).

Usage: python3 verify/verify_akira.py [--headed]
Screenshots land in verify/shots_akira/.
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
SHOTS = os.path.join(HERE, "shots_akira")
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
      akira: [...document.querySelectorAll('.fcard')].map(c => c.textContent).find(t => t.includes('AKIRA')) || '',
    })""")
    check("42 fighter cards on select screen", menu["cards"] == 42, menu["cards"])
    check("6 faction blocks", menu["factions"] == 6, menu["factions"])
    check("exactly 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae, Eun, Dong-hyuk, Rei, Kazuo, Mika, Takeshi)", menu["real"] == 20, menu["real"])
    check("22 SPRITE COMING stand-ins", menu["coming"] == 22, menu["coming"])
    check("Akira's card says REAL SPRITES", "REAL SPRITES" in menu["akira"], menu["akira"][:120])
    shot(pg, "b1-select-akira-real")


# ---------------------------------------------------------------- C: data
def section_data(pg):
    print("\n== C. Akira move data ==")
    d = pg.evaluate("""() => {
      const M = window.FG_MOVES['akira'];
      const S = window.FG_STATS_FOR('akira');
      const kinds = [...new Set(Object.values(M).map(m => m.kind))];
      const atlas = window.AKIRA_ATLAS;
      const margins = atlas.frames.map(f => {
        const [x, y, w, h] = f.trimmed_in_cell || [0, 0, 512, 512];
        return Math.min(x, y, 512 - (x + w), 512 - (y + h));
      });
      const adv = window.FG_ADV;
      return {
        jab1: M.jab1, jab3: M.jab3, kick4: M.kick4, sweep: M.sweep, uppercut: M.uppercut, cyclone: M.cyclone,
        slam: M.slam, blastLight: M.blastLight, blastHeavy: M.blastHeavy,
        overhead: M.overhead, throwM: M.throw, airKick: M.airKick, stats: S, kinds,
        frames: atlas.frames.length, anims: atlas.animations.map(a => a.name),
        minMargin: Math.min(...margins),
        advJab1Hit: adv(M.jab1, true), advJab1Block: adv(M.jab1, false),
        advJab3Hit: adv(M.jab3, true), advJab3Block: adv(M.jab3, false),
        advKick4Block: adv(M.kick4, false),
        advSweepBlock: adv(M.sweep, false), advUppercutBlock: adv(M.uppercut, false),
        advSlamBlock: adv(M.slam, false), advBlastLightBlock: adv(M.blastLight, false),
      };
    }""")
    check("jab1 is 5f startup, +3 hit / -1 block (kizami zuki)", d["jab1"]["startup"] == 5 and d["advJab1Hit"] == 3 and d["advJab1Block"] == -1, (d["jab1"], d["advJab1Hit"], d["advJab1Block"]))
    check("jab3 (gyaku zuki) is 6f startup, +2 hit / -2 block per the bible", d["jab3"]["startup"] == 6 and d["advJab3Hit"] == 2 and d["advJab3Block"] == -2, (d["jab3"], d["advJab3Hit"], d["advJab3Block"]))
    check("kick4 (mawashi geri body) is 9f startup, -4 on block per the bible", d["kick4"]["startup"] == 9 and d["advKick4Block"] == -4, (d["kick4"], d["advKick4Block"]))
    check("sweep is low, hard knockdown, -12 on block", d["sweep"]["height"] == "low" and d["sweep"]["knockdown"] == "hard" and d["advSweepBlock"] == -12, (d["sweep"], d["advSweepBlock"]))
    check("overhead (mawashi zuki) is 20f, reactable, high", d["overhead"]["startup"] == 20 and d["overhead"]["height"] == "high", d["overhead"])
    check("uppercut (S4 Tsukiage Cannon) is AA-invulnerable 1-12f, -20 on block", d["uppercut"]["antiAir"] and d["uppercut"]["invuln"] == {"vs": "air", "from": 0, "to": 11} and d["advUppercutBlock"] == -20, (d["uppercut"], d["advUppercutBlock"]))
    check("cyclone slot (S2 Soto Uke) is kind 'parry', 12f window", d["cyclone"]["kind"] == "parry" and d["cyclone"]["active"] == 12, d["cyclone"])
    check("slam slot (S3 Kumite Grab) is a command grab, kind 'throw', reach 85", d["slam"]["kind"] == "throw" and d["slam"]["reach"] == 85 and d["slam"]["unblockable"] is True, (d["slam"], d["advSlamBlock"]))
    check("blast slots (S1 Gyaku Zuki Cannon) are rush strikes, reach 130/135, -8 on block", d["blastLight"]["kind"] == "special" and d["blastLight"]["rush"] is True and d["blastLight"]["reach"] == 130 and d["blastHeavy"]["reach"] == 135 and d["advBlastLightBlock"] == -8, (d["blastLight"], d["blastHeavy"]))
    check("NO projectile kind anywhere in his move table", "projectile" not in d["kinds"], d["kinds"])
    check("chip on blocked specials (Tsukiage, Cannon rekka)", d["blastLight"]["chip"] is True and d["uppercut"]["chip"] is True, None)
    check("stats: HP 105, walk 170, dmg x1.05, no air dash, no crossup", d["stats"] == {"hp": 105, "walk": 170, "jumpV": -660, "dmgMul": 1.05, "airDash": False, "crossup": False}, d["stats"])
    check("atlas: 68 frames", d["frames"] == 68, d["frames"])
    check("atlas: 20 animations", len(d["anims"]) == 20, d["anims"])
    check("frame-fit margins >= 10px on every cell", d["minMargin"] >= 10, d["minMargin"])


# ---------------------------------------------------------------- D: fight start
def start_akira_fight(pg):
    """From the fighter-select screen (already on step 1), pick Akira
    and start a VS CPU fight. Returns True when phase == 'fight'."""
    pg.click(".fcard >> nth=9")  # Akira (10th card: Kage is nth=7, Renji nth=8, Akira nth=9)
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(400)
    pg.click("text=/FIGHT ON/")
    return wait_phase(pg, "fight", timeout=10000)


def section_fight_start(pg):
    print("\n== D. fight start as Akira ==")
    ok = start_akira_fight(pg)
    check("fight starts (phase fight)", ok, phase(pg))
    pg.wait_for_timeout(300)
    st = pg.evaluate("""() => {
      const G = window.__FG, p1 = G.p1;
      const anims = Object.keys(p1.anims || {});
      const texOk = anims.every(n => p1.anims[n].frames.every(fr => fr.tex));
      return { p1: p1.def.key, sprite: p1.def.sprite, anims: anims.length,
               texOk, idleTex: !!(p1.anims.idle && p1.anims.idle.frames[0] && p1.anims.idle.frames[0].tex) };
    }""")
    check("p1 is akira, sprite real", st["p1"] == "akira" and st["sprite"] == "real", st)
    check("all 20 atlas animations built", st["anims"] == 20, st["anims"])
    check("every animation frame has a loaded texture", st["texOk"] and st["idleTex"], st)
    shot(pg, "d1-akira-fight-idle")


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
    p1.x=400; p2.x=500; p1.facing=1; p2.facing=-1;
    p1.feetY=p1.groundY; p2.feetY=p2.groundY; p1.air=false; p2.air=false;
    p1.input={up:false,down:false,left:false,right:false};
    p2.input={up:false,down:false,left:false,right:false};
  };
  const waitIdle = async () => { for (let i=0;i<200;i++){ if (p1.state==='idle') return true; await sleep(10); } return p1.state==='idle'; };
  const snap = () => ({ move: p1.moveName, anim: p1.anim && p1.anim.name, p2hp: p2.hp, p2state: p2.state, p1x: Math.round(p1.x) });

  // A1 — Sanbon Zuki punch chain (4 presses). Press ONLY when p1 is idle and the
  // chain window is open: a direct tryPunch() call during a hit is
  // dropped (the mid-hit QUEUE is filled only by the real input-edge
  // path), and a fixed 150ms spacing misses the window once hitstop
  // stretches the hit (kick1: 22f + 8f hitstop). Polling the state is
  // the timed-press path a player uses; the mash/queue path is covered
  // by the real keyboard mash in section F. Capture the atlas anim
  // DURING the chain — a snapshot after it ends sees anim = null.
  reset(); p2.x=470; const hp0 = p2.hp;
  let a1anim = null, a1hits = 0;
  for (let i=0;i<4;i++){
    let ok=false;
    for (let j=0;j<300;j++){ if (p1.state==='idle' && (i===0 || p1.comboWindowUntil > G.game.time)) { ok=true; break; } await sleep(5); }
    if (!ok) break;
    p1.tryPunch(); a1hits++;
    await sleep(30); if (p1.anim) a1anim = p1.anim.name;
    await sleep(30);
  }
  await sleep(600); out.a1 = { ...snap(), anim: a1anim, hits: a1hits, hpLost: hp0 - p2.hp };
  await waitIdle();

  // A2 — Gedan Barai kick chain (same timed-press polling).
  reset(); p2.x=470; const hpA2 = p2.hp;
  let a2anim = null, a2hits = 0;
  for (let i=0;i<4;i++){
    let ok=false;
    for (let j=0;j<300;j++){ if (p1.state==='idle' && (i===0 || p1.comboWindowUntil > G.game.time)) { ok=true; break; } await sleep(5); }
    if (!ok) break;
    p1.tryKick(); a2hits++;
    await sleep(30); if (p1.anim) a2anim = p1.anim.name;
    await sleep(30);
  }
  await sleep(600); out.a2 = { ...snap(), anim: a2anim, hits: a2hits, hpLost: hpA2 - p2.hp };
  await waitIdle();

  // A3 — sweep (down + kick): uses simple_combo_4 frame 0 (ashi-barai).
  reset(); p1.input.down=true; p1.tryKick(); p1.input.down=false;
  await sleep(60); out.a3 = { ...snap(), anim: p1.anim && p1.anim.name };
  await sleep(700); await waitIdle();

  // A4 — step kick (toward + kick): uses simple_combo_2 frame 2 (mae geri).
  reset(); p1.input.right=true; p1.tryKick(); p1.input.right=false;
  await sleep(60); out.a4 = { ...snap() };
  await sleep(700); await waitIdle();

  // Crouch attack (down + punch) and overhead (toward + punch, mawashi zuki).
  reset(); p1.input.down=true; p1.tryPunch(); p1.input.down=false;
  await sleep(60); out.crouch = { ...snap() };
  await sleep(700); await waitIdle();
  reset(); p1.input.right=true; p1.tryPunch(); p1.input.right=false;
  await sleep(60); out.overhead = { ...snap() };
  await sleep(700); await waitIdle();

  // S4 — Tsukiage Cannon (L alone, uppercut slot): rising uppercut, feet planted.
  // Snapshot at 250ms, not 60ms: the DP's first active frame is frame 7
  // (~117ms), so a 60ms snapshot reads the HP before the hit lands.
  reset(); const hpS4 = p2.hp; p1.trySpecial(p2);
  await sleep(250); out.s4 = { ...snap(), hpLost: hpS4 - p2.hp };
  await sleep(900); await waitIdle();

  // S3 — Kumite Grab (down + L, slam slot): command grab.
  // p2 must be inside the grab's 85 reach: reset() leaves distance 100,
  // so pull p2 to 470 (distance 70) before the grab.
  reset(); p2.x=470; const hpS3 = p2.hp; p1.input.down=true; p1.trySpecial(p2); p1.input.down=false;
  await sleep(350); out.s3 = { ...snap(), hpLost: hpS3 - p2.hp };
  await sleep(900); await waitIdle();

  // S1 light — Gyaku Zuki Cannon (toward + L, blastLight slot): advancing rush.
  reset(); const hpS1 = p2.hp, xS1 = p1.x; p1.input.right=true; p1.trySpecial(p2); p1.input.right=false;
  await sleep(250); out.s1light = { ...snap(), hpLost: hpS1 - p2.hp, advanced: Math.round(p1.x) - Math.round(xS1) };
  await sleep(900); await waitIdle();

  // S1 heavy — Gyaku Zuki Cannon (down + toward + L, blastHeavy slot).
  reset(); const hpS1h = p2.hp; p1.input.down=true; p1.input.right=true; p1.trySpecial(p2); p1.input.down=false; p1.input.right=false;
  await sleep(250); out.s1heavy = { ...snap(), hpLost: hpS1h - p2.hp };
  await sleep(900); await waitIdle();

  // Throw (J+K) — uses the grab pose until a throw frame is drawn.
  reset(); p1.x=400; p2.x=470; p1.tryThrow();
  await sleep(250); out.throwM = { ...snap() };
  await sleep(900); await waitIdle();

  // S2 — Soto Uke parry (away + L): p2 punches into the active window.
  reset(); p1.x=400; p2.x=480;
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
  // 4 game frames. A fixed 350ms sleep overshot it whenever headless
  // ran at full speed (B4 flaked on the previous run). Poll the STATES.
  out.finishers = [];
  const finNames = ['special_combo_1_akira_oi_zuki_rush','special_combo_2_akira_empi_exchange','special_combo_3_akira_ren_geri','special_combo_4_akira_kokutsu_turn'];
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


def section_moves(pg):
    print("\n== E. every bible move runs ==")
    freeze_reset(pg)
    r = pg.evaluate(MOVES_JS)
    check("A1 Sanbon Zuki chain plays (4 hits, foe loses HP)", r["a1"]["anim"] == "simple_combo_1_akira_sanbon_zuki" and r["a1"]["hits"] == 4 and r["a1"]["hpLost"] >= 15, r["a1"])
    check("A2 Gedan Barai chain plays (4 hits, foe loses HP)", r["a2"]["anim"] == "simple_combo_2_akira_gedan_barai" and r["a2"]["hits"] == 4 and r["a2"]["hpLost"] >= 18, r["a2"])
    check("A3 Ashi Barai sweep plays (ashi-barai frame)", r["a3"]["move"] == "sweep" and r["a3"]["anim"] == "simple_combo_4_akira_ashi_barai", r["a3"])
    check("A4 step kick plays (mae geri frame)", r["a4"]["move"] == "stepKick" and r["a4"]["anim"] == "simple_combo_2_akira_gedan_barai", r["a4"])
    check("crouch attack plays (Tsukiage dip frame)", r["crouch"]["move"] == "crouchPunch", r["crouch"])
    check("overhead plays (mawashi zuki)", r["overhead"]["move"] == "overhead", r["overhead"])
    check("S4 Tsukiage Cannon plays (uppercut slot, AA anim)", r["s4"]["move"] == "uppercut" and r["s4"]["anim"] == "special_4_akira_tsukiage_cannon" and r["s4"]["hpLost"] > 0, r["s4"])
    check("S3 Kumite Grab plays (slam slot, command grab), hits", r["s3"]["move"] == "slam" and r["s3"]["anim"] == "special_3_akira_kumite_grab" and r["s3"]["hpLost"] > 0, r["s3"])
    check("S1 Gyaku Zuki Cannon light plays (blastLight slot), rushes forward, hits", r["s1light"]["move"] == "blastLight" and r["s1light"]["anim"] == "special_1_akira_gyaku_zuki_cannon" and r["s1light"]["hpLost"] > 0 and r["s1light"]["advanced"] > 0, r["s1light"])
    check("S1 Gyaku Zuki Cannon heavy plays (blastHeavy slot)", r["s1heavy"]["move"] == "blastHeavy" and r["s1heavy"]["anim"] == "special_1_akira_gyaku_zuki_cannon" and r["s1heavy"]["hpLost"] > 0, r["s1heavy"])
    check("throw plays (grab pose until a throw frame is drawn)", r["throwM"]["move"] == "throw" and r["throwM"]["p2state"] == "down", r["throwM"])
    check("S2 Soto Uke parry catches the strike (attacker stunned, no damage either way)",
          r["s2"]["inWindow"] and r["s2"]["p2state"] == "hurt" and r["s2"]["p2stunF"] > 0 and r["s2"]["p1hpLost"] == 0 and r["s2"]["p2hpLost"] == 0, r["s2"])
    for i, f in enumerate(r["finishers"]):
        check(f"B{i+1} finisher plays ({f['expect'].split('_')[-1]})",
              f["reeling"] and f["finisher"] and f["anim"] == f["expect"], f)
    shot(pg, "e1-akira-moves-done")


# ---------------------------------------------------------------- F: fight to KO
def section_ko(browser, pg):
    print("\n== F. fight to KO as Akira ==")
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
    ok = start_akira_fight(pg)
    check("second fight starts (phase fight)", ok, phase(pg))
    pg.evaluate("() => { const G = window.__FG; G.cpuManual = true; G.cpuThink = 100000; }")
    mash_until_round_end(pg)
    pg.wait_for_timeout(300)
    s = state(pg)
    check("round 1 won for real (p2 KO'd by Akira chains)", s["p2"]["hp"] == 0 or s["wins"][0] == 1, (s["p2"]["hp"], s["wins"]))
    shot(pg, "f1-akira-ko")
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
        img = Image.open(os.path.join(ROOT, "assets/akira", s + ".png")).convert("RGBA")
        arr = np.array(img)
        # Only VISIBLE magenta counts: stray (255,0,255) pixels with
        # alpha 0-1 (fully transparent, generator residue) are invisible
        # on screen. alpha > 10 = would show.
        mag = int(((arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255) & (arr[:, :, 3] > 10)).sum())
        total_magenta += mag
    check("zero pure-magenta pixels in his 5 sheets", total_magenta == 0, total_magenta)
    # Idle cell = 04-movement-defense R1C4 (cols 0-3, row 0): sole on ground.
    img = Image.open(os.path.join(ROOT, "assets/akira/04-movement-defense.png")).convert("RGBA")
    cell = img.crop((3 * 512, 0, 4 * 512, 512))
    arr = np.array(cell)
    mask = arr[:, :, 3] > 10
    band = mask[:, 100:412]
    rows = np.where(band.any(axis=1))[0]
    sole = int(rows.max()) if len(rows) else -1
    check("Akira idle sole sits on the ground (y >= 470, atlas: 478)", sole >= 470, sole)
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
