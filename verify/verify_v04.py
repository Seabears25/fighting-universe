"""v0.4 verification: SIZE RULE (in-game body-height pixels per state) and
COMBO RULE (press-per-hit chaining with the 300 ms window), with timed key
presses. Headless Playwright/Chromium, file://. Saves screenshots 70-*.png.
"""
import sys, time
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np

BASE = "file:///home/hatch/workspace/fighting-game/index.html"
OUT = "/home/hatch/workspace/fighting-game/verify"
errors = []

# --- in-game frame measurement: the page reports WHICH cell is being drawn
# (sheet file + cell origin + anim state); Python then measures that exact
# cell's robust body height from the same PNG the game loads (same rule as
# normalize_size.py: rows whose longest contiguous body run > 25px; body =
# alpha > 128, FX excluded). Reading pixels in-page is impossible: file://
# images taint the canvas, so getImageData throws SecurityError.
IDENTITY_JS = """() => {
  const f = window.__FG.p1;
  const fr = f.curFrame();
  if (!fr || !fr.tex) return null;
  return {state: f.state, anim: f.curAnim() ? f.curAnim().name : null,
    animIdx: f.animIdx, sx: fr.sx, sy: fr.sy, vy: f.vy,
    src: fr.tex.source.src, kage: f.def.key === 'kage'};
}"""
def _longest_run(row):
    d = np.diff(np.concatenate(([False], row, [False])).astype(np.int8))
    starts = np.where(d == 1)[0]
    ends = np.where(d == -1)[0]
    return int(np.max(ends - starts)) if len(starts) else 0
def measure_cell(src, sx, sy, kage):
    path = src.replace("file://", "")
    cell = np.array(Image.open(path).convert("RGBA"))[sy:sy + 512, sx:sx + 512].astype(int)
    r, g, b, a = cell[:, :, 0], cell[:, :, 1], cell[:, :, 2], cell[:, :, 3]
    if kage:
        fx = (b - g > 25) & (r - g > 12)      # purple smoke
    else:
        fx = (r > 200) & (g > 70) & (r - g > 50) & (b < 150)  # bright fire
    body = (a > 128) & ~fx
    rows = [_longest_run(body[y]) for y in range(512)]
    wide = [i for i, v in enumerate(rows) if v > 25]
    return {"robustH": (wide[-1] - wide[0] + 1) if wide else 0,
            "top": wide[0] if wide else -1, "bottom": wide[-1] if wide else -1}
def _finish(m):
    if m is None:
        return None
    m.update(measure_cell(m["src"], m["sx"], m["sy"], m["kage"]))
    del m["src"]; del m["kage"]
    return m
def measured(pg):
    return _finish(pg.evaluate(IDENTITY_JS))
def act_and_measure(pg, action):
    """Run `action` AND read the frame identity in one synchronous evaluate
    (no game-loop update in between — the 80ms hit frame / a forced state
    must not advance before the read)."""
    js = ("() => { " + action +
          " const f = window.__FG.p1; const fr = f.curFrame();"
          " if (!fr || !fr.tex) return null;"
          " return {state: f.state, anim: f.curAnim() ? f.curAnim().name : null,"
          " animIdx: f.animIdx, sx: fr.sx, sy: fr.sy,"
          " src: fr.tex.source.src, kage: f.def.key === 'kage'}; }")
    return _finish(pg.evaluate(js))

def start_fight(pg, pick):
    pg.goto(BASE)
    pg.wait_for_timeout(800)
    pg.click(f".pick.{pick}")
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(300)
    pg.click("text=FIGHT ON")
    pg.wait_for_timeout(1800)  # intro 1.1s -> fight
    st = pg.evaluate("({phase: window.__FG.phase, timer: window.__FG.timer})")
    assert st["phase"] == "fight" and st["timer"] > 90, f"fight did not start: {st}"
    pg.evaluate("window.__FG.cpuThink = 100")  # freeze the CPU for scripted checks
    print(f"fight started as {pick}:", st)

def reset_positions(pg):
    # Reset positions, HP, states AND the chain state: without the chain
    # reset, a previous sub-test's still-open 300ms window would make the
    # next sub-test's first press chain to hit 2 instead of hit 1 (that is
    # how the 250ms probe once read 89 = 5+6 instead of 91 = 4+5).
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

