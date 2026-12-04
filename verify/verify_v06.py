"""v0.6 verification: FRAME FIT RULE (every combo frame fits its cell)
plus the v0.5 ground + combo-unchanged + KO checks (kept verbatim).
Headless Playwright/Chromium, file://. Saves screenshots 80-*.png (v0.5
ground) and 90-*.png (v0.6 combo-fit).

Frame-fit measurement, per distinct cell the live game draws during a
combo (two independent ways, as in v0.5):
  (a) CELL: the live game reports WHICH cell it is drawing; Python
      measures that exact cell from the same PNG the game loads:
      edge-touch (opaque px within 4px of any edge, >20 = touching),
      sole (largest connected component's lowest row; planted = 478,
      tolerance >= 470), bbox and largest-component size.
      Reading pixels in-page is impossible: file:// taints the canvas.
  (b) SHOT: one screenshot per combo mid-animation for visual review
      (no clipping at the cell edge, no visible size change across
      the combo).
Plays EVERY combo for both fighters: punch string (J x5), kick string
(K x5), all 4 specials (L / S+L / D+L / A+L), and the finisher (chain
then L while foe reels) x4 to cycle all 4 special combos.
Also: combo mechanic UNCHANGED (press-per-hit, COMBO_WINDOW_MS = 300,
no CHAIN OPEN HUD text), full fight to a KO, zero console errors.
"""
import io
import os
import sys
import cv2
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

BASE = "file:///home/hatch/workspace/fighting-game/index.html"
OUT = "/home/hatch/workspace/fighting-game/verify"
errors = []

STAGES = [("dojo", "Neon Dojo Rooftop", 0.80, 432),
          ("solar", "Solar Foundry", 0.641, 346),
          ("neon", "Neon District", 0.730, 394),
          ("void", "Void Engine", 0.639, 345)]

# Cells that are airborne by design (GROUND RULE exemption, FRAMEWORK §2.8):
# rush launch, shuriken-throw leap, jump tuck — sole < 470 is correct there.
AIRBORNE_CELLS = {
    ("02-special-combos", 0, 2),   # rush launch frame 3 (both fighters)
    ("03-special-moves", 3, 1),   # Kage shuriken throw leap
    ("04-movement-defense", 2, 1),  # Kage jump tuck
}
# Uppercut frames rise off the ground by design; sole is reported, not asserted.
AIRBORNE_ANIMS = ("special_1", "jump")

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

def comp_h_of(path, sx, sy):
    """Largest-component height of one 512 cell in a PNG file."""
    sheet = np.array(Image.open(path).convert("RGBA"))
    cell = sheet[sy:sy + 512, sx:sx + 512]
    mask = (cell[:, :, 3] > 12).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    if n <= 1:
        return None
    comps = sorted([(int(s[4]), int(s[3])) for s in stats[1:]], reverse=True)
    return comps[0][1]

