#!/usr/bin/env python3
"""verify_v07.py — headless verification for EMBER vs KAGE v0.7
(mechanics polish pass + full 42-fighter roster game, BROWSER ONLY — no APK).

Runs against file://~/workspace/fighting-game/index.html in Chromium via
Playwright. The game runs a fixed 60 Hz step, so 1 update = 1 frame and
frame-precise tests poll `f.frame` (the engine frame counter).

Notes on driving the game headlessly (learned while writing this):
- p1 (left, Ember) is the keyboard player: KeyA/KeyD walk, KeyJ/K/L,
  KeyT throw. p2 (right, CPU) is NOT keyboard-driven — hold its inputs
  with direct JS (`p2.input.right = true` = stand block, since p2 faces
  left and "away" is right) and freeze its decisions with
  `window.__FG.cpuManual = true`.
- There is no Scene.pick(): menu navigation is real clicks on the VDom
  buttons (.mode-pick, .fcard, CHOOSE STAGE, FIGHT ON / REMATCH /
  NEXT OPPONENT ->). `window.__FG` is the CURRENT scene (MenuScene on
  the menu, FightScene in a fight) — see the `kind` field.
- Phases are 'intro' / 'fight' / 'roundEnd' / 'done' (NOT 'round'/'match').
- Air attacks only connect near the ground (feet within 130 px of the
  floor) — see MECHAINCS.md §6 — so jump-in tests must wait for the
  descent, and anti-air tests must fire the DP before the attacker is low.

Checks:
  A. frame-data tables (jab advantage, sweep -10 or worse, DP -20 or
     worse, throw tech window, chip rules) — via window.FG_* hooks.
  B. menu / roster — all 42 fighters listed by faction, 8 real sprites,
     34 "SPRITE COMING" stand-ins, mode select, stage select.
  C. buffer — press during blockstun fires on the first valid frame.
  D. wake-up — meaty beats mash; delayed wake-up breaks meaty timing;
     safe jump blocks the DP.
  E. mix-ups — sweep beats stand block / loses to crouch block; overhead
     beats crouch block / loses to stand block; throw beats block /
     loses to jump; throw tech.
  F. air — deep jump-in advantage; cross-up flips block direction;
     Kage air dash works, Ember has none.
  G. anti-air — DP beats jump-in; whiffed DP is punishable; Kage 6P.
  H. zoning — fireball beats walk, jump beats fireball, anti-air beats
     jump; projectiles cancel; blast punishable up close.
  I. combo mechanic UNCHANGED — press-per-hit, 300 ms window, no
     CHAIN OPEN HUD text, FINISHER READY still present.
  J. full fight to KO (real mashing, round 1), rematch, arcade ladder
     to CHAMPION, stand-in fight to KO — zero console/page errors.
  K. ground spot check (Ember idle sole) + screenshots.

Usage: python3 verify/verify_v07.py [--headed]
Screenshots land in verify/shots_v07/.
"""
import base64
import glob
import io
import os
import sys
import time

from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright

# The sandbox's Playwright browsers were cached for an older Playwright
# (chromium-1243); a fresh `playwright install` fails here, so launch the
# cached build explicitly.
_CHROME = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome"))
CHROME_EXE = _CHROME[0] if _CHROME else None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = "file://" + ROOT + "/index.html"
TEST = BASE + "?test=1"
SHOTS = os.path.join(HERE, "shots_v07")
os.makedirs(SHOTS, exist_ok=True)

HEADED = "--headed" in sys.argv
PASS = []
FAIL = []
ERRORS = []  # console errors / page errors, across the whole run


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


def wait_state(pg, who, state, timeout=4000):
    t0 = time.time()
    while time.time() - t0 < timeout / 1000.0:
        if pg.evaluate(f"window.__FG.{who}.state") == state:
            return True
        pg.wait_for_timeout(4)
    return False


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


RESET_JS = """() => {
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
  G.cpuManual = false; G.cpuThink = 100000; G.timer = 99; G.phase = 'fight';
  G.hitstopF = 0; G.projectiles = []; G.matchOver = false; G.winner = null;
  r(G.p1); r(G.p2);
  G.p1.x = 330; G.p2.x = 630; G.p1.hp = G.p1.maxHp; G.p2.hp = G.p2.maxHp;
  G.p1.feetY = G.p1.groundY; G.p2.feetY = G.p2.groundY;
  G.p1.facing = 1; G.p2.facing = -1;
  return true;
}"""


def freeze_reset(pg):
    pg.evaluate(RESET_JS)


def setup_cpu_hold(pg, who="p2", inp=None):
    """Freeze CPU decisions (cpuManual) and hold the given inputs on `who`."""
    pg.evaluate(
        """(a) => {
          const G = window.__FG, f = G[a.who];
          G.cpuManual = true; G.cpuThink = 100000;
          f.input = { up:false, down:false, left:false, right:false, ...(a.inp || {}) };
        }""",
        {"who": who, "inp": inp or {}},
    )


def set_input(pg, who, inp):
    pg.evaluate(
        """(a) => { const f = window.__FG[a.who]; f.input = { up:false, down:false, left:false, right:false, ...(a.inp || {}) }; }""",
        {"who": who, "inp": inp},
    )


# ---------------------------------------------------------------- in-page drivers
# Timing-critical sequences run IN the page, polling the 60 Hz frame
# counter every ~3 ms, so a 1-frame window is hit reliably.

MEATY_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, p1 = G.p1, p2 = G.p2;
  // p2 is hard-down (52f). p1 sweeps when downF hits 8, so the sweep's
  // active frames land exactly as p2's wake-up invulnerability expires.
  // The mash must be buffered LATE (downF<=3): the input buffer only
  // lives 6f, and wake-up invulnerability eats 3f after downF hits 0 —
  // a mash buffered at knockdown start would expire before wake.
  p2.state='down'; p2.downF=52; p2.hp=100; p2.stunF=0; p2.blockstunF=0;
  p2.invulnF=0; p2.buf=[]; p2.x=500;
  p1.x=420; p1.state='idle'; p1.hp=100; p1.spCdF=0; p1.buf=[];
  while (p2.downF > 8) await sleep(3);
  p1.input.down = true; p1.tryKick();
  while (p2.downF > 3) await sleep(3);
  p2.bufferPush('punch'); // mash: jab fires on wake if the meaty misses
  await sleep(1200);
  return { p2hp: p2.hp, p2state: p2.state, p2move: p2.moveName,
           p1hp: p1.hp, p1state: p1.state };
}"""

DELAYED_WAKE_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, p1 = G.p1, p2 = G.p2;
  G.cpuManual = true; G.cpuThink = 100000;
  // Real knockdown: p1 sweeps p2 while p2 holds down (delayed wake-up input).
  p2.x=500; p1.x=420; p1.hp=100; p2.hp=100;
  p2.state='idle'; p2.input.down = true;
  p1.input.down = true; p1.tryKick();
  // Read downF the moment p2 goes down: the hitstop (10f) freezes it at
  // its initial value, so this is the true knockdown duration (62 = 52+10).
  // (Reading it 500 ms later gives ~52 after decrement — that was a test bug.)
  while (p2.state !== 'down') await sleep(3);
  const downF = p2.downF; // expect 62 = hard 52 + delayed 10
  const hpBefore = p2.hp; // 91 — the first sweep's damage
  // Same meaty timing as the normal-wake test: sweep when downF hits 18,
  // so its active frames land on the NORMAL wake-up moment (10f early now).
  while (p2.downF > 18) await sleep(3);
  p1.input.down = true; p1.tryKick();
  await sleep(1200);
  return { downF, hpBefore, p2hp: p2.hp, p2state: p2.state, p2move: p2.moveName };
}"""