def reposition_close(pg):
    # Move the fighters close (30px apart) WITHOUT touching HP: the full
    # 5-hit string needs it, because knockback (+22/hit) shoves the foe
    # out of reach (134px) by hit 5 at the 68px test spacing — hit 5 then
    # plays but whiffs (the v0.1 knockback/range rule, not a combo bug).
    # At 30px: hits land at dist 30/52/74/96/118, all in reach.
    pg.evaluate("""window.__FG.cpuThink = 100;
      window.__FG.p2.x = 890; window.__FG.p1.x = 860;
      window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0;
      window.__FG.p2.state='idle'; window.__FG.p2.anim=null;
      window.__FG.p2.stun=0; window.__FG.p2.blockstun=0;
      [window.__FG.p1, window.__FG.p2].forEach(f => {
        f.comboStep = 0; f.comboKind = null; f.comboWindowUntil = 0;
        f.comboQueue = []; f.attackSingle = false; f.comboIsLast = false;
        f.comboCount = 0; f.lastHitAt = -9; });""")
    pg.wait_for_timeout(150)

def size_sweep(pg, who):
    """Measure the live rendered body height per state. Returns dict."""
    print(f"\n--- SIZE SWEEP ({who}) ---")
    out = {}
    # idle
    reset_positions(pg)
    m = measured(pg)
    out["idle"] = m
    print("idle:", m)
    pg.screenshot(path=f"{OUT}/70-{who}-idle.png")
    # walk: move p1 left first (room to walk), hold D, sample the 4 frames
    pg.evaluate("window.__FG.p1.x = 200; window.__FG.p2.x = 904;")
    pg.keyboard.down("KeyD")
    walk_h = []
    for _ in range(8):
        pg.wait_for_timeout(100)
        mm = measured(pg)
        if mm and mm["anim"] == "walk":
            walk_h.append(mm["robustH"])
    pg.keyboard.up("KeyD")
    out["walk"] = sorted(set(walk_h))
    print("walk robustH samples:", walk_h, "-> unique:", out["walk"])
    pg.screenshot(path=f"{OUT}/71-{who}-walk.png")
    # punch hit 1
    m = act_and_measure(pg, "window.__FG.p1.tryPunch();")
    out["punch1"] = m
    print("punch hit 1:", m)
    pg.screenshot(path=f"{OUT}/72-{who}-punch.png")
    pg.wait_for_timeout(1200)
    # kick hit 1
    m = act_and_measure(pg, "window.__FG.p1.tryKick();")
    out["kick1"] = m
    print("kick hit 1:", m)
    pg.screenshot(path=f"{OUT}/73-{who}-kick.png")
    pg.wait_for_timeout(1200)
    # block (forced state + read in one evaluate)
    m = act_and_measure(pg, "window.__FG.p1.state = 'block'; window.__FG.p1.blocking = 'high';")
    out["block"] = m
    print("block:", m)
    pg.evaluate("window.__FG.p1.state='idle'; window.__FG.p1.blocking=false;")
    pg.screenshot(path=f"{OUT}/74-{who}-block.png")
    # duck (shorter by design — reported, not asserted equal)
    pg.keyboard.down("KeyS")
    pg.wait_for_timeout(300)
    m = measured(pg)
    out["duck"] = m
    print("duck (shorter by design):", m)
    pg.screenshot(path=f"{OUT}/75-{who}-duck.png")
    pg.keyboard.up("KeyS")
    pg.wait_for_timeout(200)
    # jump: takeoff frame, then the tucked frame. Poll for the tucked
    # frame FIRST (the screenshot waits — it eats ~200ms and the apex
    # window where curFrame() returns the tucked cell is only ~270ms).
    pg.evaluate("window.__FG.p1.tryJump();")
    pg.wait_for_timeout(80)
    m = measured(pg)
    out["jump_takeoff"] = m
    print("jump takeoff:", m)
    tucked = None
    for _ in range(40):
        ident = pg.evaluate(IDENTITY_JS)
        if ident and ident["state"] == "jump" and -200 <= ident["vy"] <= 200:
            tucked = _finish(ident)
            break
        pg.wait_for_timeout(20)
    out["jump_tucked"] = tucked
    print("jump tucked (shorter by design):", tucked)
    pg.screenshot(path=f"{OUT}/76-{who}-jump.png")
    pg.wait_for_timeout(800)
    # special: uppercut (L alone) — poll the cheap identity until the hit
    # frame (animIdx 1), then measure that captured cell once
    pg.evaluate("window.__FG.p1.trySpecial(window.__FG.p2);")
    hit_frame = None
    for _ in range(40):
        ident = pg.evaluate(IDENTITY_JS)
        if ident and ident["animIdx"] == 1:
            hit_frame = _finish(ident)
            break
        pg.wait_for_timeout(20)
    out["special_uppercut_hit"] = hit_frame
    print("special uppercut hit frame:", hit_frame)
    pg.screenshot(path=f"{OUT}/77-{who}-special.png")
    pg.wait_for_timeout(1500)
    return out

