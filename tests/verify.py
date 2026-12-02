"""Browser test suite for the Ronin Zero site (pipeline phase 05).

By default it builds the site exactly as Vercel does (the buildCommand in
vercel.json, into dist/), serves dist/ with the vercel.json headers through
tests/serve.js, runs every check in Chromium, and stops the server again.

    python tests/verify.py                     # build, serve, test
    python tests/verify.py --url https://...   # test a deployed preview instead

Screenshots go to .pipeline/screenshots/ (gitignored). The exit code is 1 if
any check fails.

Needs: Python with Playwright (python -m pip install playwright; then
python -m playwright install chromium), Node.js, and a POSIX shell for the
build command (Git Bash on Windows).
"""
import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = None   # set in main()
OUT = None   # set in main()
results = []

def wait_until(pg, expr, timeout=2.0):
    """Poll from outside the page. Playwright's wait_for_function evaluates a string
    inside the page, which the site's CSP (no 'unsafe-eval') correctly blocks."""
    end = time.time() + timeout
    while time.time() < end:
        if pg.evaluate(expr):
            return True
        time.sleep(0.05)
    return False


def check(flow, viewport, ok, detail=""):
    results.append((flow, viewport, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'} [{viewport}] {flow} {detail}")

def new_page(browser, w, h, mobile=False, reduced=False):
    ctx = browser.new_context(viewport={"width": w, "height": h}, is_mobile=mobile, has_touch=mobile,
                              device_scale_factor=2 if mobile else 1,
                              reduced_motion="reduce" if reduced else "no-preference")
    pg = ctx.new_page()
    pg.errors, pg.failed = [], []
    pg.on("console", lambda m: pg.errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    # Browsers routinely cancel in-flight media range requests (ERR_ABORTED); that is not a defect
    pg.on("requestfailed", lambda r: None if ("ERR_ABORTED" in str(r.failure) and r.url.endswith((".webm", ".mp4"))) else pg.failed.append(f"{r.url} {r.failure}"))
    # Not "networkidle": a buffering video can keep a request open indefinitely.
    # The preloader lifting (below) already waits for the hero video to be playable.
    pg.goto(URL, wait_until="load")
    wait_until(pg,"document.documentElement.classList.contains('is-ready') && !document.querySelector('[data-preloader]')", 7)
    pg.wait_for_timeout(2400)  # hero intro sequence, which starts when the preloader lifts
    return ctx, pg

def scroll_shots(pg, tag):
    for sid in ["story", "features", "gallery", "community"]:
        pg.evaluate(f"document.getElementById('{sid}').scrollIntoView({{behavior:'instant'}})")
        pg.wait_for_timeout(900)
        pg.screenshot(path=f"{OUT}/{tag}-{sid}.png")

def no_overflow(pg):
    return pg.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")

def images_ok(pg):
    return pg.evaluate("[...document.images].filter(i=>i.complete && i.naturalWidth===0).map(i=>i.src)")

def trailer_flow(pg, vp, opener):
    opener()
    pg.wait_for_selector("#trailer[open]")
    pg.wait_for_timeout(1800)
    st = pg.evaluate("""(() => { const v=document.querySelector('#trailer video');
        return {src: v.currentSrc, err: v.error && v.error.code, t: v.currentTime, ready: v.readyState,
                locked: document.body.classList.contains('is-locked'),
                focusIn: document.getElementById('trailer').contains(document.activeElement)} })()""")
    check("Trailer opens and video loads", vp, bool(st["src"]) and not st["err"] and st["ready"] >= 1, str(st))
    check("Trailer plays", vp, st["t"] > 0.3, f"t={st['t']:.2f}")
    check("Body scroll locked under modal", vp, st["locked"])
    check("Focus inside modal", vp, st["focusIn"])
    pg.screenshot(path=f"{OUT}/{vp}-trailer.png")
    anim = pg.evaluate("getComputedStyle(document.getElementById('trailer')).animationName")
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(90)
    mid = pg.evaluate("(()=>{const d=document.getElementById('trailer');return {open:d.open, closing:d.classList.contains('is-closing'), anim:getComputedStyle(d).animationName}})()")
    check("Trailer enters with dialog-in and exits with dialog-out", vp, anim == "dialog-in" and mid["open"] and mid["closing"] and mid["anim"] == "dialog-out", f"enter={anim} mid-exit={mid}")
    # Wait for the close to settle (exit animation, then the queued close event) instead of a fixed sleep
    wait_until(pg, "!document.getElementById('trailer').open && !document.body.classList.contains('is-locked')")
    st2 = pg.evaluate("""(() => { const v=document.querySelector('#trailer video');
        return {open: document.getElementById('trailer').open, paused: v.paused,
                locked: document.body.classList.contains('is-locked'),
                focus: document.activeElement && (document.activeElement.textContent||'').trim().slice(0,30) + '|' + document.activeElement.className} })()""")
    check("Escape closes trailer, pauses video, unlocks", vp, not st2["open"] and st2["paused"] and not st2["locked"], str(st2))
    return st2

def gallery_flow(pg, vp):
    pg.evaluate("document.getElementById('gallery').scrollIntoView({behavior:'instant'})")
    pg.wait_for_timeout(900)
    tile = pg.locator(".tile__btn").nth(1)
    tile.click()
    pg.wait_for_selector("#lightbox[open]")
    pg.wait_for_timeout(500)
    def state():
        return pg.evaluate("""(() => { const lb=document.getElementById('lightbox'); const im=lb.querySelector('img');
            return {open: lb.open, cap: lb.querySelector('[data-lightbox-caption]').textContent,
                    count: lb.querySelector('[data-lightbox-count]').textContent, w: im.naturalWidth, alt: im.alt} })()""")
    s = state()
    check("Tile opens lightbox at that scene", vp, s["open"] and s["count"] == "2 of 5" and s["cap"] == "The Ronin" and s["w"] > 0 and len(s["alt"]) > 10, str(s))
    pg.screenshot(path=f"{OUT}/{vp}-lightbox.png")
    pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(200)
    check("ArrowRight goes to next", vp, state()["count"] == "3 of 5")
    pg.locator("[data-lightbox-prev]").click(); pg.locator("[data-lightbox-prev]").click(); pg.locator("[data-lightbox-prev]").click()
    pg.wait_for_timeout(200)
    check("Prev button wraps 1 -> 5", vp, state()["count"] == "5 of 5", state()["count"])
    pg.locator("[data-lightbox-next]").click(); pg.wait_for_timeout(200)
    check("Next button wraps 5 -> 1", vp, state()["count"] == "1 of 5")
    # Smooth swap: after rapid presses the image settles on the last scene, fully visible, nothing left animating
    for _ in range(3): pg.keyboard.press("ArrowRight")
    pg.wait_for_function("() => { const im = document.querySelector('#lightbox img'); return im.getAnimations().length === 0 && im.getAttribute('src').includes('mist'); }", timeout=5000)
    sw = pg.evaluate("""(() => { const im=document.querySelector('#lightbox img'); const cs=getComputedStyle(im);
        return {src: im.getAttribute('src'), want: document.querySelectorAll('[data-gallery] .tile__btn img')[3].getAttribute('src'),
                op: cs.opacity, anims: im.getAnimations().length} })()""")
    check("Lightbox swap settles on the last scene, fully visible", vp, sw["src"] == sw["want"] and sw["op"] == "1" and sw["anims"] == 0, str(sw))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(500)
    fidx = pg.evaluate("document.activeElement.dataset.index")
    check("Escape closes lightbox, focus returns to tile", vp, not state()["open"] and fidx == "1", f"focus idx={fidx}")
    # backdrop click closes
    pg.locator(".tile__btn").nth(0).click(); pg.wait_for_selector("#lightbox[open]")
    pg.wait_for_timeout(700)  # let the enter animation finish
    pg.mouse.click(5, pg.viewport_size["height"] // 2 if vp != "mobile" else 120)
    pg.wait_for_timeout(500)
    check("Clicking empty backdrop closes lightbox", vp, not state()["open"])


def advancing(pg):
    """True if the hero loop's playback position moves. A fixed threshold fails when a short loop wraps."""
    t1 = pg.evaluate("document.querySelector('[data-hero-video]').currentTime")
    pg.wait_for_timeout(300)
    t2 = pg.evaluate("document.querySelector('[data-hero-video]').currentTime")
    return t2 != t1

def hero_state(pg):
    return pg.evaluate("""(() => { const v=document.querySelector('[data-hero-video]'); const b=document.querySelector('[data-hero-toggle]');
        return {src: v.currentSrc.split('/').pop(), paused: v.paused, t: v.currentTime, state: b.dataset.state, hidden: b.hidden,
                label: b.querySelector('.visually-hidden').textContent} })()""")

def hero_video_flow(pg, vp):
    s = hero_state(pg)
    adv = advancing(pg)
    check("Hero video autoplays (WebM)", vp, s["src"] == "hero-loop.webm" and not s["paused"] and adv and not s["hidden"], f"{s} advancing={adv}")
    pg.locator("[data-hero-toggle]").click(); pg.wait_for_timeout(300)
    s = hero_state(pg); t0 = s["t"]; pg.wait_for_timeout(600)
    check("Pause button pauses loop + relabels", vp, s["paused"] and s["state"] == "paused" and s["label"] == "Play background video" and abs(hero_state(pg)["t"] - t0) < 0.01, str(s))
    pg.evaluate("window.scrollTo({top: 1400, behavior: 'instant'})"); pg.wait_for_timeout(500)
    pg.evaluate("window.scrollTo({top: 0, behavior: 'instant'})"); pg.wait_for_timeout(500)
    check("User pause survives scrolling away and back", vp, hero_state(pg)["paused"])
    pg.locator("[data-hero-toggle]").click(); pg.wait_for_timeout(500)
    s = hero_state(pg)
    check("Play button resumes loop", vp, not s["paused"] and s["label"] == "Pause background video", str(s))
    pg.evaluate("window.scrollTo({top: 1400, behavior: 'instant'})"); pg.wait_for_timeout(600)
    check("Loop pauses when hero is off-screen", vp, hero_state(pg)["paused"])
    pg.evaluate("window.scrollTo({top: 0, behavior: 'instant'})"); pg.wait_for_timeout(600)
    check("Loop resumes when hero returns", vp, not hero_state(pg)["paused"])


def toggle_aligned(pg, vp):
    """The hero video toggle sits on the meta line's row and ends on the content column's right edge."""
    pg.wait_for_timeout(1800)  # let the hero intro's rise animations settle
    r = pg.evaluate("""(() => { const b=document.querySelector('[data-hero-toggle]').getBoundingClientRect();
        const m=document.querySelector('.hero__meta').getBoundingClientRect();
        const c=document.querySelector('.hero__content'); const cr=c.getBoundingClientRect();
        const edge = cr.right - parseFloat(getComputedStyle(c).paddingRight);
        return {dy: (b.top + b.height/2) - (m.top + m.height/2), dx: b.right - edge, w: b.width, h: b.height}; })()""")
    check("Video toggle centred on meta line, on content column edge, >= 44px", vp,
          abs(r["dy"]) < 1 and abs(r["dx"]) < 1 and r["w"] >= 44 and r["h"] >= 44, str(r))


def run_checks():
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)

        # ---------- Desktop ----------
        ctx, pg = new_page(b, 1440, 900)
        pg.screenshot(path=f"{OUT}/desktop-hero.png")
        check("No horizontal overflow", "desktop", no_overflow(pg))
        # skip link
        pg.keyboard.press("Tab")
        check("First Tab focuses skip link", "desktop", pg.evaluate("document.activeElement.className") == "skip-link")
        hero_video_flow(pg, "desktop")
        toggle_aligned(pg, "desktop")
        story_gap_js = "(() => { const n = document.querySelector('[data-nav]').getBoundingClientRect().bottom; const r = document.querySelector('.story__grid').getBoundingClientRect(); return {above: r.top - n, below: innerHeight - r.bottom, hash: location.hash}; })()"
        pg.locator(".hero__actions a[href='#story']").click()
        pg.wait_for_timeout(1400)
        g = pg.evaluate(story_gap_js)
        expect = max(64, (g["above"] + g["below"]) / 2)
        check("Hero 'Enter Kurogane' centers story content on desktop", "desktop", abs(g["above"] - expect) < 3 and g["hash"] == "#story", f"above={g['above']:.0f}px below={g['below']:.0f}px hash={g['hash']}")
        pg.evaluate("history.replaceState(null, '', location.pathname); window.scrollTo({top:0,behavior:'instant'})"); pg.wait_for_timeout(500)
        for sid in ["story", "features", "gallery", "community"]:
            pg.locator(f".nav__links a[href='#{sid}']").click()
            pg.wait_for_timeout(1400)
            top = pg.evaluate(f"document.getElementById('{sid}').querySelector('h2').getBoundingClientRect().top - document.querySelector('[data-nav]').getBoundingClientRect().bottom")
            cur = pg.evaluate(f"document.querySelector(\".nav__links a[href='#{sid}']\").getAttribute('aria-current')")
            solid = pg.evaluate("document.querySelector('[data-nav]').classList.contains('is-solid')")
            if sid == "story":
                # Story centers its content in the space under the nav (gap never below 64px)
                g = pg.evaluate(story_gap_js)
                expect = max(64, (g["above"] + g["below"]) / 2)
                near = abs(g["above"] - expect) < 3 and g["hash"] == "#story"
                check("Nav 'story' centers story content on desktop + marks current", "desktop", near and cur == "true" and solid, f"above={g['above']:.0f}px below={g['below']:.0f}px hash={g['hash']} current={cur}")
                continue
            near = abs(top - 64) < 3 or sid == "community"
            check(f"Nav '{sid}' scrolls to section + marks current", "desktop", near and cur == "true" and solid, f"gap under nav={top:.0f}px current={cur}")
        pg.evaluate("window.scrollTo({top:0,behavior:'instant'})"); pg.wait_for_timeout(500)
        trailer_flow(pg, "desktop", lambda: pg.locator(".hero__actions [data-trailer-open]").click())
        focus_cls = pg.evaluate("document.activeElement.className")
        check("Focus returns to hero trailer button", "desktop", "btn--primary" in focus_cls, focus_cls)
        # Hero loop yields to dialogs: paused while covered, resumes after, and a visitor's own pause sticks
        pg.wait_for_timeout(600)
        check("Hero loop resumes after trailer closes", "desktop", not hero_state(pg)["paused"])
        pg.locator(".hero__actions [data-trailer-open]").click(); pg.wait_for_selector("#trailer[open]"); pg.wait_for_timeout(400)
        check("Hero loop paused while trailer is open", "desktop", hero_state(pg)["paused"])
        pg.keyboard.press("Escape")
        wait_until(pg, "!document.getElementById('trailer').open && !document.body.classList.contains('is-locked')")
        pg.locator("[data-hero-toggle]").click(); pg.wait_for_timeout(300)
        pg.locator(".hero__actions [data-trailer-open]").click(); pg.wait_for_selector("#trailer[open]"); pg.wait_for_timeout(400)
        pg.keyboard.press("Escape")
        wait_until(pg, "!document.getElementById('trailer').open && !document.body.classList.contains('is-locked')")
        pg.wait_for_timeout(500)
        check("Visitor's pause survives opening and closing the trailer", "desktop", hero_state(pg)["paused"] and hero_state(pg)["label"] == "Play background video")
        pg.locator("[data-hero-toggle]").click(); pg.wait_for_timeout(300)
        gallery_flow(pg, "desktop")
        scroll_shots(pg, "desktop")
        pg.evaluate("document.querySelectorAll('.tile__btn')[0].focus()")
        pg.screenshot(path=f"{OUT}/desktop-tile-focus.png")
        check("All loaded images decoded", "desktop", images_ok(pg) == [], str(images_ok(pg)))
        check("Console clean", "desktop", pg.errors == [] and pg.failed == [], str(pg.errors + pg.failed))
        ctx.close()

        # ---------- Wide desktop: toggle follows the centred column, not the viewport ----------
        ctx, pg = new_page(b, 1920, 1080)
        toggle_aligned(pg, "wide")
        pg.screenshot(path=f"{OUT}/wide-hero.png")
        ctx.close()

        # ---------- Tablet ----------
        ctx, pg = new_page(b, 768, 1024, mobile=True)
        pg.screenshot(path=f"{OUT}/tablet-hero.png")
        check("No horizontal overflow", "tablet", no_overflow(pg))
        toggle_aligned(pg, "tablet")
        gallery_flow(pg, "tablet")
        scroll_shots(pg, "tablet")
        check("Console clean", "tablet", pg.errors == [] and pg.failed == [], str(pg.errors + pg.failed))
        ctx.close()

        # ---------- Mobile ----------
        ctx, pg = new_page(b, 390, 844, mobile=True)
        pg.screenshot(path=f"{OUT}/mobile-hero.png")
        check("No horizontal overflow", "mobile", no_overflow(pg))
        s0 = hero_state(pg)
        adv = advancing(pg)
        check("Hero video autoplays on phone", "mobile", not s0["paused"] and adv, f"{s0} advancing={adv}")
        toggle_aligned(pg, "mobile")
        tgl = pg.locator("[data-nav-toggle]")
        box = tgl.bounding_box()
        check("Menu toggle >= 44px target", "mobile", box["width"] >= 44 and box["height"] >= 44, str(box))
        tgl.tap(); pg.wait_for_timeout(450)
        st = pg.evaluate("({exp: document.querySelector('[data-nav-toggle]').getAttribute('aria-expanded'), vis: getComputedStyle(document.getElementById('site-menu')).visibility, label: document.querySelector('[data-nav-toggle-label]').textContent})")
        check("Toggle opens menu", "mobile", st["exp"] == "true" and st["vis"] == "visible" and st["label"] == "Close menu", str(st))
        pg.screenshot(path=f"{OUT}/mobile-menu.png")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(450)
        check("Escape closes menu, focus to toggle", "mobile", pg.evaluate("document.activeElement.hasAttribute('data-nav-toggle')") and pg.evaluate("getComputedStyle(document.getElementById('site-menu')).visibility") == "hidden")
        # The logo closes the open menu and returns to the top
        pg.evaluate("window.scrollTo({top: document.documentElement.scrollHeight * 0.3, behavior:'instant'})"); pg.wait_for_timeout(400)
        tgl.tap(); pg.wait_for_timeout(450)
        pg.locator(".nav__brand").tap(); pg.wait_for_timeout(1500)
        lg = pg.evaluate("({exp: document.querySelector('[data-nav-toggle]').getAttribute('aria-expanded'), vis: getComputedStyle(document.getElementById('site-menu')).visibility, locked: document.body.classList.contains('is-locked'), y: scrollY})")
        check("Logo closes menu and returns to top", "mobile", lg["exp"] == "false" and lg["vis"] == "hidden" and not lg["locked"] and lg["y"] < 5, str(lg))
        tgl.tap(); pg.wait_for_timeout(450)
        pg.locator(".nav__links a[href='#gallery']").tap(); pg.wait_for_timeout(1500)
        top = pg.evaluate("document.querySelector('#gallery h2').getBoundingClientRect().top - document.querySelector('[data-nav]').getBoundingClientRect().bottom")
        closed = pg.evaluate("document.querySelector('[data-nav-toggle]').getAttribute('aria-expanded')") == "false"
        check("Menu link closes menu and scrolls to Gallery", "mobile", closed and abs(top - 24) < 6, f"gap under nav={top:.0f}px")
        # Menu links land 24px under the nav on phones; Story keeps 64px.
        # Community is the page end, so the scroll bottoms out before it can pin.
        for sid, want in [("story", 64), ("features", 24)]:
            pg.evaluate("window.scrollTo({top:0,behavior:'instant'})"); pg.wait_for_timeout(300)
            tgl.tap(); pg.wait_for_timeout(450)
            pg.locator(f".nav__links a[href='#{sid}']").tap(); pg.wait_for_timeout(1500)
            gap = pg.evaluate(f"document.getElementById('{sid}').getBoundingClientRect().top + parseFloat(getComputedStyle(document.getElementById('{sid}')).paddingTop) - document.querySelector('[data-nav]').getBoundingClientRect().bottom")
            check(f"Menu '{sid}' lands {want}px under the nav", "mobile", abs(gap - want) < 6, f"gap under nav={gap:.0f}px")
        # Menu opened after scrolling (solid nav) still covers the whole viewport.
        # A backdrop-filter on .nav would make it the containing block for the
        # fixed menu panel and squash the panel into the 72px bar.
        pg.evaluate("window.scrollTo({top: document.documentElement.scrollHeight * 0.5, behavior:'instant'})"); pg.wait_for_timeout(400)
        tgl.tap(); pg.wait_for_timeout(450)
        rect = pg.evaluate("""(() => { const r = document.getElementById('site-menu').getBoundingClientRect();
            const a = document.querySelector('.nav__links a').getBoundingClientRect();
            return {solid: document.querySelector('[data-nav]').classList.contains('is-solid'),
                    top: r.top, h: r.height, vh: innerHeight, w: r.width, vw: innerWidth,
                    linkVisible: a.bottom > 0 && a.top < innerHeight && a.height > 0}; })()""")
        check("Menu opened mid-page covers viewport", "mobile",
              rect["solid"] and abs(rect["top"]) < 1 and rect["h"] >= rect["vh"] - 1 and rect["w"] >= rect["vw"] - 1 and rect["linkVisible"], str(rect))
        pg.screenshot(path=f"{OUT}/mobile-menu-scrolled.png")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(450)
        # Trailer from inside the mobile menu (audit blocking item)
        pg.evaluate("window.scrollTo({top:0,behavior:'instant'})"); pg.wait_for_timeout(400)
        tgl.tap(); pg.wait_for_timeout(450)
        st2 = trailer_flow(pg, "mobile", lambda: pg.locator(".nav__menu [data-trailer-open]").tap())
        check("Focus returns to menu toggle after trailer from menu", "mobile", pg.evaluate("document.activeElement.hasAttribute('data-nav-toggle')"), st2["focus"])
        gallery_flow(pg, "mobile")
        # swipe in lightbox
        pg.locator(".tile__btn").nth(0).tap(); pg.wait_for_selector("#lightbox[open]")
        pg.evaluate("""(() => { const lb=document.getElementById('lightbox');
            const t=(type,x)=>lb.dispatchEvent(new TouchEvent(type,{bubbles:true,touches: type==='touchend'?[]:[new Touch({identifier:1,target:lb,clientX:x,clientY:400})],changedTouches:[new Touch({identifier:1,target:lb,clientX:x,clientY:400})]}));
            t('touchstart',300); t('touchend',120); })()""")
        pg.wait_for_timeout(200)
        check("Swipe left advances lightbox", "mobile", pg.evaluate("document.querySelector('[data-lightbox-count]').textContent") == "2 of 5")
        pg.keyboard.press("Escape")
        scroll_shots(pg, "mobile")
        check("All loaded images decoded", "mobile", images_ok(pg) == [], str(images_ok(pg)))
        check("Console clean", "mobile", pg.errors == [] and pg.failed == [], str(pg.errors + pg.failed))
        ctx.close()

        # ---------- Small phone + reduced motion ----------
        ctx, pg = new_page(b, 360, 740, mobile=True, reduced=True)
        pg.screenshot(path=f"{OUT}/small-reduced-hero.png")
        check("No horizontal overflow at 360", "360-reduced", no_overflow(pg))
        hm = pg.evaluate("""(() => ({tag: getComputedStyle(document.querySelector('.hero__tagline')).display,
            top: document.querySelector('.hero__title').getBoundingClientRect().top, vh: innerHeight}))()""")
        check("Phone hero: tagline shown, copy leaves the top of the video clear", "360-reduced", hm["tag"] != "none" and hm["top"] > hm["vh"] * 0.4, str(hm))
        op = pg.evaluate("getComputedStyle(document.querySelector('.hero__tagline')).opacity")
        tile_op = pg.evaluate("getComputedStyle(document.querySelector('.tile')).opacity")
        check("Reduced motion: content visible without animation", "360-reduced", op == "1" and tile_op == "1", f"tagline={op} tile={tile_op}")
        pg.evaluate("window.scrollTo(0, 400)"); pg.wait_for_timeout(200)
        s0 = hero_state(pg)
        vids = pg.evaluate("performance.getEntriesByType('resource').filter(e=>/hero-loop/.test(e.name)).length")
        check("Reduced motion: loop paused on poster, no video download", "360-reduced", s0["paused"] and s0["t"] == 0 and vids == 0 and s0["label"] == "Play background video", f"{s0} requests={vids}")
        pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(200)
        pg.locator(".hero__actions [data-trailer-open]").tap(); pg.wait_for_selector("#trailer[open]")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(40)
        check("Reduced motion: trailer closes instantly", "360-reduced", not pg.evaluate("document.getElementById('trailer').open"))
        pg.evaluate("window.scrollTo(0, 400)"); pg.wait_for_timeout(200)
        check("Reduced motion: no hero parallax", "360-reduced", pg.evaluate("document.querySelector('[data-parallax]').style.transform") in ("", "none"))
        check("Console clean", "360-reduced", pg.errors == [] and pg.failed == [], str(pg.errors + pg.failed))
        ctx.close()

        # ---------- Preloader ----------
        # Counts up on real progress, lifts, and hands the page back
        ctx = b.new_context(viewport={"width": 1440, "height": 900})
        pg = ctx.new_page(); errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        cdp = ctx.new_cdp_session(pg); cdp.send("Network.enable")
        cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150, "downloadThroughput": 500_000, "uploadThroughput": 125_000})
        pg.goto(URL, wait_until="commit")
        # Wait for the script to take over (the stylesheet blocks rendering before then, so nothing is painted earlier)
        wait_until(pg, "document.body && document.body.classList.contains('is-preloading')", 5)
        st = pg.evaluate("""(() => { const p = document.querySelector('[data-preloader]'); const r = p.getBoundingClientRect();
            return {role: p.getAttribute('role'), label: p.getAttribute('aria-label'), covers: r.width >= innerWidth && r.height >= innerHeight,
                    inert: [...document.querySelectorAll('.skip-link, header, main, footer')].every(e => e.inert)} })()""")
        check("Preloader covers the page as a labelled progressbar; page behind is inert", "preloader", st["role"] == "progressbar" and st["label"] == "Loading Ronin Zero" and st["covers"] and st["inert"], str(st))
        values = set()
        end = time.time() + 8
        while time.time() < end and pg.evaluate("!!document.querySelector('[data-preloader]')"):
            v = pg.evaluate("(() => { const p = document.querySelector('[data-preloader]'); return p ? p.getAttribute('aria-valuenow') : null })()")
            if v is not None: values.add(int(v))
            time.sleep(0.05)
        after = pg.evaluate("""({ready: document.documentElement.classList.contains('is-ready'), gone: !document.querySelector('[data-preloader]'),
            inert: [...document.querySelectorAll('.skip-link, header, main, footer')].some(e => e.inert), locked: document.body.classList.contains('is-preloading')})""")
        check("Progress climbs through intermediate values to 100", "preloader", len([v for v in values if 0 < v < 100]) >= 2 and 100 in values, str(sorted(values)))
        check("Preloader lifts: removed, hero intro starts, page interactive again", "preloader", after["ready"] and after["gone"] and not after["inert"] and not after["locked"], str(after))
        pg.wait_for_timeout(1800)
        check("Hero title visible after intro", "preloader", pg.evaluate("getComputedStyle(document.querySelector('.hero__line > span')).transform") in ("none", "matrix(1, 0, 0, 1, 0, 0)"))
        check("Console clean", "preloader", errs == [], str(errs))
        ctx.close()

        # Hard cap: a hero video that never arrives must not hold the page
        ctx = b.new_context(viewport={"width": 1440, "height": 900})
        pg = ctx.new_page()
        pg.route("**/hero-loop.*", lambda route: None)  # never answered
        t0 = time.time(); pg.goto(URL, wait_until="domcontentloaded")
        ok = wait_until(pg, "document.documentElement.classList.contains('is-ready')", 9)
        took = time.time() - t0
        check("Preloader gives up after ~5s when the video never loads", "preloader", ok and 4.5 <= took <= 7, f"revealed after {took:.1f}s")
        ctx.close()

        # Without JavaScript: no loader, static hero
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, java_script_enabled=False)
        pg = ctx.new_page(); pg.goto(URL, wait_until="load"); pg.wait_for_timeout(300)
        pre = pg.locator("[data-preloader]").evaluate("e => getComputedStyle(e).display")
        tag_op = pg.locator(".hero__tagline").evaluate("e => getComputedStyle(e).opacity")
        vis = pg.locator(".hero__title").is_visible()
        check("No JavaScript: preloader hidden, hero static and visible", "no-js", pre == "none" and tag_op == "1" and vis, f"preloader display={pre} tagline opacity={tag_op} title visible={vis}")
        pg.screenshot(path=f"{OUT}/nojs-hero.png")
        ctx.close()

        # Reduced motion: loader skipped outright
        ctx = b.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
        pg = ctx.new_page(); pg.goto(URL, wait_until="domcontentloaded")
        ok = wait_until(pg, "document.documentElement.classList.contains('is-ready') && !document.querySelector('[data-preloader]')", 1.5)
        check("Reduced motion: no preloader, page shown at once", "preloader", ok)
        ctx.close()

        # Deep link keeps its scroll position through the preloader
        ctx = b.new_context(viewport={"width": 1440, "height": 900})
        pg = ctx.new_page(); pg.goto(URL + "#gallery", wait_until="load")
        wait_until(pg, "document.documentElement.classList.contains('is-ready') && !document.querySelector('[data-preloader]')", 7)
        pg.wait_for_timeout(600)
        gap = pg.evaluate("document.querySelector('#gallery h2').getBoundingClientRect().top - document.querySelector('[data-nav]').getBoundingClientRect().bottom")
        check("Direct link to #gallery lands on the gallery after the preloader", "preloader", abs(gap - 64) < 6, f"gap under nav={gap:.0f}px")
        ctx.close()

        # ---------- Wide ----------
        ctx, pg = new_page(b, 2560, 1440)
        pg.screenshot(path=f"{OUT}/wide-hero.png")
        check("No horizontal overflow at 2560", "2560", no_overflow(pg))
        ctx.close()
        b.close()


