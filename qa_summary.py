import json
from playwright.sync_api import sync_playwright
URL="https://danielchoi1027-tech.github.io/local-biz-sample/"
with sync_playwright() as p:
    br=p.chromium.launch()
    for name,w,h,dsf in [("mobile",390,844,2),("tablet",768,1024,1),("desktop",1440,900,1)]:
        ctx=br.new_context(viewport={"width":w,"height":h},device_scale_factor=dsf,is_mobile=(name=="mobile"),has_touch=(name=="mobile"))
        pg=ctx.new_page()
        pg.goto(URL,wait_until="networkidle",timeout=90000); pg.wait_for_timeout(1000)
        # scroll through page so lazy images load
        pg.evaluate("window.scrollTo(0, document.body.scrollHeight)"); pg.wait_for_timeout(1500)
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(500)
        info=pg.evaluate("""() => {
          const d=document.documentElement;
          const wide=[...document.querySelectorAll('*')].map(el=>{
            const r=el.getBoundingClientRect();
            return {t:el.tagName, c:(el.className||'').toString().slice(0,30), l:Math.round(r.left), r:Math.round(r.right), w:Math.round(r.width)};
          }).filter(o=>o.r>window.innerWidth+2 || o.l<-2).slice(0,12);
          return {sw:d.scrollWidth, cw:d.clientWidth, wide,
            imgs:[...document.images].map(i=>({s:i.currentSrc.split('/').pop(), w:i.naturalWidth})),
            h1: document.querySelector('h1').getBoundingClientRect().width};
        }""")
        print(name, json.dumps(info,ensure_ascii=False))
        ctx.close()
    br.close()