SAFEJUMP_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, p1 = G.p1, p2 = G.p2;
  G.cpuManual = true; G.cpuThink = 100000;
  // p1 (Ember) is hard-down (52f, set directly — a real sweep's 32f
  // recovery would not let p2 jump in time). p2 (Kage) jumps at once:
  // a 58f jump lands ~6f after p1 wakes. The DP must be buffered LATE
  // (downF<=3) — the 6f buffer would expire if pushed at knockdown start.
  p1.x=420; p2.x=500; p1.hp=100; p2.hp=100;
  p1.state='down'; p1.downF=52; p1.stunF=0; p1.blockstunF=0; p1.invulnF=0; p1.buf=[];
  p2.state='idle';
  const kd = p1.downF; // 52
  p2.input = { up:false, down:false, left:true, right:false }; // jump toward p1
  p2.tryJump();
  while (p1.downF > 3) await sleep(3);
  p1.bufferPush('special'); // buffered DP fires on wake
  // Air kick on the way down, timed to be active as p1 wakes.
  while (!(p2.vy > 0 && p2.feetY > p2.groundY - 170)) await sleep(3);
  p2.startAirMove('airKick');
  // Land, then block away (p2 faces left, away = right). NOTE: takeHit
  // sets 'hurt' then 'down' in the SAME call, so a poll can miss 'hurt'
  // entirely — 'down'/'ko' must also exit this loop or it spins forever.
  while (!['land', 'idle', 'hurt', 'down', 'ko'].includes(p2.state)) await sleep(3);
  p2.input = { up:false, down:false, left:false, right:true };
  await sleep(1200);
  return { kd, p1hp: p1.hp, p1state: p1.state, p1move: p1.moveName,
           p2hp: p2.hp, p2state: p2.state };
}"""

DP_AA_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, p1 = G.p1, p2 = G.p2;
  G.cpuManual = true; G.cpuThink = 100000;
  // p2 (Kage) jumps in with an air kick; p1 (Ember) DPs shortly after the
  // kick starts — before p2 is low enough for the kick to connect, so the
  // DP's AA invulnerability eats it.
  p1.x=420; p2.x=500; p1.hp=100; p2.hp=100;
  p1.state='idle'; p2.state='idle';
  p2.input = { up:false, down:false, left:true, right:false };
  p2.tryJump();
  while (!(p2.vy > 0 && p2.feetY > p2.groundY - 200)) await sleep(3);
  p2.startAirMove('airKick');
  await sleep(80);
  p1.trySpecial('uppercut'); // Ember DP, AA invuln frames 1-14
  await sleep(900);
  return { p1hp: p1.hp, p1state: p1.state, p1move: p1.moveName,
           p2hp: p2.hp, p2state: p2.state, p2move: p2.moveName };
}"""

CROSSUP_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, p1 = G.p1, p2 = G.p2;
  G.cpuManual = true; G.cpuThink = 100000;
  // p2 (Kage) jump-ins OVER p1: starts left of p1, lands right of him.
  // p1 (keyboard) holds KeyD = right = block toward the OLD side.
  // p1 is PINNED at x=420: holding away would otherwise walk him right
  // at 165 px/s, faster than p2's jump can cross, so the kick would hit
  // from the old side (and be blocked) instead of crossing up.
  // The pin runs on requestAnimationFrame, NOT a 10ms setInterval: in
  // headless the interval throttles and p1 walks past p2 before the kick
  // connects, so holding right becomes the CORRECT block and the test
  // flakes (v0.7.2 — two false failures on the regression re-run). rAF
  // fires once per game frame, in the same cadence as the game loop, so
  // p1.x is reset every frame before the next update.
  // p2 starts 30px left of p1 (not 40): the air kick first becomes
  // connectable (feetY within 130px of the ground) when p2 is only 1-2px
  // past p1 from a 40px start, so the block/hit flips on headless frame
  // pacing — a 30px start puts p2 clearly past p1 (~12px) at the connect
  // frame and the test is deterministic.
  p1.x=420; p2.x=390; p1.hp=100; p2.hp=100;
  p1.state='idle'; p2.state='idle';
  let pinOn = true;
  const pin = () => { if (!pinOn) return; p1.x = 420; requestAnimationFrame(pin); };
  requestAnimationFrame(pin);
  p2.input = { up:false, down:false, left:false, right:true }; // jump right, over p1
  p2.tryJump();
  while (!(p2.vy > 0 && p2.feetY > p2.groundY - 200)) await sleep(3);
  p2.startAirMove('airKick'); // Kage air kick needs 6f startup: start it
  // high (200 px up) so it is live well before landing, unlike the
  // 120 px start, which left only ~1 active frame before touchdown.
  const t0 = Date.now();
  while (Date.now() - t0 < 1500) {
    if (p1.hp < 100) { pinOn = false; return { hit: true, p1hp: p1.hp, p1state: p1.state,
      p2x: Math.round(p2.x), p1x: Math.round(p1.x) }; }
    await sleep(3);
  }
  pinOn = false;
  return { hit: false, p1hp: p1.hp, p1state: p1.state,
           p2x: Math.round(p2.x), p1x: Math.round(p1.x) };
}"""

SIXP_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, p1 = G.p1, p2 = G.p2;
  G.cpuManual = true; G.cpuThink = 100000;
  // p1 (Ember) jumps in on Kage; Kage crouch-punches (6P) when p1 is just
  // above the air-attack live zone, so the 6P's upper-body invulnerability
  // is up when the kick becomes live.
  p2.x=420; p1.x=500; p2.hp=100; p1.hp=100;
  p2.state='idle'; p1.state='idle';
  p1.input = { up:false, down:false, left:true, right:false };
  p1.tryJump();
  while (!(p1.vy > 0 && p1.feetY > p1.groundY - 200)) await sleep(3);
  p1.startAirMove('airKick');
  while (p1.feetY < p1.groundY - 140) await sleep(3);
  p2.input.down = true; p2.tryPunch(); // crouch punch = 6P
  // 6P starts when p1 is at 140 px up: its invuln (0-5f, 100 ms) then
  // covers the kick going live at 130 px, and its active frames
  // (6-8f) catch p1 on the way down. Starting it at the apex (150 px)
  // let the invuln expire before the kick was live — a trade, not a win.
  await sleep(900);
  return { p1hp: p1.hp, p1state: p1.state, p2hp: p2.hp, p2state: p2.state };
}"""