def build_site():
    """Run vercel.json's buildCommand, so the tests see exactly what Vercel deploys."""
    command = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))["buildCommand"]
    shell = shutil.which("sh")
    if not shell and shutil.which("git"):
        # Git for Windows puts only git.exe on PATH; its sh.exe sits in ../bin
        candidate = Path(shutil.which("git")).resolve().parent.parent / "bin" / "sh.exe"
        shell = str(candidate) if candidate.exists() else None
    if not shell:
        bash = shutil.which("bash")
        # Skip C:\Windows\System32\bash.exe: it is the WSL launcher, not a shell for this folder
        if bash and "system32" not in bash.lower():
            shell = bash
    if not shell:
        sys.exit("No POSIX shell found for vercel.json's buildCommand. On Windows, run this from Git Bash.")
    subprocess.run([shell, "-c", command], cwd=ROOT, check=True)


def port_open(port):
    with socket.socket() as s:
        s.settimeout(0.2)
        return s.connect_ex(("127.0.0.1", port)) == 0


def start_server(port):
    if port_open(port):
        sys.exit(f"Port {port} is already in use. Stop whatever is using it or pass --port.")
    node = shutil.which("node")
    if not node:
        sys.exit("Node.js is needed to serve the build (tests/serve.js).")
    server = subprocess.Popen([node, str(ROOT / "tests" / "serve.js"), str(ROOT / "dist"), str(port), str(ROOT / "vercel.json")],
                              stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    for _ in range(100):
        if port_open(port):
            return server
        time.sleep(0.05)
    server.kill()
    sys.exit("The test server did not start.")


def main():
    global URL, OUT
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--url", help="test this URL instead of building and serving locally")
    parser.add_argument("--port", type=int, default=4180, help="port for the local server (default 4180)")
    parser.add_argument("--out", default=str(ROOT / ".pipeline" / "screenshots"), help="screenshot folder")
    args = parser.parse_args()

    OUT = args.out
    os.makedirs(OUT, exist_ok=True)
    server = None
    if args.url:
        URL = args.url if args.url.endswith("/") else args.url + "/"
    else:
        build_site()
        server = start_server(args.port)
        URL = f"http://127.0.0.1:{args.port}/"
    try:
        run_checks()
    finally:
        if server:
            server.terminate()
            server.wait(timeout=5)

    fails = [r for r in results if not r[2]]
    print()
    print(f"{len(results) - len(fails)}/{len(results)} passed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
