/* Scroll and touch effects. The page is complete without this file: if it fails to load, or the
   visitor prefers reduced motion, the normal cards and sections stay as they are. */
(function () {
  "use strict";
  if (!("IntersectionObserver" in window) || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var root = document.documentElement;
  var $ = function (s, p) { return (p || document).querySelector(s); };
  var $$ = function (s, p) { return Array.prototype.slice.call((p || document).querySelectorAll(s)); };
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  var ss = function (a, b, x) { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function onScreen(node, cb) { new IntersectionObserver(function (en) { cb(en[en.length - 1].isIntersecting); }).observe(node); }
  function safe(fn) { try { fn(); } catch (e) { if (window.console) console.error(e); } }
  root.classList.add("motion");

  // ---- 1. Touchable portrait: drag over the photo to see it as code ----
  function portrait() {
    var ring = $(".photo-ring"), size = 640;
    var cv = el("canvas"), ctx = cv.getContext("2d"), code = new Image(), ready = false;
    cv.width = cv.height = size; cv.setAttribute("aria-hidden", "true");
    ring.appendChild(cv); ring.classList.add("touch-photo");
    var hint = el("p", "touch-hint", "Move over the photo to see the code");
    if (matchMedia("(pointer: coarse)").matches) hint.textContent = "Swipe my photo to see the code";
    ring.after(hint);
    var pts = [], run = false, shown = true, touched = false, LIFE = 1500, demoStart = 0, last = null;
    function add(x, y) {
      var t = performance.now();
      if (last && t - last.t < 120) {
        var n = Math.min(12, Math.ceil(Math.hypot(x - last.x, y - last.y) / 14));
        for (var i = 1; i < n; i++) pts.push({ x: last.x + (x - last.x) * i / n, y: last.y + (y - last.y) * i / n, t: t });
      }
      last = { x: x, y: y, t: t }; pts.push(last);
      if (!run && ready) { run = true; requestAnimationFrame(draw); }
    }
    function blobs(t, extra) {
      ctx.beginPath();
      pts.forEach(function (p) {
        // A slow frame can start before the point was added, so never let the age go below 0
        var age = Math.max(0, t - p.t), a = clamp(age / LIFE, 0, 1), r = size * .15 * Math.min(1, age / 130 + .35) * (1 - a * a * a) + extra;
        if (a < 1) { ctx.moveTo(p.x + r, p.y); ctx.arc(p.x, p.y, r, 0, 6.2832); }
      });
      ctx.fill();
    }
    function draw(t) {
      pts = pts.filter(function (p) { return t - p.t < LIFE; });
      ctx.clearRect(0, 0, size, size);
      if (!pts.length || !shown) { run = false; pts = []; return; }
      ctx.fillStyle = "#000"; blobs(t, 0);
      ctx.globalCompositeOperation = "source-in"; ctx.drawImage(code, 0, 0, size, size);
      ctx.globalCompositeOperation = "destination-over"; ctx.fillStyle = "#f5a623"; blobs(t, 5);
      ctx.globalCompositeOperation = "source-over";
      requestAnimationFrame(draw);
    }
    ring.addEventListener("pointermove", function (e) {
      var r = cv.getBoundingClientRect(); touched = true;
      add((e.clientX - r.left) / r.width * size, (e.clientY - r.top) / r.height * size);
    });
    ring.addEventListener("pointerdown", function (e) {
      var r = cv.getBoundingClientRect(); touched = true; last = null;
      add((e.clientX - r.left) / r.width * size, (e.clientY - r.top) / r.height * size);
    });
    onScreen(ring, function (v) { shown = v; });
    // A short demo sweep now and then, until the visitor tries it
    function demo(t) {
      if (touched) return;
      if (!demoStart) demoStart = t;
      var k = (t - demoStart) / 1700;
      if (k < 1) { add(size * (.33 + .34 * (.5 - .5 * Math.cos(k * 15.7))), size * (.16 + .62 * k)); requestAnimationFrame(demo); }
      else { demoStart = 0; setTimeout(again, 5200); }
    }
    function again() { if (touched) return; if (shown && !document.hidden) requestAnimationFrame(demo); else setTimeout(again, 2500); }
    function load() { code.onload = function () { ready = true; setTimeout(again, 700); }; code.src = "assets/img/dilawar-zaman-code.webp"; }
    if (document.readyState === "complete") load(); else window.addEventListener("load", load);
  }

  // ---- 2. App rail: phones hang on a rail, tap one to open its details ----
  function rack() {
    var grid = $("#apps-grid"), cards = $$(".app-card", grid), filters = $$(".filter");
    var box = el("div", "rack"), track = el("div", "rack-track");
    box.setAttribute("role", "group"); box.setAttribute("aria-label", "Apps. Choose one to see its details.");
    var arrow = function (d) { return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + (d < 0 ? "M15 5l-7 7 7 7" : "M9 5l7 7-7 7") + '"/></svg>'; };
    function round(d, label, fn) { var b = el("button", "round-btn", arrow(d)); b.type = "button"; b.setAttribute("aria-label", label); b.addEventListener("click", fn); return b; }
    var items = cards.map(function (c) {
      var b = el("button", "rack-item"); b.type = "button"; b.dataset.type = c.dataset.type;
      b.innerHTML = '<span class="rack-swing"><svg class="rack-hook" viewBox="0 0 46 64" aria-hidden="true"><path d="M23 62V34c0-5 9-6 9-14a9 9 0 0 0-18 0"/></svg><span class="phone"><img alt="" draggable="false" loading="lazy" decoding="async"></span></span><span class="rack-label"><b></b><span></span></span>';
      $("img", b).src = "assets/apps/" + c.dataset.slug + "/shot-1.webp";
      $("b", b).textContent = c.dataset.name.split(":")[0]; $(".rack-label span", b).textContent = $(".tag", c).textContent;
      b.setAttribute("aria-label", "Open " + c.dataset.name);
      b.addEventListener("click", function () { if (!moved) open(items.indexOf(b)); });
      track.appendChild(b); return b;
    });
    var foot = el("div", "rack-foot");
    foot.append(round(-1, "Previous app", function () { slide(-1); }), el("span", "", "Swipe the rail, tap a phone"), round(1, "Next app", function () { slide(1); }));
    box.append(el("div", "rack-bar"), track, foot);
    var nav = el("div", "app-nav"); nav.hidden = true;
    var back = el("button", "btn btn-ghost btn-sm", "All apps"); back.type = "button"; back.insertAdjacentHTML("afterbegin", arrow(-1));
    var pair = el("div"); pair.append(round(-1, "Previous app", function () { turn(-1); }), round(1, "Next app", function () { turn(1); }));
    nav.append(back, pair); grid.before(box, nav); grid.hidden = true;

    var cur = 0, swing = 0, vel = 0, lastX = 0, live = false, moved = false;
    var visible = function () { return items.filter(function (i) { return !i.hidden; }); };
    function centre(i, smooth) { track.scrollTo({ left: i.offsetLeft + i.offsetWidth / 2 - track.clientWidth / 2, behavior: smooth ? "smooth" : "auto" }); }
    function nearest() {
      var m = track.scrollLeft + track.clientWidth / 2, best = null, bd = 1e9;
      visible().forEach(function (i) { var d = Math.abs(i.offsetLeft + i.offsetWidth / 2 - m); if (d < bd) { bd = d; best = i; } });
      return best;
    }
    function slide(d) { var v = visible(), k = clamp(v.indexOf(nearest()) + d, 0, v.length - 1); centre(v[k], true); }
    // Spring: phones lag behind the rail and swing back
    function tick() {
      if (!live) return;
      var x = track.scrollLeft, dx = clamp(x - lastX, -60, 60); lastX = x;
      vel += (dx * .55 - swing) * .09; vel *= .9; swing += vel;
      var m = x + track.clientWidth / 2;
      items.forEach(function (it, n) {
        if (it.hidden) return;
        var d = (it.offsetLeft + it.offsetWidth / 2 - m) / it.offsetWidth, c = clamp(d, -1.6, 1.6), a = Math.abs(c), f = 1 - Math.min(1, a);
        var hover = it.matches(":hover,:focus-visible") ? 1 : 0;
        it._h = (it._h || 0) + (hover - (it._h || 0)) * .14;
        it.style.zIndex = 20 - Math.round(Math.abs(d) * 4) + (hover ? 10 : 0);
        it.style.setProperty("--f", Math.max(f, it._h).toFixed(3));
        it.firstChild.style.transform = "perspective(1100px) translateZ(" + (-a * 95 + it._h * 60).toFixed(1) + "px) rotateY(" + (-c * 30 * (1 - it._h * .8)).toFixed(2) + "deg) rotateZ(" + clamp(swing * (1 + n % 3 * .12), -16, 16).toFixed(2) + "deg)";
      });
      requestAnimationFrame(tick);
    }
    var entered = false;
    onScreen(box, function (v) {
      if (v && !live) { live = true; lastX = track.scrollLeft; requestAnimationFrame(tick); }
      live = v;
      if (v && !entered) { entered = true; centre(items[0]); setTimeout(function () { centre(items[Math.min(items.length >> 1, items.length - 1)], true); }, 350); }
    });
    // Mouse drag (touch uses native scrolling)
    var down = null;
    track.addEventListener("pointerdown", function (e) { moved = false; if (e.pointerType === "mouse" && e.button === 0) down = { x: e.clientX, s: track.scrollLeft }; });
    window.addEventListener("pointermove", function (e) {
      if (!down) return; var d = e.clientX - down.x;
      if (Math.abs(d) > 6) { moved = true; track.classList.add("drag"); }
      if (moved) track.scrollLeft = down.s - d;
    });
    window.addEventListener("pointerup", function () { if (!down) return; down = null; if (moved) { var n = nearest(); centre(n, true); setTimeout(function () { track.classList.remove("drag"); }, 420); } });

    function showCard(i) {
      cur = i; cards.forEach(function (c, k) { c.hidden = k !== i; c.classList.toggle("is-featured", k === i); });
    }
    function fanIn(card, skip) {
      $$(".shot-btn", card).forEach(function (s, k) {
        if (k === 0 && skip) return;
        s.animate([{ opacity: 0, translate: (-60 * k) + "px 0", rotate: "-6deg" }, { opacity: 1, translate: "0 0", rotate: "0deg" }], { duration: 620, delay: 180 + k * 90, easing: "cubic-bezier(.16,1,.3,1)", fill: "backwards" });
      });
      $$(".app-top,.app-desc,.app-meta,.app-tags,.play-link", card).forEach(function (s, k) {
        s.animate([{ opacity: 0, filter: "blur(12px)", translate: "-34px 0" }, { opacity: 1, filter: "blur(0)", translate: "0 0" }], { duration: 560, delay: 160 + k * 70, easing: "cubic-bezier(.16,1,.3,1)", fill: "backwards" });
      });
    }
    function open(i) {
      var img = $(".phone img", items[i]), a = img.getBoundingClientRect();
      box.hidden = true; nav.hidden = false; grid.hidden = false; grid.classList.add("solo"); showCard(i);
      var y = nav.getBoundingClientRect().top;
      if (y < 80) window.scrollBy({ top: y - 90, behavior: "instant" });
      var target = $(".shot-btn", cards[i]), b = target.getBoundingClientRect();
      var fly = img.cloneNode(); fly.className = "fly"; fly.loading = "eager";
      fly.style.cssText = "left:" + b.left + "px;top:" + b.top + "px;width:" + b.width + "px;height:" + b.height + "px;max-width:none;transform-origin:0 0";
      document.body.appendChild(fly); target.style.opacity = 0;
      var done = function () { target.style.opacity = ""; fly.remove(); };
      fly.animate([{ transform: "translate(" + (a.left - b.left) + "px," + (a.top - b.top) + "px) scale(" + a.width / b.width + "," + a.height / b.height + ")" }, { transform: "none", borderRadius: "14px" }], { duration: 640, easing: "cubic-bezier(.2,.9,.25,1)" }).finished.then(done, done);
      fanIn(cards[i], true); back.focus({ preventScroll: true });
    }
    function close(focus) {
      box.hidden = false; nav.hidden = true; grid.hidden = true; grid.classList.remove("solo");
      if (items[cur].hidden) cur = items.indexOf(visible()[0]);
      centre(items[cur]);
      box.animate([{ opacity: 0, filter: "blur(16px)", transform: "scale(.94)" }, { opacity: 1, filter: "blur(0)", transform: "none" }], { duration: 480, easing: "cubic-bezier(.16,1,.3,1)" });
      vel = 2.4; if (focus) items[cur].focus({ preventScroll: true });
    }
    function turn(d) {
      var v = visible(), k = (v.indexOf(items[cur]) + d + v.length) % v.length;
      showCard(items.indexOf(v[k])); fanIn(cards[cur]);
    }
    back.addEventListener("click", function () { close(true); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !nav.hidden && $("#lightbox").hidden) close(true); }, true); // capture: runs before the lightbox handles the same key
    filters.forEach(function (f) {
      f.addEventListener("click", function () {
        var t = f.dataset.filter; items.forEach(function (i) { i.hidden = !(t === "all" || i.dataset.type === t); });
        var v = visible(); cur = items.indexOf(v[v.length >> 1]); close(false);
      });
    });
    window.addEventListener("resize", function () { if (!box.hidden && !down) centre(nearest()); });
  }

  // ---- 3. Process: scroll turns a sketch into a published app ----
  function process() {
    var list = $(".process-grid"), steps = $$(".process-step", list), app = "assets/apps/tilt-maze/";
    if (steps.length !== 4) return;
    var wrap = el("div", "proc"), stage = el("div", "proc-stage"), scene = el("div", "scene"); scene.setAttribute("aria-hidden", "true");
    var lines = ["<b>@Composable</b>", "<b>fun</b> <s>TiltMazeHome</s>() {", "  Column {", "    Title(<u>\"Tilt Maze\"</u>)", "    MazeBoard(", "      ball = tilt.ball,", "      goal = level.goal", "    )", "    Button(<u>\"PLAY\"</u>) {", "      nav.go(<s>Game</s>)", "    }", "    Row {", "      Button(<u>\"Levels\"</u>)", "      Button(<u>\"Skins\"</u>)", "    }", "  }", "}"];
    var tick = '<svg viewBox="0 0 24 24"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>', edges = "";
    for (var z = 1; z < 9; z++) edges += '<div class="p3-edge" style="transform:translateZ(' + (-z * 2.4) + 'px)"></div>';
    scene.innerHTML = '<div class="p3">' + edges +
      '<div class="p3-front"><div class="p3-scr">' +
      '<div class="p3-l p3-wire"><svg viewBox="0 0 270 540" preserveAspectRatio="none">' +
      '<path pathLength="1" d="M70 62h130M92 92h86"/><path pathLength="1" d="M38 146l194-4 20 196-236 3Z"/><path pathLength="1" d="M50 186h120M96 262h138"/><circle pathLength="1" cx="196" cy="196" r="10"/><circle pathLength="1" cx="206" cy="304" r="15"/>' +
      '<rect pathLength="1" x="14" y="372" width="242" height="46" rx="10"/><path pathLength="1" d="M124 386l24 9-24 10Z"/><rect pathLength="1" x="14" y="430" width="115" height="36" rx="9"/><rect pathLength="1" x="141" y="430" width="115" height="36" rx="9"/><rect pathLength="1" x="14" y="478" width="242" height="36" rx="9"/></svg></div>' +
      '<div class="p3-l p3-code">' + lines.map(function (l) { return "<div>" + l + "</div>"; }).join("") + "</div>" +
      '<div class="p3-l"><img src="' + app + 'shot-1.webp" alt="" loading="lazy"></div>' +
      '<div class="p3-l p3-store"><div class="r"><img src="' + app + 'icon.webp" alt="" loading="lazy"><div><strong>Tilt Maze</strong><small>Puzzle game</small></div></div><div class="g">Install</div><div class="s"><img src="' + app + 'thumb-2.webp" alt="" loading="lazy"><img src="' + app + 'thumb-3.webp" alt="" loading="lazy"></div><p>Tilt to roll a steel ball through 120 maze levels in 6 worlds. Offline, no ads.</p></div>' +
      '<div class="p3-glare"></div></div></div>' +
      '<div class="chip3" data-s="2" data-z="90" style="left:-5.4em;top:18%">' + tick + "No crashes</div>" +
      '<div class="chip3" data-s="2" data-z="130" style="right:-4.6em;top:43%">' + tick + "Layout</div>" +
      '<div class="chip3" data-s="2" data-z="70" style="left:-4.8em;top:70%">' + tick + "Smooth</div>" +
      '<div class="chip3" data-s="3" data-z="120" style="right:-5.6em;top:27%">' + tick + "On Google Play</div>" +
      '<div class="chip3" data-s="3" data-z="80" style="left:-5.4em;top:74%">' + tick + "Source code</div></div>";
    var dots = el("div", "proc-dots", "<i></i><i></i><i></i><i></i>"); dots.setAttribute("aria-hidden", "true");
    list.before(wrap); stage.append(list, scene, dots); wrap.append(stage);
    var phone = $(".p3", scene), layers = $$(".p3-l", scene), codeLines = $$(".p3-code div", scene), chips = $$(".chip3", scene), bars = $$("i", dots), wire = $(".p3-wire", scene), glare = $(".p3-glare", scene);
    // camera keys: scroll position, rotateY, rotateX, rotateZ, zoom
    var K = [[0, -34, 14, 6, .8], [.12, -24, 8, 2, 1], [.25, -4, 2, 0, 1.22], [.37, 27, 7, -2, 1], [.5, 6, -2, 0, 1.2], [.62, -25, 7, 2, .98], [.75, 0, 0, 0, 1.2], [.87, 21, 6, -2, .98], [1, -10, 4, 0, 1.02]];
    var p = 0, live = false, step = -1;
    function cam(t) {
      for (var i = 1; i < K.length - 1 && t > K[i][0]; i++);
      var a = K[i - 1], b = K[i], u = ss(a[0], b[0], t);
      return [1, 2, 3, 4].map(function (n) { return a[n] + (b[n] - a[n]) * u; });
    }
    function paint() {
      var c = cam(p), s = Math.min(3, Math.floor(p * 4 + .04));
      phone.style.transform = "translateZ(" + ((c[3] - 1) * 420).toFixed(1) + "px) rotateX(" + c[1].toFixed(2) + "deg) rotateY(" + c[0].toFixed(2) + "deg) rotateZ(" + c[2].toFixed(2) + "deg)";
      glare.style.setProperty("--g", (c[0] * 2.4).toFixed(1) + "%");
      wire.style.setProperty("--d", ss(-.02, .17, p).toFixed(3));
      for (var i = 1; i < 4; i++) { // each stage wipes over the last one as the camera pushes in
        var w = ss(i * .25 - .055, i * .25 + .035, p), edge = 100 - w * 116;
        layers[i].style.clipPath = "polygon(0 " + (edge + 16) + "%,100% " + edge + "%,100% 101%,0 101%)";
        layers[i].style.visibility = w > 0 ? "visible" : "hidden";
      }
      codeLines.forEach(function (l, n) { l.classList.toggle("on", p > .25 + n * .0105); });
      chips.forEach(function (h, n) {
        var g = +h.dataset.s * .25, o = ss(g + .05 + n % 3 * .025, g + .1 + n % 3 * .025, p) * (g < .7 ? 1 - ss(g + .19, g + .23, p) : 1);
        h.style.setProperty("--o", o.toFixed(3)); h.style.visibility = o ? "visible" : "hidden";
        h.style.transform = "translateZ(" + (h.dataset.z * o).toFixed(0) + "px) scale(" + (.7 + .3 * o).toFixed(3) + ")";
      });
      bars.forEach(function (b, n) { b.style.setProperty("--p", clamp(p * 4 - n, 0, 1).toFixed(3)); });
      if (s !== step) { step = s; steps.forEach(function (e, n) { e.classList.toggle("on", n === s); e.classList.toggle("past", n < s); }); }
    }
    function loop() {
      if (!live) return;
      var r = wrap.getBoundingClientRect(), t = clamp((68 - r.top) / (r.height - stage.offsetHeight), 0, 1);
      if (Math.abs(t - p) > .0004) { p += (t - p) * .14; paint(); }
      requestAnimationFrame(loop);
    }
    paint();
    onScreen(wrap, function (v) { if (v && !live) { live = true; requestAnimationFrame(loop); } live = v; });
  }

  // ---- 4. Blur-in reveals and ambient colour ----
  function reveals() {
    var io = new IntersectionObserver(function (en) {
      en.forEach(function (e) {
        if (!e.isIntersecting) return;
        var n = e.target; io.unobserve(n); n.classList.add("in"); drawIcon(n);
        setTimeout(function () { n.classList.remove("rv", "in"); }, 1700);
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    function mark(sel, x, y, group) {
      $$(sel).forEach(function (n) {
        if (n.getBoundingClientRect().top < innerHeight) return; // never hide what is already on screen
        var k = group ? [].indexOf.call(n.parentNode.children, n) % group : 0;
        n.classList.add("rv"); n.style.setProperty("--rx", x); n.style.setProperty("--ry", y); n.style.setProperty("--rd", (k * .09) + "s"); io.observe(n);
      });
    }
    mark(".section-head > *", "-44px", "0", 3);
    mark(".service-card", "0", "46px", 3);
    mark(".skill-group", "50px", "0", 3);
    mark(".timeline-item, .contact-card, .cta-band", "0", "50px"); mark(".faq-item, .review", "0", "26px", 4);
  }
  function ambient() {
    var box = el("div", "amb"), map = {}; box.setAttribute("aria-hidden", "true");
    [["#main", "#f5a623"], ["#work", "#5b8def"], ["#services", "#e08a4f"], ["#why", "#45b36b"], ["#process", "#7a74e8"], ["#about", "#2fa6b5"], ["#reviews", "#45b36b"], ["#contact", "#f5a623"], ["#faq", "#5b8def"]].forEach(function (a) {
      var i = el("i"); i.style.setProperty("--c", a[1]); box.appendChild(i); map[a[0]] = i;
    });
    document.body.prepend(box); map["#main"].classList.add("on");
    function set(id) { Object.keys(map).forEach(function (k) { map[k].classList.toggle("on", k === id); }); }
    var io = new IntersectionObserver(function (en) { en.forEach(function (e) { if (e.isIntersecting) set(e.target.id ? "#" + e.target.id : "#main"); }); }, { rootMargin: "-50% 0px -49% 0px" });
    Object.keys(map).forEach(function (k) { io.observe(k === "#main" ? $(".hero-wrap") : $(k)); });
  }

  // Line icons draw themselves when their card appears
  function drawIcon(card) {
    $$(".service-icon svg *", card).forEach(function (s, k) {
      if (!s.getTotalLength) return;
      var l = s.getTotalLength(); if (!l) return;
      s.animate([{ strokeDasharray: l, strokeDashoffset: l }, { strokeDasharray: l, strokeDashoffset: 0 }], { duration: 900, delay: 350 + k * 160, easing: "ease-in-out", fill: "backwards" });
    });
  }

  // ---- 5. Skills ribbon: scroll speed drives its speed and slant ----
  function ribbon() {
    var words = ["Kotlin", "Java", "Jetpack Compose", "Android Games", "Flutter", "Google Play", "Offline-first Apps", "Shopify"];
    var box = el("div", "ribbon"), row = el("div", "ribbon-row"), set = words.map(function (w) { return "<span>" + w + "</span><span>\u2726</span>"; }).join("");
    box.setAttribute("aria-hidden", "true");
    for (var i = 0; i < 3; i++) row.appendChild(el("div", "ribbon-set", set));
    box.appendChild(row); $(".hero-wrap").after(box);
    var x = 0, v = 0, last = scrollY, live = false, dir = -1, w = 0;
    function size() { w = row.firstChild.offsetWidth; } size();
    window.addEventListener("resize", size); if (document.fonts) document.fonts.ready.then(size);
    function tick() {
      if (!live) return;
      var y = scrollY, d = clamp(y - last, -90, 90); last = y; v += (d - v) * .12;
      if (Math.abs(v) > .6) dir = v > 0 ? -1 : 1;
      x += dir * (.7 + Math.abs(v) * .42);
      if (w) { while (x <= -w) x += w; while (x > 0) x -= w; }
      row.style.transform = "translate3d(" + x.toFixed(1) + "px,0,0) skewX(" + clamp(-v * .5, -14, 14).toFixed(2) + "deg)";
      requestAnimationFrame(tick);
    }
    onScreen(box, function (s) { if (s && !live) { live = true; last = scrollY; requestAnimationFrame(tick); } live = s; });
  }

  // ---- 6. Why me: earlier cards sink back as the next one slides over ----
  function stack() {
    var grid = $(".why-grid"), cards = $$(".why-card", grid), live = false;
    cards.forEach(function (c, i) { c.style.setProperty("--i", i); var n = el("span", "why-no", "0" + (i + 1)); n.setAttribute("aria-hidden", "true"); c.prepend(n); });
    function tick() {
      if (!live) return;
      var r = cards.map(function (c) { return { t: c.getBoundingClientRect().top, h: c.offsetHeight }; });
      cards.forEach(function (c, i) {
        var k = 0; for (var n = i + 1; n < cards.length; n++) k += clamp((r[i].t + r[i].h - r[n].t) / r[i].h, 0, 1);
        c.style.transform = k > .001 ? "scale(" + (1 - k * .028).toFixed(4) + ")" : "none";
      });
      requestAnimationFrame(tick);
    }
    onScreen(grid, function (s) { if (s && !live) { live = true; requestAnimationFrame(tick); } live = s; });
  }

  // ---- 7. About: words light up at reading height and stay lit ----
  function reading() {
    var words = [];
    $$(".about-text p").forEach(function (p) {
      var t = p.textContent.trim().split(/\s+/); p.textContent = "";
      t.forEach(function (w, i) { var s = el("span", "wd"); s.textContent = w; if (i) p.append(" "); p.append(s); words.push(s); });
    });
    var next = 0, live = false, box = $(".about-text");
    function tick() {
      if (!live || next >= words.length) return;
      var line = innerHeight * .8, n = 0;
      while (next < words.length && n < 3) { // a few per frame, so fast scrolling still sweeps through
        var b = words[next].getBoundingClientRect();
        if (b.top + (b.left / innerWidth) * 40 > line) break;
        words[next++].classList.add("lit"); n++;
      }
      requestAnimationFrame(tick);
    }
    onScreen(box, function (s) { if (s && !live) { live = true; requestAnimationFrame(tick); } live = s; });
  }

  // ---- 8. Theme change opens as a circle from the button ----
  function theme() {
    var b = $(".theme-toggle"), pass = false;
    if (!document.startViewTransition) return;
    b.addEventListener("click", function (e) {
      if (pass) return;
      e.stopImmediatePropagation();
      var q = b.getBoundingClientRect(), x = q.left + q.width / 2, y = q.top + q.height / 2, R = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
      root.classList.add("vt");
      var t = document.startViewTransition(function () { pass = true; b.click(); pass = false; });
      t.ready.then(function () {
        root.animate({ clipPath: ["circle(0 at " + x + "px " + y + "px)", "circle(" + R + "px at " + x + "px " + y + "px)"] }, { duration: 620, easing: "cubic-bezier(.4,0,.2,1)", pseudoElement: "::view-transition-new(root)" });
      }).catch(function () {});
      var end = function () { root.classList.remove("vt"); }; t.finished.then(end, end);
    }, true);
  }

  // ---- 9. Footer name: letter weight follows the pointer, or drifts as a wave on phones ----
  function bigName() {
    var box = el("div", "big-name container"), live = false, px = null, W = [];
    box.setAttribute("aria-hidden", "true");
    "DILAWAR ZAMAN".split("").forEach(function (c) { box.appendChild(c === " " ? el("i", "sp") : el("span", "", c)); });
    $(".footer-bottom").before(box);
    var L = $$("span", box); L.forEach(function () { W.push(200); });
    box.addEventListener("pointermove", function (e) { if (e.pointerType === "mouse") px = e.clientX; });
    box.addEventListener("pointerleave", function () { px = null; });
    function tick(t) {
      if (!live) return;
      var w = box.clientWidth, left = box.getBoundingClientRect().left;
      var c = px === null ? (Math.sin(t / 1500) * .62 + .5) * w : px - left;
      L.forEach(function (s, i) {
        var d = Math.abs((i + .5) / L.length * w - c) / w, g = 200 + 600 * Math.exp(-d * d * 26);
        W[i] += (g - W[i]) * .12; var n = Math.round(W[i] / 10) * 10;
        if (s._w !== n) { s._w = n; s.style.fontWeight = n; }
      });
      requestAnimationFrame(tick);
    }
    onScreen(box, function (s) { if (s && !live) { live = true; requestAnimationFrame(tick); } live = s; });
  }

  // ---- 10. Mouse only: buttons lean towards the pointer, service cards light up under it ----
  function pointer() {
    if (!matchMedia("(hover: hover) and (pointer: fine)").matches) return;
    $$(".btn-primary, .round-btn").forEach(function (b) {
      b.addEventListener("pointermove", function (e) {
        var r = b.getBoundingClientRect();
        b.style.transition = "translate .12s"; b.style.translate = clamp((e.clientX - r.left - r.width / 2) * .22, -12, 12).toFixed(1) + "px " + clamp((e.clientY - r.top - r.height / 2) * .3, -8, 8).toFixed(1) + "px";
      });
      b.addEventListener("pointerleave", function () { b.style.transition = "translate .6s cubic-bezier(.2,1.8,.4,1)"; b.style.translate = "0 0"; });
    });
    $$(".service-card").forEach(function (c) {
      c.addEventListener("pointermove", function (e) { var r = c.getBoundingClientRect(); c.style.setProperty("--mx", (e.clientX - r.left) + "px"); c.style.setProperty("--my", (e.clientY - r.top) + "px"); });
    });
  }

  safe(portrait); safe(rack); safe(process); safe(stack); safe(reading); safe(ribbon); safe(reveals); safe(ambient); safe(theme); safe(bigName); safe(pointer);
  safe(function () { $(".site-header").appendChild(el("div", "read-bar")); });
})();