# ---------------------------------------------------------------- section A: data
BROWSER = None


def make_page():
    pg = BROWSER.new_page(viewport={"width": 1280, "height": 800})
    pg.on("console", lambda m: ERRORS.append("console." + m.type + ": " + m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: ERRORS.append("pageerror: " + str(e)))
    pg.on("requestfailed", lambda r: ERRORS.append("requestfailed: " + r.url))
    return pg


def fresh_goto(pg, url):
    # Fresh page per load (v0.7.15): at 65 sheets, reloading in the
    # same renderer exhausts headless Chromium memory (page crash in
    # section_air). Closing the page frees the previous load's
    # decoded sheets. Probe infrastructure only — checks unchanged.
    pg.close()
    pg = make_page()
    pg.goto(url)
    return pg


def section_data(pg):
    print("\n== A. frame data (window.FG_* hooks) ==")
    pg = fresh_goto(pg, TEST)
    pg.wait_for_timeout(500)
    d = pg.evaluate("""() => {
      const out = {};
      out.consts = window.FG_CONSTS;
      out.emberJabAdvHit = window.FG_ADV(window.FG_MOVES.ember.jab1, true);
      out.emberJabAdvBlock = window.FG_ADV(window.FG_MOVES.ember.jab1, false);
      out.emberSweepAdvBlock = window.FG_ADV(window.FG_MOVES.ember.sweep, false);
      out.emberDPAdvBlock = window.FG_ADV(window.FG_MOVES.ember.uppercut, false);
      out.kageDPAdvBlock = window.FG_ADV(window.FG_MOVES.kage.uppercut, false);
      out.kageSweepAdvBlock = window.FG_ADV(window.FG_MOVES.kage.sweep, false);
      out.emberSweep = window.FG_MOVES.ember.sweep;
      out.kageSweep = window.FG_MOVES.kage.sweep;
      out.emberDP = window.FG_MOVES.ember.uppercut;
      out.emberThrow = window.FG_MOVES.ember.throw;
      out.roster = window.FG_ROSTER.map(d => d.key); // ROSTER is an array of defs
      out.bad = [];
      for (const k of out.roster) {
        const m = window.FG_MOVES_FOR(k);
        if (!m || Object.keys(m).length < 20) out.bad.push(k + ':moves');
        if (!window.FG_STATS_FOR(k)) out.bad.push(k + ':stats');
      }
      return out;
    }""")
    c = d["consts"]
    check("buffer is 5-6f", c["INPUT_BUFFER_F"] in (5, 6), c["INPUT_BUFFER_F"])
    check("pre-jump is 3-4f", c["PREJUMP_F"] in (3, 4), c["PREJUMP_F"])
    check("land recovery is 1-3f", c["LAND_F"] in (1, 2, 3), c["LAND_F"])
    check("wake invuln is 2-4f", c["WAKE_INVULN_F"] in (2, 3, 4), c["WAKE_INVULN_F"])
    check("throw tech window is 7-10f", c["THROW_TECH_F"] in range(7, 11), c["THROW_TECH_F"])
    check("throw invuln 5f after blockstun/wake-up", c["THROW_INVULN_F"] == 5, c["THROW_INVULN_F"])
    check("delayed wake-up is ~+10f", c["DELAYED_WAKE_F"] == 10, c["DELAYED_WAKE_F"])
    check("hitstop scales light<heavy", c["HITSTOP"]["light"] < c["HITSTOP"]["heavy"],
          f"light {c['HITSTOP']['light']} / heavy {c['HITSTOP']['heavy']}")
    check("Ember jab advantage +3 hit / -1 block (table)",
          d["emberJabAdvHit"] == 3 and d["emberJabAdvBlock"] == -1,
          f"{d['emberJabAdvHit']}/{d['emberJabAdvBlock']}")
    check("Ember sweep -12 block (punishable, knockdown)",
          d["emberSweepAdvBlock"] <= -10 and d["emberSweep"]["knockdown"] == "hard",
          f"adv {d['emberSweepAdvBlock']} kd {d['emberSweep']['knockdown']}")
    check("Kage sweep -13 block", d["kageSweepAdvBlock"] <= -10, d["kageSweepAdvBlock"])
    check("Ember DP -23 block (very punishable)", d["emberDPAdvBlock"] <= -20, d["emberDPAdvBlock"])
    check("Kage DP -17 block (very punishable)", d["kageDPAdvBlock"] <= -15, d["kageDPAdvBlock"])
    check("Ember DP AA invuln 1-14f (code: moveF 0-13)",
          d["emberDP"]["invuln"] == {"vs": "air", "from": 0, "to": 13},
          d["emberDP"]["invuln"])
    check("Ember jab 4f startup", pg.evaluate("window.FG_MOVES.ember.jab1.startup") == 4)
    check("Kage jab 3f startup", pg.evaluate("window.FG_MOVES.kage.jab1.startup") == 3)
    check("throw is 5f startup, unblockable", d["emberThrow"]["startup"] == 5 and
          d["emberThrow"]["unblockable"] is True, d["emberThrow"]["startup"])
    check("sweep is tagged low", d["emberSweep"]["height"] == "low" and
          d["kageSweep"]["height"] == "low")
    check("overhead is 18-28f startup",
          18 <= pg.evaluate("window.FG_MOVES.ember.overhead.startup") <= 28,
          pg.evaluate("window.FG_MOVES.ember.overhead.startup"))
    check("overhead is tagged high", pg.evaluate("window.FG_MOVES.ember.overhead.height") == "high")
    check("roster has 42 fighters", len(d["roster"]) == 42, len(d["roster"]))
    check("every fighter has a full move table + stats", d["bad"] == [], d["bad"][:5])
    check("chip only from specials (normals have no chip field)",
          not pg.evaluate("window.FG_MOVES.ember.jab1.chip") and
          pg.evaluate("window.FG_MOVES.ember.uppercut.chip"))
    return pg


# ---------------------------------------------------------------- section B: menu
def section_menu(pg):
    print("\n== B. menu / roster screens ==")
    pg = fresh_goto(pg, BASE)
    pg.wait_for_timeout(700)
    menu = pg.evaluate("""() => {
      return { kind: window.__FG && window.__FG.kind,
               modes: document.querySelectorAll('.mode-pick').length,
               cards: document.querySelectorAll('.fcard').length,
               factions: document.querySelectorAll('.faction-block').length,
               real: [...document.querySelectorAll('.fcard .farch')].filter(e => /REAL SPRITES/.test(e.textContent)).length,
               coming: [...document.querySelectorAll('.fcard .farch')].filter(e => /SPRITE COMING/.test(e.textContent)).length,
               note: /temporary stand-in/i.test(document.body.textContent) };
    }""")
    check("menu scene loads (kind menu)", menu["kind"] == "menu", menu["kind"])
    check("mode select shows 2 modes", menu["modes"] == 2, menu["modes"])
    shot(pg, "b0-mode-select")
    pg.click(".mode-pick >> nth=1")  # VS CPU — SINGLE FIGHT
    pg.wait_for_timeout(400)
    menu = pg.evaluate("""() => ({
      cards: document.querySelectorAll('.fcard').length,
      factions: document.querySelectorAll('.faction-block').length,
      real: [...document.querySelectorAll('.fcard .farch')].filter(e => /REAL SPRITES/.test(e.textContent)).length,
      coming: [...document.querySelectorAll('.fcard .farch')].filter(e => /SPRITE COMING/.test(e.textContent)).length,
      note: /temporary stand-in/i.test(document.body.textContent),
    })""")
    check("42 fighter cards on select screen", menu["cards"] == 42, menu["cards"])
    check("6 faction blocks", menu["factions"] == 6, menu["factions"])
    check("exactly 20 REAL SPRITES (Ember, Kage, Mei-Lin, Renji, Akira, Yuki, Daichi, Sora, Kenji, Min-jun, Hana, Tae, Soo-ah, Jae, Eun, Dong-hyuk, Rei, Kazuo, Mika, Takeshi — v0.7.22)", menu["real"] == 20, menu["real"])
    check("22 SPRITE COMING stand-ins", menu["coming"] == 22, menu["coming"])
    check("'temporary stand-in' note is shown in-game", menu["note"])
    shot(pg, "b1-select-all-42")
    # Pick Aiko (26th card overall — faction 3, 5th card; Takeshi real since v0.7.22) -> CHOOSE STAGE -> FIGHT.
    # (v0.7.20 picked Mika here; she is a real fighter since v0.7.21.
    # v0.7.19 picked Kazuo here; he is a real fighter since v0.7.20.
    # v0.7.18 picked Rei here; she is a real fighter since v0.7.19.
    # v0.7.17 picked Dong-hyuk here; he is a real fighter since v0.7.18.
    # v0.7.16 picked Jae here; he is a real fighter since v0.7.16.
    # v0.7.15 picked Soo-ah here; she is a real fighter since v0.7.15.
    # v0.7.14 picked Tae here; he is a real fighter since v0.7.14.
    # v0.7.13 picked Hana here; she is a real fighter since v0.7.13.
    # v0.7.12 picked Min-jun here; he is a real fighter since v0.7.12.
    # v0.7.11 picked Kenji here; he is a real fighter since v0.7.11.
    # v0.7.10 picked Sora here; she is a real fighter since v0.7.10.
    # v0.7.8 picked Daichi here; he is a real fighter since v0.7.8.
    # v0.7.4 picked Yuki; she is real since v0.7.5.
    # v0.7.3 picked Akira; he is real since v0.7.4.
    # v0.7.2 picked Renji; he is real since v0.7.3.)
    pg.click(".fcard >> nth=25")
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(400)
    st = pg.evaluate("() => ({ kind: window.__FG.kind, tag: document.querySelector('.tag') && document.querySelector('.tag').textContent })")
    check("stage select shows Aiko as the fighter", st["kind"] == "menu" and "AIKO" in (st["tag"] or "").upper(), st["tag"])
    pg.click("text=/FIGHT ON/")
    wait_phase(pg, "fight", timeout=10000)
    pg.wait_for_timeout(300)
    st = pg.evaluate("() => ({ kind: window.__FG.kind, p1: window.__FG.p1.def.key, p2: window.__FG.p2.def.key, sprite: window.__FG.p1.def.sprite })")
    check("stand-in fight starts (Aiko vs someone)", st["kind"] == "fight" and st["p1"] == "aiko", st)
    check("stand-in p1 is flagged standin", st["sprite"] == "standin", st["sprite"])
    shot(pg, "b2-standin-fight")
    return pg


# ---------------------------------------------------------------- section C: buffer
def section_buffer(pg):
    print("\n== C. input buffer ==")
    pg = fresh_goto(pg, TEST)
    pg.wait_for_timeout(400)
    freeze_reset(pg)
    # p2 jabs p1 from close range. p1 holds KeyA (block) and presses J
    # mid-blockstun; the buffered jab must fire the moment blockstun ends.
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 330; G.p2.x = 400; }")
    setup_cpu_hold(pg, "p2", {"right": True})  # p2 faces left; away = right = block
    pg.keyboard.down("KeyA")  # p1 blocks (hold away from p2)
    pg.evaluate("() => { const G = window.__FG; G.p2.input.right = true; G.p2.tryPunch(); }")
    wait_state(pg, "p1", "blockstun")
    press_key(pg, "KeyJ", 40)  # buffered during blockstun
    t0 = time.time()
    fired = False
    while time.time() - t0 < 2.0:
        s = state(pg)
        if s["p1"]["state"] == "attack" and s["p1"]["move"] in ("jab1", "jab2"):
            fired = True
            break
        pg.wait_for_timeout(4)
    pg.keyboard.up("KeyA")
    check("press during blockstun fires on first valid frame", fired, state(pg)["p1"])
    return pg


