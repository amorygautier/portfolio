/* Gautier Amory portfolio — vanilla JS, ES2015 (no optional chaining / no modules) */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function el(tag, cls, html) { var e = doc.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var canHover = window.matchMedia && window.matchMedia('(hover: hover) and (min-width: 900px)').matches;
  var ICON_PLAY = '<svg viewBox="0 0 30 30" aria-hidden="true"><path d="M9 5 L25 15 L9 25 Z" fill="#fff"/></svg>';
  var ARR_L = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M13 3 L6 10 L13 17"/></svg>';
  var ARR_R = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M7 3 L14 10 L7 17"/></svg>';
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function ytUrl(id) { return 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0&playsinline=1&modestbranding=1&iv_load_policy=3'; }
  function ytIframe(id, title) {
    var f = doc.createElement('iframe');
    f.src = ytUrl(id); f.title = title || 'Video';
    f.setAttribute('allow', 'autoplay; encrypted-media; picture-in-picture; fullscreen');
    f.setAttribute('allowfullscreen', ''); f.setAttribute('referrerpolicy', 'strict-origin-when-cross-origin');
    return f;
  }

  /* ---------- single YouTube players (click to load) ---------- */
  $$('.player[data-yt]').forEach(function (p) {
    var id = p.getAttribute('data-yt');
    if (!id) return;
    function go(e) {
      if (e) e.preventDefault();
      if (p.querySelector('iframe')) return;
      var f = ytIframe(id, p.getAttribute('data-title'));
      Array.prototype.slice.call(p.children).forEach(function (c) { c.style.display = 'none'; });
      p.appendChild(f); p.style.cursor = 'default';
    }
    p.addEventListener('click', go);
    p.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') go(e); });
  });

  /* ---------- self-hosted player (click to load) ---------- */
  $$('.player[data-src]').forEach(function (p) {
    function go(e) {
      if (e) e.preventDefault();
      if (p.querySelector('video')) return;
      var v = document.createElement('video');
      v.controls = true; v.autoplay = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'auto';
      v.src = p.getAttribute('data-src'); v.setAttribute('aria-label', p.getAttribute('data-title') || '');
      v.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;background:#000;object-fit:contain';
      Array.prototype.slice.call(p.children).forEach(function (c) { c.style.display = 'none'; });
      p.appendChild(v); p.style.cursor = 'default';
      var pr = v.play(); if (pr && pr.catch) pr.catch(function () {});
    }
    p.addEventListener('click', go);
    p.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') go(e); });
  });

  /* ---------- looping clips: play only while visible ---------- */
  var vids = $$('video[data-loop]');
  if (vids.length) {
    if ('IntersectionObserver' in window && !reduce) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (en) {
          var v = en.target;
          if (en.isIntersecting) { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); }
          else v.pause();
        });
      }, { rootMargin: '120px', threshold: 0.15 });
      vids.forEach(function (v) { v.muted = true; io.observe(v); });
    }
  }

  /* ---------- lightbox ---------- */
  var LB = null;
  function buildLB() {
    var b = el('div', 'lbx');
    b.setAttribute('role', 'dialog'); b.setAttribute('aria-modal', 'true'); b.setAttribute('aria-label', 'Viewer');
    b.innerHTML = '<div class="cn" aria-live="polite"></div><button class="x" type="button">Close</button>' +
      '<button class="arr p" type="button" aria-label="Previous">' + ARR_L + '</button>' +
      '<button class="arr n" type="button" aria-label="Next">' + ARR_R + '</button><div class="bx"></div>';
    doc.body.appendChild(b);
    var st = { items: [], i: 0, last: null };
    var bx = $('.bx', b), cn = $('.cn', b), bp = $('.p', b), bn = $('.n', b), bc = $('.x', b);
    function render() {
      var it = st.items[st.i]; bx.innerHTML = '';
      var n = st.items.length;
      cn.innerHTML = pad(st.i + 1) + ' <span>/ ' + pad(n) + '</span>';
      bp.style.display = bn.style.display = n > 1 ? '' : 'none';
      if (it.t === 'yt') {
        var w = el('div', 'yt'); var r = it.w / it.h; w.style.setProperty('--r', r); w.style.setProperty('--ar2', it.w + '/' + it.h);
        if (it.id) { w.appendChild(ytIframe(it.id, it.alt)); }
        else { w.innerHTML = '<img alt="" src="' + it.poster + '" style="width:100%;height:100%;object-fit:cover">'; }
        bx.appendChild(w);
      } else if (it.t === 'loop') {
        var v = doc.createElement('video'); v.src = it.src; v.poster = it.poster || ''; v.muted = true; v.loop = true; v.autoplay = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('muted', ''); v.controls = false;
        bx.appendChild(v); var pr = v.play(); if (pr && pr.catch) pr.catch(function () {});
      } else {
        var im = doc.createElement('img'); im.src = it.src; im.alt = it.alt || ''; im.decoding = 'async'; bx.appendChild(im);
      }
      var nx = st.items[(st.i + 1) % n]; if (nx && nx.t === 'img') { var pi = new Image(); pi.src = nx.src; }
    }
    function go(d) { var n = st.items.length; if (n < 2) return; st.i = (st.i + d + n) % n; render(); }
    function close() { b.classList.remove('on'); doc.body.classList.remove('lock'); bx.innerHTML = ''; if (st.last && st.last.focus) st.last.focus(); }
    bp.addEventListener('click', function () { go(-1); }); bn.addEventListener('click', function () { go(1); }); bc.addEventListener('click', close);
    b.addEventListener('click', function (e) { if (e.target === b || e.target === bx) close(); });
    doc.addEventListener('keydown', function (e) {
      if (!b.classList.contains('on')) return;
      if (e.key === 'Escape') close();
      else if (e.key === 'ArrowLeft') go(-1);
      else if (e.key === 'ArrowRight') go(1);
      else if (e.key === 'Tab') {
        var f = [bc, bp, bn].filter(function (x) { return x.style.display !== 'none'; }), i = f.indexOf(doc.activeElement);
        e.preventDefault(); f[(i + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus();
      }
    });
    var x0 = null, y0 = 0;
    b.addEventListener('touchstart', function (e) { if (e.touches.length === 1) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; } }, { passive: true });
    b.addEventListener('touchend', function (e) {
      if (x0 === null) return; var t = e.changedTouches[0], dx = t.clientX - x0, dy = t.clientY - y0; x0 = null;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.4) go(dx < 0 ? 1 : -1);
    }, { passive: true });
    return { open: function (items, i, from) { st.items = items; st.i = i; st.last = from; render(); b.classList.add('on'); doc.body.classList.add('lock'); bc.focus(); } };
  }
  function readItems(node) {
    var s = $('script.items', node); if (!s) return [];
    try { return JSON.parse(s.textContent); } catch (e) { return []; }
  }
  $$('[data-wall]').forEach(function (w) {
    var items = readItems(w);
    $$('.t', w).forEach(function (t, i) {
      t.addEventListener('click', function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return;
        e.preventDefault(); if (!LB) LB = buildLB(); LB.open(items, i, t);
      });
    });
  });

  /* ---------- inline slideshow ---------- */
  $$('[data-show]').forEach(function (s) {
    var items = readItems(s), i = 0, st = $('.st', s), th = $$('.th', s), num = $('.num', s);
    function render() {
      var it = items[i]; st.innerHTML = '';
      if (it.t === 'loop') {
        var v = doc.createElement('video'); v.src = it.src; v.poster = it.poster || ''; v.muted = true; v.loop = true; v.autoplay = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('muted', ''); st.appendChild(v);
        var pr = v.play(); if (pr && pr.catch) pr.catch(function () {});
      } else { var im = doc.createElement('img'); im.src = it.src; im.alt = it.alt || ''; im.width = it.w; im.height = it.h; st.appendChild(im); }
      num.innerHTML = pad(i + 1) + '<span> / ' + pad(items.length) + '</span>';
      th.forEach(function (t, k) { t.setAttribute('aria-current', k === i ? 'true' : 'false'); });
      var cur = th[i]; var box = cur && cur.parentNode;
      if (cur && box) { var l = cur.offsetLeft - (box.clientWidth - cur.clientWidth) / 2; if (box.scrollTo) box.scrollTo({ left: l, behavior: reduce ? 'auto' : 'smooth' }); else box.scrollLeft = l; }
      var nx = items[(i + 1) % items.length]; if (nx && nx.t === 'img') { var pi = new Image(); pi.src = nx.src; }
    }
    function go(d) { i = (i + d + items.length) % items.length; render(); }
    th.forEach(function (t, k) { t.addEventListener('click', function () { i = k; render(); }); });
    $('.p', s).addEventListener('click', function () { go(-1); });
    $('.n', s).addEventListener('click', function () { go(1); });
    s.setAttribute('tabindex', '0');
    s.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); } else if (e.key === 'ArrowRight') { e.preventDefault(); go(1); } });
    var x0 = null;
    st.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    st.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; x0 = null; if (Math.abs(dx) > 40) go(dx < 0 ? 1 : -1); }, { passive: true });
  });

  /* ---------- shared: big letters ---------- */
  function chars(node, t) {
    node.innerHTML = '';
    for (var k = 0; k < t.length; k++) {
      var c = el('span', 'c'), s = el('span'); s.style.setProperty('--k', k);
      s.textContent = t.charAt(k) === ' ' ? '\u00a0' : t.charAt(k);
      c.appendChild(s); node.appendChild(c);
    }
    if (node.getAttribute('data-old')) { var o = el('span', 'old'); o.setAttribute('aria-hidden', 'true'); o.textContent = '(OLD)'; node.appendChild(o); }
  }
  function setBig(node, t, animate) {
    if (!animate || reduce) { node.classList.remove('pre', 'out'); chars(node, t); return; }
    node.classList.add('out');
    window.setTimeout(function () {
      node.classList.remove('out'); node.classList.add('pre'); chars(node, t);
      void node.offsetWidth; node.classList.remove('pre');
    }, 430);
  }
  function introBig(node, t) { node.classList.add('pre'); chars(node, t); void node.offsetWidth; node.classList.remove('pre'); }
  var arrived = root.classList.contains('arrived');

  /* ---------- home ---------- */
  var home = $('.home');
  if (home && window.GA_PROJECTS) {
    var P = window.GA_PROJECTS, N = P.length;
    var strip = $('.strip', home), track = $('.track', home), open = $('.open', home), tk = $$('.ticks i', home);
    var cur = -1;
    var runIntro = function () {
        home.classList.add('intro');
        var ld = el('div', 'load', '<b>0</b>'); ld.setAttribute('aria-hidden', 'true'); doc.body.appendChild(ld);
        var nb = $('b', ld), t0 = Date.now(), dur = 1250;
        (function count() {
          var q = Math.min(1, (Date.now() - t0) / dur), v = Math.round(100 * (1 - Math.pow(1 - q, 2.2)));
          nb.textContent = v;
          if (q < 1) window.requestAnimationFrame(count);
          else window.setTimeout(function () { ld.classList.add('done'); window.setTimeout(function () { if (ld.parentNode) ld.parentNode.removeChild(ld); }, 1100); }, 180);
        })();
        try { sessionStorage.setItem('ga-seen', '1'); } catch (z) {}
    };
    window.addEventListener('pageshow', function (e) { if (e.persisted) { home.classList.remove('leaving'); open.classList.remove('leave'); } });
    if (!canHover) {
      var seenM = false; try { seenM = !!sessionStorage.getItem('ga-seen'); } catch (z) {}
      if (/[?&]intro\b/.test(location.search)) seenM = false;
      if (!reduce && !seenM && !arrived && !location.hash) runIntro();
      $$('.list a', home).forEach(function (a) {
        a.addEventListener('click', function (e) {
          if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
          e.preventDefault();
          var li = a.parentNode; li.classList.add('tap');
          window.setTimeout(function () { location.href = a.href; }, reduce ? 0 : 380);
        });
      });
      window.addEventListener('pageshow', function (e) { if (e.persisted) $$('.list li.tap', home).forEach(function (l) { l.classList.remove('tap'); }); });
    }
    if (canHover) {
      open.innerHTML = '<a class="peek p" href="#" aria-label="Previous project"><img alt="" src=""></a><a class="peek n" href="#" aria-label="Next project"><img alt="" src=""></a>' +
        '<p class="sr" role="status"></p><div class="big l" aria-hidden="true"></div><figure class="frame"></figure><div class="big r" aria-hidden="true"></div>' +
        '<a class="expl" href="#"><span class="u">Explore</span><i class="ln"></i><b>+</b></a><button class="close" type="button">Close</button>';
      var fr = $('.frame', open), bl = $('.big.l', open), br = $('.big.r', open), ex = $('.expl', open), pp = $('.peek.p', open), pn = $('.peek.n', open), live = $('.sr', open);

      /* strip: inertia scroll + drag */
      var x = 0, tx = 0, maxX = 0, raf = 0, drag = null, moved = false;
      function measure() { maxX = Math.max(0, track.offsetWidth - strip.clientWidth); tx = Math.max(0, Math.min(maxX, tx)); }
      var ws = 0, lastT = 0;
      function frame() {
        var nowT = window.performance ? performance.now() : Date.now(), dt = lastT ? Math.min(50, nowT - lastT) : 16.7; lastT = nowT;
        var kx = 1 - Math.pow(1 - 0.052, dt / 16.7), kw = 1 - Math.pow(1 - 0.07, dt / 16.7);
        x += (tx - x) * kx;
        var lag = Math.abs(tx - x), still = lag < 0.4;
        if (still) x = tx;
        ws += (Math.pow(Math.max(0, Math.min(1, (lag - 25) / 300)), 1.3) - ws) * kw;
        if (still && ws < 0.004) { ws = 0; raf = 0; lastT = 0; } else raf = window.requestAnimationFrame(frame);
        track.style.transform = 'translate3d(' + (-x) + 'px,0,0)';
        wave(ws);
      }
      var lis = $$('.slice', track);
      function hf(cx, W) { var d = (cx - W * 0.5) / (W * 0.17); return Math.exp(-d * d); }
      function wave(s) {
        var W = strip.clientWidth, G = 1.5;
        for (var q = 0; q < lis.length; q++) {
          var li = lis[q], w2 = li.offsetWidth / 2, cx = li.offsetLeft + w2 - x, bc = hf(cx, W);
          var hL = 1 + G * s * hf(cx - w2, W), hR = 1 + G * s * hf(cx + w2, W), m0 = Math.max(hL, hR, 1 + G * s * bc);
          li.style.setProperty('--g', m0.toFixed(3));
          li.style.setProperty('--tl', ((1 - hL / m0) * 50).toFixed(2) + '%');
          li.style.setProperty('--tr', ((1 - hR / m0) * 50).toFixed(2) + '%');
          li.style.setProperty('--gs', (1 - 0.85 * bc * s).toFixed(3));
          li.style.setProperty('--br', (0.5 + 0.5 * bc * s).toFixed(3));
        }
        if (lis.length > 1) {
          var pitch = lis[1].offsetLeft - lis[0].offsetLeft, ci = (x + W * 0.5 - lis[0].offsetLeft - lis[0].offsetWidth / 2) / pitch;
          for (var t = 0; t < tk.length; t++) tk[t].style.setProperty('--tk', (1 + 1.2 * s * Math.exp(-Math.pow((t - ci) / 2.4, 2))).toFixed(3));
        }
      }
      function centerOn(k) {
        var li = lis[k]; if (!li) return;
        tx = Math.max(0, Math.min(maxX, li.offsetLeft + li.offsetWidth / 2 - strip.clientWidth * 0.5)); x = tx;
        track.style.transform = 'translate3d(' + (-x) + 'px,0,0)';
      }
      function sliceRect(k) {
        var li = lis[k], a = li.firstElementChild, h = home.getBoundingClientRect(), r = a.getBoundingClientRect();
        return { left: h.left + li.offsetLeft - x, top: r.top, width: li.offsetWidth, height: li.offsetHeight };
      }
      function fly(img, f, t, done, ex) {
        var d = ex;
        if (!d) {
          d = el('div', 'fly'); d.style.cssText = 'left:' + f.left + 'px;top:' + f.top + 'px;width:' + f.width + 'px;height:' + f.height + 'px';
          img.removeAttribute('loading'); img.removeAttribute('width'); img.removeAttribute('height'); img.className = ''; d.appendChild(img); doc.body.appendChild(d);
        } else d.classList.remove('pre');
        void d.offsetWidth;
        d.style.left = t.left + 'px'; d.style.top = t.top + 'px'; d.style.width = t.width + 'px'; d.style.height = t.height + 'px'; d.classList.add('go');
        window.setTimeout(function () { if (d.parentNode) d.parentNode.removeChild(d); if (done) done(); }, 1050);
      }
      function kick() { if (!raf) raf = window.requestAnimationFrame(frame); }
      function setX(v) { tx = Math.max(0, Math.min(maxX, v)); kick(); }
      measure(); window.addEventListener('resize', measure); window.addEventListener('load', measure);
      var lastW = 0, openedAt = 0, holdUntil = 0, lastEv = 0;
      home.addEventListener('wheel', function (e) {
        var d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY, nw = Date.now(), gap = nw - lastEv;
        lastEv = nw;
        e.preventDefault();
        if (holdUntil) { if (nw > holdUntil || gap > 160) holdUntil = 0; else return; }
        if (cur >= 0) {
          var now = Date.now();
          if (now - lastW < 750 || now - openedAt < 700) return;
          var horiz = Math.abs(e.deltaX) > Math.abs(e.deltaY);
          if (horiz && Math.abs(e.deltaX) > 16) { lastW = now; show(cur + (e.deltaX > 0 ? 1 : -1), 'switch'); }
          else if (!horiz && e.deltaY > 16) { lastW = now; launch({ preventDefault: function () {} }); }
          else if (!horiz && e.deltaY < -16) { lastW = now; close(); }
          return;
        }
        setX(tx + d * 0.85);
      }, { passive: false });
      strip.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse' || e.button !== 0) return; drag = { x: e.clientX, tx: tx }; moved = false; });
      window.addEventListener('pointermove', function (e) { if (!drag) return; var dx = e.clientX - drag.x; if (Math.abs(dx) > 10) moved = true; if (moved) { tx = Math.max(0, Math.min(maxX, drag.tx - dx)); kick(); } });
      window.addEventListener('pointerup', function () { drag = null; window.setTimeout(function () { moved = false; }, 80); });
      strip.addEventListener('click', function (e) { if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; } }, true);
      strip.addEventListener('dragstart', function (e) { e.preventDefault(); });

      /* open state */
      function setFrame(src, alt, instant) {
        var old = $('img.cur', fr);
        $$('img.nw', fr).forEach(function (n) { if (n.parentNode) n.parentNode.removeChild(n); });
        var im = new Image(); im.alt = alt; im.src = src;
        if (!old || instant) { fr.innerHTML = ''; im.className = 'cur'; fr.appendChild(im); return; }
        im.className = 'nw'; fr.appendChild(im); void im.offsetWidth; im.classList.add('show');
        window.setTimeout(function () { if (old.parentNode) old.parentNode.removeChild(old); im.className = 'cur'; }, 760);
      }
      function growFrom(i, r) {
        var o = open.getBoundingClientRect(), src = $$('.slice img', track)[i], im = src.cloneNode();
        im.removeAttribute('loading'); im.removeAttribute('width'); im.removeAttribute('height'); im.className = 'cur';
        fr.innerHTML = ''; fr.appendChild(im); home.classList.add('grow');
        fr.style.transition = 'none'; fr.style.width = r.width + 'px'; fr.style.height = r.height + 'px';
        fr.style.margin = (r.top - o.top - o.height / 2) + 'px 0 0 ' + (r.left - o.left - o.width / 2) + 'px';
        void fr.offsetWidth;
        fr.style.transition = ''; fr.style.width = ''; fr.style.height = ''; fr.style.margin = '';
        window.setTimeout(function () { home.classList.remove('grow'); }, 1100);
      }
      function show(i, how, rect) {
        i = (i + N) % N; var p = P[i], first = cur < 0; cur = i; if (first) openedAt = Date.now();
        open.style.setProperty('--n', Math.max(2, p.big[0].length, p.big[1].length));
        tk.forEach(function (t, k) { t.classList.toggle('on', k === i); t.classList.remove('hl'); });
        br.setAttribute('data-old', p.old ? '1' : '');
        home.classList.add('is-open'); doc.body.classList.remove('dark');
        var alt = p.name + ', ' + p.type; live.textContent = p.name + ', ' + p.type;
        if (first) {
          var grow = how === 'enter' && rect && !reduce;
          open.classList.remove('leave'); open.classList[how === 'enter' && !grow ? 'add' : 'remove']('enter');
          if (grow) growFrom(i, rect); else setFrame(p.thumb, alt, true);
          if (how === 'enter' && !reduce) { introBig(bl, p.big[0]); introBig(br, p.big[1]); } else { chars(bl, p.big[0]); chars(br, p.big[1]); }
        } else {
          setFrame(p.thumb, alt, false); setBig(bl, p.big[0], true); setBig(br, p.big[1], true);
        }
        ex.href = p.url;
        var a = P[(i - 1 + N) % N], b = P[(i + 1) % N];
        $('img', pp).src = a.thumb; $('img', pn).src = b.thumb; pp.setAttribute('aria-label', 'Previous: ' + a.name); pn.setAttribute('aria-label', 'Next: ' + b.name);
        if (history.replaceState) history.replaceState(null, '', '#' + p.slug);
      }
      function close() {
        if (cur < 0) return;
        var k = cur; cur = -1; holdUntil = Date.now() + 2500; lastEv = Date.now();
        if (!reduce) {
          var fi = $('img.cur', fr), fo = fr.getBoundingClientRect();
          if (fi && fo.width) {
            var sr0 = lis[k].getBoundingClientRect();
            if (sr0.right < 30 || sr0.left > window.innerWidth - 30) centerOn(k);
            var from = { left: fo.left, top: fo.top, width: fo.width, height: fo.height }, to = sliceRect(k);
            fly(fi.cloneNode(), from, to);
          }
        }
        home.classList.remove('is-open', 'leaving'); open.classList.remove('enter', 'leave'); doc.body.classList.add('dark');
        tk.forEach(function (t) { t.classList.remove('on'); });
        if (history.replaceState) history.replaceState(null, '', location.pathname + location.search);
        var s = $$('.slice a', track)[k]; if (s && s.focus && doc.activeElement === doc.body) s.focus();
      }
      function launch(e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1 || cur < 0) return;
        e.preventDefault();
        var url = P[cur].url;
        if (reduce) { location.href = url; return; }
        try { sessionStorage.setItem('ga-stage', '1'); } catch (z) {}
        home.classList.add('leaving'); open.classList.add('leave');
        window.setTimeout(function () { location.href = url; }, 900);
      }
      ex.addEventListener('click', launch); fr.addEventListener('click', launch);
      pp.addEventListener('click', function (e) { e.preventDefault(); show(cur - 1, 'switch'); });
      pn.addEventListener('click', function (e) { e.preventDefault(); show(cur + 1, 'switch'); });
      $('.close', open).addEventListener('click', close);
      home.addEventListener('click', function (e) {
        if (cur < 0 || !e.target.closest) return;
        if (e.target.closest('.frame,.peek,.expl,.hd,.ft,.close,.slice')) return;
        close();
      });
      doc.addEventListener('keydown', function (e) {
        if (cur >= 0) {
          if (e.key === 'Escape') close(); else if (e.key === 'ArrowLeft') show(cur - 1, 'switch'); else if (e.key === 'ArrowRight') show(cur + 1, 'switch'); else if (e.key === 'Enter' && doc.activeElement === doc.body) launch(e);
        } else if (e.key === 'ArrowRight') setX(tx + 260); else if (e.key === 'ArrowLeft') setX(tx - 260);
      });
      var tkBox = $('.ticks', home);
      function nearTick(e) {
        var best = -1, bd = 1e9;
        for (var q = 0; q < tk.length; q++) { var r = tk[q].getBoundingClientRect(), d = Math.abs(e.clientX - (r.left + r.width / 2)); if (d < bd) { bd = d; best = q; } }
        return best;
      }
      if (tkBox) {
        function tkInfluence(n) { tk.forEach(function (t, q) { t.style.setProperty('--tw', n < 0 ? 0 : Math.exp(-Math.pow((q - n) / 1.7, 2)).toFixed(3)); }); }
        tkBox.addEventListener('mousemove', function (e) { var n = nearTick(e); tkInfluence(n); if (cur >= 0) return; tk.forEach(function (t, q) { t.classList.toggle('hl', q === n); }); });
        tkBox.addEventListener('mouseleave', function () { tkInfluence(-1); if (cur < 0) tk.forEach(function (t) { t.classList.remove('hl'); }); });
        tkBox.addEventListener('click', function (e) {
          var n = nearTick(e); if (n < 0 || n === cur) return;
          if (cur >= 0) { show(n, 'switch'); return; }
          centerOn(n); var rr = lis[n].firstElementChild.getBoundingClientRect(); show(n, 'enter', rr);
        });
      }
      $$('.slice a', track).forEach(function (a, i) {
        a.addEventListener('click', function (e) { if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return; e.preventDefault(); show(i, 'enter', a.getBoundingClientRect()); });
        a.addEventListener('mouseenter', function () { if (cur < 0) tk[i].classList.add('hl'); });
        a.addEventListener('mouseleave', function () { tk[i].classList.remove('hl'); });
        a.addEventListener('focus', function () {
          var r = a.getBoundingClientRect(), W = window.innerWidth;
          if (r.left < 40 || r.right > W - 40) setX(tx + r.left - W * 0.5);
        });
      });

      /* intro counter, then hash */
      var hash = (location.hash || '').replace('#', ''), seen = false;
      try { seen = !!sessionStorage.getItem('ga-seen'); } catch (z) {}
      if (/[?&]intro\b/.test(location.search)) seen = false;
      var gb = null;
      try { var raw = sessionStorage.getItem('ga-back'); if (raw) { gb = JSON.parse(raw); sessionStorage.removeItem('ga-back'); } } catch (z) {}
      var bi = -1; if (gb && !hash && !reduce) P.forEach(function (p, i) { if (p.slug === gb.slug) bi = i; });
      if (bi >= 0) {
        home.classList.add('rtn', 'backbg'); doc.body.classList.remove('dark'); holdUntil = Date.now() + 2500; lastEv = Date.now();
        try {
          measure();
          var nb2 = bi + (Math.random() < 0.5 ? -1 : 1); if (nb2 < 0 || nb2 >= N) nb2 = bi + (nb2 < 0 ? 1 : -1);
          centerOn(nb2);
          var bli = lis[bi], bim = $('img', bli).cloneNode();
          bli.style.visibility = 'hidden';
          fly(bim, { left: gb.l, top: gb.t, width: gb.w, height: gb.h }, sliceRect(bi), function () { bli.style.visibility = ''; }, $('.fly.pre'));
        } catch (z) { }
        window.requestAnimationFrame(function () { root.classList.remove('bk'); home.classList.remove('backbg'); doc.body.classList.add('dark'); });
      }
      else if (gb) { var pr = $('.fly.pre'); if (pr && pr.parentNode) pr.parentNode.removeChild(pr); root.classList.remove('bk'); }
      if (bi >= 0) { }
      else if (hash) { P.forEach(function (p, i) { if (p.slug === hash) { show(i, arrived ? 'instant' : 'instant'); } }); }
      else if (!reduce && !seen && !arrived) {
        runIntro();
      }
    }
  }


  /* mobile : titre de projet sur une ligne si ça rentre, sinon coupé en 2 */
  var pnm = $('.phero .pname');
  if (pnm && !canHover) {
    var fitTitle = function () {
      var o = $('.o', pnm), t = $('.t', pnm), old = $('.old', pnm);
      var cs = window.getComputedStyle(pnm.parentNode), avail = pnm.parentNode.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      var cap = window.innerWidth * 0.24;
      var probe = function (nodes) {
        var d = doc.createElement('div'); d.className = 'pname'; d.setAttribute('aria-hidden', 'true');
        d.style.cssText = 'position:absolute;left:-9999px;top:0;visibility:hidden;white-space:nowrap;font-size:100px;width:auto;height:auto;clip:auto;overflow:visible';
        var w = 0; nodes.forEach(function (s) { var sp = doc.createElement('span'); sp.style.display = 'inline-block'; sp.textContent = s; d.appendChild(sp); });
        pnm.parentNode.appendChild(d); [].forEach.call(d.children, function (c) { w = Math.max(w, c.getBoundingClientRect().width); }); pnm.parentNode.removeChild(d); return w;
      };
      var w1 = probe([o.textContent]), s1 = w1 ? 100 * avail / w1 : cap;
      var parts = $$('.t span', pnm).map(function (s) { return s.textContent; });
      if (s1 >= 62) { pnm.classList.remove('two'); pnm.style.fontSize = Math.min(cap, s1) + 'px'; }
      else { var w2 = probe(parts), s2 = w2 ? 100 * avail / w2 : cap; pnm.classList.add('two'); pnm.style.fontSize = Math.min(cap, s2) + 'px'; }
    };
    fitTitle();
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(fitTitle);
    window.addEventListener('resize', fitTitle);
  }

  /* ---------- project hero ---------- */
  var ph = $('.phero');
  if (ph) {
    var pl = $('.big.l', ph), pr = $('.big.r', ph);
    if (canHover) {
      if (arrived || reduce) { chars(pl, pl.getAttribute('data-t')); chars(pr, pr.getAttribute('data-t')); }
      else { ph.classList.add('enter'); introBig(pl, pl.getAttribute('data-t')); introBig(pr, pr.getAttribute('data-t')); }
    }
    function toContent(e) { var c = $('#content'); if (!c) return; e.preventDefault(); if (c.scrollIntoView) c.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); }
    var ex2 = $('.expl', ph); if (ex2) ex2.addEventListener('click', toContent);
    if (canHover) { var f2 = $('.frame', ph); if (f2) f2.addEventListener('click', toContent); }
    var bk = $('.back'), leaving2 = false, born = Date.now(), lastDown = Date.now();
    function goBack() {
      if (leaving2 || !bk) return; leaving2 = true;
      if (reduce || !canHover) { location.href = bk.href; return; }
      try { sessionStorage.setItem('ga-stage', '1'); } catch (z) {}
      ph.classList.add('retreat');
      window.setTimeout(function () {
        try { var f3 = $('.frame', ph), r3 = f3.getBoundingClientRect(); sessionStorage.setItem('ga-back', JSON.stringify({ slug: (bk.getAttribute('href').split('#')[1] || ''), l: r3.left, t: r3.top, w: r3.width, h: r3.height })); } catch (z) {}
        location.href = bk.href.split('#')[0];
      }, 750);
    }
    function atTop() { return (window.pageYOffset || doc.documentElement.scrollTop || 0) <= 1; }
    if (bk) bk.addEventListener('click', function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return;
      e.preventDefault(); goBack();
    });
    if (bk && canHover) {
      window.addEventListener('scroll', function () { if (!atTop()) lastDown = Date.now(); }, { passive: true });
      window.addEventListener('wheel', function (e) {
        if (e.ctrlKey || e.deltaY > -14 || !atTop()) return;
        if (Date.now() - born < 900 || Date.now() - lastDown < 600) return;
        goBack();
      }, { passive: true });
      doc.addEventListener('keydown', function (e) {
        if ((e.key === 'ArrowUp' || e.key === 'PageUp') && atTop() && Date.now() - born > 900 && Date.now() - lastDown > 600) goBack();
      });
    }
  }

  /* ---------- project page entrance ---------- */
  var cu = $('.curtain');
  if (cu) {
    var out = function () { cu.classList.add('out'); };
    var im0 = $('img', cu);
    var start = function () { window.requestAnimationFrame(function () { window.setTimeout(out, 120); }); };
    if (im0 && !im0.complete) { im0.addEventListener('load', start); im0.addEventListener('error', out); window.setTimeout(out, 1200); } else start();
    window.setTimeout(function () { if (cu.parentNode) cu.parentNode.removeChild(cu); }, 2600);
  }
  if ('IntersectionObserver' in window && !reduce && $('.pj')) {
    var targets = $$('.pj .blk, .pj .txt, .pj .sec-title, .pj .pn');
    var ro = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); ro.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    targets.forEach(function (t) { t.classList.add('rv'); ro.observe(t); });
    window.setTimeout(function () { targets.forEach(function (t) { t.classList.add('in'); }); }, 6000);
  }
})();
