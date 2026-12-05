#!/usr/bin/env python3
"""verify_dmg0.py — headless verification for FIGHTING UNIVERSE v0.7.7
(dmg <= 0 is a NON-HIT in takeHit — Daichi A2 Yorikiri grip).

Runs against file://~/workspace/fighting-game/index.html in Chromium via
Playwright. Same driving notes as verify_yuki.py: p1 is the keyboard
player, p2 (CPU) is frozen with window.__FG.cpuManual = true.

What is proven (Ember as p1, jab1 with dmg temporarily set to 0 — the
anomaly probe proved the OLD code dealt 1 HP here; this script proves the
fix on current code):
  A. a dmg:0 chain hit that connects does NOTHING: foe HP unchanged, no
     hitstun, no blockstun even when the foe is holding block, no pushback
     (x unchanged), attacker's comboCount stays 0, and the defender's
     in-progress chain (comboCount/comboStep/comboKind/comboWindowUntil/
     comboQueue, set up by hand) is NOT dropped.
  B. the chain still continues past the zero-damage link: pressing punch
     again inside the 300ms window plays jab2, which deals its real damage
     and increments comboCount — the grip is a chain link, not a whiff.
  C. control: with jab1 dmg restored, the same hit deals its real damage,
     stuns, and increments comboCount — normal dmg>0 hits are unaffected.

Usage: ~/workspace/fight-venv/bin/python verify/verify_dmg0.py [--headed]
"""
import glob
import os
import sys
import time

from playwright.sync_api import sync_playwright

_CHROME = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome"))
CHROME_EXE = _CHROME[0] if _CHROME else None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = "file://" + ROOT + "/index.html"

HEADED = "--headed" in sys.argv
PASS = []
FAIL = []
ERRORS = []


def check(name, ok, detail=""):
    (PASS if ok else FAIL).append(name)
    print(("  PASS " if ok else "  FAIL ") + name + ((" — " + str(detail)) if detail else ""))


def phase(pg):
    return pg.evaluate("() => window.__FG ? (window.__FG.phase || window.__FG.kind) : null")


def wait_phase(pg, want, timeout=10000):
    t0 = time.time()
    while time.time() - t0 < timeout / 1000.0:
        if phase(pg) == want:
            return True
        pg.wait_for_timeout(30)
    return False


def snap(pg):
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