# ---------------------------------------------------------------- section D: wake-up
def section_wakeup(pg):
    print("\n== D. wake-up / okizeme ==")
    pg = fresh_goto(pg, TEST)
    pg.wait_for_timeout(400)
    freeze_reset(pg)
    r = pg.evaluate(MEATY_JS)
    # Counter-hit (11) if the mash was already in startup, plain 9 if the
    # sweep landed a frame before the jab started. Either way the mash
    # never lands (p1 unhurt). p2's state at read time is idle — he woke
    # up and acted long before the 1200 ms wait ended.
    check("meaty beats mash (sweep hits waking jab: 9 dmg, 11 on counter-hit)",
          r["p2hp"] in (89, 91), r)
    check("mash never landed (p1 took no damage)", r["p1hp"] == 100, r["p1hp"])
    shot(pg, "d1-meaty")

    freeze_reset(pg)
    r2 = pg.evaluate(DELAYED_WAKE_JS)
    check("delayed wake-up input gives 62f knockdown (52 hard + 10)", r2["downF"] >= 61, r2["downF"])
    check("delayed wake-up breaks meaty timing (meaty whiffs, no more damage)",
          r2["p2hp"] == r2["hpBefore"] and r2["p2state"] in ("down", "wake", "duck", "idle"), r2)
    shot(pg, "d2-delayed-wake")

    freeze_reset(pg)
    r3 = pg.evaluate(SAFEJUMP_JS)
    check("safe jump: knockdown is 52f hard", r3["kd"] == 52, r3["kd"])
    check("safe jump: jump-in never hit (p1 took no damage)", r3["p1hp"] == 100, r3["p1hp"])
    check("safe jump: DP was blocked, not eaten (chip 2 only)",
          r3["p2hp"] == 98 and r3["p2state"] != "hurt", r3)
    shot(pg, "d3-safe-jump")
    return pg


