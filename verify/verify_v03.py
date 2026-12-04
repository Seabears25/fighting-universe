"""v0.3 verification: walk anim, ▼ crouch button, low block, old rules, KO."""
import json, sys, time
from playwright.sync_api import sync_playwright

BASE = "file:///home/hatch/workspace/fighting-game/index.html"
OUT = "/home/hatch/workspace/fighting-game/verify"
errors, logs = [], []

def fg(pg):
    return pg.evaluate("window.__FG")

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 960, "height": 540})
    pg.on("console", lambda m: logs.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))

    # --- menu flow ---
    pg.goto(BASE)
    pg.wait_for_timeout(800)
    pg.click(".pick.ember")
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(300)
    pg.screenshot(path=f"{OUT}/60-menu-stage.png")
    pg.click("text=FIGHT ON")
    pg.wait_for_timeout(1800)  # intro 1.1s -> fight
    st = pg.evaluate("({phase: window.__FG.phase, timer: window.__FG.timer, p1: window.__FG.p1.state, p2: window.__FG.p2.state})")
    print("menu->fight:", st)
    assert st["phase"] == "fight" and st["timer"] > 90, "fight did not start"
    # Freeze the CPU for the whole scripted section so its attacks can't
    # interrupt a key press mid-test (cpuThink>0 = no CPU input).
    pg.evaluate("window.__FG.cpuThink = 100")

    # --- walk: hold D, prove the NEW walk anim (not dash) is playing ---
    pg.keyboard.down("KeyD")
    pg.wait_for_timeout(700)
    walk = pg.evaluate("""() => {
      const f = window.__FG.p1;
      const frames = [];
      for (let i = 0; i < 6; i++) frames.push([f.curFrame().sx, f.curFrame().sy]);
      return { state: f.state, anim: f.curAnim().name, nframes: f.anims.walk.frames.length,
        walkTex: f.anims.walk.frames[0].tex === f.curFrame().tex || f.anims.walk.frames.some(fr => fr.tex === f.curFrame().tex),
        dashTex: f.anims.dash_forward.frames[0].tex === f.curFrame().tex,
        cur: f.curFrame(), x: Math.round(f.x) };
    }""")
    print("walk check:", walk)
    assert walk["state"] == "walk" and walk["anim"] == "walk", "walk state/anim wrong"
    assert walk["nframes"] == 4 and walk["walkTex"] and not walk["dashTex"], "walk frames are not the new 05-walk frames"
    assert walk["cur"]["sy"] == 0 and walk["cur"]["sx"] in (0, 512, 1024, 1536), "walk frame cell wrong"
    assert walk["x"] > 330, "fighter did not move while walking"
    pg.keyboard.up("KeyD")
    # --- v0.3 WALK RULE: walk frame 1 IS the idle cell (same trimmed box) ---
    rule = pg.evaluate("""() => {
      const chk = (atlas, walkName, idleName) => {
        const by = {}; atlas.frames.forEach(f => by[f.name] = f);
        const w = by[walkName], i = by[idleName];
        return { walkTrim: w.trimmed_in_cell, idleTrim: i.trimmed_in_cell,
          same: JSON.stringify(w.trimmed_in_cell) === JSON.stringify(i.trimmed_in_cell) };
      };
      return {
        ember: chk(window.EMBER_ATLAS, '05-walk-1-1', '04-movement-defense-1-1'),
        kage: chk(window.KAGE_ATLAS, '05-walk-1-1', '04-movement-defense-1-4'),
        emberWalk1: window.__FG.p1.anims.walk.frames[0],
        kageWalk1: window.__FG.p2.anims.walk.frames[0],
      };
    }""")
    print("walk rule (frame 1 == idle trimmed box):", rule["ember"], rule["kage"])
    assert rule["ember"]["same"] and rule["kage"]["same"], "walk frame 1 is not the idle cell"
    assert rule["emberWalk1"]["sx"] == 0 and rule["emberWalk1"]["sy"] == 0, "Ember walk frame 1 cell wrong"
    assert rule["kageWalk1"]["sx"] == 0 and rule["kageWalk1"]["sy"] == 0, "Kage walk frame 1 cell wrong"
    pg.screenshot(path=f"{OUT}/61-fight-walk.png")

    # CPU walk anim too (it walks in from range)
    pg.wait_for_timeout(600)
    cpu_walk = pg.evaluate("({state: window.__FG.p2.state, anim: window.__FG.p2.curAnim() ? window.__FG.p2.curAnim().name : null, hasWalk: !!window.__FG.p2.anims.walk})")
    print("cpu walk check:", cpu_walk)
    assert cpu_walk["hasWalk"], "Kage has no walk anim"

    # --- punch damage (old rule) ---
    # Freeze the CPU so the string lands cleanly (cpuThink>0 = no CPU input).
    # Pin p2 against the right wall so knockback can't push it out of reach
    # mid-string. Start 68px apart: hits 1-4 land (4+5+6+7=22); the 5th
    # whiffs because knockback has shoved p2 to 134px+ — that is the v0.1
    # knockback/range rule working, not a v0.2 change.
    pg.evaluate("window.__FG.cpuThink = 100; window.__FG.p2.x = 904; window.__FG.p1.x = 836; window.__FG.p1.hp = 100; window.__FG.p2.hp = 100; window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0; window.__FG.p2.state='idle'; window.__FG.p2.anim=null; window.__FG.p2.stun=0; window.__FG.p2.blockstun=0;")
    pg.wait_for_timeout(200)
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(1200)
    hp = pg.evaluate("window.__FG.p2.hp")
    print("after punch string, p2 hp:", hp)
    assert hp == 78, f"jab rush hits 1-4 should deal 22 (4+5+6+7), p2 hp={hp}"

    # --- blast projectile (old rule): -> + L ---
    pg.evaluate("window.__FG.cpuThink = 100; window.__FG.p1.x = 200; window.__FG.p2.x = 600; window.__FG.p2.hp = 100; window.__FG.p1.spCd = 0; window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0; window.__FG.p1.air=false; window.__FG.p2.state='idle'; window.__FG.p2.anim=null; window.__FG.p1.comboCount=0; window.__FG.p1.lastHitAt=-9;")
    pg.keyboard.down("KeyD")
    pg.wait_for_timeout(150)  # let the held-D register before L, or trySpecial picks uppercut instead of blast
    pg.keyboard.press("KeyL")
    pg.wait_for_timeout(250)  # keep D held across the L frame — releasing D in
    # the same instant as the L tap can land before the next game frame, and
    # trySpecial then reads no direction and picks the uppercut instead
    pg.keyboard.up("KeyD")
    blast_anim = pg.evaluate("window.__FG.p1.anim ? window.__FG.p1.anim.name : window.__FG.p1.state")
    print("blast anim started:", blast_anim)
    assert blast_anim == "special_4_ember_blast", f"expected blast special, got {blast_anim}"
    # Poll for the projectile mid-flight: it spawns ~180ms into the anim and
    # is removed the moment it hits, so a single late read can miss it.
    proj = 0
    for _ in range(20):
        proj = max(proj, pg.evaluate("window.__FG.projectiles.length"))
        if proj >= 1:
            break
        pg.wait_for_timeout(100)
    pg.wait_for_timeout(1500)
    hp2 = pg.evaluate("window.__FG.p2.hp")
    print("blast: projectiles seen:", proj, "p2 hp after:", hp2)
    assert proj >= 1, "no blast projectile spawned"
    assert hp2 == 90, f"blast should hit exactly 10 HP, got hp {hp2}"

    # --- ▼ touch button: real pointer hold (own pointerId, like a 2nd finger)
    # crouches the fighter. Synthetic PointerEvents with distinct pointerIds
    # on the canvas, because Playwright's single mouse can't hold two buttons.
    def pdown(pid, x, y):
        pg.evaluate(f"""() => document.querySelector('canvas').dispatchEvent(
          new PointerEvent('pointerdown', {{pointerId: {pid}, clientX: {x}, clientY: {y},
            bubbles: true, cancelable: true, pointerType: 'touch', isPrimary: false}}))""")
    def pup(pid, x, y):
        pg.evaluate(f"""() => document.querySelector('canvas').dispatchEvent(
          new PointerEvent('pointerup', {{pointerId: {pid}, clientX: {x}, clientY: {y},
            bubbles: true, cancelable: true, pointerType: 'touch', isPrimary: false}}))""")
    pdown(2, 110, 490)
    pg.wait_for_timeout(400)
    crouch = pg.evaluate("({down: window.__FG.p1.input.down, ducking: window.__FG.p1.ducking, state: window.__FG.p1.state, btnHeld: window.__FG.btnDown.held})")
    print("▼ hold:", crouch)
    assert crouch["down"] and crouch["ducking"] and crouch["state"] == "duck", "▼ button did not crouch"
    pg.screenshot(path=f"{OUT}/62-fight-crouch.png")
    # --- crouch + BLK = LOW block; sweep from CPU should only chip ---
    pdown(3, 810, 412)  # BLK button, second finger
    pg.wait_for_timeout(300)
    blk = pg.evaluate("({blocking: window.__FG.p1.blocking, state: window.__FG.p1.state})")
    print("▼+BLK:", blk)
    assert blk["blocking"] == "low" and blk["state"] == "block", "crouch-block is not low"
    pg.evaluate("""() => {
      const f = window.__FG;
      f.p1.hp = 100; f.p2.x = f.p1.x + 60; f.p2.facing = -1;
      f.p2.startAttack('simple_combo_3_palm_sweep');
    }""")
    pg.wait_for_timeout(1200)
    sweep_low = pg.evaluate("({hp: window.__FG.p1.hp, state: window.__FG.p1.state})")
    print("sweep vs crouch-block:", sweep_low)
    # Palm sweep has 3 hit frames (6/7/9), each blocked hit chips 1 HP — so
    # 100 -> 97. The point: chip only, no knockdown (v0.1 chip rule, unchanged).
    assert sweep_low["hp"] == 97, f"sweep vs low block should chip 1 HP per hit frame (3 frames), hp={sweep_low['hp']}"
    assert sweep_low["state"] != "down", "sweep knocked down a low-blocking fighter"
    pup(3, 810, 412)  # release BLK
    pup(2, 110, 490)  # release ▼
    pg.wait_for_timeout(200)

    # --- sweep vs STANDING block (old rule): full damage + knockdown ---
    pdown(4, 810, 412)  # BLK only, no down -> high block
    pg.wait_for_timeout(300)
    blk2 = pg.evaluate("window.__FG.p1.blocking")
    print("standing block:", blk2)
    assert blk2 == "high", "standing block is not high"
    pg.evaluate("""() => {
      const f = window.__FG;
      f.p1.hp = 100; f.p2.x = f.p1.x + 60; f.p2.facing = -1;
      f.p2.startAttack('simple_combo_3_palm_sweep');
    }""")
    pg.wait_for_timeout(1200)
    sweep_high = pg.evaluate("({hp: window.__FG.p1.hp, state: window.__FG.p1.state})")
    print("sweep vs standing block:", sweep_high)
    # The knockdown lasts 0.85s of game time, then p1 gets up — so 'down'
    # must be observed while it lasts, not after the 1.2s wait. Re-run the
    # sweep and poll for the down state inside that window.
    pg.evaluate("""() => {
      const f = window.__FG;
      f.p1.hp = 100; f.p1.state = 'idle'; f.p1.stun = 0; f.p1.blockstun = 0;
      f.p2.x = f.p1.x + 60; f.p2.facing = -1;
      f.p2.startAttack('simple_combo_3_palm_sweep');
    }""")
    was_down = False
    for _ in range(10):
        if pg.evaluate("window.__FG.p1.state") == "down":
            was_down = True
            break
        pg.wait_for_timeout(100)
    hp2 = pg.evaluate("window.__FG.p1.hp")
    print("sweep vs standing block, re-run: hp", hp2, "was down:", was_down)
    assert was_down and sweep_high["hp"] < 95, "sweep did not beat a standing block"
    pup(4, 810, 412)
    pg.wait_for_timeout(1200)  # let p1 get up

    # --- high punch whiffs a duck (old rule) ---
    pg.evaluate("window.__FG.cpuThink = 100; window.__FG.p1.hp = 100; window.__FG.p2.hp = 100;")
    pg.keyboard.down("KeyS")
    pg.wait_for_timeout(200)
    pg.evaluate("""() => {
      const f = window.__FG;
      f.p2.x = f.p1.x + 60; f.p2.facing = -1;
      f.p2.startAttack('simple_combo_1_blade_rush');
    }""")
    pg.wait_for_timeout(1200)
    whiff = pg.evaluate("window.__FG.p1.hp")
    print("high punch vs duck, p1 hp:", whiff)
    assert whiff == 100, f"high punch should whiff a duck, hp={whiff}"
    pg.keyboard.up("KeyS")

    # --- fight to KO: round 1, then round 2, then match end ---
    pg.evaluate("window.__FG.cpuThink = 100; window.__FG.p2.hp = 5; window.__FG.p1.x = window.__FG.p2.x - 70; window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0; window.__FG.p2.state='idle'; window.__FG.p2.anim=null;")
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(1500)
    r1 = pg.evaluate("({phase: window.__FG.phase, banner: window.__FG.banner, wins: window.__FG.p1.wins})")
    print("round 1 end:", r1)
    assert r1["phase"] == "roundEnd" and r1["banner"] == "K.O.!" and r1["wins"] == 1, "KO round 1 failed"
    pg.wait_for_timeout(2500)  # round 2 intro
    r2 = pg.evaluate("({phase: window.__FG.phase, round: window.__FG.round, timer: Math.round(window.__FG.timer), hp: [window.__FG.p1.hp, window.__FG.p2.hp]})")
    print("round 2:", r2)
    assert r2["phase"] == "fight" and r2["round"] == 2 and r2["hp"] == [100, 100], "round 2 did not reset"
    pg.evaluate("window.__FG.cpuThink = 100; window.__FG.p2.hp = 5; window.__FG.p1.x = window.__FG.p2.x - 70; window.__FG.p1.state='idle'; window.__FG.p1.stun=0; window.__FG.p1.blockstun=0; window.__FG.p2.state='idle'; window.__FG.p2.anim=null;")
    pg.keyboard.press("KeyJ")
    pg.wait_for_timeout(1500)
    pg.wait_for_timeout(2500)
    end = pg.evaluate("({phase: window.__FG.phase, banner: window.__FG.banner, wins: [window.__FG.p1.wins, window.__FG.p2.wins], matchOver: window.__FG.matchOver})")
    print("match end:", end)
    assert end["matchOver"] and end["banner"] == "EMBER WINS!" and end["wins"] == [2, 0], "match end failed"
    pg.screenshot(path=f"{OUT}/63-match-end.png")
    # rematch resets
    pg.click("text=REMATCH")
    pg.wait_for_timeout(1800)
    rem = pg.evaluate("({phase: window.__FG.phase, round: window.__FG.round, wins: [window.__FG.p1.wins, window.__FG.p2.wins], timer: Math.round(window.__FG.timer)})")
    print("rematch:", rem)
    assert rem["round"] == 1 and rem["wins"] == [0, 0] and rem["timer"] >= 97, "rematch failed"

    print("CONSOLE ERRORS:", errors)
    print("CONSOLE error logs:", [l for l in logs if l.startswith("error")])
    assert not errors, f"page errors: {errors}"
    print("ALL v0.3 CHECKS PASSED")
    b.close()
