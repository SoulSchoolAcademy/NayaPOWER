/* ============ FAMILY ORB BUILDER — NayaNET ELEMENT FAMILY, LITERAL ============
   Taken verbatim from the locked vault file:
   workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html
   sha256 8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971
   GLYPHS L1916-1964 · svgFor L1965-1967 · orbHTML/fillOrb/makeOrb/bindTilt/
   surge/bindSurge L1969-2035 · paintOrb L2084-2088 · hexA L2434-2438 ·
   COLOR_FOR L2482-2493 · [data-orb] fill loop L2494-2507.
   The fill loop is wrapped in buildOrbs(root) so phones built at runtime
   can call it too; the loop BODY is verbatim (see evidence/family-diff-proof.txt).
   NOT re-typed, NOT re-drawn, NOT a look-alike. */

      var GLYPHS = {
        home: '<path d="M4 11.5 12 4l8 7.5"/><path d="M6.5 9.8V20h11V9.8"/><path d="M10 20v-5h4v5"/>',
        user: '<circle cx="12" cy="8" r="3.6"/><path d="M5 20c1.2-3.4 3.8-5 7-5s5.8 1.6 7 5"/>',
        briefcase: '<rect x="3.5" y="8" width="17" height="11" rx="2"/><path d="M9 8V6a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/><path d="M3.5 13h17"/>',
        globe: '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17"/><path d="M12 3.5c2.6 2.3 3.9 5.2 3.9 8.5s-1.3 6.2-3.9 8.5c-2.6-2.3-3.9-5.2-3.9-8.5s1.3-6.2 3.9-8.5z"/>',
        mail: '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M4 7.5l8 6 8-6"/>',
        chat: '<path d="M12 4c4.7 0 8 2.9 8 6.4s-3.3 6.4-8 6.4c-1 0-2-.2-2.9-.5L5 18.6l.9-3.3C4.7 14.1 4 12.4 4 10.4 4 6.9 7.3 4 12 4z"/>',
        note: '<path d="M6 3.5h8.5L19 8v12.5H6z"/><path d="M14.5 3.5V8H19"/><path d="M9 12.5h6M9 16.5h4"/>',
        list: '<path d="M9.5 6H20M9.5 12H20M9.5 18H20"/><circle cx="5" cy="6" r="1.3" fill="currentColor" stroke="none"/><circle cx="5" cy="12" r="1.3" fill="currentColor" stroke="none"/><circle cx="5" cy="18" r="1.3" fill="currentColor" stroke="none"/>',
        calendar: '<rect x="4" y="5.5" width="16" height="15" rx="2"/><path d="M4 10.5h16"/><path d="M8.5 3v4M15.5 3v4"/><circle cx="12" cy="15.5" r="1.4" fill="currentColor" stroke="none"/>',
        gauge: '<path d="M4.5 19a8.5 8.5 0 1 1 15 0"/><path d="M12 14.5 16 9"/><circle cx="12" cy="14.5" r="1.5"/>',
        vault: '<rect x="4" y="4" width="16" height="16" rx="3.5"/><circle cx="12" cy="12" r="4.4"/><path d="M12 9.5v2M12 12.5v2M9.5 12h2M12.5 12h2"/>',
        clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5.2l3.4 2"/>',
        people: '<circle cx="8" cy="9" r="3"/><circle cx="16.5" cy="9" r="3"/><path d="M2.8 19.5c.8-3 2.7-4.5 5.2-4.5s4.4 1.5 5.2 4.5"/><path d="M14 15.3c2.9-.6 5.2.9 6.2 4.2"/>',
        chart: '<path d="M4 4v15.5h16"/><path d="M8.5 16v-4.5M12.5 16V8M16.5 16v-6.5"/>',
        spark: '<path d="M12 3l1.9 5.4L19.5 10l-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.6z"/><path d="M18.5 16.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/>',
        gear: '<circle cx="12" cy="12" r="3.2"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
        crown: '<path d="M4 17 3 8.5 8 12l4-6.5L16 12l5-3.5L20 17z"/><path d="M4.5 20.5h15"/>',
        moon: '<path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5z"/>',
        sun: '<circle cx="12" cy="12" r="4"/><path d="M12 3v2.5M12 18.5V21M3 12h2.5M18.5 12H21M5.6 5.6l1.8 1.8M16.6 16.6l1.8 1.8M18.4 5.6l-1.8 1.8M7.4 16.6l-1.8 1.8"/>',
        wave: '<path d="M2 9.5c2.5-3 5-3 7.5 0s5 3 7.5 0c1.4-1.7 3.2-2.3 5-1.4"/><path d="M2 15.5c2.5-3 5-3 7.5 0s5 3 7.5 0c1.4-1.7 3.2-2.3 5-1.4"/>',
        heart: '<path d="M12 20.5S4 15.2 4 9.7C4 6.9 6 5 8.4 5c1.5 0 2.9.8 3.6 2 .7-1.2 2.1-2 3.6-2C18 5 20 6.9 20 9.7c0 5.5-8 10.8-8 10.8z"/>',
        peak: '<path d="M3 19.5 9 9.5l4 5.8 2.8-3.8L21 19.5z"/><path d="M9 9.5 7.8 12h2.6z"/>',
        eye: '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
        plus: '<path d="M12 5v14M5 12h14"/>',
        grid: '<rect x="4" y="4" width="7" height="7" rx="1.6"/><rect x="13" y="4" width="7" height="7" rx="1.6"/><rect x="4" y="13" width="7" height="7" rx="1.6"/><rect x="13" y="13" width="7" height="7" rx="1.6"/>',
        pulse: '<path d="M3 12h4l2.5-6.5 4 13L16 12h5"/>',
        play: '<path d="M8 5.5v13l11-6.5z"/>',
        music: '<path d="M9.5 18.5v-12l10-2v11.5"/><circle cx="7" cy="18.5" r="2.5"/><circle cx="17" cy="16" r="2.5"/>',
        pencil: '<path d="M4 20l1.2-4.2L16.5 4.5a2.1 2.1 0 0 1 3 3L8.2 18.8z"/><path d="M14.5 6.5l3 3"/>',
        info: '<circle cx="12" cy="12" r="8.5"/><path d="M12 11.2V16"/><circle cx="12" cy="7.9" r="1.25" fill="currentColor" stroke="none"/>',
        trophy: '<path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M7 5.8H4.2A3.2 3.2 0 0 0 7.4 9M17 5.8h2.8A3.2 3.2 0 0 1 16.6 9"/><path d="M12 14v3.2M8.5 20.5h7M12 17.2l-1.6 3.3h3.2z"/>',
        book: '<path d="M12 6.2C10.2 4.8 8 4.2 5 4.2v13.6c3 0 5.2.6 7 2 1.8-1.4 4-2 7-2V4.2c-3 0-5.2.6-7 2z"/><path d="M12 6.2v13.6"/>',
        bolt: '<path d="M13 2.5 4.5 13.5H11L9.8 21.5 18.5 10H12z"/>',
        target: '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.8"/><circle cx="12" cy="12" r="1.4" fill="currentColor" stroke="none"/>',
        doc: '<path d="M6 3.5h8.5L19 8v12.5H6z"/><path d="M14.5 3.5V8H19"/><path d="M9 13h6M9 16.8h4"/>',
        tag: '<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.6" cy="7.6" r="1.4" fill="currentColor" stroke="none"/>',
        factory: '<path d="M4 20.5V10l5 3.2V10l5 3.2V6.7A1.7 1.7 0 0 1 15.7 5h2.6A1.7 1.7 0 0 1 20 6.7v13.8"/><path d="M3 20.5h18"/>',
        search: '<circle cx="11" cy="11" r="6.5"/><path d="M15.8 15.8 20.5 20.5"/>',
        chevR: '<path d="M9 5l7 7-7 7"/>',
        enter: '<path d="M4 12h12.5M12.5 6l6 6-6 6"/>',
        video: '<rect x="2.5" y="6" width="13" height="12" rx="2.5"/><path d="M15.5 10.8 21.5 7v10l-6-3.8"/>',
        share: '<circle cx="6" cy="12" r="2.6"/><circle cx="17.5" cy="5.5" r="2.6"/><circle cx="17.5" cy="18.5" r="2.6"/><path d="M8.3 10.7 15.2 6.8M8.3 13.3l6.9 3.9"/>',
        save: '<path d="M6.5 3.5h11V21L12 16.6 6.5 21z"/>',
        thumb: '<path d="M7 11.2V20H4.3v-8.8z"/><path d="M7 20h6.9c1.4 0 2.3-.8 2.6-2.1l1-4.4c.2-1-.5-1.9-1.5-1.9h-3.7l.8-4.1c.1-.6-.1-1.2-.6-1.6-.6-.5-1.4-.4-1.9.2L7 11.2"/>',
        star: '<path d="M12 3.6l2.5 5.3 5.8.7-4.3 4 1.1 5.7L12 16.5l-5.1 2.8 1.1-5.7-4.3-4 5.8-.7z"/>',
        orbit: '<circle cx="12" cy="12" r="2.7"/><circle cx="12" cy="4.6" r="1.9"/><circle cx="18.9" cy="16.2" r="1.9"/><circle cx="5.1" cy="16.2" r="1.9"/><path d="M12 6.5v2.8M17.3 14.9l-2.4-1.4M6.7 14.9l2.4-1.4"/>'
      };

      function svgFor(name){
        return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + GLYPHS[name] + '</svg>';
      }

      /* ---------- the object builder: every icon is this, at any size ----------
         ONE RING ONLY — per Shawn's eye on v5: the two solid outer rings are gone.
         Layer order = the anatomy, back to front:
         cast shadow → surge back → underglow → halo →
         WHITE FLOW (clockwise, around the ring) →
         THE ONE RIM — white/gray checkered, flowing slowly COUNTER-clockwise →
         core [ spinning marble clockwise + fixed shade ] → INNER current (CW) →
         glyph (dead centre, never spins) → sheen (follows tilt) → ripple.
         Every icon uses this builder — hero N, family, Seven Days (Sun–Sat),
         worlds, sidebar, buttons — so every icon carries the same motion. */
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
      function makeOrb(inner, size, extraClass){
        var s = document.createElement('span');
        s.className = 'orb' + (extraClass ? ' ' + extraClass : '') + (size && size <= 28 ? ' tiny' : '');
        if (size) s.style.setProperty('--s', size + 'px');
        return fillOrb(s, inner);
      }
      /* tilt light — the highlight travels as the pointer moves across an object */
      function bindTilt(host, orb){
        host.addEventListener('pointermove', function(e){
          var r = orb.getBoundingClientRect();
          if (!r.width) return;
          var x = Math.max(8, Math.min(92, (e.clientX - r.left) / r.width * 100));
          var y = Math.max(8, Math.min(80, (e.clientY - r.top) / r.height * 100));
          orb.style.setProperty('--mx', x + '%');
          orb.style.setProperty('--my', y + '%');
        });
        host.addEventListener('pointerleave', function(){
          orb.style.setProperty('--mx', '34%'); orb.style.setProperty('--my', '22%');
        });
      }
      function surge(orb){
        orb.classList.remove('rippling');
        void orb.offsetWidth;
        orb.classList.add('rippling');
      }
      function bindSurge(btn, orb){
        function on(e){ orb.classList.add('surging'); orb.classList.add('pressing'); surge(orb); }
        function off(){
          orb.classList.remove('pressing');
          setTimeout(function(){ orb.classList.remove('surging'); }, 200);
        }
        btn.addEventListener('pointerdown', on);
        btn.addEventListener('pointerup', off);
        btn.addEventListener('pointerleave', off);
        btn.addEventListener('pointercancel', off);
        btn.addEventListener('click', function(){ surge(orb); });
      }

      function paintOrb(orb, color){
        orb.style.setProperty('--accent', color);
        orb.style.setProperty('--glow', hexA(color, .55));
        return orb;
      }

      function hexA(hex, a){
        var r = parseInt(hex.slice(1,3),16), g = parseInt(hex.slice(3,5),16), b = parseInt(hex.slice(5,7),16);
        return 'rgba(' + r + ',' + g + ',' + b + ',' + a + ')';
      }

      /* each glyph keeps its own richest colour, everywhere it appears */
      var COLOR_FOR = {
        home:'#a78bfa', gauge:'#38bdf8', user:'#34d399', briefcase:'#fbbf24',
        globe:'#818cf8', factory:'#fb923c', search:'#38bdf8', tag:'#fb4d5e',
        grid:'#a78bfa', note:'#fbbf24', clock:'#38bdf8', chat:'#34d399',
        calendar:'#fb4d5e', vault:'#a78bfa', spark:'#fbbf24', list:'#2dd4bf',
        mail:'#fb923c', people:'#a78bfa', pulse:'#fb4d5e', heart:'#fb4d5e',
        trophy:'#fbbf24', book:'#38bdf8', bolt:'#fbbf24', target:'#fb4d5e',
        info:'#38bdf8', doc:'#818cf8', gear:'#ddd9ec', plus:'#e8e6f2',
        enter:'#a78bfa', play:'#34d399', music:'#c084fc', pencil:'#fb923c', chart:'#38bdf8',
        orbit:'#ea580c', video:'#fb4d5e', share:'#2dd4bf', save:'#fbbf24', thumb:'#fb923c', star:'#facc15'
      };

/* [data-orb] fill — vault init L2494-2507, wrapped so dynamic phones can call it too. */
      function buildOrbs(root){
        (root || document).querySelectorAll('[data-orb]').forEach(function(el){
        var g = el.getAttribute('data-orb');
        var inner = (g === 'n') ? '<span class="n-letter">N</span>' : svgFor(g);
        fillOrb(el, inner);
        if (!el.getAttribute('data-theme') && COLOR_FOR[g]) paintOrb(el, COLOR_FOR[g]);
        if (el.getAttribute('data-theme') === 'crimson'){
          el.style.setProperty('--accent', '#fb4d5e');
          el.style.setProperty('--accent-deep', '#991b2e');
          el.style.setProperty('--glow', 'rgba(251,77,94,.55)');
          el.style.setProperty('--under', 'rgba(251,77,94,.45)');
        }
        var btn = el.closest('button');
        if (btn) bindSurge(btn, el);
        });
      }
      buildOrbs(document);
      window.NayaOrb = { makeOrb: makeOrb, svgFor: svgFor, fillOrb: fillOrb, paintOrb: paintOrb, bindSurge: bindSurge, bindTilt: bindTilt, buildOrbs: buildOrbs };