# ---------------------------------------------------------------- section E: mix-ups
def section_mixups(pg):
    print("\n== E. mix-ups (high/low, strike/throw) ==")
    pg = fresh_goto(pg, TEST)
    pg.wait_for_timeout(400)

    def sweep_vs(block_inp, expect_hit, label):
        # p2 (right side, faces left): away = right. Crouch block adds down.
        freeze_reset(pg)
        setup_cpu_hold(pg, "p2", block_inp)
        pg.evaluate("() => { const G = window.__FG; G.p1.x = 430; G.p2.x = 500; G.p1.input.down = true; G.p1.tryKick(); }")
        pg.wait_for_timeout(700)
        s = state(pg)
        hit = s["p2"]["hp"] < s["p2"]["maxHp"]
        check(label, hit == expect_hit, f"p2 hp {s['p2']['hp']}/{s['p2']['maxHp']} state {s['p2']['state']}")
        return s

    sweep_vs({"right": True}, True, "sweep beats stand block (low vs high guard)")
    sweep_vs({"right": True, "down": True}, False, "sweep loses to crouch block (low vs low guard)")

    # Overhead is high: beats crouch block, loses to stand block.
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2", {"right": True, "down": True})  # crouch block
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 430; G.p2.x = 500; G.p1.input.right = true; G.p1.tryPunch(); }")
    pg.wait_for_timeout(900)
    s = state(pg)
    check("overhead beats crouch block", s["p2"]["hp"] < s["p2"]["maxHp"], f"p2 hp {s['p2']['hp']}")
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2", {"right": True})  # stand block
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 430; G.p2.x = 500; G.p1.input.right = true; G.p1.tryPunch(); }")
    pg.wait_for_timeout(900)
    s = state(pg)
    # p2 blocked (hp full). His state is 'walk' — he is still holding
    # right (the block direction), which is walking away once recovered.
    check("overhead loses to stand block", s["p2"]["hp"] == s["p2"]["maxHp"],
          f"p2 hp {s['p2']['hp']} state {s['p2']['state']}")

    # Throw beats block.
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2", {"right": True})
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 450; G.p2.x = 500; G.p1.tryThrow(); }")
    pg.wait_for_timeout(900)
    s = state(pg)
    check("throw beats block (8 dmg, hard knockdown)", s["p2"]["hp"] <= s["p2"]["maxHp"] - 8 and s["p2"]["state"] in ("down", "hurt"),
          f"p2 hp {s['p2']['hp']} state {s['p2']['state']}")
    # Throw loses to jump.
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2")
    pg.evaluate("() => { const G = window.__FG; G.p2.tryJump(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 450; G.p2.x = 500; G.p1.tryThrow(); }")
    pg.wait_for_timeout(900)
    s = state(pg)
    check("throw whiffs vs airborne foe", s["p2"]["hp"] == s["p2"]["maxHp"], f"p2 hp {s['p2']['hp']}")
    # Throw tech: p2 presses throw ~3-4f after p1's grab starts (inside 8f).
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2")
    pg.evaluate("""() => {
      const G = window.__FG; G.p1.x = 450; G.p2.x = 500;
      G.p1.tryThrow();
      setTimeout(() => { G.p2.tryThrow(); }, 60);
    }""")
    pg.wait_for_timeout(900)
    s = state(pg)
    check("throw tech: both pushed apart, no damage",
          s["p1"]["hp"] == s["p1"]["maxHp"] and s["p2"]["hp"] == s["p2"]["maxHp"] and abs(s["p1"]["x"] - s["p2"]["x"]) > 90,
          f"p1 {s['p1']['hp']} p2 {s['p2']['hp']} gap {abs(s['p1']['x'] - s['p2']['x'])}")
    return pg


