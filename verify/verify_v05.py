"""v0.5 verification: GROUND RULE (feet planted, stage floors correct) and
the CHAIN OPEN HUD removal (mechanic unchanged).
Headless Playwright/Chromium, file://. Saves screenshots 80-*.png.

Ground measurement, per state per stage, two independent ways:
  (a) CELL: the live game reports WHICH cell it is drawing; Python measures
      that exact cell's BODY bottom (largest connected component of the
      alpha>20 mask) from the same PNG the game loads. Planted = 478
      (tolerance: >= 470, i.e. float <= 3.7 cell px = 1.7 screen px).
      Reading pixels in-page is impossible: file:// taints the canvas.
  (b) STAGE: groundY from window.__FG vs the expected painted-top + 8px
      (Ranger's measurement, FRAMEWORK.md §2.8).
  (c) SHADOW: screenshot diff — fighter at x=330 vs x=700, same state.
      The lowest differing row in the fighter's strip is the shadow's
      bottom edge, which must be groundY + 10 (shadow is h12 at
      groundY + 4). Proves the shadow is really drawn under the feet
      in the live render.
Plus: screenshots per state/stage for visual review, combo-unchanged
checks (one J = one hit, chain inside 300 ms, timeout restarts at hit 1),
HUD assertions (no "CHAIN OPEN" ever; "FINISHER READY — L" still shows),
KO -> round 2 -> EMBER WINS 2-0 -> REMATCH, zero console errors.
"""
import io
import sys
import cv2
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

BASE = "file:///home/hatch/workspace/fighting-game/index.html"
OUT = "/home/hatch/workspace/fighting-game/verify"
errors = []

# expected groundY per stage (painted platform top + 8px, 540-space)
STAGES = [("dojo", "Neon Dojo Rooftop", 0.80, 432),
          ("solar", "Solar Foundry", 0.641, 346),
          ("neon", "Neon District", 0.730, 394),
          ("void", "Void Engine", 0.639, 345)]

IDENTITY_JS = """() => {
  const f = window.__FG.p1;
  const fr = f.curFrame();
  if (!fr || !fr.tex) return null;
  return {state: f.state, anim: f.curAnim() ? f.curAnim().name : null,
    animIdx: f.animIdx, sx: fr.sx, sy: fr.sy, vy: f.vy,
    src: fr.tex.source.src};
}"""

def body_bottom(src, sx, sy):
    """Largest connected component's lowest row in the 512 cell."""
    path = src.replace("file://", "")
    cell = np.array(Image.open(path).convert("RGBA"))[sy:sy + 512, sx:sx + 512]
    mask = (cell[:, :, 3] > 20).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    if n <= 1:
        return None
    comps = sorted([(int(s[4]), int(s[1] + s[3] - 1)) for s in stats[1:]], reverse=True)
    return comps[0][1]

def measured(pg):
    ident = pg.evaluate(IDENTITY_JS)
    if not ident:
        return None
    ident["sole"] = body_bottom(ident["src"], ident["sx"], ident["sy"])
    del ident["src"]
    return ident

def act_and_measure(pg, action):
    js = ("() => { " + action +
          " const f = window.__FG.p1; const fr = f.curFrame();"
          " if (!fr || !fr.tex) return null;"
          " return {state: f.state, anim: f.curAnim() ? f.curAnim().name : null,"
          " animIdx: f.animIdx, sx: fr.sx, sy: fr.sy,"
          " src: fr.tex.source.src}; }")
    ident = pg.evaluate(js)
    if not ident:
        return None
    ident["sole"] = body_bottom(ident["src"], ident["sx"], ident["sy"])
    del ident["src"]
    return ident

def start_fight(pg, pick, stage_name):
    pg.goto(BASE)
    pg.wait_for_timeout(800)
    pg.click(f".pick.{pick}")
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(300)
    if stage_name != "Neon Dojo Rooftop":
        pg.click(f"text={stage_name}")
        pg.wait_for_timeout(200)
    pg.click("text=FIGHT ON")
    pg.wait_for_timeout(1800)
    st = pg.evaluate("({phase: window.__FG.phase, timer: window.__FG.timer, groundY: window.__FG.groundY, stage: window.__FG.stage.name})")
    assert st["phase"] == "fight" and st["timer"] > 90, f"fight did not start: {st}"
    pg.evaluate("window.__FG.cpuThink = 100")
    print(f"  fight started: {pick} on {st['stage']}, groundY={st['groundY']}")
    return st

def freeze_reset(pg):
    pg.evaluate("""window.__FG.cpuThink = 100;
      window.__FG.p2.x = 904; window.__FG.p1.x = 836;
      window.__FG.p1.hp = 100; window.__FG.p2.hp = 100;
      window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0;
      window.__FG.p2.state='idle'; window.__FG.p2.anim=null;
      window.__FG.p2.stun=0; window.__FG.p2.blockstun=0;
      [window.__FG.p1, window.__FG.p2].forEach(f => {
        f.comboStep = 0; f.comboKind = null; f.comboWindowUntil = 0;
        f.comboQueue = []; f.attackSingle = false; f.comboIsLast = false;
        f.comboCount = 0; f.lastHitAt = -9; });""")
    pg.wait_for_timeout(150)

