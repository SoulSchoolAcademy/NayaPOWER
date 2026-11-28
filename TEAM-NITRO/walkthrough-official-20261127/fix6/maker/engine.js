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
    if (step.video) { S.answers[step.key] = ''; save(); return ''; }
    if (step.info) { S.answers[step.key] = ''; save(); return ''; }
    if (step.fields) {
      var parts = [];
      step.fields.forEach(function(f){
        var v = fieldValue(phone, f);
        if (f.t === 'checks') {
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
    if (!step.fields) { fieldsEl.hidden = true; ta.hidden = false; ta.value = S.answers[step.key] || ''; return; }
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
      fieldsEl.appendChild(d);
    });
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
    function refreshChild(childId){
      var f = byId[childId]; if (!f) return;
      var wrap = wrapFor(childId); if (!wrap) return;
      var sel = wrap.querySelector('select[data-fid="' + childId + '"]');
      var other = wrap.querySelector('input[data-fid="' + childId + '-other"]');
      var pv = parentValue(f.cascadeFrom);
      var saved = S.answers[childId] || '';
      if (saved === 'Choose…') saved = '';
      if (!pv) {
        wrap.classList.add('bd-cascade-hidden');
        wrap.setAttribute('data-cascade-mode', 'select');
        if (sel) { sel.hidden = false; sel.innerHTML = '<option value="">Choose…</option>'; sel.value = ''; }
        if (other) { other.hidden = true; other.value = ''; }
        S.answers[childId] = '';
        cascadeChildren(childId);
        return;
      }
      wrap.classList.remove('bd-cascade-hidden');
      var list = (f.cascadeMap || {})[pv];
      if (list && list.length) {
        wrap.setAttribute('data-cascade-mode', 'select');
        if (sel) sel.hidden = false;
        var html = '<option value="">Choose…</option>';
        var inList = false, savedVal = '';
        list.forEach(function(o){ if (o[1] === saved) { inList = true; savedVal = o[0]; } html += '<option value="' + esc(o[0]) + '">' + esc(o[1]) + '</option>'; });
        html += '<option value="__other">Other…</option>';
        if (sel) sel.innerHTML = html;
        if (saved && inList && sel) sel.value = savedVal;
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
    phone.classList.remove('bd-revealed');
    phone.classList.remove('bd-phase-pic');
    phone.classList.add('bd-phase-input');
  }
  function advance(){
    var step = QUESTIONS[idx];
    collectPhone(currentPhone(), step);
    if (idx < QUESTIONS.length - 1) { idx++; render(true); return; }
    complete();
  }
  function goBack(){
    if (idx > 0) {
      collectPhone(currentPhone(), QUESTIONS[idx]);
      idx--; render(true);
    }
  }
  function render(scroll){
    singleEl.querySelectorAll('video').forEach(function(v){ try { v.pause(); v.removeAttribute('src'); v.load(); } catch(e){} });
    singleEl.innerHTML = '';
    var step = QUESTIONS[idx];
    var n = idx + 1;
    var phone = window.bdPhone.buildPhone(step, n, QUESTIONS.length);
    singleEl.appendChild(phone);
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
      back.hidden = idx === 0;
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
        window.bdPhone.reveal(phone, step.q, '', step.def, 'Tap the ball to go in and enter.');
      }, 2200);
    } else {
      phone.classList.add('bd-phase-input');
    }
    if (scroll) { try { document.getElementById('bdSingle').scrollIntoView({block: 'start'}); } catch(e){} }
  }
  if (window.bdPhone) window.bdPhone.onBall = function(phone, step, n){
    if (step.video) return;
    if (step.info) { advance(); return; }
    if (step.pic && !phone.classList.contains('bd-phase-input')) {
      /* Tap in the pic / example phase: go IN to enter. */
      enterInput(phone);
      return;
    }
    /* Tap in the input phase: move to the next input. */
    advance();
  };
  /* NO SKIP — his ~10:41 count: no skip button anywhere. They click forward
     to advance, enter or not. The fpWalkSkip element stays in the DOM hidden
     (finish() still touches it); there is no skip handler and no skip pill. */
  render(false);
