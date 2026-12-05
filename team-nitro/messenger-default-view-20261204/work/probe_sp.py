import asyncio, threading, http.server, functools
from playwright.async_api import async_playwright
WORK="/home/hatch/workspace/team-nitro/messenger-default-view-20261204/work"
OUT="/home/hatch/workspace/team-nitro/messenger-default-view-20261204/proof"
PORT=8933
def serve():
    h=functools.partial(http.server.SimpleHTTPRequestHandler, directory=WORK)
    http.server.ThreadingHTTPServer(("127.0.0.1",PORT),h).serve_forever()
threading.Thread(target=serve,daemon=True).start()
URL=f"http://127.0.0.1:{PORT}/proof-module.html"
IMG=WORK+"/proof-v5-balls.png"  # 800x400, ratio 2.0
R=[]
def rec(name, ok, detail=""):
    R.append((name,bool(ok)))
    print(("PASS " if ok else "FAIL ")+name+" :: "+str(detail)[:240])

async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(args=["--no-sandbox"])
        # ================= PHONE 390 =================
        ctx=await b.new_context(viewport={"width":390,"height":844}, has_touch=True, is_mobile=True)
        p=await ctx.new_page(); errs=[]
        p.on("pageerror", lambda e: errs.append(str(e)[:160]))
        await p.goto(URL, wait_until="networkidle"); await p.wait_for_timeout(1200)

        boot=await p.evaluate("""() => ({ blocks: document.querySelectorAll('#blocks .lc-block').length,
          tabs: [...document.querySelectorAll('.lc-tab')].map(t=>({label:t.textContent.trim(), h:Math.round(t.getBoundingClientRect().height), orb:!!t.querySelector('.orb')})),
          panelOn: document.querySelectorAll('.lc-panel.on').length, railOn: document.getElementById('rail').classList.contains('on'),
          badge: document.getElementById('rail-badge').textContent, badgeHidden: document.getElementById('rail-badge').hidden,
          superAdmin: document.body.textContent.includes('SUPER ADMIN') })""")
        rec("boot: ONE block at open", boot["blocks"]==1, boot)
        rec("boot: top tabs present (Active Contacts/Smart Lists/Compose, icon+label, one size 48)", len(boot["tabs"])==3 and all(t["h"]==boot["tabs"][0]["h"] and t["h"]>=48 and t["orb"] for t in boot["tabs"]) and "Active Contacts" in boot["tabs"][0]["label"] and "Smart Lists" in boot["tabs"][1]["label"] and "Compose" in boot["tabs"][2]["label"], boot["tabs"])
        fit=await p.evaluate("""() => { const row=document.querySelector('.lc-tabs');
          const items=[...row.querySelectorAll('.lc-tab')].map(t=>{ const r=t.getBoundingClientRect(); return { r: Math.round(r.right), clipped: t.scrollWidth>t.clientWidth+1 }; });
          return { sw: row.scrollWidth, cw: row.clientWidth, items }; }""")
        rec("all three tabs FIT the phone screen (row not overflowing, no label clipped, Compose on-screen)", fit["sw"]<=fit["cw"]+1 and all(i["r"]<=390 and not i["clipped"] for i in fit["items"]), fit)
        rec("boot: showpiece at rest (no panel, rail closed)", boot["panelOn"]==0 and not boot["railOn"], boot)
        rec("boot: unread badge on rail button = 1", boot["badge"]=="1" and not boot["badgeHidden"], boot)
        rec("SUPER ADMIN nowhere in the module (invisible to non-admins by absence)", not boot["superAdmin"], "")
        ini=await p.evaluate("""() => { function meas(el){ const o=el.getBoundingClientRect(); const l=el.querySelector('.n-letter'); const r=l.getBoundingClientRect();
            return { ratio: +(parseFloat(getComputedStyle(l).fontSize)/o.width).toFixed(2), dx: +((r.x+r.width/2)-(o.x+o.width/2)).toFixed(1) }; }
          return { who: meas(document.querySelector('.lc-top .who .orb')), dayline: meas(document.querySelector('.lc-dayline .orb')),
            conv: meas(document.querySelector('#conv .lc-row .orb')), composer: meas(document.querySelector('.lc-comp-main .orb')) }; }""")
        rec("INITIALS: the letter construction is .80 of the orb, centred, on every person ball", all(abs(v["ratio"]-0.8)<=0.03 and abs(v["dx"])<=2.5 for v in ini.values()), ini)

        d=await p.evaluate("""() => { const pl=document.querySelector('.lc-stamp-plaque'); const r=pl.getBoundingClientRect();
          const clock=document.getElementById('lc-clock').getBoundingClientRect();
          return {plaqueRight:Math.round(r.right), plaqueScroll:pl.scrollWidth, plaqueClient:pl.clientWidth, clockRight:Math.round(clock.right)}; }""")
        rec("D1 day line fits 390, nothing clipped", d["plaqueRight"]<=390 and d["plaqueScroll"]<=d["plaqueClient"]+1 and d["clockRight"]<=390, d)

        ph=await p.evaluate("""() => { const ta=document.querySelector('#blocks textarea'); const si=document.getElementById('addr-in');
          return {block:getComputedStyle(ta,'::placeholder').color, combo:getComputedStyle(si,'::placeholder').color}; }""")
        rec("D3 placeholders pure white (block + combo)", ph["block"]=="rgb(255, 255, 255)" and ph["combo"]=="rgb(255, 255, 255)", ph)

        u=await p.evaluate("""() => { const e=document.getElementById('btn-emoji').getBoundingClientRect(); const m=document.getElementById('btn-media').getBoundingClientRect();
          const ta=document.querySelector('#blocks textarea').getBoundingClientRect();
          return {emojiCx:Math.round(e.x+e.width/2), mediaCx:Math.round(m.x+m.width/2), emojiY:Math.round(e.y), taBottom:Math.round(ta.bottom)}; }""")
        rec("corners: emoji LEFT, image RIGHT, both under the box", u["emojiCx"]<u["mediaCx"] and u["emojiY"]>=u["taBottom"]-4, u)

        flat=await p.evaluate("""() => { const comp=document.getElementById('composer');
          const pills=comp.querySelectorAll('.lc-pill').length, chips=comp.querySelectorAll('.lc-chip').length;
          const orbs={}; ['btn-plus','btn-mic','btn-later','btn-send','btn-emoji','btn-media'].forEach(id=>{ const el=document.getElementById(id); orbs[id]=!!(el&&el.querySelector('.orb')); });
          const mp=document.getElementById('mp-toggle'); return {pills, chips, orbs, mpBoard: mp.classList.contains('lc-mp-row')}; }""")
        rec("NO FLAT BUTTONS in composer (0 pills, 0 chips; every control an orb ball; Mail+Post a board row)", flat["pills"]==0 and flat["chips"]==0 and all(flat["orbs"].values()) and flat["mpBoard"], flat)

        # blocks: add underneath, in order, DM read-back matches
        tas=p.locator("#blocks textarea")
        await tas.nth(0).fill("BLOCK ONE")
        await p.click("#btn-plus"); await p.wait_for_timeout(250)
        ys=await p.evaluate("""() => [...document.querySelectorAll('#blocks .lc-block')].map(b=>Math.round(b.getBoundingClientRect().y))""")
        rec("add a block: second block lands UNDERNEATH the first", len(ys)==2 and ys[1]>ys[0], ys)
        await tas.nth(1).fill("BLOCK TWO")
        await p.click("#btn-send"); await p.wait_for_timeout(400)
        order=await p.evaluate("""() => { const rows=[...document.querySelectorAll('#conv .lc-row.mine')]; const last=rows[rows.length-1];
          return [...last.querySelectorAll('.elevated-card p')].map(x=>x.textContent); }""")
        rec("DM send: read-back order matches writing order", order==["BLOCK ONE","BLOCK TWO"], order)
        await p.wait_for_timeout(1900)  # Naya's reply

        # mode faces
        await p.click(".lc-mode[data-mode='mail']"); await p.wait_for_timeout(250)
        mf=await p.evaluate("""() => ({ banner: document.getElementById('modebanner').textContent, destMail: document.getElementById('dest-mail').classList.contains('on'), combo: !!document.getElementById('addr-in') })""")
        rec("Mail face: banner names the recipient, combo present", "Mail — to Wrena" in mf["banner"] and mf["destMail"] and mf["combo"], mf)
        await p.click(".lc-mode[data-mode='post']"); await p.wait_for_timeout(250)
        pf=await p.evaluate("""() => ({ banner: document.getElementById('modebanner').textContent, destPost: document.getElementById('dest-post').classList.contains('on') })""")
        rec("Post face: banner says the feed is picked at send time", "you pick the feed when you send" in pf["banner"] and pf["destPost"], pf)
        await p.click(".lc-mode[data-mode='note']"); await p.wait_for_timeout(250)
        nf=await p.evaluate("""() => ({ banner: document.getElementById('modebanner').textContent, destNote: document.getElementById('dest-note').classList.contains('on') })""")
        rec("Note face: banner names the Smart Vault", "Smart Vault" in nf["banner"] and nf["destNote"], nf)
        await p.click(".lc-mode[data-mode='mail']"); await p.wait_for_timeout(250)

        # combo: pick from the dropdown
        await p.click("#addr-in"); await p.wait_for_timeout(300)
        await p.fill("#addr-in","Ter"); await p.wait_for_timeout(300)
        rows=await p.evaluate("""() => [...document.querySelectorAll('#addr-list .lc-person .pn')].map(x=>x.textContent)""")
        rec("combo: typing filters the dropdown list", rows==["Terra"], rows)
        await p.locator("#addr-list .lc-person").first.click(); await p.wait_for_timeout(250)
        cb=await p.evaluate("""() => ({ v: document.getElementById('addr-in').value, banner: document.getElementById('modebanner').textContent })""")
        rec("combo: picking a row sets the recipient", cb["v"]=="Terra" and "Mail — to Terra" in cb["banner"], cb)
        # combo: type a name that is not in the list
        await p.fill("#addr-in","Marcus"); await p.wait_for_timeout(300)
        cb2=await p.evaluate("""() => document.getElementById('modebanner').textContent""")
        rec("combo: a typed name (not in the list) becomes the recipient", "Mail — to Marcus" in cb2, cb2)

        # mail send -> sheet -> Business -> Sent, filed right, no rating in mail
        mtas=p.locator("#blocks textarea"); await mtas.nth(0).fill("MAIL BODY UNIQUE")
        await p.screenshot(path=OUT+"/sp-composer-mail-390.png")
        await p.click("#btn-send"); await p.wait_for_timeout(400)
        sheet=await p.evaluate("""() => ({ on: document.getElementById('panel-dest').classList.contains('on'), title: document.getElementById('dest-title').textContent })""")
        rec("mail send: the destination sheet pops at send time", sheet["on"] and sheet["title"]=="File this mail where?", sheet)
        await p.screenshot(path=OUT+"/sp-sheet-mail-390.png")
        await p.locator('#panel-dest [data-dest="Business"]').click(); await p.wait_for_timeout(500)
        sent=await p.evaluate("""() => ({ face: document.getElementById('face-mail').classList.contains('on'),
          head: document.querySelector('#mail-list .lc-readback h3')?.textContent||'', body: document.querySelector('#mail-list')?.textContent||'',
          rating: document.getElementById('face-mail').textContent.includes('Rate the Intelligence'),
          spAct: document.querySelectorAll('#face-mail [data-sp-act]').length })""")
        rec("mail lands in Sent, filed Business, to Marcus", sent["face"] and "To Marcus" in sent["head"] and "Business mail" in sent["head"] and "MAIL BODY UNIQUE" in sent["body"], sent)
        rec("mail carries NO rating and NO sharing row", not sent["rating"] and sent["spAct"]==0, sent)
        # the same top bar lives in Smart Mail too — and its tab opens the panel from here
        tabsm=await p.evaluate("""() => { const t=document.querySelector('.lc-tabs'); const r=t.getBoundingClientRect();
          return { visible: r.height>0, hs: [...t.querySelectorAll('.lc-tab')].map(x=>Math.round(x.getBoundingClientRect().height)) }; }""")
        rec("top tabs present and identical inside Smart Mail", tabsm["visible"] and len(set(tabsm["hs"]))==1 and tabsm["hs"][0]>=48, tabsm)
        await p.click("#tab-contacts"); await p.wait_for_timeout(450)
        tmo=await p.evaluate("""() => document.getElementById('panel-contacts').classList.contains('on')""")
        rec("from Smart Mail, Active Contacts opens the panel at the side", tmo, "")
        await p.locator("#panel-contacts [data-close]").click(); await p.wait_for_timeout(300)

        # the rail on mobile: drawer, six categories, inbox, mark read
        await p.click("#btn-rail"); await p.wait_for_timeout(450)
        rail=await p.evaluate("""() => ({ on: document.getElementById('rail').classList.contains('on'),
          cats: [...document.querySelectorAll('.lc-railrow .pn')].map(x=>x.textContent),
          unreadTiles: document.getElementById('railn-unread').textContent })""")
        rec("rail opens on the button; six categories in order", rail["on"] and rail["cats"]==["Inbox","Unread","Sent","Scheduled","Smart Posts","Drafts"], rail)
        rec("rail: Unread count tile shows 1", rail["unreadTiles"]=="1", rail)
        await p.screenshot(path=OUT+"/sp-rail-390.png")
        await p.locator('.lc-railrow[data-cat="inbox"]').click(); await p.wait_for_timeout(400)
        inbox=await p.evaluate("""() => ({ railOn: document.getElementById('rail').classList.contains('on'),
          cards: [...document.querySelectorAll('#mail-list .lc-inbox')].map(c=>({h:c.querySelector('h3').textContent, unread:c.classList.contains('unread')})) })""")
        rec("Inbox: rail closes, received mail listed, Wrena unread", not inbox["railOn"] and len(inbox["cards"])==2 and any(c["unread"] and "Wrena" in c["h"] for c in inbox["cards"]), inbox)
        await p.locator("#mail-list .lc-inbox.unread").click(); await p.wait_for_timeout(400)
        rd=await p.evaluate("""() => ({ unreadLeft: document.querySelectorAll('#mail-list .lc-inbox.unread').length, badgeHidden: document.getElementById('rail-badge').hidden })""")
        rec("tap an unread mail: marked read, badge clears", rd["unreadLeft"]==0 and rd["badgeHidden"], rd)

        # ===== THE SMART POST =====
        await p.click(".lc-mode[data-mode='post']"); await p.wait_for_timeout(250)
        await p.click("#mp-toggle"); await p.wait_for_timeout(250)
        await p.click("#mp-in"); await p.wait_for_timeout(250)
        await p.locator("#mp-list .lc-person", has_text="Wrena").first.click(); await p.wait_for_timeout(200)
        await p.set_input_files("#lc-file", IMG); await p.wait_for_timeout(600)
        crown=await p.evaluate("""() => { const im=document.getElementById('crown-img'); const r=im.getBoundingClientRect();
          return { on: document.getElementById('crown').classList.contains('on'), nat: im.naturalWidth+'x'+im.naturalHeight, ratio: +(r.height/r.width).toFixed(2) }; }""")
        rec("real file picker: the chosen image sits at its own shape (2:1)", crown["on"] and crown["nat"]=="800x400" and abs(crown["ratio"]-0.5)<0.06, crown)
        ptas=p.locator("#blocks textarea")
        await ptas.nth(0).fill("The nutshell line")
        for txt in ["For the child in everyone","For grandma, plain and warm","What it means ❤️"]:
            await p.click("#btn-plus"); await p.wait_for_timeout(150)
            await ptas.nth(await ptas.count()-1).fill(txt)
        await p.screenshot(path=OUT+"/sp-composer-post-390.png")
        await p.click("#btn-send"); await p.wait_for_timeout(400)
        sheet2=await p.evaluate("""() => document.getElementById('dest-title').textContent""")
        rec("post send: sheet asks where it lands", sheet2=="Post it where?", sheet2)
        await p.click("#dest-world"); await p.wait_for_timeout(300)
        await p.locator('#panel-dest [data-world="Naya Academy"]').click(); await p.wait_for_timeout(600)
        sp=await p.evaluate("""() => { const a=document.querySelector('#post-list article.lc-sp'); if(!a) return {found:false};
          const secs=[...a.querySelectorAll('.lc-sp-sec')].map(s=>({label:s.querySelector('h4').textContent.trim(), jc:(s.querySelector('.jewel').getAttribute('style')||''), body:s.querySelector('p').textContent}));
          const img=a.querySelector('.lc-sp-imgcard img'); const ir=img?img.getBoundingClientRect():null;
          return { found:true, faceOn: document.getElementById('face-post').classList.contains('on'),
            feedline: a.querySelector('.lc-sp-feedline').textContent, secs,
            imgRatio: ir? +(ir.height/ir.width).toFixed(2) : null,
            jewelInPost: !!a.querySelector('.lc-jewel'),
            rate: a.textContent.includes('Rate the Intelligence'), stars: a.querySelectorAll('.lc-sp-star').length,
            acts: [...a.querySelectorAll('.lc-sp-social [data-sp-act]')].map(x=>x.getAttribute('data-sp-act')) }; }""")
        rec("Smart Post landed on the feed face (auto-shown)", sp["found"] and sp["faceOn"], sp)
        vis=await p.evaluate("""() => { const a=document.querySelector('#post-list article.lc-sp'); const sc=document.getElementById('scroll').getBoundingClientRect();
          const h=a.querySelector('.gboard-head').getBoundingClientRect(); const img=a.querySelector('.lc-sp-imgcard'); const nut=a.querySelector('.lc-sp-nut').getBoundingClientRect();
          const bodyStart = img? img.getBoundingClientRect().top : nut.top;
          return { scrollH: Math.round(sc.height), headIn: h.top>=sc.top-2 && h.top<sc.bottom, bodyIn: bodyStart<sc.bottom }; }""")
        rec("the landed post is IN the visible window (head + body start showing, no postage-stamp face)", vis["scrollH"]>=170 and vis["headIn"] and vis["bodyIn"], vis)
        rec("feedline: Smart Post · World: Naya Academy feed", "Smart Post" in sp["feedline"] and "World: Naya Academy" in sp["feedline"], sp["feedline"])
        labels=[s["label"] for s in sp["secs"]]; bodies=[s["body"] for s in sp["secs"]]
        rec("anatomy sections in the standing order", labels==["In a Nutshell","Child Note","Grandma Note","What It Means"], labels)
        rec("blocks distributed in writing order", bodies[0].startswith("The nutshell line") and bodies[1].startswith("For the child") and bodies[2].startswith("For grandma") and bodies[3].startswith("What it means"), bodies)
        jcs=[s["jc"] for s in sp["secs"]]
        rec("section colours flow purple>blue>green>gold", all(h in j for h,j in zip(["#7d00e6","#0f52ba","#07925f","#d4a017"], jcs)), jcs)
        rec("post image at its own shape + jewel emoji rendered as artwork", sp["imgRatio"] is not None and abs(sp["imgRatio"]-0.5)<0.06 and sp["jewelInPost"], sp)
        rec("rating + Love/Like/Comment/Share present on the post", sp["rate"] and sp["stars"]==5 and sp["acts"]==["love","like","comment","share"], sp)
        await p.screenshot(path=OUT+"/sp-landed-390.png")

        # rate it, love it, comment — then prove persistence
        await p.locator("article.lc-sp .lc-sp-star").nth(3).click(); await p.wait_for_timeout(400)
        rt=await p.evaluate("""() => document.querySelectorAll('article.lc-sp .lc-sp-star.on').length""")
        rec("Rate the Intelligence: 4 stars lit", rt==4, rt)
        await p.locator("article.lc-sp [data-sp-act='love']").click(); await p.wait_for_timeout(400)
        lv=await p.evaluate("""() => { const b=document.querySelector("article.lc-sp [data-sp-act='love']"); return {pressed:b.getAttribute('aria-pressed'), tiles:b.querySelector('.lc-tile')?.textContent}; }""")
        rec("Love toggles on, count tile = 1", lv["pressed"]=="true" and lv["tiles"]=="1", lv)
        await p.locator("article.lc-sp [data-sp-act='comment']").click(); await p.wait_for_timeout(300)
        ctas=p.locator("article.lc-sp .lc-sp-cbox textarea"); await ctas.fill("First comment, on the record.")
        await p.locator("article.lc-sp [data-sp-act='postcomment']").click(); await p.wait_for_timeout(400)
        cm=await p.evaluate("""() => ({ comments: [...document.querySelectorAll('article.lc-sp .lc-sp-comment')].map(c=>c.textContent), tile: document.querySelector("article.lc-sp [data-sp-act='comment'] .lc-tile")?.textContent })""")
        rec("Comment lands under the post, count tile = 1", len(cm["comments"])==1 and "First comment" in cm["comments"][0] and cm["tile"]=="1", cm)
        await p.reload(wait_until="networkidle"); await p.wait_for_timeout(900)
        await p.click(".lc-mode[data-mode='post']"); await p.wait_for_timeout(300)
        per=await p.evaluate("""() => ({ stars: document.querySelectorAll('article.lc-sp .lc-sp-star.on').length, comments: document.querySelectorAll('article.lc-sp .lc-sp-comment').length })""")
        rec("the post, its rating and its comment persist (Vault-side store)", per["stars"]==4 and per["comments"]==1, per)

        # Mail+Post ping: link only, never the post
        await p.click(".lc-mode[data-mode='dm']"); await p.wait_for_timeout(300)
        ping=await p.evaluate("""() => { const boards=[...document.querySelectorAll('#conv .lc-msg')];
          const hit=boards.map(b=>b.textContent).filter(t=>t.includes('mailed Wrena the link'));
          const chip=document.querySelector('#conv .lc-sp-linkchip');
          return { found: hit.length, chip: !!chip, leaks: hit.length? ['The nutshell line','For the child','For grandma','What it means'].filter(x=>hit[0].includes(x)) : ['n/a'] }; }""")
        rec("Mail+Post ping sits in the conversation, link chip present", ping["found"]==1 and ping["chip"], ping)
        rec("the ping carries the LINK ONLY — none of the post's words", ping["leaks"]==[], ping)
        await p.locator("#conv .lc-sp-linkchip").click(); await p.wait_for_timeout(600)
        jump=await p.evaluate("""() => ({ faceOn: document.getElementById('face-post').classList.contains('on'), flash: document.querySelector('article.lc-sp')?.classList.contains('lc-sp-flash') })""")
        rec("tap the link: lands on the post, post flashes", jump["faceOn"] and jump["flash"], jump)
        # Share -> a link ping too
        await p.locator("article.lc-sp [data-sp-act='share']").click(); await p.wait_for_timeout(400)
        await p.click(".lc-mode[data-mode='dm']"); await p.wait_for_timeout(300)
        sh=await p.evaluate("""() => [...document.querySelectorAll('#conv .lc-msg')].filter(b=>b.textContent.includes('shared a post')).length""")
        rec("Share drops the post's link into the conversation", sh==1, sh)

        # Later -> Scheduled -> Send now
        await p.click(".lc-mode[data-mode='mail']"); await p.wait_for_timeout(250)
        ltas=p.locator("#blocks textarea"); await ltas.nth(0).fill("LATER MAIL")
        await p.click("#btn-later"); await p.wait_for_timeout(500)
        sched=await p.evaluate("""() => ({ view: document.querySelector('#mail-list')?.textContent||'', pressed: document.querySelector('.lc-railrow[data-cat="scheduled"]')?.getAttribute('aria-pressed') })""")
        rec("Later: the stack waits in Scheduled", "LATER MAIL" in sched["view"] and "scheduled" in sched["view"].lower(), sched)
        await p.locator("[data-sendnow]").first.click(); await p.wait_for_timeout(400)
        await p.locator('#panel-dest [data-dest="Personal"]').click(); await p.wait_for_timeout(500)
        sent2=await p.evaluate("""() => document.querySelector('#mail-list')?.textContent||''""")
        rec("Send now: scheduled mail lands in Sent (Personal)", "LATER MAIL" in sent2 and "Personal mail" in sent2, sent2[:140])

        # Drafts mirror the composer
        await p.click(".lc-mode[data-mode='dm']"); await p.wait_for_timeout(250)
        dtas=p.locator("#blocks textarea"); await dtas.nth(0).fill("DRAFT TEXT")
        await p.wait_for_timeout(300)
        await p.click("#btn-rail"); await p.wait_for_timeout(400)
        dn=await p.evaluate("""() => document.getElementById('railn-drafts').textContent""")
        await p.locator('.lc-railrow[data-cat="drafts"]').click(); await p.wait_for_timeout(400)
        dv=await p.evaluate("""() => document.querySelector('#mail-list')?.textContent||''""")
        rec("Drafts: the unsent composer text is the draft", dn=="1" and "DRAFT TEXT" in dv, {"n":dn})
        await p.locator("[data-gowrite]").click(); await p.wait_for_timeout(300)
        foc=await p.evaluate("""() => document.activeElement && document.activeElement.tagName==='TEXTAREA' && document.activeElement.closest('#blocks')!==null""")
        rec("Back to writing returns focus to the composer", foc, "")

        # no 617 time tiles on boards
        n617=await p.evaluate("""() => ({ mt: document.querySelectorAll('.lc-msgtime').length,
          timed: [...document.querySelectorAll('#conv .lc-msg .elevated-card p')].filter(x=>/\\d{1,2}:\\d{2}/.test(x.textContent)).length })""")
        rec("no per-message time tiles on boards (617 stays dead)", n617["mt"]==0 and n617["timed"]==0, n617)

        # D2: Worlds never clips mid-word (lists panel chips + sheet rows)
        await p.click("#tab-lists"); await p.wait_for_timeout(400)
        d2=await p.evaluate("""() => { const w=[...document.querySelectorAll('#list-cats .lc-chip')].find(c=>c.textContent==='Worlds');
          return { sw: w.scrollWidth, cw: w.clientWidth, txt: w.textContent }; }""")
        rec("D2 'Worlds' chip whole, never clipped mid-word", d2["sw"]<=d2["cw"]+1, d2)
        await p.screenshot(path=OUT+"/sp-lists-390.png")
        await p.locator("#panel-lists [data-close]").click(); await p.wait_for_timeout(300)

        # D4 dictation: wired, click-safe (voice itself not provable headless)
        mic=await p.evaluate("""() => { const b=document.getElementById('btn-mic'); return { exists: !!b, label: b?.getAttribute('aria-label')||'' }; }""")
        await p.click("#btn-mic"); await p.wait_for_timeout(400)
        rec("D4 dictation button wired + click-safe (voice proof needs a real device)", mic["exists"] and "Dictate" in mic["label"] and len(errs)==0, mic)

        # contacts: Like Minds cards; tap a person -> their chat in the centre
        await p.click("#tab-contacts"); await p.wait_for_timeout(500)
        cards=await p.evaluate("""() => { const cs=[...document.querySelectorAll('#contacts-list .lc-pcard')];
          const panel=document.getElementById('panel-contacts'); const pr=panel.getBoundingClientRect();
          return { n: cs.length, balls: cs.map(c=>c.querySelectorAll('[data-card-act]').length), match: cs.map(c=>c.querySelector('.lc-pcard-match')?.textContent||''),
            aliases: cs.map(c=>c.querySelector('.alias')?.textContent||''), connect: cs.map(c=>!!c.querySelector('[data-connect]')),
            panelRight: Math.round(pr.right), panelW: Math.round(pr.width) }; }""")
        rec("Active Contacts: the REAL Like Minds cards (big initial ball, name centred, % tiles, four balls)", cards["n"]==5 and all(x==4 for x in cards["balls"]) and all('%' in m for m in cards["match"]) and cards["aliases"]==["Naya","Wrena","Terra","Ruth","Emesa"], cards)
        rec("CONNECT rides the card only where not connected (Emesa)", cards["connect"]==[False,False,False,False,True], cards["connect"])
        rec("mobile panel slides in from the side (drawer, not a takeover)", cards["panelRight"]==390 and cards["panelW"]<=400, cards)
        await p.screenshot(path=OUT+"/sp-contacts-390.png")
        await p.locator('#contacts-list .lc-pcard[data-chat="wrena"]').click(); await p.wait_for_timeout(500)
        chat=await p.evaluate("""() => ({ nm: document.querySelector('.lc-top .nm').textContent, panelOn: document.querySelectorAll('.lc-panel.on').length,
          heads: [...document.querySelectorAll('#conv .lc-msg .gboard-head h3')].map(x=>x.textContent) })""")
        rec("tap a person -> their conversation opens in the centre chat", chat["nm"]=="Wrena" and chat["panelOn"]==0 and "Wrena" in chat["heads"], chat)
        ctas2=p.locator("#blocks textarea"); await ctas2.nth(0).fill("Hi Wrena")
        await p.click("#btn-send"); await p.wait_for_timeout(2100)
        rep2=await p.evaluate("""() => [...document.querySelectorAll('#conv .lc-msg .gboard-head h3')].map(x=>x.textContent)""")
        rec("the reply comes from the person you are talking to", rep2 and rep2[-1]=="Wrena", rep2)
        await p.screenshot(path=OUT+"/sp-chat-wrena-390.png")
        # recency: after talking to Wrena, she leads Active Contacts
        await p.click("#tab-contacts"); await p.wait_for_timeout(450)
        first=await p.evaluate("""() => document.querySelector('#contacts-list .lc-pcard .alias')?.textContent||''""")
        rec("Active Contacts auto-sorts by most recent conversation (Wrena first now)", first=="Wrena", first)
        await p.locator("#panel-contacts [data-close]").click(); await p.wait_for_timeout(300)
        # compose tab focuses the composer
        await p.click("#tab-compose"); await p.wait_for_timeout(300)
        foc2=await p.evaluate("""() => document.activeElement && document.activeElement.closest && document.activeElement.closest('#blocks')!==null""")
        rec("Compose tab: lands you in the writing box", foc2, "")
        await p.screenshot(path=OUT+"/sp-rest-390.png")
        rec("PHONE: zero page errors across the whole walk", len(errs)==0, errs[:3])
        await ctx.close()

        # ================= DESKTOP 1440 =================
        ctx2=await b.new_context(viewport={"width":1440,"height":900})
        q=await ctx2.new_page(); errs2=[]
        q.on("pageerror", lambda e: errs2.append(str(e)[:160]))
        await q.goto(URL, wait_until="networkidle"); await q.wait_for_timeout(1200)
        lay=await q.evaluate("""() => { const app=document.getElementById('app').getBoundingClientRect();
          const rail=document.getElementById('rail').getBoundingClientRect(); const main=document.querySelector('.lc-main').getBoundingClientRect();
          return { appW: Math.round(app.width), appX: Math.round(app.x), railW: Math.round(rail.width), mainW: Math.round(main.width),
            railBtn: getComputedStyle(document.getElementById('btn-rail')).display }; }""")
        rec("desktop: the surface FILLS the screen (no centred column, no black voids)", lay["appW"]>=1420 and lay["appX"]==0, lay)
        rec("desktop: rail one third, conversation two thirds", abs(lay["railW"]/lay["mainW"]-0.5)<0.06 and lay["railBtn"]=="none", lay)
        await q.click("#tab-contacts"); await q.wait_for_timeout(500)
        dock=await q.evaluate("""() => { const panel=document.getElementById('panel-contacts'); const pr=panel.getBoundingClientRect();
          const main=document.querySelector('.lc-main').getBoundingClientRect();
          return { pos: getComputedStyle(panel).position, panelX: Math.round(pr.x), panelRight: Math.round(pr.right),
            mainCx: Math.round(main.x+main.width/2) }; }""")
        rec("desktop: panel docks at the side, chat stays down the middle", dock["pos"]=="relative" and dock["panelRight"]>=1420 and abs(dock["mainCx"]-720)<=45, dock)
        await q.screenshot(path=OUT+"/sp-desktop-panel.png")
        await q.locator("#panel-contacts [data-close]").click(); await q.wait_for_timeout(300)
        # a Smart Post at desktop width
        await q.click(".lc-mode[data-mode='post']"); await q.wait_for_timeout(250)
        qtas=q.locator("#blocks textarea"); await qtas.nth(0).fill("Desktop nutshell")
        await q.click("#btn-plus"); await q.wait_for_timeout(150)
        await qtas.nth(1).fill("Desktop second block")
        await q.click("#btn-send"); await q.wait_for_timeout(400)
        await q.locator('#panel-dest [data-dest="Personal"]').click(); await q.wait_for_timeout(600)
        dsp=await q.evaluate("""() => ({ found: !!document.querySelector('#post-list article.lc-sp'), secs: document.querySelectorAll('#post-list .lc-sp-sec').length })""")
        rec("desktop: Smart Post lands (2 blocks -> 2 sections)", dsp["found"] and dsp["secs"]==2, dsp)
        await q.screenshot(path=OUT+"/sp-desktop-post.png")
        rec("DESKTOP: zero page errors", len(errs2)==0, errs2[:3])
        await ctx2.close(); await b.close()
    fails=[n for n,ok in R if not ok]
    print(f"\\n==== {len(R)-len(fails)}/{len(R)} PASS" + ((" — FAILURES: "+"; ".join(fails)) if fails else " — ALL GREEN"))

asyncio.run(main())
