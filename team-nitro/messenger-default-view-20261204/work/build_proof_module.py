# Builds proof-module.html: harvested CSS verbatim (btnset base + harvest.css [gboard chain]
# + harvest-core.css [orb system] + harvest-stamp.css [day line]) + module layout.
import hashlib
def rd(f): return open(f, encoding='utf-8').read()
btnset = rd('btnset-base.css'); boards = rd('harvest.css'); core = rd('harvest-core.css'); stamp = rd('harvest-stamp.css')
harvest_css = btnset + "\n" + boards + "\n" + core + "\n" + stamp
print('harvest css bytes', len(harvest_css), 'sha', hashlib.sha256(harvest_css.encode()).hexdigest())
module_css = r'''
/* ===== MODULE LAYOUT (new, scoped .lc- ; geometry per OFFICIAL DESIGN §3 + direction corrections) ===== */
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:#010102;font-family:"Marcellus",Georgia,serif;color:#fff}
.lc-app{position:relative;max-width:430px;margin:0 auto;height:100dvh;display:flex;flex-direction:column;
 background:linear-gradient(135deg,rgba(255,255,255,.045) 0%,rgba(255,255,255,.008) 30%,transparent 54%,rgba(0,0,0,.45) 100%),
 repeating-linear-gradient(45deg,rgba(255,255,255,.028) 0 1px,transparent 1px 6px),
 repeating-linear-gradient(-45deg,rgba(255,255,255,.02) 0 1px,transparent 1px 6px),#0a0a0c;
 box-shadow:0 0 0 1px rgba(255,255,255,.06)}
@media(min-width:760px){.lc-app{max-width:720px}}
.lc-top{display:flex;align-items:center;gap:8px;padding:10px 16px 6px}
.lc-top .who{display:flex;align-items:center;gap:8px;flex:1;min-width:0}
.lc-top .who .nm{font-size:19px;letter-spacing:.04em;white-space:nowrap}
.lc-top .who .st{font-size:17px;color:#2fe89a}
.lc-iconbtn{background:none;border:0;padding:0;cursor:pointer;border-radius:50%}
.lc-iconbtn:focus-visible,.lc-pill:focus-visible{outline:2px solid #fff;outline-offset:2px}
.lc-dayline{margin:2px 16px 10px;white-space:nowrap}.lc-dayline .ib-stamp{flex-wrap:nowrap;gap:5px}.lc-dayline .lc-tile{min-width:19px;height:24px;padding:0 2px}padding:8px 14px;border-radius:14px;background:linear-gradient(180deg,#171720,#0f0f15 55%,#020203);border:1.5px solid rgba(255,255,255,.14);box-shadow:0 10px 18px rgba(0,0,0,.85)}
.lc-tile{display:inline-flex;align-items:center;justify-content:center;min-width:22px;height:26px;padding:0 3px;border-radius:6px;background:linear-gradient(180deg,#171720,#0f0f15 55%,#020203);border:1.5px solid var(--tc,#7d00e6);box-shadow:0 4px 8px rgba(0,0,0,.8),inset 0 1px 0 rgba(255,255,255,.35);font-size:17px;font-weight:700;color:#fff}
.lc-scroll{flex:1;min-height:0;overflow-y:auto;padding:2px 16px 12px}
.lc-conv{border-radius:20px;padding:16px;background:linear-gradient(135deg,rgba(255,255,255,.05) 0%,rgba(255,255,255,.01) 34%,transparent 56%,rgba(0,0,0,.42) 100%),repeating-linear-gradient(45deg,rgba(255,255,255,.035) 0 1px,transparent 1px 6px),#08080a;box-shadow:0 18px 30px rgba(0,0,0,.8)}
.lc-row{display:flex;gap:8px;margin:0 0 8px;align-items:flex-end}
.lc-row.mine{flex-direction:row-reverse}
.lc-row .gboard-rboard{max-width:280px;min-width:120px}
.lc-msg{position:relative;--dc:#7d00e6;--rim-d:60s}
.lc-msg::before{content:"";position:absolute;inset:0;border-radius:22px;padding:2.5px;pointer-events:none;z-index:3;
 background:conic-gradient(from var(--a,0deg),transparent 0 70%,var(--dc) 84%,#ffffff 94%,#ffffff 97%,transparent 100%);
 -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;
 animation:chase var(--rim-d) linear infinite;animation-delay:var(--rim-delay,0s)}
.lc-msg.arrive{--rim-d:24s}
.lc-msg .gboard-head{cursor:default;min-height:0;padding:10px 14px 2px;gap:10px}
.lc-msg .gboard-head h3{font-size:19px}
.lc-msg .gboard-body{padding:2px 12px 12px}
.lc-msg .elevated-card p{margin:0;font-size:17px;line-height:1.45;color:#fff}
.lc-typing{display:none;align-items:center;gap:6px;margin:2px 0 8px 56px}
.lc-typing.on{display:flex}
.lc-typing .jewel{animation:lc-rise 1.2s ease-in-out infinite}
.lc-typing .jewel:nth-child(2){animation-delay:.2s}.lc-typing .jewel:nth-child(3){animation-delay:.4s}
@keyframes lc-rise{0%,100%{transform:translateY(2px);opacity:.55}50%{transform:translateY(-3px);opacity:1}}
.lc-composer{margin:0 16px 8px;border-radius:20px;padding:12px;background:linear-gradient(135deg,rgba(255,255,255,.05) 0%,rgba(255,255,255,.01) 34%,transparent 56%,rgba(0,0,0,.42) 100%),repeating-linear-gradient(45deg,rgba(255,255,255,.035) 0 1px,transparent 1px 6px),#08080a;box-shadow:0 18px 30px rgba(0,0,0,.8)}
.lc-crown{display:none;margin:0 0 10px;border-radius:14px;overflow:hidden;position:relative}
.lc-crown.on{display:block}
.lc-crown img{display:block;width:100%;height:auto}
.lc-crown .x{position:absolute;top:8px;right:8px}
.lc-block{margin:0 0 8px}
.lc-block textarea{width:100%;background:transparent;border:0;color:#fff;font-family:inherit;font-size:17px;line-height:1.45;resize:none;min-height:24px;outline:none;text-shadow:0 1px 2px rgba(0,0,0,.85),0 0 1px rgba(0,0,0,.6)}
.lc-block textarea::placeholder{color:#fff}
.lc-crow{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.lc-pill{font-family:inherit;font-size:17px;font-weight:700;letter-spacing:.03em;color:#fff;background:#050607;border:2px solid var(--pc,#7d00e6);border-radius:999px;padding:8px 14px;cursor:pointer;box-shadow:0 8px 16px rgba(0,0,0,.8),0 0 14px var(--pcg,rgba(125,0,230,.4))}
.lc-pill[aria-pressed="true"]{background:var(--pc);text-shadow:0 1px 2px rgba(0,0,0,.6)}
.lc-destrow{display:flex;justify-content:center;align-items:flex-start;gap:16px;margin-top:10px}
.lc-destbtn{display:flex;flex-direction:column;align-items:center;gap:2px;background:none;border:0;cursor:pointer;border-radius:50%;padding:0}
.lc-destbtn .cap{font-size:17px;color:#fff;font-family:"Marcellus",Georgia,serif}
.lc-destbtn[aria-pressed="true"] .cap{color:#2fe89a}
.lc-plusbtn{display:inline-flex;flex-direction:column;align-items:center;gap:2px;border-radius:999px}
.lc-pluslab{font-size:17px;color:#fff;font-family:"Marcellus",Georgia,serif;white-space:nowrap}
.lc-dayline{display:flex;align-items:center;gap:10px}
.lc-stamp-plaque{display:inline-flex;align-items:center;gap:7px;background:linear-gradient(180deg,#171720,#0f0f15 55%,#020203);border:1.5px solid rgba(255,255,255,.18);border-radius:999px;padding:6px 14px;box-shadow:0 10px 18px rgba(0,0,0,.85);white-space:nowrap}
.lc-time{color:#2fe89a;font-weight:700;font-size:17px;letter-spacing:.03em}
.lc-comp-main{display:flex;gap:10px;align-items:flex-start}
.lc-comp-right{flex:1;min-width:0}
.lc-mode .orb::after{content:"";position:absolute;inset:-4px;border-radius:50%;padding:3px;pointer-events:none;z-index:5;
 background:conic-gradient(from var(--a,0deg),transparent 0 66%,var(--mc,#8e24aa) 84%,#ffffff 95%,#ffffff 97%,transparent 100%);
 -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;
 animation:chase 24s linear infinite}
.lc-mode[aria-pressed="true"] .orb::after{animation-duration:12s}
.lc-jewel{display:inline-flex;vertical-align:-4px;width:22px;height:22px;margin:0 1px;position:relative}
.lc-jewel svg{width:100%;height:100%;display:block}
.lc-jewel .raw{position:absolute;width:1px;height:1px;overflow:hidden;opacity:0;white-space:nowrap}
.lc-emoji-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin-bottom:14px}
.lc-emoji-btn{display:flex;align-items:center;justify-content:center;height:52px;border-radius:16px;background:linear-gradient(135deg,rgba(255,255,255,.06) 0%,rgba(255,255,255,.012) 34%,transparent 56%,rgba(0,0,0,.42) 100%),#101013;border:1px solid rgba(255,255,255,.14);cursor:pointer;padding:8px}
.lc-emoji-btn svg{width:34px;height:34px}
.lc-emoji-sys{display:flex;gap:10px;flex-wrap:wrap}
.lc-emoji-sys .lc-emoji-btn{font-size:26px;width:52px;padding:0}
.lc-top,.lc-composer,.lc-switch{flex-shrink:0}
.lc-scroll{min-height:96px}
@media (max-height:600px){
 .lc-app{height:auto;min-height:100dvh}
 .lc-scroll{flex:none;overflow:visible;min-height:0}
}
.lc-dest{display:none;margin-top:10px}
.lc-dest.on{display:block}
.lc-dest .lab{font-size:17px;margin:0 0 6px}
.lc-chip{font-family:inherit;font-size:17px;color:#fff;background:#0f0f15;border:1.5px solid rgba(255,255,255,.35);border-radius:999px;padding:6px 12px;cursor:pointer;margin:0 6px 6px 0}
.lc-chip[aria-pressed="true"]{border-color:var(--pc,#2fe89a);box-shadow:0 0 12px var(--pcg,rgba(47,232,154,.45))}
.lc-sendrow{display:flex;align-items:center;gap:8px;margin-top:10px}
.lc-sendrow .sp{flex:1}
.lc-switch{display:flex;justify-content:center;gap:8px;padding:6px 0 18px}
.lc-mode{display:flex;flex-direction:column;align-items:center;gap:2px;background:none;border:0;cursor:pointer;border-radius:50%}
.lc-mode .cap{font-size:17px;color:#fff;font-family:"Marcellus",Georgia,serif}
.lc-mode[aria-pressed="true"] .cap{color:#2fe89a}
.lc-face{display:none}
.lc-face.on{display:block}
.lc-panel{position:absolute;inset:0;z-index:30;display:none;flex-direction:column;padding:14px 16px;background:linear-gradient(135deg,rgba(255,255,255,.05) 0%,rgba(255,255,255,.01) 34%,transparent 56%,rgba(0,0,0,.42) 100%),repeating-linear-gradient(45deg,rgba(255,255,255,.035) 0 1px,transparent 1px 6px),#08080a}
.lc-panel.on{display:flex}
.lc-panel h2{font-size:25px;margin:2px 0 4px;font-weight:400}
.lc-panel .sub{font-size:17px;margin:0 0 10px;color:rgba(255,255,255,.94)}
.lc-search{width:100%;font-family:inherit;font-size:17px;color:#fff;background:#050607;border:1.5px solid rgba(255,255,255,.3);border-radius:999px;padding:10px 16px;outline:none;margin:0 0 12px}
.lc-person{display:flex;align-items:center;gap:10px;width:100%;text-align:left;background:linear-gradient(135deg,rgba(255,255,255,.06) 0%,rgba(255,255,255,.012) 34%,transparent 56%,rgba(0,0,0,.42) 100%),#101013;border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:8px 12px;margin:0 0 8px;cursor:pointer;color:#fff;font-family:inherit}
.lc-person .pn{font-size:19px;flex:1}
.lc-person .ps{font-size:17px;color:#2fe89a}
.lc-person .ps.recent{color:#d4a017}
.lc-panel .scroll2{flex:1;overflow-y:auto}
.lc-card-orb{display:flex;justify-content:center;margin:6px 0 2px}
.lc-card{text-align:center}
.lc-card .alias{font-size:25px;letter-spacing:.05em;margin:4px 0 0}
.lc-card .real{font-size:19px;margin:2px 0}
.lc-card .from{font-size:17px;margin:2px 0 8px}
.lc-match{display:flex;justify-content:center;align-items:center;gap:3px;margin:6px 0}
.lc-areas{text-align:left;margin:10px auto;max-width:300px}
.lc-areas .ar{display:flex;justify-content:space-between;font-size:17px;padding:3px 0;border-bottom:1px solid rgba(255,255,255,.1)}
.lc-balls{display:flex;justify-content:center;gap:10px;margin:12px 0}
.lc-notes{text-align:left;margin-top:10px}
.lc-notes textarea{width:100%;min-height:56px;background:#050607;border:1.5px solid rgba(255,255,255,.3);border-radius:12px;color:#fff;font-family:inherit;font-size:17px;padding:10px;outline:none}
.lc-noteitem{font-size:17px;padding:6px 0;border-bottom:1px solid rgba(255,255,255,.1)}
.lc-noteitem .d{color:#d4a017}
.lc-readback{border-radius:16px;padding:12px 14px;margin:0 0 10px;background:#101013;border:1px solid rgba(255,255,255,.12)}
.lc-readback h3{margin:0 0 4px;font-size:19px;font-weight:400}
.lc-readback p{margin:0;font-size:17px;line-height:1.45}
.lc-readback .meta{color:#d4a017;font-size:17px;margin-top:4px}
.lc-empty{font-size:17px;padding:10px 2px}
/* ===== ROUND 2 (Shawn's eye-walk 19:28–19:36): composer layout, mode faces, aliveness ===== */
.lc-boxctl{display:flex;justify-content:flex-end;gap:8px;margin-top:8px}
#blocks{width:100%}
.btnset .lc-block{width:100%}
.lc-block textarea{display:block}
.lc-block .elevated-stack{width:100%}
.lc-block .elevated-card{flex-wrap:wrap}
.lc-boxctl{flex:1 1 100%}
.lc-plusbtn{max-width:56px}
.lc-pluslab{white-space:normal;text-align:center;line-height:1.15}
.lc-underbox{display:flex;gap:8px;margin-top:10px;align-items:center;justify-content:space-between}
.lc-msgcol{display:flex;flex-direction:column;gap:8px;min-width:0;flex:1}
.lc-row.them .lc-msgcol{align-items:flex-start}
.lc-row.mine .lc-msgcol{align-items:flex-end}
.lc-modebanner{display:none;align-items:center;gap:10px;margin-top:10px;padding:10px 14px;border-radius:14px;background:#050607;border:1.5px solid var(--bc,#8e24aa);box-shadow:0 8px 16px rgba(0,0,0,.8),0 0 14px var(--bcg,rgba(142,36,170,.4));font-size:19px}
.lc-modebanner.on{display:flex}
.lc-facehead{display:flex;align-items:center;gap:10px;margin:0 0 6px}
.lc-facehead h3{font-size:19px;margin:0;font-weight:400}
.btnset .lc-block{box-shadow:0 0 0 1.5px rgba(255,255,255,.28),0 12px 22px rgba(0,0,0,.85);transition:box-shadow .3s}
.btnset .lc-block:focus-within{box-shadow:0 0 0 2px var(--fc,#8e24aa),0 0 18px var(--fcg,rgba(142,36,170,.5)),0 12px 22px rgba(0,0,0,.85)}
.lc-chip{transition:transform .3s,box-shadow .3s,border-color .3s}
.lc-chip:hover{transform:translateY(-2px);border-color:#fff;box-shadow:0 10px 18px rgba(0,0,0,.85),0 0 14px var(--pcg,rgba(255,255,255,.35))}
.lc-chip:active{transform:scale(.97)}
.lc-person{transition:transform .3s,box-shadow .3s}
.lc-person:hover{transform:translateY(-2px);box-shadow:0 14px 24px rgba(0,0,0,.85),0 0 14px rgba(255,255,255,.22)}
.lc-person:active{transform:scale(.98)}
.lc-pill{transition:transform .3s,box-shadow .3s}
.lc-pill:hover{transform:translateY(-2px)}
.lc-emoji-btn{transition:transform .3s,box-shadow .3s}
.lc-emoji-btn:hover{transform:translateY(-2px);box-shadow:0 10px 18px rgba(0,0,0,.85),0 0 12px rgba(255,255,255,.25)}
.lc-iconbtn{transition:transform .3s}
.lc-iconbtn:hover{transform:translateY(-2px)}
.lc-mode{transition:transform .3s}
.lc-mode:hover{transform:translateY(-2px)}
.lc-msg{transition:transform .3s,box-shadow .3s}
.lc-msg:hover{transform:translateY(-2px)}
.lc-search{transition:box-shadow .3s,border-color .3s}
.lc-search:focus{border-color:#fff;box-shadow:0 0 0 1.5px #fff,0 0 16px rgba(255,255,255,.3)}
.lc-notes textarea{transition:box-shadow .3s,border-color .3s}
.lc-notes textarea:focus{border-color:#fff;box-shadow:0 0 14px rgba(255,255,255,.25)}
.lc-readback{transition:transform .3s,box-shadow .3s}
.lc-readback:hover{transform:translateY(-2px);box-shadow:0 14px 24px rgba(0,0,0,.85)}
@media (prefers-reduced-motion: reduce){.lc-msg::before{animation:none}}

/* ===== C21 OVERRIDES (checker R2 defects D1/D2/D3 + Shawn 20:20 corrections) ===== */
#mail-cats,#list-cats{display:flex;flex-wrap:wrap;gap:8px}
#mail-cats .lc-chip,#list-cats .lc-chip{margin:0}
.lc-scroll{padding-bottom:28px}
.lc-search::placeholder,#pnote-text::placeholder{color:#fff}
.lc-crown img{display:block;width:100%;height:auto}
@media (max-width:430px){
 .lc-dayline{margin:2px 2px 10px;gap:2px}
 .lc-stamp-plaque{gap:3px;padding:5px 4px}
 .lc-dayline .lc-tile{min-width:15px;height:21px;padding:0 1px}
 .lc-time{letter-spacing:0}
}

/* ===== COMPLETION ROUND: Smart Post · send-time destinations · recipient combo · Later · the one rail ===== */
.lc-sp{margin:0 0 16px}
.lc-sp .gboard-head{cursor:default}
.lc-sp-feedline{margin:0 0 2px;font-size:17px;color:#fff}
.lc-sp-feedline b{color:#d4a017;font-weight:400}
.lc-sp-sec h4{display:flex;align-items:center;gap:9px;margin:0 0 5px;font-size:17px;font-weight:400;letter-spacing:.1em;color:#fff}
.lc-sp-sec h4 .jewel{width:22px;height:22px}
.lc-sp-sec p{margin:0;font-size:17px;line-height:1.45;color:#fff}
.lc-sp-nut p{font-size:19px;text-align:center;line-height:1.5}
.lc-sp-imgcard{padding:10px}
.lc-sp-imgcard img{display:block;width:100%;height:auto;border-radius:10px}
.lc-sp-rate{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:14px 2px 0}
.lc-sp-ratelab{font-size:17px;margin-right:4px}
.lc-sp-star{background:none;border:0;padding:2px;cursor:pointer;line-height:0;transition:transform .3s}
.lc-sp-star:hover{transform:translateY(-2px)}
.lc-sp-star svg{width:26px;height:26px;fill:rgba(255,255,255,.07);stroke:#d4a017;stroke-width:1.3}
.lc-sp-star.on svg{fill:url(#gGold)}
.lc-sp-social{display:flex;gap:8px;flex-wrap:wrap;margin:10px 2px 0}
.lc-sp-act{display:inline-flex;align-items:center;gap:7px}
.lc-sp-act svg{width:19px;height:19px;display:block}
.lc-sp-act .lc-tile{min-width:20px;height:24px}
.lc-sp-comments{margin:10px 2px 0}
.lc-sp-comment{display:flex;gap:8px;align-items:flex-start;margin:0 0 8px}
.lc-sp-cbub{flex:1;padding:10px 12px}
.lc-sp-cbub p{margin:0;font-size:17px;line-height:1.45}
.lc-sp-cbub .who{color:#d4a017;margin:0 0 2px}
.lc-sp-cbox{display:none;gap:8px;align-items:flex-start;margin:10px 2px 0}
.lc-sp-cbox.on{display:flex}
.lc-sp-cbox textarea{flex:1;min-height:44px;background:#050607;border:1.5px solid rgba(255,255,255,.3);border-radius:12px;color:#fff;font-family:inherit;font-size:17px;padding:10px;outline:none;resize:none}
.lc-sp-cbox textarea::placeholder{color:#fff}
.lc-sp-cbox textarea:focus{border-color:#fff;box-shadow:0 0 14px rgba(255,255,255,.25)}
.lc-sp-linkchip{margin-top:8px;display:inline-flex;align-items:center;gap:7px}
.lc-sp-linkchip svg{width:18px;height:18px}
@keyframes lc-sp-flash{0%,100%{box-shadow:0 0 0 0 rgba(212,160,23,0)}25%,60%{box-shadow:0 0 0 3px #d4a017,0 0 26px rgba(212,160,23,.55)}}
.lc-sp-flash{animation:lc-sp-flash 1.8s ease}
.lc-combo{position:relative}
.lc-combo-list{margin-top:8px;max-height:224px;overflow-y:auto}
.lc-combo-list .lc-person{margin:0 0 8px}
.lc-mp{margin-top:10px}
.lc-mp-row{display:flex;align-items:center;gap:10px;width:100%;text-align:left;background:linear-gradient(135deg,rgba(255,255,255,.06) 0%,rgba(255,255,255,.012) 34%,transparent 56%,rgba(0,0,0,.42) 100%),#101013;border:1.5px solid rgba(255,255,255,.14);border-radius:16px;padding:10px 12px;cursor:pointer;color:#fff;font-family:inherit;font-size:17px;transition:transform .3s,box-shadow .3s,border-color .3s}
.lc-mp-row:hover{transform:translateY(-2px)}
.lc-mp-row[aria-pressed="true"]{border-color:#d4a017;box-shadow:0 0 14px rgba(212,160,23,.45)}
.lc-main{display:flex;flex-direction:column;flex:1 1 auto;min-width:0;min-height:0}
.lc-rail{display:none}
#btn-rail{position:relative;flex:none}
.lc-badge{position:absolute;top:-2px;right:-2px;min-width:20px;height:20px;border-radius:999px;background:#c62828;color:#fff;font-size:17px;line-height:20px;text-align:center;padding:0 5px;box-shadow:0 4px 8px rgba(0,0,0,.7);z-index:2}
.lc-railn{margin-left:auto;display:inline-flex;gap:2px;align-items:center}
.lc-railrow[aria-pressed="true"]{border-color:#fff;box-shadow:0 0 14px rgba(255,255,255,.28)}
.lc-rail-lab{font-size:17px;letter-spacing:.08em;margin:14px 2px 8px;color:#fff}
.lc-inbox{cursor:pointer}
.lc-inbox.unread{border-color:rgba(198,40,40,.6)}
@media (max-width:1023px){
 .lc-rail{display:flex;flex-direction:column;position:absolute;top:0;left:0;bottom:0;width:min(300px,82%);z-index:40;padding:14px;transform:translateX(-106%);transition:transform .35s ease;background:linear-gradient(135deg,rgba(255,255,255,.05) 0%,rgba(255,255,255,.01) 34%,transparent 56%,rgba(0,0,0,.42) 100%),repeating-linear-gradient(45deg,rgba(255,255,255,.035) 0 1px,transparent 1px 6px),#08080a;box-shadow:24px 0 48px rgba(0,0,0,.65);overflow-y:auto}
 .lc-rail.on{transform:none}
}
@media (min-width:1024px){
 .lc-app{max-width:none;width:100%;margin:0;flex-direction:row}
 .lc-rail{display:flex;flex-direction:column;flex:1 1 0;min-width:0;padding:18px 14px;overflow-y:auto;border-right:1.5px solid rgba(255,255,255,.12);background:linear-gradient(135deg,rgba(255,255,255,.05) 0%,rgba(255,255,255,.01) 34%,transparent 56%,rgba(0,0,0,.42) 100%),repeating-linear-gradient(45deg,rgba(255,255,255,.035) 0 1px,transparent 1px 6px),#08080a}
 .lc-main{flex:2 1 0}
 #btn-rail{display:none}
 .lc-rail-x{display:none}
 .lc-panel.on{position:relative;inset:auto;flex:1 1 0;min-width:280px;border-left:1.5px solid rgba(255,255,255,.12)}
}
@media (max-width:1023px){
 .lc-panel{left:auto;right:0;width:min(400px,94%);transform:translateX(106%);transition:transform .35s ease,visibility .35s;display:flex;visibility:hidden}
 .lc-panel.on{transform:none;visibility:visible}
}
.lc-tabs{display:flex;gap:8px;padding:10px 16px 2px;flex-wrap:nowrap;overflow-x:auto}
.lc-tab{display:inline-flex;align-items:center;gap:9px;height:48px;flex:none;padding:0 16px 0 10px;border-radius:999px;background:linear-gradient(180deg,#171720,#0f0f15 55%,#020203);border:1.5px solid rgba(255,255,255,.2);box-shadow:0 10px 18px rgba(0,0,0,.85);color:#fff;font-family:inherit;font-size:17px;cursor:pointer;transition:transform .3s,box-shadow .3s}
.lc-tab:hover{transform:translateY(-2px);box-shadow:0 14px 24px rgba(0,0,0,.85),0 0 14px rgba(255,255,255,.22)}
.btnset .orb .n-letter{font-size:calc(var(--s)*.8)}
.btnset .orb.nb-official .n-letter{font-size:calc(var(--s)*.8)}
.btnset .orb.fs-ball .glyph .n-letter{font-size:calc(var(--s)*.8)}
.lc-pcard{border-radius:16px;padding:12px 14px;margin:0 0 10px;background:linear-gradient(135deg,rgba(255,255,255,.06) 0%,rgba(255,255,255,.012) 34%,transparent 56%,rgba(0,0,0,.42) 100%),#101013;border:1px solid rgba(255,255,255,.12);text-align:center;cursor:pointer;transition:transform .3s,box-shadow .3s}
.lc-pcard:hover{transform:translateY(-2px);box-shadow:0 14px 24px rgba(0,0,0,.85)}
.lc-pcard-top{display:flex;align-items:flex-start;justify-content:space-between}
.lc-pcard-match{display:inline-flex;align-items:center;gap:2px}
.lc-pcard .alias{font-size:25px;letter-spacing:.05em;margin:4px 0 0}
.lc-pcard .real{font-size:19px;margin:2px 0}
.lc-pcard .from{font-size:17px;margin:2px 0 8px}
.lc-pcard .lc-balls{margin:8px 0 2px}
@media (min-height:601px){html,body{height:100dvh;overflow:hidden}}
.lc-composer{max-height:44dvh;overflow-y:auto}
.lc-tab{min-width:0}
@media (max-width:560px){ .lc-tabs{gap:6px;padding:8px 10px} .lc-tab{flex:1 1 0;min-width:0;height:56px;padding:5px 4px;gap:6px} .lc-tab .orb{--s:24px} .lc-tab .tx{min-width:0;white-space:normal;line-height:1.12} }

'''
html = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Living Conversation — Proof Module (STAGED)</title>
<link href="https://fonts.googleapis.com/css2?family=Marcellus&display=swap" rel="stylesheet">
<style id="lc-harvest">__HARVEST__</style>
<style id="lc-module">__MODULE__</style></head>
<body><svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<radialGradient id="gGold" cx="0.35" cy="0.3" r="0.95"><stop offset="0" stop-color="#fff3c4"/><stop offset="0.45" stop-color="#ffd94d"/><stop offset="0.78" stop-color="#d4a017"/><stop offset="1" stop-color="#8a5f02"/></radialGradient>
<radialGradient id="gRed" cx="0.35" cy="0.3" r="0.95"><stop offset="0" stop-color="#ffc4c4"/><stop offset="0.45" stop-color="#ff6b6b"/><stop offset="0.8" stop-color="#c62828"/><stop offset="1" stop-color="#6e0f0f"/></radialGradient>
<radialGradient id="gPurple" cx="0.35" cy="0.3" r="0.95"><stop offset="0" stop-color="#e9c8ff"/><stop offset="0.45" stop-color="#b45cff"/><stop offset="0.8" stop-color="#8e24aa"/><stop offset="1" stop-color="#4a0e5c"/></radialGradient>
<radialGradient id="gBlue" cx="0.35" cy="0.3" r="0.95"><stop offset="0" stop-color="#c4e2ff"/><stop offset="0.45" stop-color="#4d9fff"/><stop offset="0.8" stop-color="#0f52ba"/><stop offset="1" stop-color="#062a5e"/></radialGradient>
<radialGradient id="gGreen" cx="0.35" cy="0.3" r="0.95"><stop offset="0" stop-color="#c8ffe2"/><stop offset="0.45" stop-color="#3fe08a"/><stop offset="0.8" stop-color="#07925f"/><stop offset="1" stop-color="#03402a"/></radialGradient>
<radialGradient id="gFire" cx="0.4" cy="0.25" r="1"><stop offset="0" stop-color="#ffe9a8"/><stop offset="0.5" stop-color="#ff9a3d"/><stop offset="0.85" stop-color="#c2410c"/><stop offset="1" stop-color="#6e1e02"/></radialGradient>
<radialGradient id="gGem" cx="0.35" cy="0.3" r="0.95"><stop offset="0" stop-color="#d6f4ff"/><stop offset="0.45" stop-color="#57c8f0"/><stop offset="0.85" stop-color="#0e7490"/><stop offset="1" stop-color="#06384a"/></radialGradient>
</defs></svg><div class="btnset"><div class="lc-app" id="app">
  <aside class="lc-rail" id="rail" aria-label="Mail — categories and people, the one rail">
    <div class="lc-crow"><h2 style="flex:1">Mail</h2><button class="lc-iconbtn lc-rail-x" id="rail-x" aria-label="Close the rail"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="17" height="17" stroke="#fff" stroke-width="2.4" fill="none"><path d="M5 5l14 14M19 5L5 19"/></svg></span></button></div>
    <p class="sub" style="font-size:17px;margin:0 0 10px">One rail — your categories and your people.</p>
    <div id="rail-cats"></div>
    <p class="lc-rail-lab">PEOPLE</p>
    <button class="lc-person" id="rail-contacts"><span class="jewel" style="--jc:#2fe89a;--jcg:rgba(47,232,154,.72)"></span><span class="pn">Active Contacts</span><span class="ps">online now</span></button>
    <button class="lc-person" id="rail-lists"><span class="jewel" style="--jc:#8e24aa;--jcg:rgba(142,36,170,.72)"></span><span class="pn">Smart Lists</span><span class="ps">by category</span></button>
  </aside>
  <div class="lc-main">
  <div class="lc-tabs" aria-label="Top tabs">
    <button class="lc-tab" id="tab-contacts"><span class="orb sym-orb" style="--s:32px"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#fff" stroke-width="2"><circle cx="9" cy="8" r="3.2"/><path d="M3.5 19c.6-3 2.8-4.5 5.5-4.5S13.9 16 14.5 19"/><circle cx="17" cy="9" r="2.4"/><path d="M15.5 14.7c2.3.2 4.3 1.6 5 4.3"/></svg></span><span>Active Contacts</span></button>
    <button class="lc-tab" id="tab-lists"><span class="orb sym-orb" style="--s:32px"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#fff" stroke-width="2"><path d="M8 6h12M8 12h12M8 18h12"/><circle cx="4.5" cy="6" r="1.3" fill="#fff"/><circle cx="4.5" cy="12" r="1.3" fill="#fff"/><circle cx="4.5" cy="18" r="1.3" fill="#fff"/></svg></span><span>Smart Lists</span></button>
    <button class="lc-tab" id="tab-compose"><span class="orb sym-orb" style="--s:32px"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#fff" stroke-width="2"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5Z"/></svg></span><span>Compose</span></button>
  </div>

  <div class="lc-top">
    <button class="lc-iconbtn" id="btn-rail" aria-label="Open the mail rail — categories and people"><span class="orb sym-orb" style="--s:40px" role="img" aria-label="Mail rail"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9.5 4v16"/></svg></span><span class="lc-badge" id="rail-badge" hidden></span></button>
    <div class="who">
      <button class="lc-iconbtn" data-open-card="naya" aria-label="Open Naya's contact card"><span class="orb nb-official" data-letter="N" style="--s:48px" role="img" aria-label="Naya"></span></button>
      <div><div class="nm">Naya</div><div class="st">● awake now</div></div>
    </div>
  </div>

  <div class="lc-dayline"><button class="lc-iconbtn" data-open-card="shawn" aria-label="Your card"><span class="orb nb-official" data-letter="S" style="--s:40px"></span></button><div class="ib-stamp lc-stamp-plaque"><span class="live-dot" style="background:#c62828;border-radius:50%;display:inline-block"></span><span class="ib-stamp-rel">Friday, December</span><span class="lc-tile" style="--tc:#07925f">4</span><span aria-hidden="true">,</span><span aria-label="2026" style="display:inline-flex;gap:2px"><span class="lc-tile" style="--tc:#c2410c">2</span><span class="lc-tile" style="--tc:#ffffff">0</span><span class="lc-tile" style="--tc:#c2410c">2</span><span class="lc-tile" style="--tc:#3f51b5">6</span></span><span class="lc-time" id="lc-clock">6:45 PM</span></div></div>

  <div class="lc-scroll" id="scroll">
   <section class="lc-face on" id="face-dm">
    <div class="lc-conv" id="conv">
      <div class="lc-row them"><button class="lc-iconbtn" data-open-card="naya" aria-label="Naya's card"><span class="orb nb-official" data-letter="N" style="--s:48px"></span></button>
        <div class="gboard-rboard lc-msg arrive" style="--dc:#7d00e6;--rim-delay:0s"><div class="gboard-head"><span class="jewel" style="--jc:#7d00e6;--jcg:rgba(125,0,230,.72)"></span><h3>Naya</h3></div>
        <div class="gboard-body"><div class="elevated-stack"><div class="elevated-card"><p>Good evening, Shawn. This room is alive now — every message a board of graphite and light, handed back and forth between us.</p></div></div></div></div></div>
      <div class="lc-row mine"><button class="lc-iconbtn" data-open-card="shawn" aria-label="Your card"><span class="orb nb-official" data-letter="S" style="--s:48px"></span></button>
        <div class="gboard-rboard lc-msg" style="--dc:#0f52ba;--rim-delay:-7s"><div class="gboard-head"><span class="jewel" style="--jc:#0f52ba;--jcg:rgba(15,82,186,.72)"></span><h3>Shawn</h3></div>
        <div class="gboard-body"><div class="elevated-stack"><div class="elevated-card"><p>Show me the most beautiful DM interface anyone has ever seen.</p></div></div></div></div></div>
      <div class="lc-row them"><button class="lc-iconbtn" data-open-card="naya" aria-label="Naya's card"><span class="orb nb-official" data-letter="N" style="--s:48px"></span></button>
        <div class="gboard-rboard lc-msg" style="--dc:#07925f;--rim-delay:-14s"><div class="gboard-head"><span class="jewel" style="--jc:#07925f;--jcg:rgba(7,146,95,.72)"></span><h3>Naya</h3></div>
        <div class="gboard-body"><div class="elevated-stack"><div class="elevated-card"><p>The builders are here — and every word in this room is a jewel, lit up and alive. Write below, and watch your own words land as a living board. Send the same object as Mail, a Post, or a Note — its face never changes, only where it goes.</p></div></div></div></div></div>
      <div class="lc-typing" id="typing"><span class="jewel" style="--jc:#7d00e6;--jcg:rgba(125,0,230,.72)"></span><span class="jewel" style="--jc:#7d00e6;--jcg:rgba(125,0,230,.72)"></span><span class="jewel" style="--jc:#7d00e6;--jcg:rgba(125,0,230,.72)"></span></div>
    </div>
   </section>
   <section class="lc-face" id="face-mail"><div class="lc-conv"><div class="lc-facehead"><span class="jewel" style="--jc:#0f52ba;--jcg:rgba(15,82,186,.72)"></span><h3>Smart Mail</h3></div><p class="lc-empty" style="margin-top:0">Your mail lives in the rail — Inbox · Unread · Sent · Scheduled · Smart Posts · Drafts.</p><div id="mail-list"></div></div></section>
   <section class="lc-face" id="face-post"><div class="lc-conv"><div class="lc-facehead"><span class="jewel" style="--jc:#07925f;--jcg:rgba(7,146,95,.72)"></span><h3>Your Feeds</h3></div><p class="lc-empty" style="margin-top:0">What you send as a Post lands on the feed you chose.</p><div id="post-list"></div></div></section>
   <section class="lc-face" id="face-note"><div class="lc-conv"><div class="lc-facehead"><span class="jewel" style="--jc:#d4a017;--jcg:rgba(212,160,23,.72)"></span><h3>Manual Notes</h3></div><p class="lc-empty" style="margin-top:0">Yours, in your Smart Vault — organized automatically, linked to this day. What you send as a Note lands here.</p><div id="note-list"></div></div></section>
  </div>

  <div class="lc-composer" id="composer">
    <div class="lc-crown" id="crown"><img id="crown-img" alt="Your chosen image — it shows first, on top of your message"><button class="lc-iconbtn x" id="crown-x" aria-label="Remove media"><span class="orb sym-orb" style="--s:32px"><svg viewBox="0 0 24 24" width="15" height="15" stroke="#fff" stroke-width="2.4" fill="none"><path d="M5 5l14 14M19 5L5 19"/></svg></span></button></div>
    <input type="file" id="lc-file" accept="image/*" hidden>
    <div class="lc-comp-main">
      <button class="lc-iconbtn" data-open-card="shawn" title="You" aria-label="Your living initial — you, about to write"><span class="orb nb-official" data-letter="S" style="--s:48px"></span></button>
      <div class="lc-comp-right"><div id="blocks"></div></div>
      <button class="lc-iconbtn lc-plusbtn" id="btn-plus" title="Add a block" aria-label="Add a block — adds another block underneath" style="align-self:flex-start"><span class="orb sym-orb" style="--s:48px"><svg viewBox="0 0 24 24" width="22" height="22" stroke="#fff" stroke-width="2.4" fill="none"><path d="M12 4v16M4 12h16"/></svg></span><span class="lc-pluslab">Add a block</span></button>
    </div>
    <div class="lc-underbox">
      <button class="lc-iconbtn" id="btn-emoji" title="Jewels" aria-label="Emoji — the jewel set, underneath the box"><span class="orb sym-orb" style="--s:48px"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="#fff" stroke-width="2"><circle cx="12" cy="12" r="8.5"/><circle cx="9" cy="10" r="1.1" fill="#fff"/><circle cx="15" cy="10" r="1.1" fill="#fff"/><path d="M8 14.5c1.2 1.4 2.6 2 4 2s2.8-.6 4-2"/></svg></span></button>
      <button class="lc-iconbtn" id="btn-media" title="Add image" aria-label="Add image — underneath the box, the right corner. Opens your photo library"><span class="orb sym-orb" style="--s:48px"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M4 18l5.5-5 3.5 3.5L17 12l3 3.5"/></svg></span></button>
    </div>
    <div class="lc-boxctl" id="boxctl">
      <button class="lc-iconbtn" id="btn-later" title="Later — schedule it; it waits in Scheduled" aria-label="Later — schedule this; it waits in Scheduled"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#fff" stroke-width="2"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg></span></button>
      <button class="lc-iconbtn" id="btn-mic" title="Dictate" aria-label="Dictate — speak and your words land in the board"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#fff" stroke-width="2"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/></svg></span></button>
      <button class="lc-iconbtn" id="btn-send" title="Send" aria-label="Send — sends every block you wrote, in order" style="display:none"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#fff" stroke-width="2"><path d="M21 3L10 14M21 3l-7 18-4-7-7-4 18-7z"/></svg></span></button>
    </div>
    <div class="lc-modebanner" id="modebanner" role="status"></div>
    <div class="lc-dest" id="dest-mail"><p class="lab">Mail it to — pick a name, or type one:</p><div class="lc-combo"><input class="lc-search lc-combo-in" id="addr-in" type="text" placeholder="Type a name, or pick from the list" autocomplete="off" aria-label="Mail it to — pick a name, or type one"><div class="lc-combo-list" id="addr-list" hidden></div></div></div>
    <div class="lc-dest" id="dest-post"><p class="lab">You choose where it lands when you send — Personal, Business, or one of your Worlds.</p><div class="lc-mp"><button class="lc-mp-row" id="mp-toggle" type="button" aria-pressed="false"><span class="jewel" style="--jc:#d4a017;--jcg:rgba(212,160,23,.72)"></span><span>Mail + Post — they get the link, never the post</span></button><div id="mp-who" hidden><p class="lab">Mail the link to — pick a name, or type one:</p><div class="lc-combo"><input class="lc-search lc-combo-in" id="mp-in" type="text" placeholder="Type a name, or pick from the list" autocomplete="off" aria-label="Mail the link to — pick a name, or type one"><div class="lc-combo-list" id="mp-list" hidden></div></div></div></div></div>
    <div class="lc-dest" id="dest-note"><p class="lab">Smart Vault · Manual Note · Friday, December 4</p></div>
  </div>

  <nav class="lc-switch" aria-label="One app — choose DM, Mail, Post or Note">
    <button class="lc-mode" data-mode="dm" aria-pressed="true"><span class="orb sym-orb" style="--s:48px;--mc:#8e24aa"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="#fff" stroke-width="2"><path d="M21 12a8 8 0 0 1-8 8H4l2.3-2.9A8 8 0 1 1 21 12z"/><circle cx="9" cy="12" r="1.2" fill="#fff"/><circle cx="13" cy="12" r="1.2" fill="#fff"/></svg></span><span class="cap">DM</span></button>
    <button class="lc-mode" data-mode="mail" aria-pressed="false"><span class="orb sym-orb" style="--s:48px;--mc:#0f52ba"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5L12 13l8.5-6.5"/></svg></span><span class="cap">Mail</span></button>
    <button class="lc-mode" data-mode="post" aria-pressed="false"><span class="orb sym-orb" style="--s:48px;--mc:#07925f"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="#fff" stroke-width="2"><circle cx="12" cy="12" r="1.8" fill="#fff"/><path d="M8.5 15.5a5 5 0 0 1 0-7M15.5 8.5a5 5 0 0 1 0 7M6 18a9.4 9.4 0 0 1 0-12M18 6a9.4 9.4 0 0 1 0 12"/></svg></span><span class="cap">Post</span></button>
    <button class="lc-mode" data-mode="note" aria-pressed="false"><span class="orb sym-orb" style="--s:48px;--mc:#d4a017"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="#fff" stroke-width="2"><path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/></svg></span><span class="cap">Note</span></button>
  </nav>

  </div>
  <div class="lc-panel" id="panel-contacts" role="dialog" aria-label="Active Contacts">
    <div class="lc-crow"><h2 style="flex:1">Active Contacts</h2><button class="lc-iconbtn" data-close aria-label="Close — back to the conversation"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="17" height="17" stroke="#fff" stroke-width="2.4" fill="none"><path d="M5 5l14 14M19 5L5 19"/></svg></span></button></div>
    <input class="lc-search" id="search-contacts" type="search" placeholder="Search active contacts…" aria-label="Search active contacts">
    <div class="scroll2" id="contacts-list"></div>
  </div>

  <div class="lc-panel" id="panel-lists" role="dialog" aria-label="Smart Lists">
    <div class="lc-crow"><h2 style="flex:1">Smart Lists</h2><button class="lc-iconbtn" data-close aria-label="Close — back to the conversation"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="17" height="17" stroke="#fff" stroke-width="2.4" fill="none"><path d="M5 5l14 14M19 5L5 19"/></svg></span></button></div>
    <div id="list-cats" style="margin-bottom:10px"><button class="lc-chip" data-cat="Personal" aria-pressed="true" style="--pc:#8e24aa;--pcg:rgba(142,36,170,.5)">Personal</button><button class="lc-chip" data-cat="Business" aria-pressed="false" style="--pc:#0f52ba;--pcg:rgba(15,82,186,.5)">Business</button><button class="lc-chip" data-cat="Worlds" aria-pressed="false" style="--pc:#d4a017;--pcg:rgba(212,160,23,.5)">Worlds</button></div>
    <input class="lc-search" id="search-network" type="search" placeholder="Search the whole network…" aria-label="Search the whole network">
    <div class="scroll2" id="lists-list"></div>
  </div>

  <div class="lc-panel" id="panel-emoji" role="dialog" aria-label="Emoji — the jewel set">
    <div class="lc-crow"><h2 style="flex:1">Jewels</h2><button class="lc-iconbtn" data-close aria-label="Close — back to the conversation"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="17" height="17" stroke="#fff" stroke-width="2.4" fill="none"><path d="M5 5l14 14M19 5L5 19"/></svg></span></button></div>
    <div class="scroll2"><div class="lc-emoji-grid" id="emoji-grid"></div>
    <p class="sub" style="margin-top:4px">Your phone's set:</p><div class="lc-emoji-sys" id="emoji-sys"></div></div>
  </div>

  <div class="lc-panel" id="panel-card" role="dialog" aria-label="Contact card">
    <div class="lc-crow"><span style="flex:1"></span><button class="lc-iconbtn" data-close aria-label="Close card"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="17" height="17" stroke="#fff" stroke-width="2.4" fill="none"><path d="M5 5l14 14M19 5L5 19"/></svg></span></button></div>
    <div class="scroll2 lc-card" id="card-body"></div>
  </div>
  <div class="lc-panel" id="panel-dest" role="dialog" aria-label="Choose where this goes">
    <div class="lc-crow"><h2 style="flex:1" id="dest-title">Post it where?</h2><button class="lc-iconbtn" data-close aria-label="Close — back to writing"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="17" height="17" stroke="#fff" stroke-width="2.4" fill="none"><path d="M5 5l14 14M19 5L5 19"/></svg></span></button></div>
    <p class="sub" id="dest-sub">Pick the feed — the post lands there the moment you choose.</p>
    <div class="scroll2">
      <button class="lc-person" data-dest="Personal"><span class="jewel" style="--jc:#07925f;--jcg:rgba(7,146,95,.72)"></span><span class="pn">Personal</span><span class="ps" id="dest-sub-personal">Your personal feed</span></button>
      <button class="lc-person" data-dest="Business"><span class="jewel" style="--jc:#0f52ba;--jcg:rgba(15,82,186,.72)"></span><span class="pn">Business</span><span class="ps" id="dest-sub-business">Your business feed</span></button>
      <button class="lc-person" id="dest-world" aria-expanded="false"><span class="jewel" style="--jc:#d4a017;--jcg:rgba(212,160,23,.72)"></span><span class="pn">World</span><span class="ps">Pick your world</span></button>
      <div id="world-list" hidden>
        <button class="lc-person" data-world="Naya Academy"><span class="jewel" style="--jc:#d4a017;--jcg:rgba(212,160,23,.72)"></span><span class="pn">Naya Academy</span><span class="ps">Your world</span></button>
        <button class="lc-person" data-world="AI Masterclass"><span class="jewel" style="--jc:#d4a017;--jcg:rgba(212,160,23,.72)"></span><span class="pn">AI Masterclass</span><span class="ps">Your world</span></button>
        <button class="lc-person" data-world="Fast Action Club"><span class="jewel" style="--jc:#d4a017;--jcg:rgba(212,160,23,.72)"></span><span class="pn">Fast Action Club</span><span class="ps">Your world</span></button>
      </div>
    </div>
  </div>

