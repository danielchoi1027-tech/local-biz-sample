#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""배포된 '밀도' 샘플 사이트 라이브 검수 — 390/768/1440 렌더, 가로 넘침·콘솔·404·폰트 확인."""
import json
from playwright.sync_api import sync_playwright

URL = "https://danielchoi1027-tech.github.io/local-biz-sample/"
OUT = "/workspace/work/sample-local-biz/checks"
SECTIONS = ["story", "menu", "space", "film", "reserve", "visit"]
report = {}

with sync_playwright() as p:
    br = p.chromium.launch()
    for name, w, h, dsf in [("mobile", 390, 844, 2), ("tablet", 768, 1024, 1), ("desktop", 1440, 900, 1)]:
        ctx = br.new_context(viewport={"width": w, "height": h}, device_scale_factor=dsf,
                             is_mobile=(name == "mobile"), has_touch=(name == "mobile"))
        pg = ctx.new_page()
        errs, bad = [], []
        pg.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        pg.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        resp = pg.goto(URL, wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(1500)
        info = pg.evaluate("""() => {
          const d = document.documentElement;
          const over = [...document.querySelectorAll('*')]
            .filter(el => el.getBoundingClientRect().right > window.innerWidth + 2)
            .slice(0, 10)
            .map(el => el.tagName + '.' + (el.className || '').toString().slice(0, 40)
                      + ' right=' + Math.round(el.getBoundingClientRect().right));
          const v = document.querySelector('video');
          return {
            status: document.status || 'ok',
            title: document.title,
            scrollWidth: d.scrollWidth, clientWidth: d.clientWidth,
            scrollHeight: d.scrollHeight,
            overflow: over,
            imgs: [...document.images].map(i => ({src: i.currentSrc.split('/').pop(), w: i.naturalWidth, h: i.naturalHeight})),
            fontsReady: document.fonts.status,
            bodyFont: getComputedStyle(document.body).fontFamily,
            videoReady: v ? v.readyState : null,
            heroH: Math.round(document.querySelector('.hero').getBoundingClientRect().height)
          };
        }""")
        info["http"] = resp.status if resp else None
        info["consoleErrors"] = errs
        info["badResponses"] = sorted(set(bad))
        report[name] = info

        pg.screenshot(path=f"{OUT}/live-{name}-fold.png")
        if name == "mobile":
            pg.click("#menuToggle")
            pg.wait_for_timeout(600)
            pg.screenshot(path=f"{OUT}/live-{name}-drawer.png")
            pg.click("#drawerClose")
            pg.wait_for_timeout(500)
        pg.screenshot(path=f"{OUT}/live-{name}-full.png", full_page=True)
        for sid in SECTIONS:
            el = pg.query_selector(f"#{sid}")
            if el:
                el.scroll_into_view_if_needed()
                pg.wait_for_timeout(700)
                pg.screenshot(path=f"{OUT}/live-{name}-{sid}.png")
        ctx.close()
    br.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
