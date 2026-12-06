#!/usr/bin/env python3
"""verify_loadbar.py — headless verification for EMBER vs KAGE v0.7.1
(startup loading screen, BROWSER ONLY — no APK).

Checks:
  A. fresh load shows the loading screen FIRST (title, bar, %, asset
     name), the bar advances on REAL asset loads (images are delayed by
     an init-script Image override so mid-load is observable), the
     percentage text matches loaded/total from window.FG_LOAD, the bar
     hits 100% and the menu appears after load, zero console errors.
  B. a blocked asset does NOT hang the bar: an init-script Image
     override makes one file fail (its retry fails too) — the failure
     is named on the screen in plain words, the bar still reaches 100%
     and the menu appears.

Usage: python3 verify/verify_loadbar.py [--headed]
Screenshots land in verify/shots_loadbar/.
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
SHOTS = os.path.join(HERE, "shots_loadbar")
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


# Delay every Image load by a staggered 150-750 ms so the bar's
# mid-load states are observable instead of flashing past in ~50 ms.
DELAY_JS = """window.__imgN = 0;
const RealImage = window.Image;
window.Image = class extends RealImage {
  set src(v) {
    const n = (window.__imgN = (window.__imgN || 0) + 1);
    const delay = 150 + ((n - 1) % 5) * 150;
    setTimeout(() => { super.src = v; }, delay);
  }
};"""

# Fail exactly one asset (Kage movement-defense sheet); the retry fails
# too, so the loader must name it and carry on.
BLOCK_JS = """const RealImage = window.Image;
window.Image = class extends RealImage {
  set src(v) {
    if (String(v).includes('kage/04-movement-defense')) {
      setTimeout(() => { if (this.onerror) this.onerror(new Event('error')); }, 60);
    } else { super.src = v; }
  }
};"""


def load_info(pg):
    return pg.evaluate("""() => {
      const L = window.FG_LOAD || {};
      const pctEl = document.getElementById('load-pct');
      const assetEl = document.getElementById('load-asset');
      const failEl = document.getElementById('load-fail');
      const fillEl = document.getElementById('load-fill');
      return {
        done: L.done, total: L.total, failed: L.failed || [], current: L.current,
        pctText: pctEl ? pctEl.textContent : null,
        assetText: assetEl ? assetEl.textContent : null,
        failText: failEl ? failEl.textContent : null,
        barWidth: fillEl ? fillEl.style.width : null,
        screenVisible: !!document.getElementById('load-screen'),
        menuVisible: document.querySelector('.menu-card') !== null,
      };
    }""")


def wait_for(pg, fn, timeout=20000, poll=40):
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

        # ---- A. delayed loads: watch the bar move on real progress -----
        ctx = browser.new_context(viewport={"width": 960, "height": 540})
        ctx.add_init_script(DELAY_JS)
        ctx.on("console", lambda m: ERRORS.append("console." + m.type + ": " + m.text) if m.type == "error" else None)
        ctx.on("pageerror", lambda e: ERRORS.append("pageerror: " + str(e)))
        pg = ctx.new_page()
        pg.goto(BASE, wait_until="commit")
        ok = wait_for(pg, lambda p: p.locator("#load-screen").count() > 0, 5000)
        check("A1 loading screen appears first", ok)
        # The load screen is static HTML: it can exist before the boot
        # script runs loadAssets and sets FG_LOAD.total. Wait for the
        # loader to have started (total > 0) before asserting the
        # count — otherwise the read races the boot and sees total 0
        # under load (tripped once in the v0.7.13 regression run; the
        # game itself sets total = 64 synchronously in loadAssets).
        wait_for(pg, lambda p: (load_info(p)["total"] or 0) > 0, 5000)
        info = load_info(pg)
        check("A2 total is the 64 real assets (60 sheets + 4 stages)",  # counts updated v0.7.14 — 14 was v0.7.1
              info["total"] == 64, f"total={info['total']}")
        # Catch a mid-load state: 0 < done < total, bar part-filled.
        ok = wait_for(pg, lambda p: 0 < (load_info(p)["done"] or 0) < (load_info(p)["total"] or 99), 15000)
        info = load_info(pg)
        shot(pg, "a1-mid-load")
        check("A3 bar advances mid-load on real progress", ok and info["done"] > 0 and info["done"] < info["total"],
              f"done={info['done']}/{info['total']} bar={info['barWidth']}")
        # Percentage text must match loaded/total.
        import re
        m = re.search(r"(\d+)/(\d+)\s*·\s*(\d+)%", info["pctText"] or "")
        pct_ok = bool(m) and int(m.group(1)) == info["done"] and int(m.group(2)) == info["total"] \
            and int(m.group(3)) == round(info["done"] / info["total"] * 100)
        check("A4 percentage text matches loaded/total", pct_ok, info["pctText"])
        check("A5 current-asset name is shown", bool(info["assetText"]) and "Loading" in info["assetText"],
              info["assetText"])
        ok = wait_for(pg, lambda p: load_info(p)["menuVisible"], 20000)
        info = load_info(pg)
        check("A6 menu appears after load", ok)
        # The overlay fades out over ~670 ms (350 ms "Ready!" beat +
        # 320 ms fade) after the menu appears — give the fade time.
        ok_gone = wait_for(pg, lambda p: not load_info(p)["screenVisible"], 3000)
        info = load_info(pg)
        check("A7 load screen is gone at 100%", ok_gone, info)
        check("A8 all 64 assets loaded, none failed", info["done"] == 64 and info["failed"] == [],
              f"done={info['done']} failed={info['failed']}")
        shot(pg, "a2-menu-after-load")
        pg.close()
        ctx.close()

        # ---- B. blocked asset: no hang, failure named ------------------
        ctx2 = browser.new_context(viewport={"width": 960, "height": 540})
        ctx2.add_init_script(BLOCK_JS)
        ctx2.on("console", lambda m: ERRORS.append("console." + m.type + ": " + m.text) if m.type == "error" else None)
        ctx2.on("pageerror", lambda e: ERRORS.append("pageerror: " + str(e)))
        pg2 = ctx2.new_page()
        pg2.goto(BASE, wait_until="commit")
        ok = wait_for(pg2, lambda p: load_info(p)["menuVisible"], 20000)
        info = load_info(pg2)
        check("B1 blocked asset does not hang the bar (menu appears)", ok, info)
        check("B2 failure is named on the screen in plain words",
              "Kage 04-movement-defense" in (info["failText"] or ""), info["failText"])
        check("B3 failed asset still counts: done == total (64)",
              info["done"] == 64 and info["total"] == 64, f"done={info['done']}/{info['total']}")
        check("B4 exactly one asset recorded failed", len(info["failed"]) == 1, info["failed"])
        shot(pg2, "b1-blocked-asset-menu")
        pg2.close()
        ctx2.close()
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
