  var idx = 0;
  /* FIX5 — PICTURE FIRST, THEN EXAMPLE, THEN ENTER (Shawn 2026-11-28).
     One phone per screen in #bdSingle. A step with a picture opens on the
     picture ALONE (bd-phase-pic: input hidden, picture full-bleed); after
     ~2.2s the example rises over it (reveal card, with an X to close back
     to the picture; the I button reopens it). Tap the ball in the pic or
     example phase and you go IN to enter (bd-phase-input); tap the ball
     again and you advance. Picture-less steps go straight to input. Info
     steps (nayanet) have no input at all — the ball just moves on.
     Lit sequence going down a board: purple -> blue -> green -> gold
     (country PURPLE, province BLUE, city GREEN, type-in GOLD). */
  var LIT = [['#8e24aa','rgba(142,36,170,.6)'],['#0f52ba','rgba(15,82,186,.6)'],['#07925f','rgba(7,146,95,.6)'],['#d4a017','rgba(212,160,23,.6)']];
  var singleEl = document.getElementById('bdSingle');
  function esc(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function fieldLabel(f){ return f.label || f.id; }
  function currentPhone(){ return singleEl ? singleEl.querySelector('.bd-phone') : null; }
  function otherVal(fieldsEl, fid){
    var o = fieldsEl.querySelector('[data-fid="' + fid + '-other"]');
    return o ? (o.value || '') : '';
  }
  function fieldValue(phone, f){
    if (!f || !phone) return '';
    var fieldsEl = phone.querySelector('.bd-fields');
    if (!fieldsEl) return '';
    if (f.t === 'checks') {
      var vals = [];
      fieldsEl.querySelectorAll('[data-fid="' + f.id + '"] input[type=checkbox]').forEach(function(b){ if (b.checked) vals.push(b.value); });
      return vals;
    }
    if (f.t === 'multisel') {
      var mvals = [];
      fieldsEl.querySelectorAll('[data-mslist="' + f.id + '"] input[type=checkbox]').forEach(function(b){ if (b.checked) mvals.push(b.value); });
      var mo = fieldsEl.querySelector('[data-fid="' + f.id + '-other"]');
      if (mo && mo.value.trim()) mvals.push(mo.value.trim());
      return mvals;
    }
    if (f.t === 'subs' || f.t === 'catsel') {
      var cats = [];
      fieldsEl.querySelectorAll('[data-fid="' + f.id + '"] input[data-cat]').forEach(function(b){ if (b.checked) cats.push(b.value); });
      var subs = [];
      fieldsEl.querySelectorAll('input[data-sub]').forEach(function(b){ if (b.checked) subs.push(b.getAttribute('data-cat-label') + ': ' + b.value); });
      return {cats: cats, subs: subs};
    }
    if (f.cascadeFrom) {
      var selC = fieldsEl.querySelector('[data-fid="' + f.id + '"]');
      var otherC = fieldsEl.querySelector('[data-fid="' + f.id + '-other"]');
      var wrapC = selC ? selC.closest('.bd-field') : null;
      var modeC = wrapC ? wrapC.getAttribute('data-cascade-mode') : 'select';
      if (modeC === 'text') return otherC ? (otherC.value || '') : '';
      if (!selC) return '';
      if (!selC.value) return '';
      if (selC.value === '__other') return otherC ? (otherC.value || '') : '';
      var optC = selC.options[selC.selectedIndex];
      return optC ? optC.text : '';
    }
    var el = fieldsEl.querySelector('[data-fid="' + f.id + '"]');
    if (!el) return '';
    if (f.t === 'select') {
      if (!el.value) return '';
      if (el.value === '__other') return otherVal(fieldsEl, f.id);
      var opt = el.options[el.selectedIndex];
      return opt ? opt.text : '';
    }
    return el.value || '';
  }
  function collectPhone(phone, step){
    if (!phone || !step) return '';
    /* FIX4-RESUME (D3): the step you are on saves with the answers, so a
       reload resumes here instead of at step 1. Set before every save()
       below — collectPhone runs on every advance and back. */
    S.idx = idx;
    if (step.video) { S.answers[step.key] = ''; save(); return ''; }
    if (step.info) { S.answers[step.key] = ''; save(); return ''; }
    if (step.fields) {
      var parts = [];
      step.fields.forEach(function(f){
        var v = fieldValue(phone, f);
        if (f.t === 'checks' || f.t === 'multisel') {
          S.answers[f.id] = v;
          if (v.length) parts.push(fieldLabel(f) + ': ' + v.join(', '));
        } else if (f.t === 'subs' || f.t === 'catsel') {
          S.answers[f.id] = v.cats;
          S.answers[f.id + '_subs'] = v.subs;
          if (v.cats.length) parts.push(fieldLabel(f) + ': ' + v.cats.join(', '));
          v.subs.forEach(function(s){ parts.push(s); });
        } else {
          S.answers[f.id] = v;
          if (v) parts.push(fieldLabel(f) + ': ' + v);
        }
      });
      var summary = parts.join('\n');
      var collides = step.fields.some(function(f){ return f.id === step.key; });
      if (!collides) S.answers[step.key] = summary;
      save();
      return summary;
    }
    var ta = phone.querySelector('.bd-answer');
    var val = ta ? ta.value : '';
    S.answers[step.key] = val;
    save();
    return val;
  }
  function buildFields(step, phone){
    var fieldsEl = phone.querySelector('.bd-fields');
    var ta = phone.querySelector('.bd-answer');
    var infoEl = phone.querySelector('.bd-info-text');
    if (!fieldsEl || !ta) return;
    if (infoEl) { infoEl.hidden = true; infoEl.textContent = ''; }
    if (step.info) {
      ta.hidden = true;
      fieldsEl.hidden = true;
      if (infoEl) { infoEl.hidden = false; infoEl.textContent = step.info; }
      return;
    }
    if (!step.fields) {
      fieldsEl.hidden = true; ta.hidden = false; ta.value = S.answers[step.key] || '';
      /* FIX10 D15 — the helper/example: a free-text step shows its def above the box (it existed in steps.js and was never displayed), so the box is never empty with only a mic. Dictation stays — this IS typing free text. */
      if (infoEl && step.def) { infoEl.hidden = false; infoEl.textContent = 'Our example: ' + step.def; }
      if (ta && !ta.placeholder) ta.placeholder = 'Type it in your own words';
      /* FIX7 D5 — the free-text steps get dictation too: a mic row
         under the answer box; dictated words land in the box and save. */
      var _taRow = ta.parentNode ? ta.parentNode.querySelector('.bd-microw') : null;
      if (ta.parentNode && !_taRow) {
        _taRow = document.createElement('div');
        _taRow.className = 'bd-microw';
        var _mic2 = document.createElement('button');
        _mic2.type = 'button';
        _mic2.className = 'bd-micbtn';
        _mic2.setAttribute('aria-label', 'Dictate — speak your answer');
        _mic2.title = 'Dictate';
        _mic2.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3" stroke="#fff" stroke-width="2"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg>';
        _taRow.appendChild(_mic2);
        ta.parentNode.insertBefore(_taRow, ta.nextSibling);
        _mic2.addEventListener('click', function(ev){ ev.stopPropagation(); startDictation(phone, step, null, _mic2); });
      }
      return;
    }
    ta.hidden = true;
    fieldsEl.hidden = false;
    fieldsEl.innerHTML = '';
    step.fields.forEach(function(f){
      var d = document.createElement('div');
      d.className = 'bd-field';
      if (f.t === 'text') {
        d.innerHTML = '<label>' + esc(fieldLabel(f)) + '</label><input type="text" data-fid="' + esc(f.id) + '" placeholder="' + esc(f.ph || '') + '" value="' + esc(S.answers[f.id] || '') + '">';
      } else if (f.t === 'select') {
        /* FIX5 — every dropdown offers typing in your own words: a plain
           select with f.otherText gets an "Other…" option + a hidden
           type-in box, exactly like the cascade "Other…" path. A saved
           custom answer restores into the type-in box. */
        var saved = S.answers[f.id] || '';
        var opts = '';
        var inList = false;
        if (!f.cascadeFrom) {
          opts = f.options.map(function(o){
            if (o[1] === saved) inList = true;
            return '<option value="' + esc(o[0]) + '"' + (saved === o[1] ? ' selected' : '') + '>' + esc(o[1]) + '</option>';
          }).join('');
          if (f.otherText) {
            opts += '<option value="__other"' + (saved && !inList ? ' selected' : '') + '>Other…</option>';
          }
        }
        d.innerHTML = '<label>' + esc(fieldLabel(f)) + '</label><select data-fid="' + esc(f.id) + '">' + opts + '</select>' + (f.otherText ? '<input type="text" data-fid="' + esc(f.id) + '-other" placeholder="' + esc(f.otherText) + '" value="' + esc(saved && !inList ? saved : '') + '"' + ((saved && !inList) ? '' : ' hidden') + '>' : '');
        if (f.cascadeFrom) d.classList.add('bd-cascade-hidden');
      } else if (f.t === 'checks') {
        var chips = f.options.map(function(o){
          var on = (S.answers[f.id] || []).indexOf(o[1]) >= 0;
          return '<label class="bd-check"><input type="checkbox" value="' + esc(o[1]) + '"' + (on ? ' checked' : '') + '><span>' + esc(o[1]) + '</span></label>';
        }).join('');
        d.innerHTML = '<label>' + esc(fieldLabel(f)) + '</label><div class="bd-checks" data-fid="' + esc(f.id) + '">' + chips + '</div>';
      } else if (f.t === 'multisel') {
        /* FIX7 D3 — music is a DROPDOWN, never buttons: a closed box
           (styled like the other dropdowns) opens a panel with a
           type-in filter on top and the genres as checkboxes inside —
           pick one or several. The Example artists dropdown below is a
           cascade off this field (see wireCascade). */
        var savedM = S.answers[f.id] || [];
        var savedOtherM = '';
        var inListM = [];
        var rowsM = f.options.map(function(o){
          var on = savedM.indexOf(o[1]) >= 0;
          if (on) inListM.push(o[1]);
          return '<label class="bd-check"><input type="checkbox" value="' + esc(o[1]) + '"' + (on ? ' checked' : '') + '><span>' + esc(o[1]) + '</span></label>';
        }).join('');
        savedM.forEach(function(v){ if (inListM.indexOf(v) < 0) savedOtherM = v; });
        var sumM = inListM.length ? inListM.join(', ') : 'Choose…';
        if (savedOtherM) sumM = sumM === 'Choose…' ? savedOtherM : sumM + ', ' + savedOtherM;
        d.innerHTML = '<label>' + esc(fieldLabel(f)) + '</label><div class="bd-multisel" data-fid="' + esc(f.id) + '">' +
          '<button type="button" class="bd-multisel-box" data-msbox="' + esc(f.id) + '">' + esc(sumM) + '</button>' +
          '<div class="bd-multisel-panel" hidden>' +
          '<input type="text" class="bd-multisel-filter" data-msf="' + esc(f.id) + '" placeholder="Type the music you want" autocomplete="off">' +
          '<div class="bd-checks" data-mslist="' + esc(f.id) + '">' + rowsM + '</div>' +
          (f.otherText ? '<input type="text" data-fid="' + esc(f.id) + '-other" placeholder="' + esc(f.otherText) + '" value="' + esc(savedOtherM) + '">' : '') +
          '</div></div>';

      } else if (f.t === 'subs') {
        var cats = f.options.map(function(o){
          var on = (S.answers[f.id] || []).indexOf(o[1]) >= 0;
          return '<label class="bd-check"><input type="checkbox" data-cat="' + esc(o[0]) + '" value="' + esc(o[1]) + '"' + (on ? ' checked' : '') + '><span>' + esc(o[1]) + '</span></label>';
        }).join('');
        d.innerHTML = '<label>' + esc(fieldLabel(f)) + '</label><div class="bd-checks" data-fid="' + esc(f.id) + '">' + cats + '</div><div class="bd-subs" data-subs-for="' + esc(f.id) + '"></div>';
      } else if (f.t === 'catsel') {
        /* FIX5 — categories come from a DROPDOWN: pick one, it joins the
           picked chips below (with its sub-choices); pick again from the
           dropdown for another. Uncheck a chip to drop that category. */
        var catOpts = '<option value="">Choose a category…</option>' + f.options.map(function(o){
          return '<option value="' + esc(o[0]) + '">' + esc(o[1]) + '</option>';
        }).join('');
        var picked = (S.answers[f.id] || []).map(function(savedCat){
          var o = null;
          f.options.forEach(function(x){ if (x[1] === savedCat) o = x; });
          if (!o) return '';
          return '<label class="bd-check"><input type="checkbox" data-cat="' + esc(o[0]) + '" value="' + esc(o[1]) + '" checked><span>' + esc(o[1]) + '</span></label>';
        }).join('');
        d.innerHTML = '<label>' + esc(fieldLabel(f)) + '</label><select data-fid="' + esc(f.id) + '-pick">' + catOpts + '</select><div class="bd-checks" data-fid="' + esc(f.id) + '">' + picked + '</div><div class="bd-subs" data-subs-for="' + esc(f.id) + '"></div>';
        var pick = d.querySelector('[data-fid="' + f.id + '-pick"]');
        if (pick) pick.addEventListener('change', function(){
          var v = pick.value;
          if (!v) return;
          var host = d.querySelector('[data-fid="' + f.id + '"]');
          var exists = host ? host.querySelector('input[data-cat="' + v + '"]') : null;
          if (!exists && host) {
            var label = '';
            f.options.forEach(function(o){ if (o[0] === v) label = o[1]; });
            var lab = document.createElement('label');
            lab.className = 'bd-check';
            lab.innerHTML = '<input type="checkbox" data-cat="' + esc(v) + '" value="' + esc(label) + '" checked><span>' + esc(label) + '</span>';
            host.appendChild(lab);
          }
          pick.value = '';
          renderSubs(step, phone);
          collectPhone(phone, step);
          markChosen(phone);
        });
      }
      /* FIX3 (alignment 2026-11-28) — DICTATION OFF EVERY DROPDOWN.
         Shawn's order, still not done in FIX2: he is still seeing mic
         icons on the dropdowns. The mic sits ONLY on free-text fields
         where you type (t:'text': loveelse, skillselse, connectown,
         values, stand), NEVER on a dropdown (select / multisel /
         checks / subs / catsel). The free-text answer-box steps keep
         their own mic row (above); the select "Other…" type-in boxes
         are typed, never dictated — they are part of a dropdown. */
      /* FIX10 D5 — no mic on "Type your own skill": skillselse is a dropdown-adjacent type-in, not a free-text answer — dictation lives only where you type free text. */
      var _lab = (f.t === 'text' && f.id !== 'skillselse') ? d.querySelector('label') : null;
      if (_lab) {
        var _head = document.createElement('div');
        _head.className = 'bd-field-head';
        _lab.parentNode.insertBefore(_head, _lab);
        _head.appendChild(_lab);
        var _mic = document.createElement('button');
        _mic.type = 'button';
        _mic.className = 'bd-micbtn';
        _mic.setAttribute('aria-label', 'Dictate — speak your answer');
        _mic.title = 'Dictate';
        _mic.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3" stroke="#fff" stroke-width="2"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg>';
        _head.appendChild(_mic);
        _mic.addEventListener('click', function(ev){ ev.stopPropagation(); startDictation(phone, step, f, _mic); });
      }
      fieldsEl.appendChild(d);
    });
    /* FIX7 D3 — multisel dropdown behaviour: the box toggles the
       panel, the filter narrows the checkbox rows, picking refreshes
       the summary, the answers and any cascade child (Example
       artists). One document click-closer for all panels. */
    fieldsEl.querySelectorAll('.bd-multisel').forEach(function(ms){
      var fid = ms.getAttribute('data-fid');
      var box = ms.querySelector('[data-msbox]');
      var panel = ms.querySelector('.bd-multisel-panel');
      var filter = ms.querySelector('[data-msf]');
      if (box && panel && !box._bdMsWired) {
        box._bdMsWired = true;
        box.addEventListener('click', function(ev){
          ev.stopPropagation();
          var wasHidden = panel.hidden;
          fieldsEl.querySelectorAll('.bd-multisel-panel').forEach(function(p){ p.hidden = true; });
          panel.hidden = !wasHidden;
          if (!panel.hidden && filter) filter.focus();
        });
      }
      if (filter && !filter._bdMsWired) {
        filter._bdMsWired = true;
        filter.addEventListener('input', function(){
          var q = filter.value.trim().toLowerCase();
          ms.querySelectorAll('[data-mslist] .bd-check').forEach(function(row){
            var txt = (row.textContent || '').toLowerCase();
            row.style.display = (!q || txt.indexOf(q) >= 0) ? '' : 'none';
          });
        });
        filter.addEventListener('click', function(ev){ ev.stopPropagation(); });
      }
      ms.querySelectorAll('[data-mslist] input[type=checkbox]').forEach(function(cb){
        if (cb._bdMsWired) return; cb._bdMsWired = true;
        cb.addEventListener('change', function(){
          syncMsSummary(ms);
          collectPhone(phone, step);
          markChosen(phone);
          if (phone.__bdCascade) phone.__bdCascade(fid);
        });
      });
      var mo2 = ms.querySelector('input[data-fid$="-other"]');
      if (mo2 && !mo2._bdMsWired) {
        mo2._bdMsWired = true;
        mo2.addEventListener('input', function(){ syncMsSummary(ms); collectPhone(phone, step); markChosen(phone); if (phone.__bdCascade) phone.__bdCascade(fid); });
        mo2.addEventListener('click', function(ev){ ev.stopPropagation(); });
      }
    });
    if (!window.__bdMsDocWired) {
      window.__bdMsDocWired = true;
      document.addEventListener('click', function(ev){
        if (ev.target && ev.target.closest && ev.target.closest('.bd-multisel')) return;
        document.querySelectorAll('.bd-multisel-panel').forEach(function(p){ p.hidden = true; });
      });
    }

    /* FIX5 — a plain select's "Other…" box toggles on its own change. */
    fieldsEl.querySelectorAll('select[data-fid]').forEach(function(sel){
      var fid = sel.getAttribute('data-fid');
      if (fid.slice(-5) === '-pick') return;
      var other = fieldsEl.querySelector('[data-fid="' + fid + '-other"]');
      if (!other) return;
      if (sel._bdOtherWired) return;
      sel._bdOtherWired = true;
      sel.addEventListener('change', function(){
        other.hidden = (sel.value !== '__other');
        if (sel.value !== '__other') other.value = '';
        markChosen(phone);
      });
    });
    renderSubs(step, phone);
    wireCascade(step, phone);
    markChosen(phone);
    if (!fieldsEl._bdWired) {
      fieldsEl._bdWired = true;
      fieldsEl.addEventListener('change', function(ev){
        collectPhone(phone, step);
        if (ev.target && ev.target.hasAttribute('data-cat')) renderSubs(step, phone);
        else if (!ev.target || !ev.target.hasAttribute('data-sub')) renderSubs(step, phone);
        markChosen(phone);
      });
      fieldsEl.addEventListener('input', function(){ collectPhone(phone, step); markChosen(phone); });
    }
  }
  /* FIX5 — LIT SEQUENCE. Each VISIBLE field takes its colour by position
     going down the board: 1st purple, 2nd blue, 3rd green, 4th gold. The
     colour rides on --lit / --litg, so the chosen field's rim and edge
     glow are that field's colour — country PURPLE, province BLUE, city
     GREEN, type-your-city GOLD. */
  function markChosen(phone){
    if (!phone) return;
    var vis = [];
    phone.querySelectorAll('.bd-field').forEach(function(wrap){
      if (wrap.classList.contains('bd-cascade-hidden')) return;
      if (wrap.offsetParent === null && !wrap.closest('.bd-fields')) return;
      vis.push(wrap);
    });
    vis.forEach(function(wrap, i){
      var c = LIT[i % LIT.length];
      wrap.style.setProperty('--lit', c[0]);
      wrap.style.setProperty('--litg', c[1]);
    });
    phone.querySelectorAll('.bd-field').forEach(function(wrap){
      var chosen = false;
      var sel = wrap.querySelector('select');
      var txt = wrap.querySelector('input[type=text]:not([data-fid$="-other"])');
      var other = wrap.querySelector('input[data-fid$="-other"]');
      if (sel && sel.value && sel.value !== '__other') chosen = true;
      if (other && !other.hidden && other.value.trim()) chosen = true;
      if (txt && txt.value.trim()) chosen = true;
      if (wrap.querySelector('input[type=checkbox]:checked')) chosen = true;
      if (chosen) wrap.classList.add('bd-chosen'); else wrap.classList.remove('bd-chosen');
    });
    /* FIX6 D4 — the type-in box lights GOLD, not its field's colour: the
       "type your city" box is the 4th field in the lit sequence
       (purple -> blue -> green -> gold). The --lit var rides on the
       element itself, so the wrap's bdEdgeGlow animation and rim read
       gold on this input while the select keeps its own colour. */
    phone.querySelectorAll('input[data-fid$="-other"]').forEach(function(o){
      if (!o.hidden) { o.style.setProperty('--lit', '#d4a017'); o.style.setProperty('--litg', 'rgba(212,160,23,.6)'); }
      else { o.style.removeProperty('--lit'); o.style.removeProperty('--litg'); }
    });
  }
  /* FIX7 D5 — DICTATION, harvested from Settings fix13 sr-q-mic:
     SpeechRecognition straight into the field, saving like typing.
     applyTranscript is the one landing path: the recognition result
     and the probe hook (__bdDictate) both run through it, so a
     dictated word lands exactly where a typed word lands. */
  function syncMsSummary(ms){
    var box = ms.querySelector('[data-msbox]');
    if (!box) return;
    var picked = [];
    ms.querySelectorAll('[data-mslist] input[type=checkbox]').forEach(function(b){ if (b.checked) picked.push(b.value); });
    var other = ms.querySelector('input[data-fid$="-other"]');
    if (other && other.value.trim()) picked.push(other.value.trim());
    box.textContent = picked.length ? picked.join(', ') : 'Choose…';
  }
  function applyTranscript(phone, step, f, text){
    var fieldsEl = phone ? phone.querySelector('.bd-fields') : null;
    var t = String(text || '').trim();
    if (!t || !phone) return;
    var low = t.toLowerCase();
    var wrap = null;
    if (f && f.id && fieldsEl) {
      var _el = fieldsEl.querySelector('[data-fid="' + f.id + '"]') || fieldsEl.querySelector('[data-mslist="' + f.id + '"]');
      wrap = _el ? _el.closest('.bd-field') : null;
    }
    var matched = false;
    if (f && (f.t === 'select' || f.cascadeFrom)) {
      var sel = wrap && wrap.querySelector('select[data-fid="' + f.id + '"]');
      if (sel && !sel.hidden) {
        for (var i = 0; i < sel.options.length; i++) {
          var o = sel.options[i];
          if (o.value && o.value !== '__other' && o.text.toLowerCase().indexOf(low) >= 0) { sel.value = o.value; matched = true; break; }
        }
        if (!matched) {
          sel.value = '__other';
          var other = wrap.querySelector('[data-fid="' + f.id + '-other"]');
          if (other) { other.hidden = false; other.value = t; matched = true; }
        }
        if (matched) sel.dispatchEvent(new Event('change', {bubbles: true}));
      }
    }
    if (!matched && f && (f.t === 'checks' || f.t === 'multisel' || f.t === 'subs')) {
      var boxes = wrap ? wrap.querySelectorAll('input[type=checkbox]') : [];
      boxes.forEach(function(b){
        if (b.value.toLowerCase().indexOf(low) >= 0 || low.indexOf(b.value.toLowerCase()) >= 0) {
          if (!b.checked) { b.checked = true; matched = true; }
        }
      });
      if (matched && f.t === 'multisel' && wrap) syncMsSummary(wrap.querySelector('.bd-multisel'));
    }
    if (!matched && f && f.t === 'catsel') {
      var pick = wrap && wrap.querySelector('[data-fid="' + f.id + '-pick"]');
      if (pick) {
        for (var j = 0; j < pick.options.length; j++) {
          var po = pick.options[j];
          if (po.value && po.text.toLowerCase().indexOf(low) >= 0) { pick.value = po.value; pick.dispatchEvent(new Event('change', {bubbles: true})); matched = true; break; }
        }
      }
    }
    if (!matched) {
      var txt = wrap && wrap.querySelector('input[type=text]:not([data-fid$="-other"])');
      if (txt) { txt.value = txt.value ? txt.value.replace(/\s+$/, '') + ' ' + t : t; matched = true; }
      else {
        var ob = wrap && wrap.querySelector('input[data-fid$="-other"]');
        if (ob) { ob.hidden = false; ob.value = ob.value ? ob.value.replace(/\s+$/, '') + ' ' + t : t; matched = true; }
      }
    }
    if (!matched) {
      var ta = phone.querySelector('.bd-answer');
      if (ta && !ta.hidden) { ta.value = ta.value ? ta.value.replace(/\s+$/, '') + ' ' + t : t; }
    }
    collectPhone(phone, step);
    markChosen(phone);
    if (f && phone.__bdCascade) phone.__bdCascade(f.id);
  }
  function startDictation(phone, step, f, micBtn){
    var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      micBtn.title = 'Dictation needs a browser that supports it — you can type here instead.';
      return;
    }
    if (micBtn.classList.contains('on')) return;
    try {
      var rec = new SR();
      rec.lang = 'en-US'; rec.interimResults = false; rec.maxAlternatives = 1;
      micBtn.classList.add('on');
      rec.onresult = function(ev){
        var tr = (ev.results[0][0] && ev.results[0][0].transcript) || '';
        if (tr) applyTranscript(phone, step, f, tr);
      };
      rec.onend = function(){ micBtn.classList.remove('on'); };
      rec.onerror = function(){ micBtn.classList.remove('on'); };
      rec.start();
    } catch (err) { micBtn.classList.remove('on'); }
  }
  window.__bdDictate = function(fid, text){
    var phone = currentPhone();
    var step = QUESTIONS[idx];
    if (!phone || !step) return;
    var f = null;
    (step.fields || []).forEach(function(x){ if (x.id === fid) f = x; });
    if (f) { applyTranscript(phone, step, f, text); return; }
    var ta = phone.querySelector('.bd-answer');
    if (ta && !ta.hidden) {
      ta.value = ta.value ? ta.value.replace(/\s+$/, '') + ' ' + text : text;
      collectPhone(phone, step);
    }
  };

  function wireCascade(step, phone){
    var fieldsEl = phone.querySelector('.bd-fields');
    if (!fieldsEl || !step.fields) return;
    var byId = {};
    step.fields.forEach(function(f){ byId[f.id] = f; });
    var hasCascade = step.fields.some(function(f){ return !!f.cascadeFrom; });
    if (!hasCascade) return;
    function wrapFor(fid){
      var el = fieldsEl.querySelector('[data-fid="' + fid + '"]');
      return el ? el.closest('.bd-field') : null;
    }
    function parentValue(fid){
      var pf = byId[fid]; if (!pf) return '';
      if (pf.t === 'multisel') {
        var picked = [];
        fieldsEl.querySelectorAll('[data-mslist="' + fid + '"] input[type=checkbox]').forEach(function(b){ if (b.checked) picked.push(b.value); });
        var pmo = fieldsEl.querySelector('[data-fid="' + fid + '-other"]');
        if (!picked.length && pmo && pmo.value.trim()) picked.push(pmo.value.trim());
        return picked;
      }
      var sel = fieldsEl.querySelector('[data-fid="' + fid + '"]');
      if (!sel) return '';
      if (pf.cascadeFrom) {
        var wrap = sel.closest('.bd-field');
        var mode = wrap ? wrap.getAttribute('data-cascade-mode') : 'select';
        var o = fieldsEl.querySelector('[data-fid="' + fid + '-other"]');
        if (mode === 'text') return o ? o.value.trim() : '';
        if (sel.value === '__other') return o ? o.value.trim() : '';
        return sel.value || '';
      }
      return sel.value || '';
    }
    function cascadeChildren(fid){
      step.fields.forEach(function(g){ if (g.cascadeFrom === fid) refreshChild(g.id); });
    }
    phone.__bdCascade = function(fid){ cascadeChildren(fid); };
    function refreshChild(childId){
      var f = byId[childId]; if (!f) return;
      var wrap = wrapFor(childId); if (!wrap) return;
      var sel = wrap.querySelector('select[data-fid="' + childId + '"]');
      var other = wrap.querySelector('input[data-fid="' + childId + '-other"]');
      var pv = parentValue(f.cascadeFrom);
      var saved = S.answers[childId] || '';
      if (saved === 'Choose…') saved = '';
      if (!pv || (Array.isArray(pv) && !pv.length)) {
        wrap.classList.add('bd-cascade-hidden');
        wrap.setAttribute('data-cascade-mode', 'select');
        if (sel) { sel.hidden = false; sel.innerHTML = '<option value="">Choose…</option>'; sel.value = ''; }
        if (other) { other.hidden = true; other.value = ''; }
        S.answers[childId] = '';
        cascadeChildren(childId);
        return;
      }
      wrap.classList.remove('bd-cascade-hidden');
      var list = null;
      if (Array.isArray(pv)) {
        list = [];
        var seen = {};
        pv.forEach(function(v){ ((f.cascadeMap || {})[String(v).toLowerCase()] || []).forEach(function(o){ if (!seen[o[0]]) { seen[o[0]] = true; list.push(o); } }); });
      } else {
        list = (f.cascadeMap || {})[pv];
      }
      if (list && list.length) {
        wrap.setAttribute('data-cascade-mode', 'select');
        if (sel) sel.hidden = false;
        var html = '<option value="">Choose…</option>';
        var inList = false, savedVal = '';
        list.forEach(function(o){ if (o[1] === saved) { inList = true; savedVal = o[0]; } html += '<option value="' + esc(o[0]) + '">' + esc(o[1]) + '</option>'; });
        html += '<option value="__other">Other…</option>';
        if (sel) sel.innerHTML = html;
        if (saved && inList && sel) { sel.value = savedVal; if (other) { other.hidden = true; other.value = ''; } }
        /* FIX6 D2 — the line above used to leave the "Other…" type-in box
           visible with the saved value in it: buildFields shows it on
           restore (it cannot tell a cascade value from a custom one —
           inList is never computed for cascade fields), and refreshChild
           never hid it again when the saved value matched a list
           option. The citizen saw the same answer twice — a phantom
           "Queen" box — and its ~60px pushed the last field's label
           mid-glyph past the card's bottom edge on resume. Hiding and
           clearing it here restores the one-box-per-answer layout. */
        else if (saved && sel) { sel.value = '__other'; if (other) { other.hidden = false; other.value = saved; } }
        else if (sel) { sel.value = ''; if (other) { other.hidden = true; other.value = ''; } }
      } else {
        wrap.setAttribute('data-cascade-mode', 'text');
        if (sel) sel.hidden = true;
        if (other) { other.hidden = false; other.value = saved; }
      }
      cascadeChildren(childId);
    }
    step.fields.forEach(function(f){
      if (!f.cascadeFrom) return;
      refreshChild(f.id);
      var parentSel = fieldsEl.querySelector('[data-fid="' + f.cascadeFrom + '"]');
      if (parentSel && !parentSel._bdParentWired) {
        parentSel._bdParentWired = true;
        parentSel.addEventListener('change', function(){ cascadeChildren(f.cascadeFrom); markChosen(phone); });
      }
      var parentOther = fieldsEl.querySelector('[data-fid="' + f.cascadeFrom + '-other"]');
      if (parentOther && !parentOther._bdParentWired) {
        parentOther._bdParentWired = true;
        parentOther.addEventListener('input', function(){ cascadeChildren(f.cascadeFrom); markChosen(phone); });
      }
      var sel = fieldsEl.querySelector('[data-fid="' + f.id + '"]');
      if (sel && !sel._bdOwnWired) {
        sel._bdOwnWired = true;
        sel.addEventListener('change', function(){
          var other = fieldsEl.querySelector('[data-fid="' + f.id + '-other"]');
          if (other) other.hidden = (sel.value !== '__other');
          markChosen(phone);
        });
      }
    });
  }
  function renderSubs(step, phone){
    var f = null;
    (step.fields || []).forEach(function(x){ if (x.t === 'subs' || x.t === 'catsel') f = x; });
    if (!f || !phone) return;
    var fieldsEl = phone.querySelector('.bd-fields');
    var host = fieldsEl ? fieldsEl.querySelector('[data-subs-for="' + f.id + '"]') : null;
    if (!host) return;
    var picked = [];
    fieldsEl.querySelectorAll('[data-fid="' + f.id + '"] input[data-cat]').forEach(function(b){
      if (b.checked) picked.push(b.getAttribute('data-cat'));
    });
    var html = '';
    picked.forEach(function(cat){
      var catLabel = '';
      f.options.forEach(function(o){ if (o[0] === cat) catLabel = o[1]; });
      var subs = (f.subs[cat] || []).map(function(o){
        var saved = S.answers[f.id + '_subs'] || [];
        var on = saved.indexOf(catLabel + ': ' + o[1]) >= 0;
        return '<label class="bd-check"><input type="checkbox" data-sub="' + esc(o[0]) + '" data-cat-label="' + esc(catLabel) + '" value="' + esc(o[1]) + '"' + (on ? ' checked' : '') + '><span>' + esc(o[1]) + '</span></label>';
      }).join('');
      html += '<p class="bd-subs-label">' + esc(catLabel) + '</p><div class="bd-checks">' + subs + '</div>';
    });
    host.innerHTML = html;
  }
  function enterInput(phone){
    if (!phone) return;
    phone.__bdEnteredAt = Date.now();
    phone.classList.remove('bd-revealed');
    phone.classList.remove('bd-phase-pic');
    phone.classList.add('bd-phase-input');
  }
  function advance(){
    var step = QUESTIONS[idx];
    collectPhone(currentPhone(), step);
    if (idx < QUESTIONS.length - 1) { idx++; render(true); return; }
    /* FIX13f — the final tap must VISIBLY advance on the first tap: complete() takes up to 10s (POST + verifyWorld race), and until it resolves the citizen stares at the same screen. Show the end phone at once with a finishing line; finish() fills the link/cert lines and corrects the state if the world no longer verifies. (Mirrors the proven FIX4-RESUME pattern: show the end phone, verify in the background.) */
    try {
      var __end = document.getElementById('fpWalkEnd'); if (__end) __end.hidden = false;
      var __r = document.getElementById('fpWalkReadyLine'); if (__r) { __r.textContent = 'Finishing your world — saving your answers…'; __r.hidden = false; }
      var __f = document.getElementById('fpWalkFailLine'); if (__f) __f.hidden = true;
      if (window.bdPhone) window.bdPhone.showEnd();
    } catch(e){}
    complete();
  }
  function goBack(){
    if (idx > 0) {
      collectPhone(currentPhone(), QUESTIONS[idx]);
      idx--; render(true);
    }
  }
  function render(scroll){
    /* FIX4-RESUME (D3): the step you land on saves, so a reload resumes
       here. (collectPhone saves it too, on the way out of a step.) */
    S.idx = idx; save();
    singleEl.querySelectorAll('video').forEach(function(v){ try { v.pause(); v.removeAttribute('src'); v.load(); } catch(e){} });
    singleEl.innerHTML = '';
    var step = QUESTIONS[idx];
    var n = idx + 1;
    var phone = window.bdPhone.buildPhone(step, n, QUESTIONS.length);
    /* FIX12 D12/D13 — long-example steps get the room-back layout (see phone-style3.html). Pic steps hide the face once in to enter; info steps keep their face and get the card trims only. */
    if (!step.fields && step.pic) phone.classList.add('bd-long-ex');
    if (!step.fields && step.info) phone.classList.add('bd-long-info');
    singleEl.appendChild(phone);
    /* FIX10 D16 — paint the live clock on the fresh phone now (its own buildPhone paints it too; this catches the end phone and any re-render). */
    if (window.bdPhone && window.bdPhone.tick) window.bdPhone.tick();
    buildFields(step, phone);
    var ta = phone.querySelector('.bd-answer');
    if (ta && !step.fields && !step.video && !step.info) {
      ta.addEventListener('input', function(){
        S.answers[step.key] = ta.value;
        save();
      });
    }
    var back = phone.querySelector('#fpWalkBack');
    if (back) {
      backBtn = back;
      /* FIX6 D1 — the back arrow stays IN the row foot's layout on step
         1 (invisible, not removed): the row is space-between, so
         removing it would push the ball off-centre. visibility keeps
         the 48px slot and takes no taps. */
      back.style.visibility = idx === 0 ? 'hidden' : '';
      back.addEventListener('click', function(){ goBack(); });
    }
    var next = phone.querySelector('#fpWalkNext');
    if (next) next.addEventListener('click', function(){ advance(); });
    /* FIX5 — PICTURE FIRST: a step with a picture opens on the picture
       alone; the example rises over it a couple of seconds later. */
    if (step.pic) {
      phone.classList.add('bd-phase-pic');
      setTimeout(function(){
        if (!phone.isConnected) return;
        if (phone.classList.contains('bd-phase-input')) return;
        if (phone.classList.contains('bd-revealed')) return;
        /* FIX10 D14 — the Smart Match example is built from the answers just entered (country, industry, skills) — never the stock Sofia/Beirut poster. */
        var _def = step.def;
        if (step.key === 'connect') {
          var _fn = (pname || S.alias || 'you').split(/\s+/)[0] || 'you';
          var _ct = S.answers.country || 'your country';
          var _in = S.answers.industry || 'what you do';
          var _sk = S.answers.skills || S.answers.skillselse || '';
          _def = 'You \u2022 ' + _fn + ' \u2014 ' + (_sk || _in) + ' \u2022 ' + _ct + '. People near you in ' + _ct + ' who do ' + _in + ' \u2014 matched on what you just told Naya. Tap CONNECT to say hello.';
        }
        window.bdPhone.reveal(phone, step.q, '', _def, 'Tap the ball to go in and enter.', step.key);
      }, 2200);
    } else {
      phone.classList.add('bd-phase-input');
    }
    if (scroll) { try { document.getElementById('bdSingle').scrollIntoView({block: 'start'}); } catch(e){} }
  }
  if (window.bdPhone) window.bdPhone.onBall = function(phone, step, n){
    if (step.video) return;
    /* FIX13f — a ball tap landing <700ms after the input card appears is a double-tap echo, not a deliberate advance without an answer; ignore it so no question is ever skipped by a double tap. */
    if (phone.classList.contains('bd-phase-input') && phone.__bdEnteredAt && (Date.now() - phone.__bdEnteredAt) < 700) { return; }
    if (step.info) { advance(); return; }
    if (step.pic && !phone.classList.contains('bd-phase-input')) {
      /* Tap in the pic / example phase: go IN to enter. */
      enterInput(phone);
      return;
    }
    /* Tap in the input phase: move to the next input. */
    advance();
  };
  /* FIX2 (alignment 2026-11-28) — SUPERSEDES FIX1: there is no exit
     hook any more. The example's X only closes the reveal
     (see phone-script3.html); advancing is the ball's job. FIX1's
     close+advance trapped the citizen in the carousel: every X tap
     showed the next example 2.2s later, so the carousel never exited. */
  /* NO SKIP — his ~10:41 count: no skip button anywhere. They click forward
     to advance, enter or not. The fpWalkSkip element stays in the DOM hidden
     (finish() still touches it); there is no skip handler and no skip pill. */
  /* FIX4-RESUME (D3) + BACK-FROM-HUB (FIX3 defect 2): where the walk
     opens is decided by the SAVED walk, not always step 1.
     - S.reveal set (complete() succeeded before, same alias): the
       citizen already finished. Show the end phone at once — its hired
       copy is baked into the section — and re-verify in the background
       via complete(); finish() fills the link/cert lines and corrects
       the state if the world no longer verifies. Never step 1 again,
       and never a re-walk. This is also what a back-navigation from
       the Hub lands on.
     - S.idx set (mid-walk reload): resume at the saved step, answers
       intact — buildFields restores every field from S.answers.
     - Otherwise: step 1, as before. */
  if (S.reveal) {
    var __endPh = document.getElementById('bdEndPhone'); if (__endPh) __endPh.hidden = false;
    var __endIn = document.getElementById('fpWalkEnd'); if (__endIn) __endIn.hidden = false;
    var __single = document.getElementById('bdSingle'); if (__single) __single.hidden = true;
    complete();
  } else if (typeof S.idx === 'number' && S.idx > 0 && S.idx < QUESTIONS.length) {
    idx = S.idx; render(false);
    /* FIX6 D2 — resume lands on the last field: if the card still
       overflows after the phantom-box fix (long step, small phone),
       scroll it to the bottom so the last label + input are fully
       visible on arrival — no cut label, no hidden input, no hunting
       for the card's scroll. Only engages when content overflows;
       when everything fits, scrollTop stays 0. */
    var __rPh = currentPhone(); var __rCard = __rPh && __rPh.querySelector('.bd-card');
    if (__rCard && __rCard.scrollHeight > __rCard.clientHeight) __rCard.scrollTop = __rCard.scrollHeight - __rCard.clientHeight;
  } else {
    render(false);
  }