</div></div>
<script>__ORB_JS__</script>
<script>__APP_JS__</script>
</body></html>'''
orb_js = r'''
/* ===== HARVESTED VERBATIM from Naya Code Set __6: the orb builder (dual-effect orb construction) ===== */
(function(){
function orbHTML(inner){
      return '<span class="cast"></span>' +
             '<span class="back"></span>' +
             '<span class="under"></span>' +
             '<span class="halo"></span>' +
             '<span class="ring ring-outer"><span class="comet-spill"></span><span class="comet-tail"></span><span class="comet-filament"></span><span class="comet-head head-a"></span><span class="comet-head head-b"></span></span>' +
             '<span class="rim"></span>' +
             '<span class="segs"></span>' +
             '<span class="core"><span class="marble"></span><span class="core-shade"></span></span>' +
             '<span class="ring ring-inner"></span>' +
             '<span class="glyph">' + inner + '</span>' +
             '<span class="sheen"></span>' +
             '<span class="ripple"></span>';
    }
function fillOrb(el, inner){
      el.innerHTML = orbHTML(inner);
      var sz = parseFloat(getComputedStyle(el).getPropertyValue('--s')) || 96;
      el.classList.toggle('tiny', sz <= 28);
      return el;
    }
document.querySelectorAll('.orb').forEach(function(el){
  if (el.classList.contains('sym-orb')) {
    var sym = el.querySelector('svg'); var symHTML = sym ? sym.outerHTML : '';
    fillOrb(el, '<span class="sym-glyph">' + symHTML + '</span>'); return;
  }
  var letter = el.getAttribute('data-letter') || 'N';
  fillOrb(el, '<span class="n-letter">' + letter + '</span>');
});
document.querySelectorAll('.orb').forEach(function(el){
  el.addEventListener('pointerdown', function(){ el.classList.add('surging','pressing'); });
  ['pointerup','pointerleave','pointercancel'].forEach(function(ev){ el.addEventListener(ev, function(){ el.classList.remove('surging','pressing'); }); });
});
window.__lcFillOrb = fillOrb;
})();
'''
app_js = r'''
(function(){
"use strict";
var PEOPLE = {
  naya:{letter:'N',alias:'Naya',name:'Naya',from:'NayaNET',match:100,areas:[['Conversation',100],['Intelligence',100],['Building',98]],status:'online',connected:true},
  shawn:{letter:'S',alias:'Shawn',name:'Shawn Vibert',from:'Vancouver',match:100,areas:[['Vision',100],['Building',100]],status:'online',connected:true},
  wrena:{letter:'W',alias:'Wrena',name:'Wrena Narzan',from:'Team Naya',match:95,areas:[['Building',96],['Design',94],['Systems',95]],status:'online',connected:true},
  terra:{letter:'T',alias:'Terra',name:'Terra Narzan',from:'Team Naya',match:88,areas:[['Infrastructure',92],['Building',85]],status:'online',connected:true},
  ruth:{letter:'R',alias:'Ruth',name:'Ruth Narzan',from:'Team Naya',match:88,areas:[['Team',90],['Building',86]],status:'recent',connected:true},
  emesa:{letter:'E',alias:'Emesa',name:'Emesa Narzan',from:'Team Naya',match:84,areas:[['Learning',88],['Building',80]],status:'recent',connected:false},
  jordyn:{letter:'J',alias:'Jordyn',name:'Jordyn',from:'Family',match:77,areas:[['Family',95]],status:'offline',connected:false},
  vera:{letter:'V',alias:'Vera',name:'Vera Narzan',from:'Team Naya',match:93,areas:[['Verification',97],['Building',90]],status:'offline',connected:false},
  resolve:{letter:'R',alias:'Resolve',name:'Resolve Narzan',from:'Team Naya',match:91,areas:[['Systems',93],['Building',89]],status:'offline',connected:false}
};
var ACTIVE = ['naya','wrena','terra','ruth','emesa'];
var LISTS = {Personal:['wrena','ruth','jordyn'],Business:['terra','resolve'],Worlds:['emesa','vera']};
var FEEDS = ['Personal','Business','NayaNET'];
var store = {mail:[],posts:[],notes:[]};
try{ var s = localStorage.getItem('lc-store-v1'); if(s) store = JSON.parse(s); }catch(e){}
function save(){ try{ localStorage.setItem('lc-store-v1', JSON.stringify(store)); }catch(e){} }
if(!store.received){ store.received=[{from:'wrena',cat:'Personal',blocks:['The new boards are in — graphite, elevated, alive. Take a look when you land.'],text:'The new boards are in — graphite, elevated, alive. Take a look when you land.',read:false},{from:'terra',cat:'Business',blocks:['Infrastructure held all night. The rail you asked for is on my list next.'],text:'Infrastructure held all night. The rail you asked for is on my list next.',read:true}]; }
if(!store.scheduled){ store.scheduled=[]; }
if(!store.lastChat){ store.lastChat={}; }
if(!store.pings){ store.pings=[]; }
var dest='dm', addr='wrena', feed='Personal', crown=false, crownSrc=null, rimIdx=3;
var addrName='Wrena', mcat='Personal', mailPost=false, mpAddr='wrena', mpLabel='Wrena', pendingPing=null, curMailCat='inbox', schedItem=null, sheetFor='post', partner='naya';
var MAILCATS=[['inbox','Inbox','#0f52ba'],['unread','Unread','#c62828'],['sent','Sent','#7d00e6'],['scheduled','Scheduled','#d4a017'],['posts','Smart Posts','#07925f'],['drafts','Drafts','#c2410c']];
var SPECTRUM=['#7d00e6','#0f52ba','#07925f','#d4a017','#c2410c','#c62828','#a21caf'];
function esc(t){ return t.replace(/&/g,'&amp;').replace(/</g,'&lt;'); }
function tiles(n){ return String(n).split('').map(function(d){return '<span class="lc-tile">'+d+'</span>';}).join(''); }
function orbHTMLBtn(id,letter,size,extra){ return '<button class="lc-iconbtn" data-open-card="'+id+'" aria-label="'+PEOPLE[id].alias+' card"><span class="orb nb-official" data-letter="'+letter+'" style="--s:'+size+'px"></span></button>'; }

/* ===== THE JEWEL EMOJI SET (item 12): standard Unicode text layer, jewel artwork display layer ===== */
function gemBase(gid){ return '<circle cx="12" cy="12" r="9.5" fill="url(#'+gid+')" stroke="rgba(0,0,0,.4)" stroke-width="1"/><path d="M12 2.5v19M2.5 12h19M5.2 5.2l13.6 13.6M18.8 5.2L5.2 18.8" stroke="rgba(255,255,255,.20)" stroke-width=".7"/><ellipse cx="8" cy="6.6" rx="3.4" ry="1.9" fill="rgba(255,255,255,.42)"/>'; }
function faceSVG(f){ return '<svg viewBox="0 0 24 24" aria-hidden="true">'+gemBase('gGold')+f+'</svg>'; }
var EYE='<ellipse cx="8.6" cy="10.4" rx="1.15" ry="1.6" fill="#402a02"/><ellipse cx="15.4" cy="10.4" rx="1.15" ry="1.6" fill="#402a02"/>';
var HEARTP='M12 20.5C6 15.5 3.5 12 3.5 8.8 3.5 6 5.7 4 8.2 4c1.6 0 3 .8 3.8 2 .8-1.2 2.2-2 3.8-2C18.3 4 20.5 6 20.5 8.8c0 3.2-2.5 6.7-8.5 11.7Z';
function heartSVG(gid){ return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+HEARTP+'" fill="url(#'+gid+')" stroke="rgba(0,0,0,.4)"/><path d="M12 6v13M4.5 9.5c2 1 4.5 1.4 7.5 1.4s5.5-.4 7.5-1.4" stroke="rgba(255,255,255,.22)" stroke-width=".7" fill="none"/><ellipse cx="8" cy="7" rx="2.6" ry="1.5" fill="rgba(255,255,255,.42)"/></svg>'; }
var ART = {
'😀': faceSVG(EYE+'<path d="M7 14.2Q12 19.4 17 14.2Q12 16.6 7 14.2Z" fill="#402a02"/>'),
'😄': faceSVG('<path d="M6.8 10.6q1.8-2 3.6 0M13.6 10.6q1.8-2 3.6 0" stroke="#402a02" stroke-width="1.5" fill="none" stroke-linecap="round"/><path d="M7 13.8Q12 20 17 13.8Q12 16.2 7 13.8Z" fill="#402a02"/><path d="M9.5 16.6q2.5 1.2 5 0" stroke="#ff8a8a" stroke-width="1.4" fill="none"/>'),
'😂': faceSVG('<path d="M6.8 10.6q1.8-2 3.6 0M13.6 10.6q1.8-2 3.6 0" stroke="#402a02" stroke-width="1.5" fill="none" stroke-linecap="round"/><path d="M7.5 14.5Q12 18.6 16.5 14.5Q12 16.4 7.5 14.5Z" fill="#402a02"/><path d="M3.4 12.6c.8 1.2 1 2 .4 2.8-.5.7-1.6.5-2-.3-.4-.9.2-2 1.6-1.5Z" fill="url(#gGem)"/><path d="M20.6 12.6c-.8 1.2-1 2-.4 2.8.5.7 1.6.5 2-.3.4-.9-.2-2-1.6-1.5Z" fill="url(#gGem)"/>'),
'🙂': faceSVG(EYE+'<path d="M8 14.8Q12 17.4 16 14.8" stroke="#402a02" stroke-width="1.6" fill="none" stroke-linecap="round"/>'),
'😉': faceSVG('<ellipse cx="8.6" cy="10.4" rx="1.15" ry="1.6" fill="#402a02"/><path d="M13.8 10.4h3.2" stroke="#402a02" stroke-width="1.5" stroke-linecap="round"/><path d="M8 14.8Q12 17.4 16 14.8" stroke="#402a02" stroke-width="1.6" fill="none" stroke-linecap="round"/>'),
'😍': faceSVG('<path d="M8.6 12.6C6.9 11 6.2 9.8 6.2 8.7c0-1 .8-1.7 1.7-1.7.3 0 .6.1.7.3.1-.2.4-.3.7-.3 1 0 1.7.7 1.7 1.7 0 1.1-.7 2.3-2.4 3.9Z" fill="url(#gRed)"/><path d="M15.4 12.6c-1.7-1.6-2.4-2.8-2.4-3.9 0-1 .8-1.7 1.7-1.7.3 0 .6.1.7.3.1-.2.4-.3.7-.3 1 0 1.7.7 1.7 1.7 0 1.1-.7 2.3-2.4 3.9Z" fill="url(#gRed)"/><path d="M8 14.8Q12 17.4 16 14.8" stroke="#402a02" stroke-width="1.6" fill="none" stroke-linecap="round"/>'),
'😎': faceSVG('<path d="M4 9.2h16l-.7 3.4c-.2 1.2-1.2 2-2.4 2h-2.2c-1 0-1.9-.6-2.3-1.5l-.4-.9-.4.9c-.4.9-1.3 1.5-2.3 1.5H7.1c-1.2 0-2.2-.8-2.4-2L4 9.2Z" fill="#14161c" stroke="rgba(255,255,255,.35)" stroke-width=".7"/><path d="M8.4 16.8Q12 18.8 15.6 16.8" stroke="#402a02" stroke-width="1.6" fill="none" stroke-linecap="round"/>'),
'😮': faceSVG(EYE+'<ellipse cx="12" cy="15.8" rx="2" ry="2.6" fill="#402a02"/><ellipse cx="12" cy="16.6" rx="1" ry="1.3" fill="#8a4b12"/>'),
'😢': faceSVG(EYE+'<path d="M8 17.6Q12 15 16 17.6" stroke="#402a02" stroke-width="1.6" fill="none" stroke-linecap="round"/><path d="M6.4 12.8c.7 1.1.9 1.9.3 2.6-.5.6-1.4.4-1.8-.3-.4-.8.2-1.8 1.5-1.3Z" fill="url(#gGem)"/>'),
'❤️': heartSVG('gRed'), '💜': heartSVG('gPurple'), '💙': heartSVG('gBlue'), '💚': heartSVG('gGreen'),
'👍': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 21.5v-10H4.5v10H7Z" fill="url(#gBlue)" stroke="rgba(0,0,0,.4)"/><path d="M7 11.5 12.2 4c1.7.2 2.7 1.5 2.4 3.2L14 10.5h4.6c1.3 0 2.2 1.2 1.9 2.5l-.8 5.6c-.2 1.3-1.3 2.3-2.7 2.3H7v-9.4Z" fill="url(#gGold)" stroke="rgba(0,0,0,.4)"/><ellipse cx="11" cy="7.6" rx="2.6" ry="1.3" fill="rgba(255,255,255,.4)"/></svg>',
'👎': '<svg viewBox="0 0 24 24" aria-hidden="true"><g transform="translate(0 24) scale(1 -1)"><path d="M7 21.5v-10H4.5v10H7Z" fill="url(#gBlue)" stroke="rgba(0,0,0,.4)"/><path d="M7 11.5 12.2 4c1.7.2 2.7 1.5 2.4 3.2L14 10.5h4.6c1.3 0 2.2 1.2 1.9 2.5l-.8 5.6c-.2 1.3-1.3 2.3-2.7 2.3H7v-9.4Z" fill="url(#gGold)" stroke="rgba(0,0,0,.4)"/></g></svg>',
'🙏': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11.4 21.5C8 18.8 6.2 14.9 6.4 10.6L7 4.8c.1-1 .8-1.6 1.6-1.4.7.1 1.1.8 1.2 1.6l1.6 6.4v10.1Z" fill="url(#gGold)" stroke="rgba(0,0,0,.4)"/><path d="M12.6 21.5c3.4-2.7 5.2-6.6 5-10.9L17 4.8c-.1-1-.8-1.6-1.6-1.4-.7.1-1.1.8-1.2 1.6l-1.6 6.4v10.1Z" fill="url(#gGold)" stroke="rgba(0,0,0,.4)"/><path d="M4 21.5h16l-1-3.4H5L4 21.5Z" fill="url(#gBlue)" stroke="rgba(0,0,0,.4)"/></svg>',
'👏': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 20.8C6 18.6 4.8 15.4 5.4 11.8L6.6 5.6c.2-1 1-1.6 1.9-1.4.8.2 1.3 1 1.2 1.9L10.5 12l1.3 5.4c.3 1.4-.4 2.8-1.7 3.2-.6.2-1.1.1-1.6-.2Z" fill="url(#gGold)" stroke="rgba(0,0,0,.4)" transform="rotate(-8 9 12)"/><path d="M15.5 20.8c2.5-2.2 3.7-5.4 3.1-9L17.4 5.6c-.2-1-1-1.6-1.9-1.4-.8.2-1.3 1-1.2 1.9L13.5 12l-1.3 5.4c-.3 1.4.4 2.8 1.7 3.2.6.2 1.1.1 1.6-.2Z" fill="url(#gGold)" stroke="rgba(0,0,0,.4)" transform="rotate(8 15 12)"/><path d="M12 2.2v2.4M5.4 3.6l1.4 2M18.6 3.6l-1.4 2" stroke="#ffd94d" stroke-width="1.4" stroke-linecap="round"/></svg>',
'🔥': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.6c.6 3.4-1 5.2-2.3 6.9C8.4 11.2 7 13 7 15.6A5.2 5.2 0 0 0 12.2 21a5.4 5.4 0 0 0 5.3-5.6c0-2.2-1.1-3.8-2.1-5.2-.4 1-1 1.7-1.9 2.1.3-3.3-.3-6.9-1.5-9.7Z" fill="url(#gFire)" stroke="rgba(0,0,0,.35)"/><path d="M12.2 21a3 3 0 0 1-3-3.1c0-1.5.8-2.6 1.6-3.7.5-.7 1-1.4 1.2-2.3 1.1 1.3 2.2 2.9 2.2 4.9A3.1 3.1 0 0 1 12.2 21Z" fill="url(#gGold)"/></svg>',
'⭐': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.3L12 17.1l-5.7 3.1 1.2-6.3L2.8 9.5l6.4-.8L12 2.8Z" fill="url(#gGold)" stroke="rgba(0,0,0,.4)"/><path d="M12 3.4v13.2M3.4 9.7l17.2.4M6.8 19.4 17.8 6" stroke="rgba(255,255,255,.22)" stroke-width=".7"/></svg>',
'✨': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11 3c.5 4.8 1.6 6.9 6.5 8-4.9 1.1-6 3.2-6.5 8-.5-4.8-1.6-6.9-6.5-8C9.4 9.9 10.5 7.8 11 3Z" fill="url(#gGold)" stroke="rgba(0,0,0,.3)"/><path d="M18.6 13.6c.3 2.4.8 3.5 3.2 4-2.4.5-2.9 1.6-3.2 4-.3-2.4-.8-3.5-3.2-4 2.4-.5 2.9-1.6 3.2-4Z" fill="url(#gGem)"/></svg>',
'💎': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3.5h10L21 9l-9 11.5L3 9l4-5.5Z" fill="url(#gGem)" stroke="rgba(0,0,0,.4)"/><path d="M3 9h18M7 3.5L9.5 9 12 20.5 14.5 9 17 3.5M9.5 9h5" stroke="rgba(255,255,255,.35)" stroke-width=".8" fill="none"/><ellipse cx="8.6" cy="6" rx="2.4" ry="1.1" fill="rgba(255,255,255,.45)"/></svg>',
'🌙': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 15.8A8.6 8.6 0 0 1 8.2 4 8.8 8.8 0 1 0 20 15.8Z" fill="url(#gGold)" stroke="rgba(0,0,0,.4)"/><path d="M17.5 4.2c.2 1.7.7 2.5 2.3 2.9-1.6.4-2.1 1.2-2.3 2.9-.2-1.7-.7-2.5-2.3-2.9 1.6-.4 2.1-1.2 2.3-2.9Z" fill="url(#gGem)"/></svg>',
'☀️': '<svg viewBox="0 0 24 24" aria-hidden="true"><g stroke="#d4a017" stroke-width="1.8" stroke-linecap="round"><path d="M12 2.8v2.6M12 18.6v2.6M2.8 12h2.6M18.6 12h2.6M5.2 5.2l1.8 1.8M17 17l1.8 1.8M18.8 5.2 17 7M7 17l-1.8 1.8"/></g><circle cx="12" cy="12" r="5.2" fill="url(#gGold)" stroke="rgba(0,0,0,.35)"/><ellipse cx="10" cy="9.8" rx="2.2" ry="1.3" fill="rgba(255,255,255,.45)"/></svg>'
};
function jewelize(text){ var out='', buf=''; var chars=[...text]; for(var i=0;i<chars.length;i++){ var ch=chars[i]; if((ch==='\u2764'||ch==='\u2600') && chars[i+1]==='\uFE0F'){ ch=ch+'\uFE0F'; i++; } if(ART[ch]){ out+=esc(buf); buf=''; out+='<span class="lc-jewel" role="img" aria-label="jewel emoji">'+ART[ch]+'<span class="raw" aria-hidden="true">'+ch+'</span></span>'; } else buf+=ch; } return out+esc(buf); }

function msgBoard(who, text, c, withHead, arrive, crownHere, delay){
  var p=PEOPLE[who];
  var b=document.createElement('div'); b.className='gboard-rboard lc-msg'+(arrive?' arrive':'');
  b.style.setProperty('--dc',c); b.style.setProperty('--rim-delay',(delay||0)+'s');
  b.innerHTML=(withHead?'<div class="gboard-head"><span class="jewel" style="--jc:'+c+';--jcg:'+c+'"></span><h3>'+p.alias+'</h3></div>':'')+
   '<div class="gboard-body"><div class="elevated-stack"><div class="elevated-card">'+(crownHere&&crownSrc?'<div style="width:100%"><img src="'+crownSrc+'" alt="" style="width:100%;height:auto;display:block;border-radius:12px;margin-bottom:8px"></div>':'')+'<p>'+jewelize(text)+'</p></div></div></div>';
  return b;
}
/* One sent object = one group: the sender's orb once, then one board per written block,
   in order, head strip on the first board only (design §6 grouping). */
function msgGroup(side, who, blocksArr, arrive){
  var p=PEOPLE[who]; var c=SPECTRUM[rimIdx++ % SPECTRUM.length];
  var row=document.createElement('div'); row.className='lc-row '+(side==='mine'?'mine':'them');
  row.innerHTML=orbHTMLBtn(who,p.letter,48);
  var col=document.createElement('div'); col.className='lc-msgcol';
  blocksArr.forEach(function(t,i){ col.appendChild(msgBoard(who,t,c,i===0,arrive&&i===0,crown&&side==='mine'&&i===0,-7*i)); });
  row.appendChild(col);
  return row;
}
function wireOrbs(root){ root.querySelectorAll('.orb:not([data-filled])').forEach(function(el){ el.setAttribute('data-filled','1');
  if(el.classList.contains('sym-orb')){ var sym=el.querySelector('svg'); window.__lcFillOrb(el,'<span class="sym-glyph">'+(sym?sym.outerHTML:'')+'</span>'); }
  else window.__lcFillOrb(el,'<span class="n-letter">'+(el.getAttribute('data-letter')||'N')+'</span>');
  el.addEventListener('pointerdown',function(){el.classList.add('surging','pressing');});
  ['pointerup','pointerleave','pointercancel'].forEach(function(ev){el.addEventListener(ev,function(){el.classList.remove('surging','pressing');});});
});}
function wireCards(root){ root.querySelectorAll('[data-open-card]').forEach(function(b){ if(b.dataset.wired) return; b.dataset.wired='1'; b.addEventListener('click',function(){ openCard(b.getAttribute('data-open-card')); }); }); }
/* ---- composer blocks ---- */
var blocksEl=document.getElementById('blocks');
var boxctl=document.getElementById('boxctl');
var FOCUSC=[['#7d00e6','rgba(125,0,230,.5)'],['#0f52ba','rgba(15,82,186,.5)'],['#07925f','rgba(7,146,95,.5)'],['#d4a017','rgba(212,160,23,.5)'],['#c2410c','rgba(194,65,12,.5)'],['#c62828','rgba(198,40,40,.5)'],['#a21caf','rgba(162,28,175,.5)']];
/* Dictation + Send live INSIDE the typing box, at its end: the control row seats itself
   inside the last block's card, and moves down as blocks are added underneath. */
function placeCtl(){ var cards=blocksEl.querySelectorAll('.elevated-card'); if(cards.length) cards[cards.length-1].appendChild(boxctl); }
function addBlock(text){
  var d=document.createElement('div'); d.className='gboard-rboard lc-block';
  var fc=FOCUSC[blocksEl.children.length % FOCUSC.length]; d.style.setProperty('--fc',fc[0]); d.style.setProperty('--fcg',fc[1]);
  d.innerHTML='<div class="gboard-body"><div class="elevated-stack"><div class="elevated-card" style="width:100%"><textarea rows="1" placeholder="Write…" aria-label="Message block">'+(text?esc(text):'')+'</textarea></div></div></div>';
  blocksEl.appendChild(d);
  placeCtl();
  var ta=d.querySelector('textarea');
  ta.addEventListener('input',function(){ ta.style.height='auto'; ta.style.height=ta.scrollHeight+'px'; syncSend(); renderRailCounts(); });
  if(text){ ta.style.height='auto'; ta.style.height=ta.scrollHeight+'px'; }
  return ta;
}
addBlock('');
function composerBlocks(){ return Array.prototype.map.call(blocksEl.querySelectorAll('textarea'),function(t){return t.value.trim();}).filter(Boolean); }
function composerText(){ return composerBlocks().join('\n'); }
var sendBtn=document.getElementById('btn-send');
function syncSend(){ sendBtn.style.display = composerText() ? '' : 'none'; }
document.getElementById('btn-plus').addEventListener('click',function(){ var ta=addBlock(''); ta.focus(); ta.scrollIntoView({block:'nearest'}); });
document.getElementById('btn-media').addEventListener('click',function(){ document.getElementById('lc-file').click(); });
document.getElementById('lc-file').addEventListener('change',function(){ var f=this.files&&this.files[0]; if(!f) return; var rd=new FileReader(); rd.onload=function(){ crownSrc=rd.result; crown=true; var im=document.getElementById('crown-img'); im.src=crownSrc; document.getElementById('crown').classList.add('on'); }; rd.readAsDataURL(f); this.value=''; });
document.getElementById('crown-x').addEventListener('click',function(){ crown=false; crownSrc=null; document.getElementById('crown-img').removeAttribute('src'); document.getElementById('crown').classList.remove('on'); });
/* ---- destinations ---- */
function resolvePerson(label){ var t=(label||'').trim().toLowerCase(); if(!t) return null; var hit=null; Object.keys(PEOPLE).forEach(function(id){ if(PEOPLE[id].alias.toLowerCase()===t) hit=id; }); return hit; }
function buildCombo(inId, listId, onPick){
  var inp=document.getElementById(inId), list=document.getElementById(listId);
  function renderList(){ var f=inp.value.trim().toLowerCase(); list.innerHTML='';
    Object.keys(PEOPLE).forEach(function(id){ if(id==='shawn') return; var p=PEOPLE[id];
      if(f && p.alias.toLowerCase().indexOf(f)<0) return;
      var b=document.createElement('button'); b.type='button'; b.className='lc-person';
      b.innerHTML='<span class="orb nb-official" data-letter="'+p.letter+'" style="--s:40px"></span><span class="pn">'+p.alias+'</span><span class="ps'+(p.status==='recent'?' recent':'')+'">'+(p.status==='online'?'online now':p.status==='recent'?'recent':'')+'</span>';
      b.addEventListener('click',function(){ inp.value=p.alias; list.hidden=true; onPick(id, p.alias); });
      list.appendChild(b); });
    wireOrbs(list); list.hidden = !list.children.length; }
  inp.addEventListener('focus', renderList);
  inp.addEventListener('input', function(){ renderList(); onPick(resolvePerson(inp.value), inp.value.trim()); });
  inp.addEventListener('blur', function(){ setTimeout(function(){ list.hidden=true; }, 200); });
}
buildCombo('addr-in','addr-list', function(id, label){ if(id){ addr=id; addrName=PEOPLE[id].alias; } else { addr='custom'; addrName=label; } updateBanner(); });
buildCombo('mp-in','mp-list', function(id, label){ if(id){ mpAddr=id; mpLabel=PEOPLE[id].alias; } else { mpAddr=null; mpLabel=label; } });
var mpToggle=document.getElementById('mp-toggle');
mpToggle.addEventListener('click', function(){ mailPost=!mailPost; mpToggle.setAttribute('aria-pressed', mailPost?'true':'false'); document.getElementById('mp-who').hidden=!mailPost; });
/* The destination banner: the mode's face, stated inside the composer where the citizen
   is writing — unmistakable at a glance (Mail → who it goes to · Post → which feed ·
   Note → the Vault). DM needs no banner: the conversation itself is the face. */
var banner=document.getElementById('modebanner');
var MODEC={mail:'#0f52ba',post:'#07925f',note:'#d4a017'};
function updateBanner(){ if(dest==='dm'){ banner.className='lc-modebanner'; banner.innerHTML=''; return; }
  var c=MODEC[dest]; banner.style.setProperty('--bc',c); banner.style.setProperty('--bcg',c+'66');
  var txt = dest==='mail' ? 'Mail — to '+(addrName||PEOPLE[addr].alias) : dest==='post' ? 'Post — you pick the feed when you send' : 'Note — files itself into your Smart Vault';
  banner.innerHTML='<span class="jewel" style="--jc:'+c+';--jcg:'+c+'"></span><span>'+txt+'</span>'; banner.classList.add('on'); }
function setDest(d){ dest=d;
  document.getElementById('dest-mail').classList.toggle('on', d==='mail');
  document.getElementById('dest-post').classList.toggle('on', d==='post');
  document.getElementById('dest-note').classList.toggle('on', d==='note');
  updateBanner();
}
/* ---- the jewel picker ---- */
(function(){ var grid=document.getElementById('emoji-grid'), sys=document.getElementById('emoji-sys');
  function insert(ch){ var tas=blocksEl.querySelectorAll('textarea'); var ta=tas[tas.length-1]; if(!ta) return;
    try{ ta.setRangeText(ch, ta.selectionStart, ta.selectionEnd, 'end'); }catch(e){ ta.value+=ch; }
    ta.focus(); syncSend(); openPanel(null); }
  Object.keys(ART).forEach(function(ch){ var b=document.createElement('button'); b.className='lc-emoji-btn'; b.title=ch; b.setAttribute('aria-label','Insert '+ch); b.innerHTML=ART[ch]; b.addEventListener('click',function(){ insert(ch); }); grid.appendChild(b); });
  ['🦄','🐢','🍕','🚀'].forEach(function(ch){ var b=document.createElement('button'); b.className='lc-emoji-btn'; b.textContent=ch; b.title=ch+' — your phone\u2019s set'; b.setAttribute('aria-label','Insert '+ch+' (phone set)'); b.addEventListener('click',function(){ insert(ch); }); sys.appendChild(b); });
  document.getElementById('btn-emoji').addEventListener('click',function(){ openPanel('panel-emoji'); });
})();
/* ---- dictation: speak, and the words land in the board ---- */
(function(){ var btn=document.getElementById('btn-mic'); var orb=btn.querySelector('.orb');
  var SR=window.SpeechRecognition||window.webkitSpeechRecognition; var rec=null, live=false;
  function done(){ live=false; orb.classList.remove('surging'); btn.setAttribute('aria-label','Dictate — speak and your words land in the board'); }
  btn.addEventListener('click',function(){
    if(!SR){ btn.title='Dictation is not available in this browser'; return; }
    if(live&&rec){ try{rec.stop();}catch(e){} return; }
    rec=new SR(); rec.interimResults=false; rec.continuous=false;
    rec.onresult=function(ev){ var t=''; for(var i=0;i<ev.results.length;i++) t+=ev.results[i][0].transcript;
      var tas=blocksEl.querySelectorAll('textarea'); var ta=tas[tas.length-1]; if(ta){ ta.value=(ta.value?ta.value+' ':'')+t.trim(); syncSend(); } };
    rec.onend=done; rec.onerror=done;
    try{ rec.start(); live=true; orb.classList.add('surging'); btn.setAttribute('aria-label','Listening — tap to stop'); }catch(e){ done(); }
  });
})();
/* ---- the day line clock: live time, green ---- */
(function(){ function tick(){ var el=document.getElementById('lc-clock'); if(!el) return; var d=new Date(); var h=d.getHours()%12||12; el.textContent=h+':'+String(d.getMinutes()).padStart(2,'0')+' '+(d.getHours()>=12?'PM':'AM'); } tick(); setInterval(tick,20000); })();
/* ---- read-back faces ---- */
function rb(listId, items, emptyMsg, fmt){ var el=document.getElementById(listId); if(!items.length){ el.innerHTML='<p class="lc-empty">'+emptyMsg+'</p>'; return; }
  el.innerHTML=items.map(fmt).join(''); }
function blocksHTML(m){ return (m.blocks||[m.text]).map(function(b){ return '<p>'+jewelize(b)+'</p>'; }).join(''); }
  var SP_SECTIONS=[['In a Nutshell','#7d00e6'],['Child Note','#0f52ba'],['Grandma Note','#07925f'],['What It Means','#d4a017'],['Why It Matters','#c2410c'],['How to Apply','#c62828'],["What's In It For You",'#a21caf']];
  var SP_STAR='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.3L12 17.1l-5.7 3.1 1.2-6.3L2.8 9.5l6.4-.8L12 2.8Z"/></svg>';
  var SP_LINK='<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M10 14a5 5 0 0 0 7.1 0l2.8-2.8a5 5 0 0 0-7-7.1L11.2 5.8"/><path d="M14 10a5 5 0 0 0-7.1 0L4.1 12.8a5 5 0 0 0 7 7.1l1.7-1.7"/></svg>';
  var SP_BUBBLE='<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-8 8H4l2.3-2.9A8 8 0 1 1 21 12Z"/></svg>';
  function spTiles(n, c){ return String(Math.max(0, n)).split('').map(function(d){ return '<span class="lc-tile" style="--tc:'+c+'">'+d+'</span>'; }).join(''); }
  function flashBtn(b, msg){ var o=b.innerHTML; b.innerHTML='<span style="font-size:17px">'+msg+'</span>'; setTimeout(function(){ b.innerHTML=o; }, 1500); }
  function spSections(m){ var bs=(m.blocks&&m.blocks.length)?m.blocks:[m.text]; return bs.slice(0, SP_SECTIONS.length).map(function(b, i){ var s=SP_SECTIONS[i]; return '<section class="elevated-card lc-sp-sec'+(i===0?' lc-sp-nut':'')+'"><h4><span class="jewel" style="--jc:'+s[1]+';--jcg:'+s[1]+'"></span>'+s[0]+'</h4><p>'+jewelize(b)+'</p></section>'; }).join(''); }
  function smartPostHTML(m, idx){
    var pid = m.ts? ('spost-'+m.ts) : ('spost-old'+idx);
    var love=(m.loveBase||0)+(m.loved?1:0), like=(m.likeBase||0)+(m.liked?1:0);
    var stars=''; for(var i=1;i<=5;i++){ stars+='<button type="button" class="lc-sp-star'+(i<=(m.rating||0)?' on':'')+'" data-sp-act="rate" data-v="'+i+'" aria-label="Rate '+i+' of 5" aria-pressed="'+(i===(m.rating||0)?'true':'false')+'">'+SP_STAR+'</button>'; }
    var comments=(m.comments||[]).map(function(c){ var p=PEOPLE[c.who]||PEOPLE.shawn; return '<div class="lc-sp-comment">'+orbHTMLBtn(c.who, p.letter, 36)+'<div class="elevated-card lc-sp-cbub"><p class="who">'+esc(p.alias)+'</p><p>'+jewelize(c.text)+'</p></div></div>'; }).join('');
    return '<article class="gboard-rboard lc-msg lc-sp" id="'+pid+'" data-idx="'+idx+'" style="--dc:#07925f;--rim-delay:-7s">'
      +'<div class="gboard-head"><span class="jewel" style="--jc:#07925f;--jcg:rgba(7,146,95,.72)"></span><h3>Shawn</h3>'+orbHTMLBtn('shawn','S',48)+'</div>'
      +'<div class="gboard-body"><p class="lc-sp-feedline"><b>Smart Post</b> · '+esc(m.feed)+' feed · Friday, December 4</p>'
      +'<div class="elevated-stack">'+(m.img? '<div class="elevated-card lc-sp-imgcard"><img src="'+m.img+'" alt="The picture on this post"></div>' : '')+spSections(m)+'</div>'
      +'<div class="lc-sp-rate"><span class="lc-sp-ratelab">Rate the Intelligence</span>'+stars+'</div>'
      +'<div class="lc-sp-social">'
      +'<button type="button" class="lc-pill lc-sp-act" data-sp-act="love" aria-pressed="'+(m.loved?'true':'false')+'" style="--pc:#c62828;--pcg:rgba(198,40,40,.45)">'+heartSVG('gRed')+'<span>Love</span>'+spTiles(love,'#c62828')+'</button>'
      +'<button type="button" class="lc-pill lc-sp-act" data-sp-act="like" aria-pressed="'+(m.liked?'true':'false')+'" style="--pc:#0f52ba;--pcg:rgba(15,82,186,.45)">'+ART['👍']+'<span>Like</span>'+spTiles(like,'#0f52ba')+'</button>'
      +'<button type="button" class="lc-pill lc-sp-act" data-sp-act="comment" aria-expanded="false" style="--pc:#07925f;--pcg:rgba(7,146,95,.45)">'+SP_BUBBLE+'<span>Comment</span>'+spTiles((m.comments||[]).length,'#07925f')+'</button>'
      +'<button type="button" class="lc-pill lc-sp-act" data-sp-act="share" style="--pc:#d4a017;--pcg:rgba(212,160,23,.45)">'+SP_LINK+'<span>Share</span></button>'
      +'</div>'
      +'<div class="lc-sp-comments">'+comments+'</div>'
      +'<div class="lc-sp-cbox"><textarea rows="2" placeholder="Write a comment…" aria-label="Write a comment"></textarea><button type="button" class="lc-pill" data-sp-act="postcomment" style="--pc:#07925f;--pcg:rgba(7,146,95,.45)">Post</button></div>'
      +'</div></article>';
  }
  function spPing(m, label){ store.pings=store.pings||[]; store.pings.push({feed:m.feed, ts:m.ts||null, label:label||null}); save(); renderPings(); }
  function renderPings(){ var conv=document.getElementById('conv'); if(!conv) return;
    conv.querySelectorAll('.lc-pingrow').forEach(function(r){ r.remove(); });
    (store.pings||[]).forEach(function(pg){
      var txt = pg.label? ('Shawn posted to the '+pg.feed+' feed and mailed '+pg.label+' the link — the post itself never travels.')
                        : ('Shawn shared a post from the '+pg.feed+' feed — here is its link; the post itself never travels.');
      var row=msgGroup('them','naya',[txt],true); row.classList.add('lc-pingrow');
      var card=row.querySelector('.elevated-card'); if(!card) return;
      var chip=document.createElement('button'); chip.type='button'; chip.className='lc-pill lc-sp-linkchip';
      chip.style.setProperty('--pc','#d4a017'); chip.style.setProperty('--pcg','rgba(212,160,23,.45)');
      chip.innerHTML=SP_LINK+'<span>'+esc(pg.feed)+' feed — see the post</span>';
      chip.addEventListener('click', function(){ setMode('post'); setTimeout(function(){ var t=pg.ts? document.getElementById('spost-'+pg.ts) : null; if(t){ t.scrollIntoView({block:'center'}); t.classList.remove('lc-sp-flash'); void t.offsetWidth; t.classList.add('lc-sp-flash'); } },80); });
      card.appendChild(chip); wireOrbs(row); wireCards(row);
      conv.insertBefore(row, document.getElementById('typing'));
    }); }
  function catCount(c){ if(c==='inbox') return store.received.length; if(c==='unread') return store.received.filter(function(m){ return !m.read; }).length; if(c==='sent') return store.mail.length; if(c==='scheduled') return store.scheduled.length; if(c==='posts') return store.posts.length; if(c==='drafts') return composerBlocks().length?1:0; return 0; }
  function renderRailCounts(){ MAILCATS.forEach(function(c){ var s=document.getElementById('railn-'+c[0]); if(s){ var n=catCount(c[0]); s.innerHTML = n? spTiles(n, c[2]) : ''; } });
    var un=catCount('unread'); var badge=document.getElementById('rail-badge'); if(badge){ badge.hidden=!un; badge.textContent=un||''; } }
  function renderRailPressed(){ document.querySelectorAll('.lc-railrow').forEach(function(b){ b.setAttribute('aria-pressed', b.getAttribute('data-cat')===curMailCat?'true':'false'); }); }
  function setCat(c){ curMailCat=c; renderRailPressed(); renderMailView(); }
  function mailCard(head, m, meta){ return '<div class="lc-readback"><h3>'+head+'</h3>'+(m.img? '<img src="'+m.img+'" alt="" style="width:100%;height:auto;display:block;border-radius:10px;margin-bottom:8px">' : '')+blocksHTML(m)+'<p class="meta">'+meta+'</p></div>'; }
  function renderMailView(){ var el=document.getElementById('mail-list'); if(!el) return; var h='';
    if(curMailCat==='inbox'||curMailCat==='unread'){ var items=store.received.filter(function(m){ return curMailCat==='inbox' || !m.read; });
      h = items.length? items.map(function(m){ var p=PEOPLE[m.from]||{alias:m.from}; return '<div class="lc-readback lc-inbox'+(m.read?'':' unread')+'" data-inbox="'+store.received.indexOf(m)+'" tabindex="0" role="button" aria-label="Mail from '+esc(p.alias)+(m.read?'':', unread')+'"><h3>'+(m.read?'':'<span class="jewel" style="--jc:#c62828;--jcg:#c62828"></span> ')+'From '+esc(p.alias)+' · '+esc(m.cat||'Personal')+' mail</h3>'+blocksHTML(m)+'<p class="meta">'+(m.read?'Read':'Unread — tap to mark read')+' · Friday, December 4</p></div>'; }).join('') : '<p class="lc-empty">'+(curMailCat==='unread'?'Nothing unread — you are caught up.':'Your inbox is empty.')+'</p>'; }
    else if(curMailCat==='sent'){ h = store.mail.length? store.mail.map(function(m){ var p=PEOPLE[m.to]||{alias:m.toName||'Someone'}; return mailCard('To '+esc(p.alias)+' · '+esc(m.cat||'Personal')+' mail', m, 'Delivered · Friday, December 4'); }).join('') : '<p class="lc-empty">No mail sent yet — write above, choose MAIL, send.</p>'; }
    else if(curMailCat==='scheduled'){ h = store.scheduled.length? store.scheduled.map(function(m, i){ return '<div class="lc-readback"><h3>'+(m.kind==='post'?'Post':'Mail')+' · scheduled</h3>'+blocksHTML(m)+'<p class="meta">'+(m.kind==='mail'?('To '+(m.toName||'—')+' · '):'')+'Waiting for you to send it</p><button type="button" class="lc-pill" data-sendnow="'+i+'" style="--pc:#d4a017;--pcg:rgba(212,160,23,.45)">Send now</button></div>'; }).join('') : '<p class="lc-empty">Nothing scheduled — write something, tap the clock in the box, and it waits here.</p>'; }
    else if(curMailCat==='drafts'){ var bs=composerBlocks(); h = bs.length? '<div class="lc-readback"><h3>Draft · in the composer now</h3>'+bs.map(function(b){ return '<p>'+jewelize(b)+'</p>'; }).join('')+'<p class="meta">'+bs.length+(bs.length===1?' block':' blocks')+' · unsent</p><button type="button" class="lc-pill" data-gowrite="1" style="--pc:#c2410c;--pcg:rgba(194,65,12,.45)">Back to writing</button></div>' : '<p class="lc-empty">No draft — what you write in the composer waits here until you send it.</p>'; }
    el.innerHTML=h; wireOrbs(el); wireCards(el); }
function renderStores(){
  rb('post-list', store.posts, 'No posts yet — write above, choose POST, send.', function(m, i){ return smartPostHTML(m, i); });
  var pl=document.getElementById('post-list'); wireOrbs(pl); wireCards(pl);
  var pintro=document.querySelector('#face-post .lc-empty'); if(pintro) pintro.style.display = store.posts.length? 'none' : '';
  rb('note-list', store.notes, 'No Manual Notes yet — write above, choose NOTE, send.', function(m){ return '<div class="lc-readback"><h3>Manual Note · filed under '+m.cat+'</h3>'+blocksHTML(m)+'<p class="meta">Smart Vault · Friday, December 4</p></div>'; });
  renderMailView(); renderRailCounts();
}
renderStores();
/* ---- send ---- */
function doSend(){
  var blocks, text, img=null, fromSched=false;
  if(schedItem){ blocks=schedItem.blocks; text=schedItem.text; img=schedItem.img||null; fromSched=true; }
  else { blocks=composerBlocks(); if(!blocks.length) return; text=blocks.join('\n'); img=(crown&&crownSrc)?crownSrc:null; }
  var eff = fromSched? schedItem.kind : dest;
  if(eff==='dm'){ store.lastChat=store.lastChat||{}; store.lastChat[partner]=Date.now(); var conv=document.getElementById('conv'); var row=msgGroup('mine','shawn',blocks,true); conv.insertBefore(row, document.getElementById('typing')); wireOrbs(row); wireCards(row); }
  if(eff==='mail'){ store.mail.unshift({to:fromSched?schedItem.to:addr, toName:fromSched?schedItem.toName:addrName, cat:mcat, blocks:blocks, text:text, img:img}); }
  if(eff==='post'){ store.posts.unshift({feed:feed, blocks:blocks, text:text, img:img, ts:Date.now(), rating:0, loved:false, liked:false, loveBase:0, likeBase:0, comments:[]}); if(mailPost && !fromSched && mpLabel) pendingPing={post:store.posts[0], label:mpLabel}; }
  if(eff==='note'){ store.notes.unshift({blocks:blocks,text:text,cat:'Personal'}); }
  if(fromSched){ var si=store.scheduled.indexOf(schedItem); if(si>=0) store.scheduled.splice(si,1); schedItem=null; }
  save(); renderStores();
  if(pendingPing){ spPing(pendingPing.post, pendingPing.label); pendingPing=null; }
  if(!fromSched){ document.getElementById('mp-who').hidden=true; document.querySelectorAll('.lc-combo-list').forEach(function(l){ l.hidden=true; }); blocksEl.innerHTML=''; addBlock(''); crown=false; crownSrc=null; document.getElementById('crown-img').removeAttribute('src'); document.getElementById('crown').classList.remove('on'); syncSend(); }
  if(eff==='mail'){ setMode('mail'); setCat('sent'); } else if(eff==='post'){ setMode('post'); } else if(eff==='note'){ setMode('note'); }
  var sc=document.getElementById('scroll'); if(eff==='dm'){ sc.scrollTop=sc.scrollHeight; }
  if(eff==='dm'){ var ty=document.getElementById('typing'); ty.classList.add('on');
    setTimeout(function(){ ty.classList.remove('on'); var conv2=document.getElementById('conv'); var r=msgGroup('them',partner,['Received — and it landed as a living board, exactly as you wrote it. That is the whole idea: one object, alive, wherever it goes.'],true); conv2.insertBefore(r, ty); wireOrbs(r); wireCards(r); sc.scrollTop=sc.scrollHeight; },1600); }
}
sendBtn.addEventListener('click',function(){ if(dest==='post'||dest==='mail'){ openDestSheet(dest); } else { doSend(); } });
/* ---- mode switch ---- */
function setMode(m){ document.querySelectorAll('.lc-mode').forEach(function(b){ b.setAttribute('aria-pressed', b.getAttribute('data-mode')===m?'true':'false'); });
  ['dm','mail','post','note'].forEach(function(f){ document.getElementById('face-'+f).classList.toggle('on', f===m); });
  if(m==='post') setDest('post'); else if(m==='note') setDest('note'); else if(m==='mail') setDest('mail'); else setDest('dm');
  document.getElementById('scroll').scrollTop=0; }
document.querySelectorAll('.lc-mode').forEach(function(b){ b.addEventListener('click',function(){ setMode(b.getAttribute('data-mode')); }); });
/* ---- summoned panels ---- */
function openPanel(id){ document.querySelectorAll('.lc-panel').forEach(function(p){ p.classList.remove('on'); }); if(id) document.getElementById(id).classList.add('on'); }
/* contacts door = the Active Contacts top tab now. */
/* lists door = the Smart Lists top tab now. */
document.querySelectorAll('[data-close]').forEach(function(b){ b.addEventListener('click',function(){ openPanel(null); }); });
function personRow(id, extra){ var p=PEOPLE[id];
  return '<button class="lc-person" data-open-card="'+id+'"><span class="orb nb-official" data-letter="'+p.letter+'" style="--s:48px"></span><span class="pn">'+p.alias+'</span>'+(extra||'')+'<span class="ps'+(p.status==='recent'?' recent':'')+'">'+(p.status==='online'?'online now':p.status==='recent'?'recent':'')+'</span></button>'; }
function likeMindsCardHTML(id){ var p=PEOPLE[id];
  function ball(act, svg){ return '<button class="lc-iconbtn" data-card-act="'+act+'" data-id="'+id+'" aria-label="'+act+' with '+p.alias+'"><span class="orb sym-orb" style="--s:60px">'+svg+'</span></button>'; }
  var dm='<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><path d="M21 12a8 8 0 0 1-8 8H4l2.3-2.9A8 8 0 1 1 21 12z"/></svg>';
  var mail='<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5L12 13l8.5-6.5"/></svg>';
  var audio='<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><path d="M4 10v4h3l5 4V6l-5 4H4z"/><path d="M15 9a4.5 4.5 0 0 1 0 6M17.5 6.5a8 8 0 0 1 0 11"/></svg>';
  var video='<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="6" width="12" height="12" rx="2"/><path d="M15 10.5l6-3.5v10l-6-3.5"/></svg>';
  return '<div class="lc-pcard" data-chat="'+id+'" role="button" tabindex="0" aria-label="Chat with '+p.alias+'">'
    +'<div class="lc-pcard-top"><span class="orb nb-official" data-letter="'+p.letter+'" style="--s:64px"></span>'
    +'<span class="lc-pcard-match"><span style="font-size:17px;margin-right:6px">Your match</span>'+tiles(p.match)+'<span class="lc-tile" style="--tc:#ffffff">%</span></span></div>'
    +'<div class="alias">'+p.alias+'</div><div class="real">'+p.name+'</div><div class="from">'+p.from+' · '+(p.status==='online'?'online now':p.status==='recent'?'recently online':'offline')+'</div>'
    +(p.connected ? '' : '<button class="lc-pill" data-connect="'+id+'" style="--pc:#c2410c;--pcg:rgba(194,65,12,.4)">CONNECT</button>')
    +'<div class="lc-balls">'+ball('dm',dm)+ball('mail',mail)+ball('audio',audio)+ball('video',video)+'</div></div>'; }
function renderContacts(filter){ var el=document.getElementById('contacts-list');
  var ids=ACTIVE.filter(function(id){ return !filter || PEOPLE[id].alias.toLowerCase().indexOf(filter)>=0; });
  ids.sort(function(a,b){ var d=((store.lastChat&&store.lastChat[b])||0)-((store.lastChat&&store.lastChat[a])||0); return d!==0? d : ACTIVE.indexOf(a)-ACTIVE.indexOf(b); });
  el.innerHTML = ids.map(likeMindsCardHTML).join('') || '<p class="lc-empty">Nobody in the active set matches.</p>';
  wireOrbs(el);
  el.querySelectorAll('[data-chat]').forEach(function(card){ card.addEventListener('click',function(){ openConversation(card.getAttribute('data-chat')); }); });
  el.querySelectorAll('[data-connect]').forEach(function(bn){ bn.addEventListener('click',function(e){ e.stopPropagation(); PEOPLE[bn.getAttribute('data-connect')].connected=true; bn.outerHTML='<p style="font-size:17px;color:#2fe89a">Connected ✓</p>'; }); });
  el.querySelectorAll('[data-card-act]').forEach(function(b){ b.addEventListener('click',function(e){ e.stopPropagation(); var id=b.getAttribute('data-id'), act=b.getAttribute('data-card-act');
    if(act==='dm'){ openConversation(id); }
    else if(act==='mail'){ addr=id; addrName=PEOPLE[id].alias; var ai=document.getElementById('addr-in'); if(ai) ai.value=PEOPLE[id].alias; openPanel(null); setMode('mail'); }
    else { openPanel(null); } }); });
}
renderContacts('');
document.getElementById('search-contacts').addEventListener('input',function(e){ renderContacts(e.target.value.trim().toLowerCase()); });
var curCat='Personal';
function renderLists(filter){ var el=document.getElementById('lists-list'); var html='';
  if(!filter){ html += LISTS[curCat].map(function(id){ return personRow(id); }).join(''); }
  else { var hits=Object.keys(PEOPLE).filter(function(id){ return id!=='shawn' && PEOPLE[id].alias.toLowerCase().indexOf(filter)>=0; });
    html += hits.map(function(id){ var inList = LISTS[curCat].indexOf(id)>=0;
      return '<div class="lc-person" style="cursor:default"><span class="orb nb-official" data-letter="'+PEOPLE[id].letter+'" style="--s:48px"></span><span class="pn">'+PEOPLE[id].alias+'</span>'+(inList?'<span class="ps">in '+curCat+'</span>':'<button class="lc-chip" data-add="'+id+'">+ Add to '+curCat+'</button>')+'</div>'; }).join('') || '<p class="lc-empty">No one in the network matches.</p>'; }
  el.innerHTML=html; wireOrbs(el); wireCards(el);
  el.querySelectorAll('[data-add]').forEach(function(b){ b.addEventListener('click',function(){ var id=b.getAttribute('data-add'); if(LISTS[curCat].indexOf(id)<0) LISTS[curCat].push(id); renderLists(document.getElementById('search-network').value.trim().toLowerCase()); }); });
}
renderLists('');
document.getElementById('search-network').addEventListener('input',function(e){ renderLists(e.target.value.trim().toLowerCase()); });
document.querySelectorAll('#list-cats .lc-chip').forEach(function(c){ c.addEventListener('click',function(){ curCat=c.getAttribute('data-cat'); document.querySelectorAll('#list-cats .lc-chip').forEach(function(x){x.setAttribute('aria-pressed','false');}); c.setAttribute('aria-pressed','true'); renderLists(document.getElementById('search-network').value.trim().toLowerCase()); }); });
/* mail-cats retired: the rail organizes the mail face now; filing is chosen at send time in the sheet. */
/* ---- contact card (in-frame, folds over the app — no alien pop-up) ---- */
function pnotes(id){ try{ return JSON.parse(localStorage.getItem('lc-pnotes-'+id)||'[]'); }catch(e){ return []; } }
function openCard(id){ var p=PEOPLE[id]; var el=document.getElementById('card-body');
  el.innerHTML = '<div class="lc-card-orb"><span class="orb nb-official" data-letter="'+p.letter+'" style="--s:96px"></span></div>'+
   '<div class="alias">'+p.alias+'</div><div class="real">'+p.name+'</div><div class="from">'+p.from+'</div>'+
   '<div class="lc-match"><span style="font-size:17px;margin-right:6px">Your match</span>'+tiles(p.match)+'<span class="lc-tile" style="--tc:#ffffff">%</span></div>'+
   '<div class="lc-areas">'+p.areas.map(function(a){ return '<div class="ar"><span>'+a[0]+'</span><span>'+a[1]+'%</span></div>'; }).join('')+'</div>'+
   (p.connected ? '' : '<button class="lc-pill" id="card-connect" style="--pc:#c2410c;--pcg:rgba(194,65,12,.4)">CONNECT</button>')+
   '<div class="lc-balls">'+
   '<button class="lc-iconbtn" data-card-act="dm" aria-label="Message"><span class="orb sym-orb" style="--s:60px"><svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><path d="M21 12a8 8 0 0 1-8 8H4l2.3-2.9A8 8 0 1 1 21 12z"/></svg></span></button>'+
   '<button class="lc-iconbtn" data-card-act="mail" aria-label="Mail"><span class="orb sym-orb" style="--s:60px"><svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5L12 13l8.5-6.5"/></svg></span></button>'+
   '<button class="lc-iconbtn" data-card-act="audio" aria-label="Audio call"><span class="orb sym-orb" style="--s:60px"><svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><path d="M4 10v4h3l5 4V6l-5 4H4z"/><path d="M15 9a4.5 4.5 0 0 1 0 6M17.5 6.5a8 8 0 0 1 0 11"/></svg></span></button>'+
   '<button class="lc-iconbtn" data-card-act="video" aria-label="Video call"><span class="orb sym-orb" style="--s:60px"><svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="6" width="12" height="12" rx="2"/><path d="M15 10.5l6-3.5v10l-6-3.5"/></svg></span></button></div>'+
   '<div class="lc-notes"><p class="lab" style="font-size:19px">My Notes — private, about '+p.alias+'</p><textarea id="pnote-text" placeholder="Take a note on '+p.alias+'…" aria-label="My note on this person"></textarea>'+
   '<div style="margin-top:8px"><button class="lc-pill" id="pnote-save" style="--pc:#7d00e6;--pcg:rgba(125,0,230,.4)">SAVE NOTE</button></div><div id="pnote-list"></div></div>';
  openPanel('panel-card'); wireOrbs(el);
  function renderNotes(){ var ns=pnotes(id); document.getElementById('pnote-list').innerHTML = ns.map(function(n){ return '<div class="lc-noteitem"><span class="d">'+n.day+'</span> — '+esc(n.text)+'</div>'; }).join(''); }
  renderNotes();
  var sv=document.getElementById('pnote-save'); if(sv) sv.addEventListener('click',function(){ var t=document.getElementById('pnote-text').value.trim(); if(!t) return; var ns=pnotes(id); ns.unshift({day:'Friday, December 4',text:t}); try{ localStorage.setItem('lc-pnotes-'+id, JSON.stringify(ns)); }catch(e){} renderNotes(); });
  var cn=document.getElementById('card-connect'); if(cn) cn.addEventListener('click',function(){ p.connected=true; cn.outerHTML='<p style="font-size:17px;color:#2fe89a">Connected ✓</p>'; });
  el.querySelectorAll('[data-card-act]').forEach(function(b){ b.addEventListener('click',function(){ var act=b.getAttribute('data-card-act'); openPanel(null); if(act==='dm'){ setMode('dm'); } if(act==='mail'){ addr=id; addrName=PEOPLE[id].alias; var ai=document.getElementById('addr-in'); if(ai) ai.value=PEOPLE[id].alias; setMode('mail'); } }); });
}
/* ---- the send-time destination sheet ---- */
function openDestSheet(kind){ sheetFor=kind; var post = kind==='post';
  document.getElementById('dest-title').textContent = post? 'Post it where?' : 'File this mail where?';
  document.getElementById('dest-sub').textContent = post? 'Pick the feed — the post lands there the moment you choose.' : 'Pick the folder — this mail files there the moment you choose.';
  document.getElementById('dest-sub-personal').textContent = post? 'Your personal feed' : 'Your personal mail';
  document.getElementById('dest-sub-business').textContent = post? 'Your business feed' : 'Your work mail';
  document.getElementById('world-list').hidden=true; document.getElementById('dest-world').setAttribute('aria-expanded','false');
  openPanel('panel-dest'); }
function pickDest(value){ if(sheetFor==='post') feed=value; else mcat=value; openPanel(null); doSend(); }
document.querySelectorAll('#panel-dest [data-dest]').forEach(function(b){ b.addEventListener('click',function(){ pickDest(b.getAttribute('data-dest')); }); });
document.querySelectorAll('#panel-dest [data-world]').forEach(function(b){ b.addEventListener('click',function(){ pickDest('World: '+b.getAttribute('data-world')); }); });
document.getElementById('dest-world').addEventListener('click',function(){ var w=document.getElementById('world-list'); w.hidden=!w.hidden; this.setAttribute('aria-expanded', w.hidden?'false':'true'); });
/* ---- Later: the stack waits in Scheduled ---- */
document.getElementById('btn-later').addEventListener('click', function(){
  var blocks=composerBlocks(); if(!blocks.length) return;
  if(dest==='dm'){ banner.style.setProperty('--bc','#d4a017'); banner.style.setProperty('--bcg','rgba(212,160,23,.4)'); banner.innerHTML='<span class="jewel" style="--jc:#d4a017;--jcg:#d4a017"></span><span>Later is for Mail, Post and Note — pick one below, then tap the clock.</span>'; banner.classList.add('on'); setTimeout(updateBanner, 2400); return; }
  store.scheduled.unshift({kind:dest, to:addr, toName:addrName, blocks:blocks, text:blocks.join('\n'), img:(crown&&crownSrc)?crownSrc:null});
  save(); blocksEl.innerHTML=''; addBlock(''); crown=false; crownSrc=null; document.getElementById('crown-img').removeAttribute('src'); document.getElementById('crown').classList.remove('on'); syncSend(); renderStores();
  setMode('mail'); setCat('scheduled');
});
/* ---- the one rail ---- */
var railCats=document.getElementById('rail-cats');
MAILCATS.forEach(function(c){ var b=document.createElement('button'); b.type='button'; b.className='lc-person lc-railrow'; b.setAttribute('data-cat',c[0]); b.setAttribute('aria-pressed', c[0]===curMailCat?'true':'false');
  b.innerHTML='<span class="jewel" style="--jc:'+c[2]+';--jcg:'+c[2]+'"></span><span class="pn">'+c[1]+'</span><span class="lc-railn" id="railn-'+c[0]+'"></span>';
  b.addEventListener('click',function(){ pickCat(c[0]); });
  railCats.appendChild(b); });
function closeRail(){ document.getElementById('rail').classList.remove('on'); }
function pickCat(c){ closeRail(); if(c==='posts'){ setMode('post'); return; } setMode('mail'); setCat(c); }
document.getElementById('btn-rail').addEventListener('click',function(){ document.getElementById('rail').classList.toggle('on'); });
document.getElementById('rail-x').addEventListener('click', closeRail);
document.getElementById('rail-contacts').addEventListener('click',function(){ closeRail(); document.getElementById('search-contacts').value=''; renderContacts(''); openPanel('panel-contacts'); });
document.getElementById('rail-lists').addEventListener('click',function(){ closeRail(); document.getElementById('search-network').value=''; renderLists(''); openPanel('panel-lists'); });
renderRailCounts(); renderRailPressed(); renderPings();
/* ---- mail face actions: mark read · send now · back to writing ---- */
document.getElementById('mail-list').addEventListener('click', function(e){
  var sn=e.target.closest('[data-sendnow]'); if(sn){ schedItem=store.scheduled[+sn.getAttribute('data-sendnow')]; if(schedItem) openDestSheet(schedItem.kind); return; }
  var gw=e.target.closest('[data-gowrite]'); if(gw){ var ta=blocksEl.querySelector('textarea'); if(ta) ta.focus(); return; }
  var ib=e.target.closest('[data-inbox]'); if(ib){ var m=store.received[+ib.getAttribute('data-inbox')]; if(m&&!m.read){ m.read=true; save(); renderStores(); } }
});
/* ---- the landed Smart Post: rate · love · like · comment · share ---- */
document.getElementById('post-list').addEventListener('click', function(e){
  var b=e.target.closest('[data-sp-act]'); if(!b) return;
  var art=b.closest('.lc-sp'); if(!art) return;
  var m=store.posts[+art.getAttribute('data-idx')]; if(!m) return;
  var act=b.getAttribute('data-sp-act');
  if(act==='rate'){ m.rating=+b.getAttribute('data-v'); save(); renderStores(); }
  else if(act==='love'){ m.loved=!m.loved; save(); renderStores(); }
  else if(act==='like'){ m.liked=!m.liked; save(); renderStores(); }
  else if(act==='comment'){ var box=art.querySelector('.lc-sp-cbox'); var on=box.classList.toggle('on'); b.setAttribute('aria-expanded', on?'true':'false'); var ta=box.querySelector('textarea'); if(on&&ta) ta.focus(); }
  else if(act==='postcomment'){ var ta2=art.querySelector('.lc-sp-cbox textarea'); var t=ta2? ta2.value.trim() : ''; if(!t) return; (m.comments=m.comments||[]).push({who:'shawn', text:t}); save(); renderStores(); }
  else if(act==='share'){ spPing(m, null); flashBtn(b, 'Link in DM'); }
});
/* ---- the top tabs ---- */
document.getElementById('tab-contacts').addEventListener('click',function(){ document.getElementById('search-contacts').value=''; renderContacts(''); openPanel('panel-contacts'); });
document.getElementById('tab-lists').addEventListener('click',function(){ document.getElementById('search-network').value=''; renderLists(''); openPanel('panel-lists'); });
document.getElementById('tab-compose').addEventListener('click',function(){ openPanel(null); closeRail(); var ta=blocksEl.querySelector('textarea'); if(ta){ ta.focus(); ta.scrollIntoView({block:'nearest'}); } });
/* ---- tap a person -> their conversation, in the centre chat ---- */
function openConversation(id){ var p=PEOPLE[id]; if(!p) return; partner=id; store.lastChat=store.lastChat||{}; store.lastChat[id]=Date.now(); save();
  var whoBtn=document.querySelector('.lc-top .who .lc-iconbtn'); if(whoBtn) whoBtn.setAttribute('data-open-card', id);
  var nm=document.querySelector('.lc-top .nm'); if(nm) nm.textContent=p.alias;
  var st=document.querySelector('.lc-top .st'); if(st) st.textContent = p.status==='online'? '● awake now' : p.status==='recent'? '● recently online' : '● offline';
  var orb=document.querySelector('.lc-top .who .orb'); if(orb){ orb.setAttribute('data-letter', p.letter); orb.removeAttribute('data-filled'); window.__lcFillOrb(orb, '<span class="n-letter">'+p.letter+'</span>'); }
  var conv=document.getElementById('conv');
  conv.querySelectorAll('.lc-row').forEach(function(r){ r.remove(); });
  var greet = id==='naya' ? 'Good evening, Shawn. This room is alive now — every message a board of graphite and light, handed back and forth between us.' : p.alias+' is here. This room is yours — boards of graphite and light, handed back and forth.';
  var row=msgGroup('them', id, [greet], true); conv.insertBefore(row, document.getElementById('typing')); wireOrbs(row); wireCards(row);
  openPanel(null); closeRail(); setMode('dm');
  var sc2=document.getElementById('scroll'); sc2.scrollTop=sc2.scrollHeight;
}
wireCards(document);
})();
'''
out = html.replace('__HARVEST__', harvest_css).replace('__MODULE__', module_css).replace('__ORB_JS__', orb_js).replace('__APP_JS__', app_js)
open('proof-module.html','w',encoding='utf-8').write(out)
print('module bytes', len(out.encode()), 'sha', hashlib.sha256(out.encode()).hexdigest())
