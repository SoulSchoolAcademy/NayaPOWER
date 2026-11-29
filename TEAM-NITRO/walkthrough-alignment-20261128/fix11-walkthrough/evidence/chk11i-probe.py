"""FIX11 probe 3i — D13 definitive: Range-measure the last line of the Q26
example text node after scrolling the reveal card to its bottom.
"""
import asyncio, json
from playwright.async_api import async_playwright
BASE = "https://official-walkthrough-fix11.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix11-walkthrough/evidence"
Q26DEF = "Simply put, plug in your AI to NayaNET and have her operate it for you. How powerful is a computer not connected to the internet? How powerful is an AI not connected to AI net? Naya IS the AI net. She is designed to give you 10-star service, and a collective intelligence network you're part of \u00e2\u0080\u0094 everybody can be part of it for free. The mother brain is free, but if you want to plug in your AI there's a monthly charge, with the nine-day free trial."
async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"}, args=["--no-sandbox", "--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.goto(BASE + "?walk=1&name=D%20Nine&alias=fix11d9", wait_until="commit", timeout=300000)
        await pg.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
        await pg.evaluate("""(def) => {
          const phone = document.querySelector('#bdSingle .bd-phone');
          window.bdPhone.reveal(phone, 'Naya is the AI net.', '', def, 'Tap the ball to go in and enter.', 'nayanet2');
        }""", Q26DEF)
        await pg.wait_for_timeout(1500)
        m = await pg.evaluate("""() => {
          const phone = document.querySelector('#bdSingle .bd-phone');
          const card = phone.querySelector('.bd-reveal-card');
          const ex = phone.querySelector('.bd-reveal-ex');
          card.scrollTop = card.scrollHeight;
          const cr = card.getBoundingClientRect();
          const textNode = Array.from(ex.childNodes).find(n => n.nodeType === 3 && n.textContent.trim().length > 0);
          const range = document.createRange();
          const full = textNode.textContent;
          const needle = 'with the nine-day free trial.';
          const start = full.indexOf(needle);
          range.setStart(textNode, start);
          range.setEnd(textNode, full.length);
          const rects = Array.from(range.getClientRects()).map(b => ({x: b.x, y: b.y, w: b.width, h: b.height, top: b.top, bottom: b.bottom}));
          const last = rects[rects.length - 1];
          const cs = getComputedStyle(card);
          return {cardBottom: cr.bottom, cardTop: cr.top, cardPaddingBottom: cs.paddingBottom,
                  scrollH: card.scrollHeight, clientH: card.clientHeight, scrollTop: card.scrollTop,
                  lastLineRect: last, nLineRects: rects.length,
                  fullyVisible: last ? (last.bottom <= cr.bottom + 1 && last.top >= cr.top - 1) : null,
                  clippedBy: last ? (last.bottom > cr.bottom ? (last.bottom - cr.bottom) : 0) : null,
                  tail: full.slice(-60)};
        }""")
        print(json.dumps({"ev": "I_reveal_last_line", **m}))
        await pg.screenshot(path=f"{OUT}/chk11i-reveal-q26-bottom-390.png")
        await browser.close()
        print("PROBE3i DONE")
asyncio.run(main())
