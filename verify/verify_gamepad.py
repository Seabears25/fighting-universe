#!/usr/bin/env python3
"""verify_gamepad.py — headless verification for EMBER vs KAGE v0.7.1
(Xbox controller support, Gamepad API, BROWSER ONLY — no APK).

No real controller is available headless, so the Gamepad API is MOCKED:
an add_init_script overrides navigator.getGamepads with a fake Xbox pad
(window.__FAKEPAD) that the test drives from Python (press/release
buttons, move the sticks). The game itself is never told it is a mock —
Pad.poll() reads navigator.getGamepads() exactly as it would a real pad.

Checks:
  A. menu status — mocked pad connected -> menu shows "Controller
     connected — Xbox 360 Controller"; HUD shows the pad line in a fight.
  B. movement — D-pad left/right walks, D-pad down ducks, left stick
     walks, stick inside the 0.30 deadzone does NOT move.
  C. A jumps; X punches (one press = one hit, holding X does NOT repeat);
     Y kicks.
  D. RB + direction fires the right special (alone uppercut, down slam,
     forward blastLight, back cyclone).
  E. LB dashes on the ground; Kage LB in the air = air dash.
  F. B throws (p2 down, -8 HP).
  G. LT blocks — blocked normal deals 0 damage, blocked blast chips 2.
  H. disconnect -> pad status clears, keyboard J still punches.
  I. full fight to KO driven on the pad (CPU held idle), zero
     console/page errors.

Usage: python3 verify/verify_gamepad.py [--headed]
Screenshots land in verify/shots_gamepad/.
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
TEST = BASE + "?test=1"
SHOTS = os.path.join(HERE, "shots_gamepad")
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


# ---------------------------------------------------------------- mock pad
# Standard mapping: 0 A, 1 B, 2 X, 3 Y, 4 LB, 5 RB, 6 LT, 7 RT, 8 Back,
# 9 Start, 12 D-up, 13 D-down, 14 D-left, 15 D-right.
MOCK_JS = """window.__FAKEPAD = {
  id: 'Xbox 360 Controller (STANDARD GAMEPAD Vendor: 045e Product: 028e)',
  index: 0, connected: true, mapping: 'standard',
  axes: [0, 0, 0, 0],
  buttons: Array.from({length: 17}, () => ({ pressed: false, value: 0 })),
  timestamp: 0,
};
Object.defineProperty(window.navigator, 'getGamepads', {
  value: () => (window.__FAKEPAD && window.__FAKEPAD.connected ? [window.__FAKEPAD] : []),
  configurable: true,
});"""


def pad_btn(pg, i, down, value=None):
    pg.evaluate(
        """(a) => { const b = window.__FAKEPAD.buttons[a.i];
                    b.pressed = a.down; b.value = (a.value !== null && a.value !== undefined)
                      ? a.value : (a.down ? 1 : 0); }""",
        {"i": i, "down": down, "value": value},
    )


def pad_press(pg, i, ms=120, value=None):
    pad_btn(pg, i, True, value)
    pg.wait_for_timeout(ms)
    pad_btn(pg, i, False, 0)


def pad_axis(pg, x, y):
    pg.evaluate("(a) => { window.__FAKEPAD.axes[0] = a.x; window.__FAKEPAD.axes[1] = a.y; }",
                {"x": x, "y": y})


def pad_state(pg):
    return pg.evaluate("""() => ({
      connected: window.FG_PAD ? window.FG_PAD.connected : null,
      id: window.FG_PAD ? window.FG_PAD.id : null,
    })""")


def phase(pg):
    return pg.evaluate("() => window.__FG ? (window.__FG.phase || window.__FG.kind) : null")


def wait_phase(pg, want, timeout=10000):
    t0 = time.time()
    while time.time() - t0 < timeout / 1000.0:
        if phase(pg) == want:
            return True
        pg.wait_for_timeout(30)
    return False


def state(pg):
    return pg.evaluate("""() => {
      const G = window.__FG, s = f => ({
        x: Math.round(f.x), hp: f.hp, maxHp: f.maxHp, state: f.state,
        move: f.moveName, frame: f.frame, blocking: f.blocking,
        air: !!f.air, airDashUsed: !!f.airDashUsed,
      });
      return { p1: s(G.p1), p2: s(G.p2), phase: G.phase,
               wins: [G.p1.wins, G.p2.wins],
               projectiles: G.projectiles.length };
    }""")


RESET_JS = """() => {
  const G = window.__FG;
  const r = f => {
    f.state = 'idle'; f.move = null; f.moveName = ''; f.moveF = 0;
    f.stunF = 0; f.blockstunF = 0; f.invulnF = 0; f.throwInvulnF = 0;
    f.spCdF = 0; f.dashCdF = 0; f.downF = 0; f.landF = 0; f.prejumpF = 0;
    f.buf = []; f.comboQueue = []; f.comboStep = 0;
    f.airDashUsed = false; f.airAttackUsed = false; f.airMove = null;
    f.input = { up:false, down:false, left:false, right:false };
  };
  G.cpuManual = true; G.cpuThink = 100000; G.timer = 99; G.phase = 'fight';
  G.hitstopF = 0; G.projectiles = []; G.matchOver = false; G.winner = null;
  r(G.p1); r(G.p2);
  G.p1.x = 330; G.p2.x = 630; G.p1.hp = G.p1.maxHp; G.p2.hp = G.p2.maxHp;
  G.p1.feetY = G.p1.groundY; G.p2.feetY = G.p2.groundY;
  G.p1.facing = 1; G.p2.facing = -1;
  return true;
}"""


def freeze_reset(pg):
    pg.evaluate(RESET_JS)


def set_positions(pg, x1=560, x2=630):
    pg.evaluate("(a) => { const G = window.__FG; G.p1.x = a.x1; G.p2.x = a.x2; }",
                {"x1": x1, "x2": x2})


def cpu_hold_idle(pg):
    pg.evaluate("""() => { const G = window.__FG;
      G.cpuManual = true; G.cpuThink = 100000;
      G.p2.input = { up:false, down:false, left:false, right:false }; }""")


def cpu_pulse(pg, who, inp, ms=80):
    """Pulse raw inputs on a fighter for one frame-ish (CPU is frozen)."""
    pg.evaluate("(a) => { const f = window.__FG[a.who]; Object.assign(f.input, a.inp); }",
                {"who": who, "inp": inp})
    pg.wait_for_timeout(ms)
    pg.evaluate("(a) => { const f = window.__FG[a.who]; Object.keys(a.inp).forEach(k => f.input[k] = false); }",
                {"who": who, "inp": inp})


def wait_for(pg, fn, timeout=3000, poll=30):
    t0 = time.time()
    while time.time() - t0 < timeout / 1000.0:
        try:
            if fn(pg):
                return True
        except Exception:
            pass
        pg.wait_for_timeout(poll)
    return False


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME_EXE, headless=not HEADED,
                                     args=["--no-sandbox", "--disable-gpu"])
        ctx = browser.new_context(viewport={"width": 960, "height": 540})
        ctx.add_init_script(MOCK_JS)
        ctx.on("console", lambda m: ERRORS.append("console." + m.type + ": " + m.text) if m.type in ("error",) else None)
        ctx.on("pageerror", lambda e: ERRORS.append("pageerror: " + str(e)))

        # Fresh page per load (v0.7.15): at 65 sheets, reloading in
        # the same renderer exhausts headless Chromium memory
        # (ERR_FAILED asset loads). Same context, so the mock-pad
        # init script still applies. Probe infrastructure only.
        def fresh_goto(pg, url):
            if pg is not None:
                pg.close()
            pg = ctx.new_page()
            pg.goto(url)
            return pg

        # ---- A. menu status line -------------------------------------
        pg = fresh_goto(None, BASE)
        ok = wait_for(pg, lambda p: p.locator(".menu-card").count() > 0, 15000)
        check("A1 menu appears after load", ok)
        txt = pg.evaluate("() => document.body.innerText")
        check("A2 menu shows controller connected", "Controller connected" in txt and "Xbox 360 Controller" in txt, txt[:400])
        check("A3 Pad.poll sees the mocked pad", pad_state(pg)["connected"] is True, pad_state(pg))
        shot(pg, "a1-menu-pad")

        # ---- B..I in a test fight ------------------------------------
        pg = fresh_goto(pg, TEST)
        ok = wait_phase(pg, "fight", 15000)
        check("fight phase reached (?test=1)", ok, phase(pg))
        freeze_reset(pg)
        cpu_hold_idle(pg)

        # B. movement — D-pad + stick + deadzone
        x0 = state(pg)["p1"]["x"]
        pad_btn(pg, 15, True)  # D-pad right
        pg.wait_for_timeout(400)
        pad_btn(pg, 15, False)
        x1 = state(pg)["p1"]["x"]
        check("B1 D-pad right walks right", x1 - x0 > 30, f"{x0} -> {x1}")
        pad_btn(pg, 14, True)  # D-pad left
        pg.wait_for_timeout(400)
        pad_btn(pg, 14, False)
        x2 = state(pg)["p1"]["x"]
        check("B2 D-pad left walks left", x1 - x2 > 30, f"{x1} -> {x2}")
        pad_axis(pg, 0.8, 0)
        pg.wait_for_timeout(400)
        pad_axis(pg, 0, 0)
        x3 = state(pg)["p1"]["x"]
        check("B3 left stick right walks right", x3 - x2 > 30, f"{x2} -> {x3}")
        pad_axis(pg, 0.1, 0)  # inside the 0.30 deadzone
        pg.wait_for_timeout(300)
        pad_axis(pg, 0, 0)
        x4 = state(pg)["p1"]["x"]
        check("B4 stick inside deadzone does not move", abs(x4 - x3) < 5, f"{x3} -> {x4}")
        pad_btn(pg, 13, True)  # D-pad down
        pg.wait_for_timeout(200)
        st = state(pg)["p1"]["state"]
        pad_btn(pg, 13, False)
        check("B5 D-pad down ducks", st == "duck", st)
        shot(pg, "b1-walk-duck")

        # C. A jumps; X punches once; Y kicks
        freeze_reset(pg)
        pad_press(pg, 0)  # A
        ok = wait_for(pg, lambda p: state(p)["p1"]["air"], 1500)
        check("C1 A jumps", ok)
        wait_for(pg, lambda p: state(p)["p1"]["state"] == "idle", 3000)

        freeze_reset(pg)
        set_positions(pg)
        cpu_hold_idle(pg)
        hp0 = state(pg)["p2"]["hp"]
        pad_press(pg, 2)  # X
        pg.wait_for_timeout(400)
        hp1 = state(pg)["p2"]["hp"]
        check("C2 X punches (jab1 = 4 dmg)", hp0 - hp1 == 4, f"{hp0} -> {hp1}")
        shot(pg, "c1-punch")

        freeze_reset(pg)
        set_positions(pg)
        cpu_hold_idle(pg)
        hp0 = state(pg)["p2"]["hp"]
        pad_btn(pg, 2, True)  # HOLD X for 700 ms
        pg.wait_for_timeout(700)
        pad_btn(pg, 2, False)
        pg.wait_for_timeout(300)
        hp1 = state(pg)["p2"]["hp"]
        check("C3 holding X does NOT repeat the punch", hp0 - hp1 == 4, f"{hp0} -> {hp1}")

        freeze_reset(pg)
        set_positions(pg)
        cpu_hold_idle(pg)
        hp0 = state(pg)["p2"]["hp"]
        pad_press(pg, 3)  # Y
        pg.wait_for_timeout(400)
        hp1 = state(pg)["p2"]["hp"]
        check("C4 Y kicks (kick1 = 5 dmg)", hp0 - hp1 == 5, f"{hp0} -> {hp1}")

        # D. RB specials by direction
        def special(move_want, hold_btn=None):
            freeze_reset(pg)
            set_positions(pg)
            cpu_hold_idle(pg)
            if hold_btn is not None:
                pad_btn(pg, hold_btn, True)
            pad_press(pg, 5, 120)  # RB
            pg.wait_for_timeout(120)
            mv = state(pg)["p1"]["move"]
            if hold_btn is not None:
                pad_btn(pg, hold_btn, False)
            return mv

        check("D1 RB alone = uppercut", special("uppercut") == "uppercut", state(pg)["p1"]["move"])
        check("D2 RB + down = ground slam", special("slam", 13) == "slam", state(pg)["p1"]["move"])
        freeze_reset(pg)
        # Far apart for the blast check: at 560/630 the projectile
        # spawns on top of p2 and is gone before the state read.
        set_positions(pg, 330, 900)
        cpu_hold_idle(pg)
        pad_btn(pg, 15, True)  # hold forward (right, p1 faces right)
        pad_press(pg, 5, 120)
        pg.wait_for_timeout(400)
        mv = state(pg)["p1"]["move"]
        nproj = state(pg)["projectiles"]
        pad_btn(pg, 15, False)
        check("D3 RB + forward = blast (projectile spawns)", mv == "blastLight" and nproj >= 1, f"{mv}, projectiles={nproj}")
        check("D4 RB + back = cyclone", special("cyclone", 14) == "cyclone", state(pg)["p1"]["move"])
        shot(pg, "d1-special")

        # E. LB dash
        freeze_reset(pg)
        cpu_hold_idle(pg)
        x0 = state(pg)["p1"]["x"]
        pad_press(pg, 4)  # LB
        pg.wait_for_timeout(300)
        x1 = state(pg)["p1"]["x"]
        check("E1 LB dashes (ground)", x1 - x0 > 60, f"{x0} -> {x1}")
        shot(pg, "e1-dash")

        # E2. Kage air dash — pick Kage through the menu with real clicks
        pg = fresh_goto(pg, BASE)
        wait_for(pg, lambda p: p.locator(".menu-card").count() > 0, 15000)
        pg.locator(".mode-pick").nth(1).click()  # VS CPU
        pg.wait_for_timeout(300)
        pg.locator(".fcard", has_text="Kage").first.click()
        pg.wait_for_timeout(200)
        pg.get_by_text("CHOOSE STAGE").click()
        pg.wait_for_timeout(300)
        pg.get_by_text("FIGHT ON").click()
        ok = wait_phase(pg, "fight", 15000)
        check("E2a menu picks Kage as P1", ok and pg.evaluate("() => window.__FG.p1.def.key") == "kage",
              pg.evaluate("() => window.__FG && window.__FG.p1.def.key"))
        freeze_reset(pg)
        cpu_hold_idle(pg)
        pad_press(pg, 0)  # A jump
        ok = wait_for(pg, lambda p: state(p)["p1"]["air"], 1500)
        pad_press(pg, 4)  # LB in the air
        pg.wait_for_timeout(200)
        used = pg.evaluate("() => window.__FG.p1.airDashUsed")
        check("E2b Kage LB in the air = air dash", ok and used is True, f"air={ok} airDashUsed={used}")
        shot(pg, "e2-kage-airdash")

        # F. B throws — back to an Ember test fight
        pg = fresh_goto(pg, TEST)
        wait_phase(pg, "fight", 15000)
        freeze_reset(pg)
        set_positions(pg)
        cpu_hold_idle(pg)
        hp0 = state(pg)["p2"]["hp"]
        pad_press(pg, 1)  # B
        pg.wait_for_timeout(400)
        st2 = state(pg)
        check("F1 B throws (p2 down, -8 HP)", st2["p2"]["state"] == "down" and hp0 - st2["p2"]["hp"] == 8,
              f"state={st2['p2']['state']} {hp0}->{st2['p2']['hp']}")
        shot(pg, "f1-throw")

        # G. LT blocks — normal 0 chip, blast 2 chip
        freeze_reset(pg)
        set_positions(pg)
        cpu_hold_idle(pg)
        pad_btn(pg, 6, True, 1.0)  # hold LT
        pg.wait_for_timeout(150)
        blk = pg.evaluate("() => window.__FG.p1.blocking")
        check("G1 LT held = high block", blk == "high", blk)
        hp0 = state(pg)["p2"]["hp"]  # (p1 hp checked below; keep p2 still)
        hp1_0 = state(pg)["p1"]["hp"]
        cpu_pulse(pg, "p2", {"punch": True})
        pg.wait_for_timeout(400)
        st = state(pg)
        check("G2 blocked normal deals 0 damage", st["p1"]["hp"] == hp1_0, f"{hp1_0}->{st['p1']['hp']}")
        pad_btn(pg, 6, False)
        freeze_reset(pg)
        set_positions(pg)
        cpu_hold_idle(pg)
        pad_btn(pg, 6, True, 1.0)  # hold LT again
        pg.wait_for_timeout(150)
        cpu_pulse(pg, "p2", {"left": True, "special": True})  # Kage shuriken (forward = left, he faces left)
        pg.wait_for_timeout(600)
        st = state(pg)
        pad_btn(pg, 6, False)
        check("G3 blocked blast chips exactly 2", st["p1"]["hp"] == st["p1"]["maxHp"] - 2,
              f"{st['p1']['maxHp']}->{st['p1']['hp']}")
        shot(pg, "g1-lt-block")

        # H. disconnect -> keyboard still works, status clears
        pg.evaluate("() => { window.__FAKEPAD.connected = false; }")
        pg.wait_for_timeout(400)
        check("H1 disconnect detected by the game", pad_state(pg)["connected"] is False, pad_state(pg))
        txt = pg.evaluate("() => document.body.innerText")
        check("H2 HUD pad line clears on disconnect", "🎮" not in txt)
        freeze_reset(pg)
        set_positions(pg)
        cpu_hold_idle(pg)
        hp0 = state(pg)["p2"]["hp"]
        pg.keyboard.down("KeyJ")
        pg.wait_for_timeout(60)
        pg.keyboard.up("KeyJ")
        pg.wait_for_timeout(400)
        hp1 = state(pg)["p2"]["hp"]
        check("H3 keyboard J still punches after disconnect", hp0 - hp1 == 4, f"{hp0}->{hp1}")
        pg.evaluate("() => { window.__FAKEPAD.connected = true; }")
        pg.wait_for_timeout(300)

        # I. full fight to KO driven on the pad (CPU held idle)
        freeze_reset(pg)
        cpu_hold_idle(pg)
        pad_btn(pg, 15, True)  # hold D-pad right: walk in while mashing
        won = False
        t0 = time.time()
        while time.time() - t0 < 60:
            pad_press(pg, 2, 60)  # X
            pg.wait_for_timeout(200)
            s = state(pg)
            if s["wins"][0] >= 1 or s["phase"] in ("roundEnd", "done"):
                won = True
                break
        pad_btn(pg, 15, False)
        check("I1 pad-driven fight reaches a KO (round won)", won, state(pg))
        shot(pg, "i1-pad-ko")

        pg.close()
        browser.close()

    print(f"\nFINAL: {len(PASS)} passed, {len(FAIL)} failed")
    print("Console/page errors:", len(ERRORS))
    for e in ERRORS:
        print("  ERR", e)
    if FAIL:
        print("FAILED:", FAIL)
    return 1 if (FAIL or ERRORS) else 0


if __name__ == "__main__":
    sys.exit(main())