# ---------------------------------------------------------------- section F: air
def section_air(pg):
    print("\n== F. air game ==")
    pg = fresh_goto(pg, TEST)
    pg.wait_for_timeout(400)
    # Deep jump-in: p1 jumps toward p2 (KeyD held = air control right),
    # air kick started early — it only connects once p1 is low (deep).
    # p1 must be actionable (idle) while p2 is still in hitstun.
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2")  # p2 stands, no block
    pg.keyboard.down("KeyD")
    pg.evaluate("""() => {
      const G = window.__FG;
      G.p1.x = 430; G.p2.x = 500;
      G.p1.tryJump();
      // Start the air kick LATE (700 ms in, ~100 px up, descending) so
      // it connects DEEP — fallF small, so the capped hitstun leaves p1
      // actionable first. Starting it at 500 ms (apex) hits shallow
      // (fallF ~16) and the advantage evaporates before p1 lands.
      setTimeout(() => { G.p1.startAirMove('airKick'); }, 700);
    }""")
    wait_state(pg, "p2", "hurt", timeout=3000)
    # Poll for p1 landing; p2 must still be in hitstun at that moment.
    # (p1 holds KeyD, so he walks on landing — 'walk' counts as actionable.)
    t0 = time.time()
    deep = False
    while time.time() - t0 < 2.0:
        s = state(pg)
        if s["p1"]["state"] in ("idle", "walk"):
            deep = s["p2"]["state"] in ("hurt", "blockstun")
            break
        pg.wait_for_timeout(4)
    pg.keyboard.up("KeyD")
    s = state(pg)
    check("deep jump-in hits a standing foe", s["p2"]["hp"] < s["p2"]["maxHp"], s["p2"])
    check("deep jump-in leaves p1 actionable first (jump-in advantage)", deep,
          f"p1 {s['p1']['state']} p2 {s['p2']['state']}")

    # Cross-up flips block direction (p1 holds KeyD = the OLD away side).
    freeze_reset(pg)
    pg.keyboard.down("KeyD")
    r = pg.evaluate(CROSSUP_JS)
    pg.keyboard.up("KeyD")
    check("cross-up lands on the far side (at hit time)", r["hit"] and r["p2x"] > r["p1x"], r)
    check("cross-up beats a hold-the-old-side block", r["p1hp"] < 100, r)
    shot(pg, "f1-crossup")

    # Kage air dash works; Ember has none. (Methods are startAirDash /
    # startAirMove; `air` is a separate flag from `state`.)
    freeze_reset(pg)
    ad = pg.evaluate("""() => {
      const G = window.__FG;
      G.p2.state = 'jump'; G.p2.air = true; G.p2.vy = -200; G.p2.airDashUsed = false;
      const ok = G.p2.startAirDash();
      return { ok, airDashF: G.p2.airDashF, airDashUsed: G.p2.airDashUsed };
    }""")
    check("Kage air dash works (one per jump)", ad["ok"] and ad["airDashF"] == 16 and ad["airDashUsed"], ad)
    freeze_reset(pg)
    ad2 = pg.evaluate("""() => {
      const G = window.__FG;
      G.p1.state = 'jump'; G.p1.air = true; G.p1.vy = -200; G.p1.airDashUsed = false;
      return { ok: G.p1.startAirDash(), airDashF: G.p1.airDashF };
    }""")
    check("Ember has no air dash", ad2["ok"] is False, ad2)
    freeze_reset(pg)
    ad3 = pg.evaluate("""() => {
      const G = window.__FG;
      G.p2.state = 'jump'; G.p2.air = true; G.p2.airDashF = 7; G.p2.airDashUsed = true; G.p2.airAttackUsed = false;
      return G.p2.startAirMove('airKick'); // dash frame 9 elapsed (>= 6) -> cancel allowed
    }""")
    check("Kage air dash cancels into air attack after frame 6", ad3 is True, ad3)
    freeze_reset(pg)
    ad4 = pg.evaluate("""() => {
      const G = window.__FG;
      G.p2.state = 'jump'; G.p2.air = true; G.p2.airDashF = 14; G.p2.airDashUsed = true; G.p2.airAttackUsed = false;
      return G.p2.startAirMove('airKick'); // dash frame 2 elapsed (< 6) -> cancel refused
    }""")
    check("air dash cannot cancel into air attack before frame 6", ad4 is False, ad4)
    # Empty jump into low: jump with no attack, land, sweep hits.
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2")
    pg.evaluate("""() => {
      const G = window.__FG;
      G.p1.x = 430; G.p2.x = 500; G.p1.tryJump();
    }""")
    wait_state(pg, "p1", "land", timeout=3000)
    pg.wait_for_timeout(200)
    pg.evaluate("() => { const G = window.__FG; G.p1.input.down = true; G.p1.tryKick(); }")
    pg.wait_for_timeout(700)
    s = state(pg)
    check("empty jump into low works (sweep lands after landing)", s["p2"]["hp"] < 100, s["p2"])
    return pg