def check_sizes(who, out, idle_h):
    print(f"\n--- SIZE ASSERTIONS ({who}, idle robustH={idle_h}) ---")
    for h in out["walk"]:
        assert abs(h - idle_h) <= 15, f"{who} walk frame robustH {h} vs idle {idle_h} (must match within 15px)"
    print(f"  walk frames match idle within 15px: {out['walk']}")
    for key in ("punch1", "kick1", "block", "special_uppercut_hit"):
        m = out[key]
        assert m, f"{who} {key}: no frame measured"
        r = m["robustH"] / idle_h
        assert 0.72 <= r <= 1.18, f"{who} {key} robustH {m['robustH']} is {r:.2f}x idle {idle_h} (gross size drift)"
        print(f"  {key}: robustH {m['robustH']} = {r:.2f}x idle (screen: {round(m['robustH'] * 0.46)}px)")
    print(f"  duck: {out['duck']['robustH']} (shorter by design, crouch)")
    assert out["jump_tucked"], f"{who} jump tucked frame was never observed"
    print(f"  jump takeoff: {out['jump_takeoff']['robustH']}, tucked: {out['jump_tucked']['robustH']} (tuck shorter by design)")

def hp(pg):
    return pg.evaluate("window.__FG.p2.hp")

def combo_tests(pg):
    print("\n--- COMBO TESTS (Ember jab rush [4,5,6,7,8], hook kick [5,6,7,5,10]) ---")
    # (a) ONE J press = exactly ONE hit, then idle
    reset_positions(pg)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(1200)
    print("(a) one J press, p2 hp:", hp(pg), "(expect 96 = one hit of 4)")
    assert hp(pg) == 96, f"(a) one J press should land exactly one hit (4 dmg), hp={hp(pg)}"
    st = pg.evaluate("({state: window.__FG.p1.state, step: window.__FG.p1.comboStep})")
    assert st["state"] == "idle" and st["step"] == 0, f"(a) fighter should be idle with chain reset, {st}"
    print("    p1 idle, chain reset:", st)
    # HUD chain indicator: appears while the window is open, gone after it lapses
    reset_positions(pg)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(180)  # hit frame (80ms) done, window (300ms) still open
    hud = pg.evaluate("document.body.innerText.includes('CHAIN OPEN')")
    print("    HUD 'CHAIN OPEN' while window open:", hud)
    assert hud, "HUD chain indicator did not show while the window was open"
    pg.wait_for_timeout(600)
    hud2 = pg.evaluate("document.body.innerText.includes('CHAIN OPEN')")
    assert not hud2, "HUD chain indicator stayed up after the window lapsed"
    print("    HUD indicator gone after window lapsed:", not hud2)
    # (b) THREE J presses inside the window = three hits in order (4+5+6=15)
    reset_positions(pg)
    timeline = []
    pg.keyboard.press("KeyJ")
    for i in range(40):
        timeline.append(hp(pg))
        pg.wait_for_timeout(30)
        if i == 4:
            pg.keyboard.press("KeyJ")   # ~150ms in, inside the window
        if i == 9:
            pg.keyboard.press("KeyJ")   # ~300ms in, inside the window
    print("(b) three J in-window, hp values seen:", sorted(set(timeline)), "final:", hp(pg))
    assert hp(pg) == 85, f"(b) three chained hits should deal 4+5+6=15, hp={hp(pg)}"
    assert 96 in timeline and 91 in timeline and 85 in timeline, f"(b) hits did not land in order 96->91->85: {sorted(set(timeline))}"
    # (c) press, wait PAST the window, press again = chain restarts at hit 1 (4 dmg, not 5)
    reset_positions(pg)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(150)
    assert hp(pg) == 96, f"(c) setup hit 1 failed, hp={hp(pg)}"
    pg.wait_for_timeout(600)  # window (300ms from hit end ~80ms) long closed
    st = pg.evaluate("window.__FG.p1.comboStep")
    assert st == 0, f"(c) chain should have reset after the window lapsed, step={st}"
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(300)
    print("(c) press-wait-600ms-press, p2 hp:", hp(pg), "(expect 92 = hit 1 again, 4 dmg; hit 2 would be 91)")
    assert hp(pg) == 92, f"(c) after the timeout the chain must restart at hit 1 (4 dmg), hp={hp(pg)}"
    # window bracket: a press at 250ms (still inside) must chain (hit 2, 5 dmg)
    reset_positions(pg)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(250)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(400)
    print("    press at 250ms chains (window still open): p2 hp:", hp(pg), "(expect 91 = 4+5)")
    assert hp(pg) == 91, f"press at 250ms should still be inside the window, hp={hp(pg)}"
    # (d) kick string behaves the same: one K = 5 dmg; three K in-window = 5+6+7=18
    reset_positions(pg)
    pg.keyboard.press("KeyK")
    pg.wait_for_timeout(1200)
    print("(d) one K press, p2 hp:", hp(pg), "(expect 95 = one hit of 5)")
    assert hp(pg) == 95, f"(d) one K press should land exactly one hit (5 dmg), hp={hp(pg)}"
    reset_positions(pg)
    pg.keyboard.press("KeyK")
    pg.wait_for_timeout(150)
    pg.keyboard.press("KeyK")
    pg.wait_for_timeout(150)
    pg.keyboard.press("KeyK")
    pg.wait_for_timeout(1200)
    print("    three K in-window, p2 hp:", hp(pg), "(expect 82 = 5+6+7)")
    assert hp(pg) == 82, f"(d) three chained kicks should deal 5+6+7=18, hp={hp(pg)}"
    # mashing fast: 5 rapid presses = the full 5-hit string, no auto-play
    # past it. Presses are 250 ms apart with D held, so the fighter walks
    # forward between hits and stays in reach: knockback (+22/hit) would
    # otherwise shove the foe out of reach (134px) by hit 5 — hit 5 then
    # plays but whiffs (the v0.1 knockback/range rule, not a combo bug;
    # the min separation is 56px, so a static test can never land hit 5).
    # At 250 ms spacing every press still lands inside the 300 ms window.
    reset_positions(pg)
    pg.keyboard.down("KeyD")
    for _ in range(5):
        pg.keyboard.press("KeyJ")
        pg.wait_for_timeout(250)
    pg.keyboard.up("KeyD")
    pg.wait_for_timeout(1200)
    print("    five J presses (250ms, walking), p2 hp:", hp(pg), "(expect 70 = full 5-hit string 4+5+6+7+8=30)")
    assert hp(pg) == 70, f"five chained hits should deal 30, hp={hp(pg)}"
    # a 6th press after the string ends starts a fresh hit 1 (4 dmg)
    # (repositioned close first — after the string the foe is ~100px away,
    # and the fresh hit would whiff on range alone at the far spacing)
    reposition_close(pg)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(300)
    print("    6th press after string end, p2 hp:", hp(pg), "(expect 66 = fresh hit 1)")
    assert hp(pg) == 66, f"a press past the last frame must start a fresh hit 1, hp={hp(pg)}"
    # mashing PAST the string: 6 presses at 250 ms with D held. The 6th
    # press lands during the last hit's frame, so it must start a fresh
    # hit 1 instead of being dropped. Proved by the attack frame sequence
    # [0,1,2,3,4,0] and by damage (30 + 4 = 34).
    reset_positions(pg)
    pg.keyboard.down("KeyD")
    seq = []
    for _ in range(6):
        pg.keyboard.press("KeyJ")
        for _ in range(8):
            pg.wait_for_timeout(15)
            s = pg.evaluate("({st: window.__FG.p1.state, idx: window.__FG.p1.animIdx})")
            if s["st"] == "attack" and (not seq or seq[-1] != s["idx"]):
                seq.append(s["idx"])
        pg.wait_for_timeout(100)  # ~250ms press spacing, inside the window
    pg.keyboard.up("KeyD")
    pg.wait_for_timeout(1200)
    print("    six J presses (250ms, walking), attack frame sequence:", seq, "(expect [0,1,2,3,4,0])")
    print("    six J presses (250ms, walking), p2 hp:", hp(pg), "(expect 66 = 30 + fresh hit 1)")
    assert seq == [0, 1, 2, 3, 4, 0], f"six mashed presses must play hits 1-5 then a fresh hit 1, got {seq}"
    assert hp(pg) == 66, f"six mashed presses should deal 30 + fresh hit 1, hp={hp(pg)}"
    print("ALL COMBO CHECKS PASSED")