def reset_fight(pg, p2_block=False, p2_chain=False):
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
      return { jab1dmg: G.p1.moves.jab1.dmg, jab2dmg: G.p1.moves.jab2.dmg,
               p2max: p2.maxHp };
    }""", {"p2_block": p2_block, "p2_chain": p2_chain})


def wait_idle(pg, timeout=2000):
    t0 = time.time()
    while time.time() - t0 < timeout / 1000.0:
        if snap(pg)["p1"]["state"] == "idle":
            return True
        pg.wait_for_timeout(10)
    return False


def main():
    t0 = time.time()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=not HEADED, args=["--no-sandbox"],
                                     executable_path=CHROME_EXE)
        pg = browser.new_page(viewport={"width": 1280, "height": 800})
        pg.on("console", lambda m: ERRORS.append("console." + m.type + ": " + m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: ERRORS.append("pageerror: " + str(e)))
        pg.on("requestfailed", lambda r: ERRORS.append("requestfailed: " + r.url))
        try:
            # --- start a VS CPU fight as Ember ---
            pg.goto(BASE)
            t1 = time.time()
            load = None
            while time.time() - t1 < 30:
                load = pg.evaluate("() => window.FG_LOAD ? { total: window.FG_LOAD.total, done: window.FG_LOAD.done, failed: window.FG_LOAD.failed } : null")
                if load and load["total"] and load["done"] == load["total"]:
                    break
                pg.wait_for_timeout(200)
            check("load bar reaches 100%, zero failed", load and load["done"] == load["total"] and load["failed"] == [], load)
            pg.wait_for_timeout(800)
            pg.click(".mode-pick >> nth=1")  # VS CPU
            pg.wait_for_timeout(400)
            pg.click(".fcard >> nth=0")  # Ember
            pg.wait_for_timeout(200)
            pg.click("text=CHOOSE STAGE")
            pg.wait_for_timeout(400)
            pg.click("text=/FIGHT ON/")
            check("fight starts (phase fight)", wait_phase(pg, "fight"), phase(pg))

            # --- A. dmg:0 grip does nothing ---
            print("\n== A. dmg:0 chain hit is a non-hit ==")
            info = reset_fight(pg, p2_chain=True)
            check("Ember jab1 has real dmg before the probe", info["jab1dmg"] > 0, info)
            pg.evaluate("() => { window.__FG.p1.moves.jab1.dmg = 0; return true; }")
            s0 = snap(pg)
            pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryPunch(); return true; }")
            pg.wait_for_timeout(500)
            wait_idle(pg)
            s1 = snap(pg)
            check("dmg:0 hit leaves foe HP unchanged", s1["p2"]["hp"] == s0["p2"]["hp"], (s0["p2"]["hp"], s1["p2"]["hp"]))
            check("dmg:0 hit applies no hitstun (foe stays idle)", s1["p2"]["state"] == "idle" and s1["p2"]["stunF"] == 0, (s1["p2"]["state"], s1["p2"]["stunF"]))
            check("dmg:0 hit applies no pushback (foe x unchanged)", s1["p2"]["x"] == s0["p2"]["x"], (s0["p2"]["x"], s1["p2"]["x"]))
            check("dmg:0 hit does not increment attacker comboCount", s1["p1"]["comboCount"] == 0, s1["p1"]["comboCount"])
            check("dmg:0 hit does not drop defender's chain (count/step/kind/window/queue kept)",
                  s1["p2"]["comboCount"] == 2 and s1["p2"]["comboStep"] == 2 and
                  s1["p2"]["comboKind"] == "punch" and s1["p2"]["win"] and s1["p2"]["queue"] == 1,
                  (s1["p2"]["comboCount"], s1["p2"]["comboStep"], s1["p2"]["comboKind"], s1["p2"]["win"], s1["p2"]["queue"]))

            # --- A2. dmg:0 vs a blocking foe: no blockstun, no chip ---
            print("\n== A2. dmg:0 vs blocking foe ==")
            reset_fight(pg, p2_block=True)
            pg.evaluate("() => { window.__FG.p1.moves.jab1.dmg = 0; return true; }")
            s0 = snap(pg)
            pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryPunch(); return true; }")
            pg.wait_for_timeout(500)
            wait_idle(pg)
            s1 = snap(pg)
            check("dmg:0 hit vs block leaves HP unchanged (no chip)", s1["p2"]["hp"] == s0["p2"]["hp"], (s0["p2"]["hp"], s1["p2"]["hp"]))
            check("dmg:0 hit vs block applies no blockstun (foe stays in guard stance, blockstunF 0)", s1["p2"]["state"] in ("idle", "block") and s1["p2"]["blockstunF"] == 0, (s1["p2"]["state"], s1["p2"]["blockstunF"]))

            # --- B. chain continues past the zero-damage link ---
            print("\n== B. chain continues past the dmg:0 link ==")
            reset_fight(pg)
            pg.evaluate("() => { window.__FG.p1.moves.jab1.dmg = 0; return true; }")
            pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryPunch(); return true; }")
            # wait for jab1 to end and the 300ms window to open, then chain jab2
            ok = False
            t1 = time.time()
            while time.time() - t1 < 2.0:
                s = snap(pg)
                if s["p1"]["state"] == "idle" and s["p1"]["win"]:
                    ok = True
                    break
                pg.wait_for_timeout(5)
            check("combo window opens after the dmg:0 link", ok, snap(pg)["p1"])
            hp_before_jab2 = snap(pg)["p2"]["hp"]
            pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryPunch(); return true; }")
            pg.wait_for_timeout(500)
            wait_idle(pg)
            s2 = snap(pg)
            check("chain continues: second press plays jab2", s2["p1"]["move"] == "jab2" or s2["p1"]["comboStep"] >= 2, (s2["p1"]["move"], s2["p1"]["comboStep"]))
            check("jab2 after the grip deals real damage", s2["p2"]["hp"] < hp_before_jab2, (hp_before_jab2, s2["p2"]["hp"]))
            check("jab2 after the grip increments comboCount to 1", s2["p1"]["comboCount"] == 1, s2["p1"]["comboCount"])

            # --- C. control: normal dmg>0 hit unaffected ---
            print("\n== C. control: dmg>0 hit unchanged ==")
            reset_fight(pg)
            dmg = pg.evaluate("() => { const G = window.__FG; G.p1.moves.jab1.dmg = 4; return G.p1.moves.jab1.dmg; }")
            s0 = snap(pg)
            pg.evaluate("() => { const G = window.__FG; G.p1.input.right = false; G.p1.tryPunch(); return true; }")
            pg.wait_for_timeout(300)
            s1 = snap(pg)
            check("restored jab1 deals its real damage (4 HP)", s1["p2"]["hp"] == s0["p2"]["hp"] - 4, (s0["p2"]["hp"], s1["p2"]["hp"]))
            check("restored jab1 stuns the foe (state hurt)", s1["p2"]["state"] == "hurt", s1["p2"]["state"])
            check("restored jab1 increments comboCount to 1", s1["p1"]["comboCount"] == 1, s1["p1"]["comboCount"])
            check("restored jab1 pushes the foe back", s1["p2"]["x"] > s0["p2"]["x"], (s0["p2"]["x"], s1["p2"]["x"]))
            pg.evaluate("() => { const G = window.__FG; G.p1.moves.jab1.dmg = 4; return true; }")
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