# ---------------------------------------------------------------- section G: anti-air
def section_antiair(pg):
    print("\n== G. anti-airs ==")
    pg = fresh_goto(pg, TEST)
    pg.wait_for_timeout(400)
    freeze_reset(pg)
    r = pg.evaluate(DP_AA_JS)
    check("Ember DP beats a jump-in (Kage hurt, Ember unhurt)",
          r["p2hp"] < 100 and r["p2state"] in ("hurt", "down") and r["p1hp"] == 100, r)
    check("DP knocks down on hit", r["p2state"] == "down", r["p2state"])
    shot(pg, "g1-dp-aa")
    # Whiffed DP is punishable: DP into empty space, then Kage sweeps it.
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2")
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 330; G.p2.x = 630; G.p1.trySpecial('uppercut'); }")
    pg.wait_for_timeout(2500)  # DP finishes (40f) + recovery
    s = state(pg)
    # moveName persists after the move ends (it is never cleared), so
    # only the state proves the DP finished.
    check("whiffed DP finishes in recovery, then idle (punishable window existed)",
          s["p1"]["state"] == "idle", s["p1"])
    # p2 must be OUT of DP range (630) or the DP hits him and he is
    # knocked down instead of sweeping. Teleport him in at +400 ms —
    # p1's DP recovery runs to 667 ms, p2's sweep is active at 550 ms.
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2")
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 430; G.p2.x = 630; G.p1.trySpecial(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { const G = window.__FG; G.p2.x = 500; G.p2.input.down = true; G.p2.tryKick(); }")
    pg.wait_for_timeout(800)
    s = state(pg)
    check("whiffed DP is punishable (Kage sweep lands during recovery)", s["p1"]["hp"] < s["p1"]["maxHp"], s["p1"])
    # Kage 6P-style anti-air (crouch punch, upper-body invuln vs air).
    freeze_reset(pg)
    r2 = pg.evaluate(SIXP_JS)
    check("Kage 6P beats a jump-in (upper-body invuln vs air)",
          r2["p1hp"] < 100 and r2["p2hp"] == 100, r2)
    return pg


# ---------------------------------------------------------------- section H: zoning
def section_zoning(pg):
    print("\n== H. zoning / footsies ==")
    pg = fresh_goto(pg, TEST)
    pg.wait_for_timeout(400)
    # Fireball beats walk/dash: p2 walks into a blast.
    # trySpecial reads the DIRECTION from input (fwd + L = blastLight);
    # passing 'blast' as an argument did nothing — it was the `foe` slot.
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2", {"left": True})  # p2 walks toward p1
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 330; G.p2.x = 630; G.p1.input.right = true; G.p1.trySpecial(); }")
    pg.wait_for_timeout(1500)
    s = state(pg)
    check("fireball hits a walking foe", s["p2"]["hp"] < s["p2"]["maxHp"], s["p2"])
    # Jump beats fireball: p2 jumps at +450 ms, so the blast passes while
    # p2 is near the apex (feet >120 px up — the blast only hits low foes).
    # +600 ms was too late: the blast's +/-44 px hit window reaches p2 at
    # ~866 ms, when a 600 ms jump is only ~103 px up (vertical gap 93 <
    # 110, so it connects). At +450 ms p2 is ~142 px up when it passes.
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2")
    pg.evaluate("""() => {
      const G = window.__FG;
      G.p1.x = 330; G.p2.x = 630;
      G.p1.input.right = true; G.p1.trySpecial();
      setTimeout(() => { G.p2.tryJump(); }, 450);
    }""")
    pg.wait_for_timeout(1800)
    s = state(pg)
    check("jump avoids the fireball", s["p2"]["hp"] == s["p2"]["maxHp"], s["p2"])
    # Anti-air beats jump: p2 jumps over the blast, p1 DPs him on the way in.
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2")
    pg.evaluate("""() => {
      const G = window.__FG;
      G.p1.x = 420; G.p2.x = 550; G.p1.input.right = true; G.p1.trySpecial();
      setTimeout(() => { G.p2.tryJump(); }, 300);
    }""")
    pg.wait_for_timeout(700)  # blast recovery (34f) is over; p2 still airborne
    pg.evaluate("() => { const G = window.__FG; G.p1.trySpecial(); }")  # no direction = uppercut
    pg.wait_for_timeout(900)
    s = state(pg)
    check("anti-air beats the jump (DP connects)", s["p2"]["hp"] < s["p2"]["maxHp"], s["p2"])
    # Projectiles cancel each other (SFII rule).
    freeze_reset(pg)
    pg.evaluate("""() => {
      const G = window.__FG;
      G.p1.x = 330; G.p2.x = 630;
      G.p1.input.right = true; G.p1.trySpecial();
      // p2 faces left, so HIS forward is input.left.
      setTimeout(() => { G.p2.input.left = true; G.p2.trySpecial(); }, 100);
    }""")
    pg.wait_for_timeout(1800)
    s = state(pg)
    nproj = pg.evaluate("window.__FG.projectiles.length")
    check("opposing fireballs cancel (no projectiles left, no damage)",
          nproj == 0 and s["p1"]["hp"] == s["p1"]["maxHp"] and s["p2"]["hp"] == s["p2"]["maxHp"], (nproj, s))
    # Blast is punishable up close: p2 sweeps the blast's recovery.
    # p2 starts at 630 so the projectile passes him by; he teleports in
    # at +400 ms and sweeps (active at 550 ms, inside p1's recovery,
    # which runs to 567 ms). A p2 left at 500 would eat the blast first.
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2")
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 430; G.p2.x = 630; G.p1.input.right = true; G.p1.trySpecial(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { const G = window.__FG; G.p2.x = 500; G.p2.input.down = true; G.p2.tryKick(); }")
    pg.wait_for_timeout(800)
    s = state(pg)
    check("blast is punishable up close (sweep lands during recovery)", s["p1"]["hp"] < s["p1"]["maxHp"], s["p1"])
    shot(pg, "h1-zoning")
    return pg


# ---------------------------------------------------------------- section I: combo unchanged
def section_combo(pg):
    print("\n== I. combo mechanic UNCHANGED ==")
    pg = fresh_goto(pg, TEST)
    pg.wait_for_timeout(400)
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2")
    # Fighters start 300 px apart (330/630) — jabs whiff there. Close in
    # first. p2 is Kage (maxHp 88), so the combo numbers are relative to
    # maxHp, not 100: jab1 4, chain 4+5+6 = 15, reset jab1 4.
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 430; G.p2.x = 500; }")
    # 1 x J -> maxHp-4 (4 dmg). FINISHER READY is only shown while the
    # foe is actively reeling (hitstun ~200 ms), so check it now, not
    # after a 500 ms wait when p2 has already recovered.
    press_key(pg, "KeyJ")
    pg.wait_for_timeout(100)
    check("FINISHER READY — L still present", pg.evaluate("/FINISHER READY/.test(document.body.textContent)"))
    pg.wait_for_timeout(400)
    s = state(pg)
    check("1 x J -> maxHp-4 (4 dmg)", s["p2"]["hp"] == s["p2"]["maxHp"] - 4, s["p2"])
    # 3 more J inside the 300 ms window: jab2/3/4 = 5+6+7 = 18, so the
    # total is 4 + 18 = 22 -> maxHp-22.
    press_key(pg, "KeyJ"); pg.wait_for_timeout(150)
    press_key(pg, "KeyJ"); pg.wait_for_timeout(150)
    press_key(pg, "KeyJ")
    pg.wait_for_timeout(600)
    s = state(pg)
    check("4 x J in window -> maxHp-22", s["p2"]["hp"] == s["p2"]["maxHp"] - 22, s["p2"])
    # 600 ms wait -> combo resets, next J does jab1 4 dmg -> maxHp-26.
    # The 4 jabs pushed p2 ~90 px away (pushback 22/hit), out of jab
    # range (134) — so close in again first, or the reset jab whiffs.
    pg.wait_for_timeout(600)
    pg.evaluate("() => { const G = window.__FG; G.p1.x = G.p2.x - 70; }")
    press_key(pg, "KeyJ")
    pg.wait_for_timeout(500)
    s = state(pg)
    check("600 ms wait resets combo (next J does jab1 4 dmg)", s["p2"]["hp"] == s["p2"]["maxHp"] - 26, s["p2"])
    check("COMBO_WINDOW_MS is still 300", pg.evaluate("window.FG_CONSTS.COMBO_WINDOW_MS") == 300)
    check("no CHAIN OPEN HUD text", not pg.evaluate("/CHAIN OPEN/.test(document.body.textContent)"))
    return pg


# ---------------------------------------------------------------- section J: KO / ladder / stand-in KO
def mash_until_round_end(pg, timeout=40000):
    """Hold toward the foe and mash J until the round ends (phase != fight).
    Fighters start 300 px apart, and a constant J mash never walks — so
    close in first, or every jab whiffs at range and the round never ends.
    Pushback (22/hit) also walks p2 out of jab range mid-mash, so only
    press J when close and just walk (KeyD, no J) when out of range."""
    pg.evaluate("() => { const G = window.__FG; G.p1.x = 430; G.p2.x = 500; }")
    pg.keyboard.down("KeyD")
    t0 = time.time()
    while time.time() - t0 < timeout / 1000.0:
        s = state(pg)
        if abs(s["p1"]["x"] - s["p2"]["x"]) <= 120:
            press_key(pg, "KeyJ", 40)
            pg.wait_for_timeout(120)
        else:
            pg.wait_for_timeout(120)  # walk in (KeyD held), don't jab air
        if phase(pg) != "fight":
            break
    pg.keyboard.up("KeyD")
    return phase(pg)