def measure_cell(src, sx, sy):
    """Full fit measurement for one 512 cell from the PNG the game loads.
    Also compares component height against the same cell in the v0.5
    backup sheet (clean-v05-backup/) — the v0.6 fit shrink is at most
    5.5%, so a cell whose comp_h moved >8% vs v0.5 is a real size change."""
    path = src.replace("file://", "")
    sheet = np.array(Image.open(path).convert("RGBA"))
    cell = sheet[sy:sy + 512, sx:sx + 512]
    a = cell[:, :, 3]
    mask = (a > 12).astype(np.uint8)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return {"empty": True}
    edges = {"L": int((mask[:, :4]).sum()), "R": int((mask[:, -4:]).sum()),
             "T": int((mask[:4, :]).sum()), "B": int((mask[-4:, :]).sum())}
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    comps = sorted([(int(s[4]), int(s[0]), int(s[1]), int(s[2]), int(s[3]))
                    for s in stats[1:]], reverse=True)
    area, bx, by, bw, bh = comps[0]
    ref_h = None
    if "/fighting-game/assets/ember/" in path:
        ref = path.replace("/fighting-game/assets/ember/",
                           "/fighting-game-spritesheet/v2/clean-v05-backup/").replace(".png", "-clean.png")
        ref_h = comp_h_of(ref, sx, sy) if os.path.exists(ref) else None
    elif "/fighting-game/assets/kage/" in path:
        ref = path.replace("/fighting-game/assets/kage/",
                           "/fighting-game-spritesheet/ninja/clean-v05-backup/").replace(".png", "-clean.png")
        ref_h = comp_h_of(ref, sx, sy) if os.path.exists(ref) else None
    return {"empty": False, "edges": edges,
            "touch": [k for k, v in edges.items() if v > 20],
            "sole": by + bh - 1, "bbox": [int(xs.min()), int(ys.min()),
            int(xs.max()), int(ys.max())],
            "margin": min(int(xs.min()), int(511 - xs.max()),
                          int(ys.min()), int(511 - ys.max())),
            "comp": {"area": area, "w": bw, "h": bh},
            "ref_comp_h": ref_h,
            "sheet": path.split("/")[-1], "col": sx // 512, "row": sy // 512}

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
    # cpuThink = 100000 freezes the CPU: with the v0.5 value (100ms) the
    # CPU could dash/walk out of punch range between the reset and the
    # press, and combo test (a) flaked (hp stayed 100). The foe must
    # stand still for deterministic hit checks; the finisher reeling
    # check only needs the foe to be hittable, not thinking.
    pg.evaluate("""window.__FG.cpuThink = 100000;
      window.__FG.p2.x = 904; window.__FG.p1.x = 836;
      window.__FG.p1.hp = 100; window.__FG.p2.hp = 100;
      window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0;
      window.__FG.p2.state='idle'; window.__FG.p2.anim=null;
      window.__FG.p2.stun=0; window.__FG.p2.blockstun=0;
      [window.__FG.p1, window.__FG.p2].forEach(f => {
        f.comboStep = 0; f.comboKind = null; f.comboWindowUntil = 0;
        f.comboQueue = []; f.attackSingle = false; f.comboIsLast = false;
        f.comboCount = 0; f.lastHitAt = -9; f.spCd = 0; });""")
    pg.wait_for_timeout(150)

def shadow_bottom_row(pg):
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
    print(f"\n--- GROUND SWEEP ({who} on {stage_name}, expected groundY={expected_gy}) ---")
    st = start_fight(pg, who, stage_name)
    assert st["groundY"] == expected_gy, f"{stage_name}: groundY {st['groundY']} != expected {expected_gy}"
    print(f"  groundY correct: {st['groundY']}")
    results = {}
    freeze_reset(pg)
    m = measured(pg)
    results["idle"] = m
    print("  idle:", m)
    assert m and m["sole"] is not None and m["sole"] >= 470, f"{who} idle sole {m}"
    pg.screenshot(path=f"{OUT}/80-{who}-{stage_key}-idle.png")
    if stage_key in ("dojo", "neon"):
        srow, gy = shadow_bottom_row(pg)
        print(f"  shadow bottom row in screenshot: {srow} (expect groundY+10 = {gy + 10})")
        assert srow is not None and abs(srow - (gy + 10)) <= 4, f"shadow not under feet: row {srow} vs {gy + 10}"
    if stage_key != "dojo":
        return results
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
    m = act_and_measure(pg, "window.__FG.p1.tryPunch();")
    results["punch1"] = m
    print("  punch hit 1:", m)
    assert m and m["sole"] >= 470, f"{who} punch floats: {m}"
    pg.screenshot(path=f"{OUT}/82-{who}-punch.png")
    pg.wait_for_timeout(1200)
    m = act_and_measure(pg, "window.__FG.p1.tryKick();")
    results["kick1"] = m
    print("  kick hit 1:", m)
    assert m and m["sole"] >= 470, f"{who} kick floats: {m}"
    pg.screenshot(path=f"{OUT}/83-{who}-kick.png")
    pg.wait_for_timeout(1200)
    m = act_and_measure(pg, "window.__FG.p1.state = 'block'; window.__FG.p1.blocking = 'high';")
    results["block"] = m
    print("  block:", m)
    assert m and m["sole"] >= 470, f"{who} block floats: {m}"
    pg.evaluate("window.__FG.p1.state='idle'; window.__FG.p1.blocking=false;")
    pg.screenshot(path=f"{OUT}/84-{who}-block.png")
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

RECORDER_JS = """async (trigger) => {
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const G = window.__FG, f = G.p1, foe = G.p2;
  const rec = [];
  const t0 = performance.now();
  const iv = setInterval(() => {
    const fr = f.curFrame();
    if (fr && fr.tex) rec.push([fr.tex.source.src, fr.sx, fr.sy,
      f.curAnim() ? f.curAnim().name : null, f.state]);
  }, 30);
  // chainHit mirrors what a real key press does (tryPunch/tryKick when
  // idle, queue when mid-hit) — see main.js hitstop branch.
  const chain = (kind) => {
    if (f.state === 'attack' && f.attackSingle) {
      if (f.comboQueue.length < 3) f.comboQueue.push(kind);
    } else if (kind === 'punch') f.tryPunch();
    else f.tryKick();
  };
  const special = (dir) => {
    f.input.down = dir === 'down';
    f.input.left = dir === 'back';
    f.input.right = dir === 'fwd';
    f.trySpecial(foe);
    f.input.down = false; f.input.left = false; f.input.right = false;
  };
  if (trigger === 'punch') {
    for (let i = 0; i < 5; i++) { chain('punch'); await sleep(150); }
    await sleep(600);
  } else if (trigger === 'kick') {
    for (let i = 0; i < 5; i++) { chain('kick'); await sleep(150); }
    await sleep(600);
  } else if (trigger.startsWith('special:')) {
    special(trigger.split(':')[1]);
    await sleep(1200);
  } else if (trigger === 'finisher') {
    for (let i = 0; i < 3; i++) { chain('punch'); await sleep(150); }
    await sleep(200);
    f.input.down = false; f.input.left = false; f.input.right = false;
    f.trySpecial(foe);
    await sleep(1500);
  }
  clearInterval(iv);
  return rec;
}"""

def record_combo(pg, trigger, label):
    """Drive a combo in-page (deterministic, no keyboard timing) and record
    every cell the live game draws at 30ms cadence. Returns {key: meas}."""
    raw = pg.evaluate(RECORDER_JS, trigger)
    seen = {}
    for src, sx, sy, anim, state in raw:
        key = (src, sx, sy)
        if key not in seen:
            seen[key] = measure_cell(src, sx, sy)
            seen[key]["anim"] = anim
            seen[key]["state"] = state
    print(f"  {label}: {len(raw)} samples, {len(seen)} distinct cells drawn")
    for k, m in seen.items():
        tag = f"{m.get('sheet','?')} R{m.get('row',0)+1}C{m.get('col',0)+1} {m.get('anim')}"
        if m.get("empty"):
            print(f"    {tag}: EMPTY CELL (blank frame!)")
            continue
        print(f"    {tag}: sole={m['sole']} margin={m['margin']} touch={m['touch']} comp_h={m['comp']['h']} bbox={m['bbox']}")
    return seen

def shot_combo(pg, key, holds, shot_path, wait_ms=300):
    """Replay the same combo with real keyboard input and screenshot it
    mid-animation (visual evidence; measurements come from record_combo).
    Parks p1 at spawn x=330 so the fighter is centred, not overlapping
    the foe at the screen edge (freeze_reset parks them 68px apart)."""
    freeze_reset(pg)
    pg.evaluate("window.__FG.p1.x = 330; window.__FG.p2.x = 800;")
    for h in holds:
        pg.keyboard.down(h)
    press_key(pg, key)
    for h in holds:
        pg.keyboard.up(h)
    pg.wait_for_timeout(wait_ms)
    pg.screenshot(path=shot_path)
    pg.wait_for_timeout(1200)

def assert_fit(seen, label, idle_comp_h):
    """Edge-touch none; sole planted except known airborne cells/anims.
    Size: each cell's component height vs the SAME cell in the v0.5
    backup — the v0.6 fit shrink is at most 5.5%, so >8% vs v0.5 is a
    real size change. (Comparing against idle is wrong: a pose
    legitimately crouches — hook kick comp_h ~290 vs idle 358 — or
    lunges, so idle-relative bars fail on real poses.)"""
    for k, m in seen.items():
        assert not m.get("empty"), f"{label}: blank cell drawn {k}"
        assert not m["touch"], f"{label}: cell {m['sheet']} R{m['row']+1}C{m['col']+1} touches edge(s) {m['touch']}"
        anim = m.get("anim") or ""
        sheet_key = m["sheet"].replace("-clean.png", "").replace(".png", "")
        airborne = (sheet_key, m["row"], m["col"]) in AIRBORNE_CELLS \
            or any(a in anim for a in AIRBORNE_ANIMS)
        if not airborne:
            assert m["sole"] >= 470, f"{label}: {m['sheet']} R{m['row']+1}C{m['col']+1} ({anim}) floats, sole={m['sole']}"
        ref = m.get("ref_comp_h")
        if ref:
            delta = (m["comp"]["h"] - ref) / ref * 100
            print(f"    size: {m['sheet']} R{m['row']+1}C{m['col']+1} comp_h={m['comp']['h']} vs v0.5 {ref} ({delta:+.1f}%)")
            assert abs(delta) <= 8, \
                f"{label}: {m['sheet']} R{m['row']+1}C{m['col']+1} comp_h moved {delta:+.1f}% vs v0.5 (>8%)"

def idle_comp_height(pg):
    freeze_reset(pg)
    pg.wait_for_timeout(300)
    ident = pg.evaluate(IDENTITY_JS)
    m = measure_cell(ident["src"], ident["sx"], ident["sy"])
    print(f"  idle cell comp_h={m['comp']['h']} sole={m['sole']} margin={m['margin']}")
    return m["comp"]["h"]

def combo_fit_sweep(pg, who):
    """Play EVERY combo for one fighter, measuring every drawn cell."""
    print(f"\n--- FRAME FIT SWEEP ({who}) ---")
    start_fight(pg, who, "Neon Dojo Rooftop")
    idle_h = idle_comp_height(pg)
    # punch string (J x5) and kick string (K x5)
    for trig, key, shot in [("punch", "KeyJ", f"{OUT}/90-{who}-punch-string.png"),
                            ("kick", "KeyK", f"{OUT}/91-{who}-kick-string.png")]:
        freeze_reset(pg)
        seen = record_combo(pg, trig, f"{who} {trig} string")
        assert_fit(seen, f"{who} {trig}", idle_h)
        shot_combo(pg, key, [], shot)
    # 4 specials: uppercut (L) / ground slam (S+L) / blast (D+L) / cyclone (A+L)
    # In-page dir: 'none' = uppercut, 'down' = slam, 'fwd' = blast, 'back' = cyclone.
    specials = [("uppercut", "none", [], "KeyL"), ("ground-slam", "down", ["KeyS"], "KeyL"),
                ("blast", "fwd", ["KeyD"], "KeyL"), ("cyclone", "back", ["KeyA"], "KeyL")]
    for name, direction, holds, key in specials:
        freeze_reset(pg)
        seen = record_combo(pg, f"special:{direction}", f"{who} special {name}")
        assert_fit(seen, f"{who} special {name}", idle_h)
        shot_combo(pg, key, holds, f"{OUT}/92-{who}-special-{name}.png")
    # finisher x4: punch chain then L while foe reels (special combos 1-4).
    # The keyboard screenshot replay after each record ALSO consumes a
    # finisher cycle, so pin finisherIdx before each recorded run to
    # guarantee all four combos (rush/cyclone/slam/flurry) are measured.
    for idx in range(4):
        freeze_reset(pg)
        pg.evaluate(f"window.__FG.p1.finisherIdx = {idx};")
        seen = record_combo(pg, "finisher", f"{who} finisher #{idx+1}")
        assert_fit(seen, f"{who} finisher #{idx+1}", idle_h)
        # screenshot replay: 3 x J then L via keyboard
        freeze_reset(pg)
        pg.evaluate("window.__FG.p1.x = 330; window.__FG.p2.x = 800;")
        for _ in range(3):
            press_key(pg, "KeyJ")
            pg.wait_for_timeout(150)
        pg.wait_for_timeout(200)
        press_key(pg, "KeyL")
        pg.wait_for_timeout(300)
        pg.screenshot(path=f"{OUT}/93-{who}-finisher-{idx+1}.png")
        pg.wait_for_timeout(1200)
    print(f"FRAME FIT SWEEP ({who}): ALL CELLS FIT, FEET PLANTED, SIZE HELD")

def hp(pg):
    return pg.evaluate("window.__FG.p2.hp")

def press_key(pg, key):
    """Hold a key ~50ms instead of a tap: a CDP tap (down+up back-to-back)
    can land entirely between two rAF ticks, so Pocket never sees it and
    the press is silently lost — combo test (a) flaked twice this way
    (hp stayed 100) while the same press worked in a quiet probe. A 50ms
    hold spans 2-3 ticks, so the edge always registers exactly once
    (the game's prev.* logic fires on the first tick only)."""
    pg.keyboard.down(key)
    pg.wait_for_timeout(50)
    pg.keyboard.up(key)


def combo_tests(pg):
    print("\n--- COMBO UNCHANGED (Ember jab [4,5,6,7,8]) + HUD ---")
    freeze_reset(pg)
    press_key(pg, "KeyJ")
    pg.wait_for_timeout(180)
    hud = pg.evaluate("document.body.innerText")
    assert "CHAIN OPEN" not in hud, "CHAIN OPEN text still on screen during the window!"
    print("  (a) no CHAIN OPEN text while window open: OK")
    pg.wait_for_timeout(1000)
    print("  (a) one J press, p2 hp:", hp(pg), "(expect 96)")
    assert hp(pg) == 96, f"(a) one J must land exactly one hit, hp={hp(pg)}"
    freeze_reset(pg)
    press_key(pg, "KeyJ")
    pg.wait_for_timeout(150)
    press_key(pg, "KeyJ")
    pg.wait_for_timeout(150)
    press_key(pg, "KeyJ")
    pg.wait_for_timeout(1200)
    hud = pg.evaluate("document.body.innerText")
    assert "CHAIN OPEN" not in hud, "CHAIN OPEN text appeared during chaining!"
    print("  (b) three J in-window, p2 hp:", hp(pg), "(expect 85), no CHAIN OPEN: OK")
    assert hp(pg) == 85, f"(b) three chained hits = 15 dmg, hp={hp(pg)}"
    freeze_reset(pg)
    press_key(pg, "KeyJ")
    pg.wait_for_timeout(150)
    assert hp(pg) == 96
    pg.wait_for_timeout(600)
    press_key(pg, "KeyJ")
    pg.wait_for_timeout(300)
    print("  (c) press-wait-600ms-press, p2 hp:", hp(pg), "(expect 92 = hit 1 again)")
    assert hp(pg) == 92, f"(c) chain must restart at hit 1, hp={hp(pg)}"
    freeze_reset(pg)
    press_key(pg, "KeyJ")
    pg.wait_for_timeout(180)
    hud = pg.evaluate("document.body.innerText")
    assert "FINISHER READY" in hud, "FINISHER READY indicator is gone — it must stay!"
    assert "CHAIN OPEN" not in hud, "CHAIN OPEN text appeared alongside the finisher!"
    print("  (d) FINISHER READY shows while foe reels, no CHAIN OPEN: OK")
    print("ALL COMBO + HUD CHECKS PASSED")

def ko_test(pg):
    print("\n--- KO / ROUND / MATCH ---")
    pg.evaluate("window.__FG.cpuThink = 100000; window.__FG.p2.hp = 3; window.__FG.p1.x = window.__FG.p2.x - 70; window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0; window.__FG.p2.state='idle'; window.__FG.p2.anim=null;")
    press_key(pg, "KeyJ")
    pg.wait_for_timeout(1500)
    r1 = pg.evaluate("({phase: window.__FG.phase, banner: window.__FG.banner, wins: window.__FG.p1.wins})")
    print("round 1 end:", r1)
    assert r1["phase"] == "roundEnd" and r1["banner"] == "K.O.!" and r1["wins"] == 1
    pg.wait_for_timeout(2500)
    r2 = pg.evaluate("({phase: window.__FG.phase, round: window.__FG.round, hp: [window.__FG.p1.hp, window.__FG.p2.hp]})")
    print("round 2:", r2)
    assert r2["phase"] == "fight" and r2["round"] == 2 and r2["hp"] == [100, 100]
    pg.evaluate("window.__FG.cpuThink = 100000; window.__FG.p2.hp = 3; window.__FG.p1.x = window.__FG.p2.x - 70; window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0; window.__FG.p2.state='idle'; window.__FG.p2.anim=null;")
    press_key(pg, "KeyJ")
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
    pg.goto(BASE)
    pg.wait_for_timeout(800)
    menu_txt = pg.evaluate("document.body.innerText")
    assert "CHAIN OPEN" not in menu_txt, "menu still mentions the CHAIN OPEN prompt"
    assert "ONE hit" in menu_txt and "0.3s" in menu_txt, "menu does not explain the press-per-hit rule"
    print("menu: combo rule explained, no CHAIN OPEN mention: OK")
    for who in ("ember", "kage"):
        for key, name, _frac, gy in STAGES:
            ground_sweep(pg, who, key, name, gy)
    # frame-fit sweep: every combo, both fighters
    combo_fit_sweep(pg, "ember")
    combo_fit_sweep(pg, "kage")
    # combo + HUD + KO on a fresh Ember/Dojo fight
    start_fight(pg, "ember", "Neon Dojo Rooftop")
    combo_tests(pg)
    ko_test(pg)
    print("CONSOLE ERRORS:", errors)
    assert not errors, f"page errors: {errors}"
    print("ALL v0.6 CHECKS PASSED")
    b.close()