def ko_test(pg):
    print("\n--- KO / ROUND / MATCH (one hit now deals 4, so p2 hp=3 for the KO) ---")
    pg.evaluate("window.__FG.cpuThink = 100; window.__FG.p2.hp = 3; window.__FG.p1.x = window.__FG.p2.x - 70; window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0; window.__FG.p2.state='idle'; window.__FG.p2.anim=null;")
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(1500)
    r1 = pg.evaluate("({phase: window.__FG.phase, banner: window.__FG.banner, wins: window.__FG.p1.wins})")
    print("round 1 end:", r1)
    assert r1["phase"] == "roundEnd" and r1["banner"] == "K.O.!" and r1["wins"] == 1, "KO round 1 failed"
    pg.wait_for_timeout(2500)
    r2 = pg.evaluate("({phase: window.__FG.phase, round: window.__FG.round, timer: Math.round(window.__FG.timer), hp: [window.__FG.p1.hp, window.__FG.p2.hp]})")
    print("round 2:", r2)
    assert r2["phase"] == "fight" and r2["round"] == 2 and r2["hp"] == [100, 100], "round 2 did not reset"
    pg.evaluate("window.__FG.cpuThink = 100; window.__FG.p2.hp = 3; window.__FG.p1.x = window.__FG.p2.x - 70; window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0; window.__FG.p2.state='idle'; window.__FG.p2.anim=null;")
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(1500)
    pg.wait_for_timeout(2500)
    end = pg.evaluate("({phase: window.__FG.phase, banner: window.__FG.banner, wins: [window.__FG.p1.wins, window.__FG.p2.wins], matchOver: window.__FG.matchOver})")
    print("match end:", end)
    assert end["matchOver"] and end["banner"] == "EMBER WINS!" and end["wins"] == [2, 0], "match end failed"
    pg.screenshot(path=f"{OUT}/78-match-end.png")
    pg.click("text=REMATCH")
    pg.wait_for_timeout(1800)
    rem = pg.evaluate("({phase: window.__FG.phase, round: window.__FG.round, wins: [window.__FG.p1.wins, window.__FG.p2.wins], timer: Math.round(window.__FG.timer)})")
    print("rematch:", rem)
    assert rem["round"] == 1 and rem["wins"] == [0, 0] and rem["timer"] >= 97, "rematch failed"

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 960, "height": 540})
    pg.on("console", lambda m: errors.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    # menu text carries the new rule
    pg.goto(BASE)
    pg.wait_for_timeout(800)
    menu_txt = pg.evaluate("document.body.innerText")
    assert "ONE hit" in menu_txt and "0.3s" in menu_txt, "menu does not explain the press-per-hit rule"
    print("menu explains the combo rule: OK")
    # --- Ember as P1: size sweep + combo tests + KO ---
    start_fight(pg, "ember")
    ember = size_sweep(pg, "ember")
    check_sizes("ember", ember, ember["idle"]["robustH"])
    combo_tests(pg)
    ko_test(pg)
    # --- Kage as P1: size sweep (combo already proven on Ember; Kage uses the same code path) ---
    start_fight(pg, "kage")
    kage = size_sweep(pg, "kage")
    check_sizes("kage", kage, kage["idle"]["robustH"])
    # Kage chain sanity: one K press = one kick hit (5 dmg for kick_slash hit 1)
    reset_positions(pg)
    pg.keyboard.press("KeyK")
    pg.wait_for_timeout(1200)
    print("Kage one K press, p2 hp:", hp(pg), "(expect 95)")
    assert hp(pg) == 95, f"Kage kick chain failed, hp={hp(pg)}"
    print("CONSOLE ERRORS:", errors)
    assert not errors, f"page errors: {errors}"
    print("ALL v0.4 CHECKS PASSED")
    b.close()
