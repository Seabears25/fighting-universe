#!/usr/bin/env python3
"""Probe: Daichi B1-B4 finisher HP — does the all-strike B1 drop hits on
pushback? (finisher strikes push 45px each, reach 140+34=174.)
Prints the raw FINISHERS_JS results for Daichi."""
import glob, os, sys, time
from playwright.sync_api import sync_playwright

_CHROME = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome"))
CHROME_EXE = _CHROME[0] if _CHROME else None
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = "file://" + ROOT + "/index.html"

FIN = """async () => {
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
    if (!reeling) return { n, mode, ok: false, why: 'no reeling window' };
    if (mode === 'whiff') p2.x = 900;
    const hpAfterJab = p2.hp;
    p1.spCdF = 0;
    const started = p1.trySpecial(p2);
    const anim = p1.anim && p1.anim.name;
    const kinds = p1.anim && p1.anim.kinds;
    // TECH: press throw only when the attacker is in grab range during a
    // THROW frame and the defender is idle (a range-gated press, not a
    // blind mash). A blind 2ms/50ms mash fails Daichi's B2 deterministically:
    // after teching the first throw the defender's press starts a 28f throw
    // that locks them out, and the second throw frame's step-in (~13f after
    // the tech, counting the +80px tech push-apart) lands after the 8f tech
    // window from that press expires. A range-gated press refreshes
    // lastThrowPressF at the moment each throw frame closes in, so both
    // throws tech — the same press a real player makes when they see the
    // grab coming. (Yuki's single-throw B2 only ever needed one tech, so
    // her blind mash worked; Daichi's two-throw B2 needs one per frame.)
    let mash = null;
    if (mode === 'tech') {
      mash = setInterval(() => {
        const idx = p1.animIdx;
        if ((kinds || [])[idx] === 'throw' && Math.abs(p2.x - p1.x) <= 120 && p2.state === 'idle') p2.tryThrow();
      }, 2);
    }
    let downIdx = null, techHappened = false, prev = null;
    for (let i = 0; i < 1500; i++) {
      const s = { idx: p1.animIdx, p2s: p2.state, p2hp: p2.hp, dist: Math.round(Math.abs(p2.x - p1.x)) };
      if (downIdx === null && s.p2s === 'down') downIdx = s.idx;
      if (prev && !techHappened && s.p2hp === prev.p2hp && s.p2s !== 'down' && s.dist - prev.dist >= 70) techHappened = true;
      prev = s;
      if (!p1.finisher && p1.state === 'idle') break;
      await sleep(2);
    }
    if (mash) clearInterval(mash);
    p2.input.throw = false;
    return { n, mode, ok: true, started, anim, kinds,
             hpLost: hpAfterJab - p2.hp, downDuring: downIdx !== null, downIdx, techHappened };
  };
  const out = [];
  for (const n of [1, 2, 3, 4]) out.push(await runCase(n, 'success'));
  out.push(await runCase(2, 'tech'));
  out.push(await runCase(1, 'whiff'));
  return out;
}"""

def phase(pg):
    return pg.evaluate("() => window.__FG ? (window.__FG.phase || window.__FG.kind) : null")

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=["--no-sandbox"], executable_path=CHROME_EXE)
    pg = browser.new_page(viewport={"width": 1280, "height": 800})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BASE)
    t0 = time.time()
    while time.time() - t0 < 30:
        load = pg.evaluate("() => window.FG_LOAD ? { total: window.FG_LOAD.total, done: window.FG_LOAD.done } : null")
        if load and load["total"] and load["done"] == load["total"]:
            break
        pg.wait_for_timeout(200)
    print("load:", load)
    pg.wait_for_timeout(800)
    pg.click(".mode-pick >> nth=1")
    pg.wait_for_timeout(400)
    idx = pg.evaluate("() => [...document.querySelectorAll('.fcard')].findIndex(c => c.textContent.includes('DAICHI'))")
    print("daichi card index:", idx)
    pg.click(f".fcard >> nth={idx}")
    pg.wait_for_timeout(200)
    pg.click("text=CHOOSE STAGE")
    pg.wait_for_timeout(400)
    pg.click("text=/FIGHT ON/")
    t0 = time.time()
    while time.time() - t0 < 10:
        if phase(pg) == "fight":
            break
        pg.wait_for_timeout(30)
    print("phase:", phase(pg))
    res = pg.evaluate(FIN)
    for c in res:
        print(f"B{c['n']}: {c}")
    print("pageerrors:", errs)
    browser.close()