def shadow_bottom_row(pg):
    """Diff trick: fighter at x=330 vs x=700 (idle). Lowest differing row
    in the x=250..410 strip = shadow bottom edge (shadow h12 at
    groundY+4, so bottom = groundY+10). Returns (lowest_diff_row, groundY)."""
    pg.evaluate("window.__FG.p1.x = 330; window.__FG.p1.state='idle';")
    pg.wait_for_timeout(250)
    a = np.array(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"))
    pg.evaluate("window.__FG.p1.x = 700;")
    pg.wait_for_timeout(250)
    b = np.array(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"))
    pg.evaluate("window.__FG.p1.x = 330;")
    diff = np.abs(a.astype(int) - b.astype(int)).sum(axis=2)
    strip = diff[:, 250:410]
    rows = np.where((strip > 40).any(axis=1))[0]
    gy = pg.evaluate("window.__FG.groundY")
    return (int(rows.max()) if len(rows) else None, gy)

def ground_sweep(pg, who, stage_key, stage_name, expected_gy):
    """Idle/walk/punch/kick/block/duck sole measurements on one stage."""
    print(f"\n--- GROUND SWEEP ({who} on {stage_name}, expected groundY={expected_gy}) ---")
    st = start_fight(pg, who, stage_name)
    assert st["groundY"] == expected_gy, f"{stage_name}: groundY {st['groundY']} != expected {expected_gy}"
    print(f"  groundY correct: {st['groundY']}")
    results = {}
    # idle
    freeze_reset(pg)
    m = measured(pg)
    results["idle"] = m
    print("  idle:", m)
    assert m and m["sole"] is not None and m["sole"] >= 470, f"{who} idle sole {m}"
    pg.screenshot(path=f"{OUT}/80-{who}-{stage_key}-idle.png")
    # shadow position (idle, Dojo + one Ranger stage only — the check is identical per stage)
    if stage_key in ("dojo", "neon"):
        srow, gy = shadow_bottom_row(pg)
        print(f"  shadow bottom row in screenshot: {srow} (expect groundY+10 = {gy + 10})")
        assert srow is not None and abs(srow - (gy + 10)) <= 4, f"shadow not under feet: row {srow} vs {gy + 10}"
    if stage_key != "dojo":
        return results  # full state sweep only on the home stage
    # walk (hold D, sample frames)
    pg.evaluate("window.__FG.p1.x = 200; window.__FG.p2.x = 904;")
    pg.keyboard.down("KeyD")
    soles = []
    for _ in range(8):
        pg.wait_for_timeout(100)
        mm = measured(pg)
        if mm and mm["anim"] == "walk":
            soles.append(mm["sole"])
    pg.keyboard.up("KeyD")
    results["walk"] = sorted(set(soles))
    print("  walk soles:", soles, "-> unique:", results["walk"])
    assert all(s >= 470 for s in soles), f"{who} walk frame floats: {soles}"
    pg.screenshot(path=f"{OUT}/81-{who}-walk.png")
    # punch hit 1
    m = act_and_measure(pg, "window.__FG.p1.tryPunch();")
    results["punch1"] = m
    print("  punch hit 1:", m)
    assert m and m["sole"] >= 470, f"{who} punch floats: {m}"
    pg.screenshot(path=f"{OUT}/82-{who}-punch.png")
    pg.wait_for_timeout(1200)
    # kick hit 1
    m = act_and_measure(pg, "window.__FG.p1.tryKick();")
    results["kick1"] = m
    print("  kick hit 1:", m)
    assert m and m["sole"] >= 470, f"{who} kick floats: {m}"
    pg.screenshot(path=f"{OUT}/83-{who}-kick.png")
    pg.wait_for_timeout(1200)
    # block
    m = act_and_measure(pg, "window.__FG.p1.state = 'block'; window.__FG.p1.blocking = 'high';")
    results["block"] = m
    print("  block:", m)
    assert m and m["sole"] >= 470, f"{who} block floats: {m}"
    pg.evaluate("window.__FG.p1.state='idle'; window.__FG.p1.blocking=false;")
    pg.screenshot(path=f"{OUT}/84-{who}-block.png")
    # duck
    pg.keyboard.down("KeyS")
    pg.wait_for_timeout(300)
    m = measured(pg)
    results["duck"] = m
    print("  duck:", m)
    assert m and m["sole"] >= 470, f"{who} duck floats: {m}"
    pg.screenshot(path=f"{OUT}/85-{who}-duck.png")
    pg.keyboard.up("KeyS")
    pg.wait_for_timeout(200)
    return results

def hp(pg):
    return pg.evaluate("window.__FG.p2.hp")

def combo_tests(pg):
    print("\n--- COMBO UNCHANGED (Ember jab [4,5,6,7,8]) + HUD ---")
    # (a) one J = one hit, and CHAIN OPEN must NEVER appear
    freeze_reset(pg)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(180)  # hit done, window still open
    hud = pg.evaluate("document.body.innerText")
    assert "CHAIN OPEN" not in hud, "CHAIN OPEN text still on screen during the window!"
    print("  (a) no CHAIN OPEN text while window open: OK")
    pg.wait_for_timeout(1000)
    print("  (a) one J press, p2 hp:", hp(pg), "(expect 96)")
    assert hp(pg) == 96, f"(a) one J must land exactly one hit, hp={hp(pg)}"
    # (b) three J in-window = 4+5+6 = 15, still no CHAIN OPEN
    freeze_reset(pg)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(150)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(150)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(1200)
    hud = pg.evaluate("document.body.innerText")
    assert "CHAIN OPEN" not in hud, "CHAIN OPEN text appeared during chaining!"
    print("  (b) three J in-window, p2 hp:", hp(pg), "(expect 85), no CHAIN OPEN: OK")
    assert hp(pg) == 85, f"(b) three chained hits = 15 dmg, hp={hp(pg)}"
    # (c) timeout restarts at hit 1
    freeze_reset(pg)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(150)
    assert hp(pg) == 96
    pg.wait_for_timeout(600)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(300)
    print("  (c) press-wait-600ms-press, p2 hp:", hp(pg), "(expect 92 = hit 1 again)")
    assert hp(pg) == 92, f"(c) chain must restart at hit 1, hp={hp(pg)}"
    # (d) FINISHER READY still shows when the foe reels
    freeze_reset(pg)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(180)
    hud = pg.evaluate("document.body.innerText")
    assert "FINISHER READY" in hud, "FINISHER READY indicator is gone — it must stay!"
    assert "CHAIN OPEN" not in hud, "CHAIN OPEN text appeared alongside the finisher!"
    print("  (d) FINISHER READY shows while foe reels, no CHAIN OPEN: OK")
    print("ALL COMBO + HUD CHECKS PASSED")

def ko_test(pg):
    print("\n--- KO / ROUND / MATCH ---")
    pg.evaluate("window.__FG.cpuThink = 100; window.__FG.p2.hp = 3; window.__FG.p1.x = window.__FG.p2.x - 70; window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0; window.__FG.p2.state='idle'; window.__FG.p2.anim=null;")
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(1500)
    r1 = pg.evaluate("({phase: window.__FG.phase, banner: window.__FG.banner, wins: window.__FG.p1.wins})")
    print("round 1 end:", r1)
    assert r1["phase"] == "roundEnd" and r1["banner"] == "K.O.!" and r1["wins"] == 1
    pg.wait_for_timeout(2500)
    r2 = pg.evaluate("({phase: window.__FG.phase, round: window.__FG.round, hp: [window.__FG.p1.hp, window.__FG.p2.hp]})")
    print("round 2:", r2)
    assert r2["phase"] == "fight" and r2["round"] == 2 and r2["hp"] == [100, 100]
    pg.evaluate("window.__FG.cpuThink = 100; window.__FG.p2.hp = 3; window.__FG.p1.x = window.__FG.p2.x - 70; window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0; window.__FG.p2.state='idle'; window.__FG.p2.anim=null;")
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(1500)
    pg.wait_for_timeout(2500)
    end = pg.evaluate("({phase: window.__FG.phase, banner: window.__FG.banner, wins: [window.__FG.p1.wins, window.__FG.p2.wins], matchOver: window.__FG.matchOver})")
    print("match end:", end)
    assert end["matchOver"] and end["banner"] == "EMBER WINS!" and end["wins"] == [2, 0]
    pg.screenshot(path=f"{OUT}/86-match-end.png")
    pg.click("text=REMATCH")
    pg.wait_for_timeout(1800)
    rem = pg.evaluate("({phase: window.__FG.phase, round: window.__FG.round, wins: [window.__FG.p1.wins, window.__FG.p2.wins], timer: Math.round(window.__FG.timer)})")
    print("rematch:", rem)
    assert rem["round"] == 1 and rem["wins"] == [0, 0] and rem["timer"] >= 97

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 960, "height": 540})
    pg.on("console", lambda m: errors.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    # menu must not mention a CHAIN OPEN HUD prompt any more
    pg.goto(BASE)
    pg.wait_for_timeout(800)
    menu_txt = pg.evaluate("document.body.innerText")
    assert "CHAIN OPEN" not in menu_txt, "menu still mentions the CHAIN OPEN prompt"
    assert "ONE hit" in menu_txt and "0.3s" in menu_txt, "menu does not explain the press-per-hit rule"
    print("menu: combo rule explained, no CHAIN OPEN mention: OK")
    # ground sweeps: Ember full sweep on Dojo + idle on all 4 stages; Kage same
    for who in ("ember", "kage"):
        for key, name, _frac, gy in STAGES:
            ground_sweep(pg, who, key, name, gy)
    # combo + HUD + KO on the Dojo fight (last started fight is Kage on Void;
    # start a fresh Ember/Dojo fight for the combo tests)
    start_fight(pg, "ember", "Neon Dojo Rooftop")
    combo_tests(pg)
    ko_test(pg)
    print("CONSOLE ERRORS:", errors)
    assert not errors, f"page errors: {errors}"
    print("ALL v0.5 CHECKS PASSED")
    b.close()