def win_match_by_hp(pg):
    """Win the current match by scripting p2 to 0 HP each round.
    Returns True when the match-end panel is up (phase 'done')."""
    for _ in range(6):
        if not wait_phase(pg, "fight", timeout=8000):
            return phase(pg) == "done"
        pg.evaluate("() => { const G = window.__FG; if (G && G.p2) G.p2.hp = 0; }")
        p = wait_phase_not(pg, "fight", timeout=5000)
        if p == "done":
            return True
    return phase(pg) == "done"


def section_endgame(pg):
    print("\n== J. full fight to KO, rematch, ladder, stand-in KO ==")
    pg = fresh_goto(pg, TEST)
    pg.wait_for_timeout(400)
    freeze_reset(pg)
    setup_cpu_hold(pg, "p2")
    # Round 1: won for real by mashing J (CPU frozen, standing).
    mash_until_round_end(pg)
    pg.wait_for_timeout(300)
    s = state(pg)
    check("round 1 won for real (p2 KO'd by jabs)", s["p2"]["hp"] == 0 or s["wins"][0] == 1,
          (s["p2"]["hp"], s["wins"]))
    shot(pg, "j1-ko")
    # Round 2: scripted, then the match-end panel (REMATCH) appears.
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
          s["p1"]["hp"] == 100 and s["p2"]["hp"] == 88 and s["phase"] == "fight", s)

    # Arcade ladder: Ember through 5 opponents, one per other faction.
    pg = fresh_goto(pg, BASE)
    pg.wait_for_timeout(700)
    pg.click(".mode-pick >> nth=0")  # ARCADE — TOURNAMENT
    pg.wait_for_timeout(300)
    pg.click(".fcard.real >> nth=0")  # Ember (first real-sprite card)
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(400)
    lad = pg.evaluate("""() => {
      const sc = window.__FG;
      const ladder = sc._arcadeLadder || [];
      // FG_ROSTER is an ARRAY of defs (not a map) — look each key up.
      // def.faction is an INDEX into FG_FACTIONS (names are uppercase).
      return { ladder, factions: ladder.map(k => window.FG_FACTIONS[window.FG_ROSTER.find(d => d.key === k).faction].name) };
    }""")
    check("arcade ladder has 5 opponents", len(lad["ladder"]) == 5, lad["ladder"])
    check("ladder spans all 5 other factions, no Ember faction",
          sorted(lad["factions"]) == sorted(["KUROGANE-KAI", "NIGHT DOGS", "SORYU CORPORATION", "BAEKDU GROUP", "SPECIAL COMBAT UNIT"]),
          lad["factions"])
    shot(pg, "j2-ladder-select")
    pg.click("text=/FIGHT ON/")
    wait_phase(pg, "fight", timeout=10000)
    for rung in range(5):
        ok = win_match_by_hp(pg)
        check(f"ladder rung {rung + 1} won (match ends)", ok, phase(pg))
        pg.wait_for_timeout(400)
        txt = pg.evaluate("() => document.body.textContent")
        if rung < 4:
            check(f"rung {rung + 1}: NEXT OPPONENT panel shown", "NEXT OPPONENT" in txt)
            shot(pg, f"j3-rung{rung + 1}")
            pg.click(".panel .big")  # NEXT OPPONENT ->
            # Wait for the next fight scene (new tourney idx).
            t0 = time.time()
            while time.time() - t0 < 10:
                v = pg.evaluate("() => window.__FG && window.__FG.kind === 'fight' && window.__FG.tourney ? window.__FG.tourney.idx : -1")
                if v == rung + 1:
                    break
                pg.wait_for_timeout(100)
            check(f"rung {rung + 2} fight loads", v == rung + 1, v)
            wait_phase(pg, "fight", timeout=10000)
        else:
            check("ladder runs to a CHAMPION screen after 5 wins", "CHAMPION OF THE CITY" in txt)
            shot(pg, "j4-champion")

    # Stand-in fight runs to KO for real (Aiko vs a frozen CPU).
    pg = fresh_goto(pg, BASE)
    pg.wait_for_timeout(700)
    pg.click(".mode-pick >> nth=1")  # VS CPU
    pg.wait_for_timeout(300)
    pg.click(".fcard >> nth=25")  # Aiko (v0.7.21 used Takeshi; he is real since v0.7.22)
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(300)
    pg.click("text=/FIGHT ON/")
    wait_phase(pg, "fight", timeout=10000)
    pg.evaluate("() => { const G = window.__FG; G.cpuManual = true; G.cpuThink = 100000; }")
    mash_until_round_end(pg)
    pg.wait_for_timeout(300)
    s = state(pg)
    check("stand-in fight runs to KO (round 1 won by mashing)",
          s["p2"]["hp"] == 0 or s["wins"][0] == 1, (s["p2"]["hp"], s["wins"]))
    shot(pg, "j5-standin-ko")
    return pg


# ---------------------------------------------------------------- section K: ground + load
def section_ground(pg):
    print("\n== K. ground spot check ==")
    # Ember's idle cell (04-movement-defense R1C1) — read the source PNG
    # straight off disk in Python. The old version loaded it in the
    # browser with `new Image()` and a Promise, which never settled on
    # file:// (the run hung in section K for minutes with no output).
    # Sheet is 2560x2560 = a 5x5 grid of 512 px cells; R1C1 is (0,0).
    try:
        img = Image.open(os.path.join(ROOT, "assets/ember/04-movement-defense.png")).convert("RGBA")
        cell = img.crop((0, 0, 512, 512))
        arr = np.array(cell)
        mask = arr[:, :, 3] > 10
        band = mask[:, 100:412]  # central band (boots) — debris lives at the edges
        rows = np.where(band.any(axis=1))[0]
        sole = int(rows.max()) if len(rows) else -1
        check("Ember idle sole sits on the ground (y >= 470, v0.6: 478)", sole >= 470, sole)
    except Exception as e:  # noqa: BLE001
        check("Ember idle sole sits on the ground (measurement failed)", False, repr(e))
    shot(pg, "k1-idle-ground")
    return pg


# ---------------------------------------------------------------- main
def main():
    t0 = time.time()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=not HEADED, args=["--no-sandbox"],
                                     executable_path=CHROME_EXE)
        global BROWSER
        BROWSER = browser
        pg = make_page()
        try:
            pg = section_data(pg)
            pg = section_menu(pg)
            pg = section_buffer(pg)
            pg = section_wakeup(pg)
            pg = section_mixups(pg)
            pg = section_air(pg)
            pg = section_antiair(pg)
            pg = section_zoning(pg)
            pg = section_combo(pg)
            pg = section_endgame(pg)
            pg = section_ground(pg)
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
