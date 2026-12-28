(function () {
  "use strict";
  var WHATSAPP_NUMBER = "923321709310", EMAIL = "mdilawar9310@gmail.com";
  var $ = function (s, p) { return (p || document).querySelector(s); };
  var $$ = function (s, p) { return Array.prototype.slice.call((p || document).querySelectorAll(s)); };
  var memory = {}; // used when the browser blocks storage
  function read(k, d) { try { var v = localStorage.getItem(k); return v === null ? (k in memory ? memory[k] : d) : JSON.parse(v); } catch (e) { return k in memory ? memory[k] : d; } }
  function write(k, v) { memory[k] = v; try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }

  function send(via, subject, text) {
    if (via === "email") location.href = "mailto:" + EMAIL + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(text);
    else window.open("https://wa.me/" + WHATSAPP_NUMBER + "?text=" + encodeURIComponent(text), "_blank", "noopener");
  }

  // ---- Currency: rupees for visitors in Pakistan, dollars for everyone else, until they choose ----
  var zone = ""; try { zone = Intl.DateTimeFormat().resolvedOptions().timeZone; } catch (e) {}
  var cur = read("cur", zone === "Asia/Karachi" ? "pkr" : "usd");
  if (cur !== "pkr") cur = "usd";
  function money(o) { return (cur === "pkr" ? "Rs " : "$") + Number(o[cur]).toLocaleString("en-US"); }
  function showPrices() {
    $$(".price").forEach(function (p) { p.textContent = money(p.dataset); });
    $$("[data-cur]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.cur === cur)); });
    drawCart();
  }

  // ---- Cart: { slug: quantity } ----
  function getCart() { var c = read("cart", {}); return c && typeof c === "object" && !Array.isArray(c) ? c : {}; }
  function showCount() {
    var c = getCart(), n = Object.keys(c).reduce(function (a, k) { return a + (+c[k] || 0); }, 0);
    $$(".cart-count").forEach(function (e) { e.textContent = n; e.hidden = !n; });
    $$(".cart-link").forEach(function (e) { e.setAttribute("aria-label", n ? "Cart, " + n + (n === 1 ? " item" : " items") : "Cart"); });
    $$("[data-add]").forEach(function (b) { b.textContent = c[b.dataset.add] ? "In cart, view" : "Add to cart"; });
  }
  function setQty(slug, n) { var c = getCart(); if (n > 0) c[slug] = Math.min(20, n); else delete c[slug]; write("cart", c); showCount(); drawCart(); }

  var catalog = $("#catalog") ? JSON.parse($("#catalog").textContent) : null;
  function lines() { var c = getCart(); return catalog.filter(function (p) { return c[p.slug]; }).map(function (p) { return { p: p, n: p.kind === "game" ? 1 : +c[p.slug] || 1 }; }); }
  function total(l) { return l.reduce(function (t, x) { return { usd: t.usd + x.p.usd * x.n, pkr: t.pkr + x.p.pkr * x.n }; }, { usd: 0, pkr: 0 }); }
  function times(p, n) { return { usd: p.usd * n, pkr: p.pkr * n }; }
  function drawCart() {
    if (!catalog) return;
    var l = lines();
    $("#cart-empty").hidden = l.length > 0;
    $("#cart-full").hidden = !l.length;
    // Names come from data/products.json, not from visitors.
    $("#cart-list").innerHTML = l.map(function (x) {
      var game = x.p.kind === "game";
      return "<li>" + (game ? '<img src="/assets/games/' + x.p.slug + '/icon.webp" width="44" height="44" alt="">' : '<i style="background:' + x.p.color + '"></i>') +
        '<div><a href="/' + (game ? "games/#" + x.p.slug : "software/" + x.p.slug + "/") + '">' + x.p.name + "</a><p>" + (game ? "Android game" : x.p.nav) + "</p>" +
        '<button type="button" class="link" data-qty="0" data-slug="' + x.p.slug + '">Remove</button></div>' +
        (game ? '<div class="qty"><span>1 game</span></div>' : '<div class="qty"><button type="button" data-qty="' + (x.n - 1) + '" data-slug="' + x.p.slug + '" aria-label="One less ' + x.p.name + '">−</button><span>' + x.n + (x.n === 1 ? " computer" : " computers") +
        '</span><button type="button" data-qty="' + (x.n + 1) + '" data-slug="' + x.p.slug + '" aria-label="One more ' + x.p.name + '">+</button></div>') + "<strong>" + money(times(x.p, x.n)) + "</strong></li>";
    }).join("");
    $("#cart-total").textContent = money(total(l));
  }

  document.addEventListener("click", function (e) {
    var t = e.target.closest("[data-add],[data-cur],[data-qty],[data-start],[data-gf]");
    if (!t) return;
    if (t.dataset.add) {
      if (getCart()[t.dataset.add]) { location.href = "/cart/"; return; }
      setQty(t.dataset.add, 1);
    } else if (t.dataset.gf) {
      $$("[data-gf]").forEach(function (b) { b.classList.toggle("is-active", b === t); b.setAttribute("aria-pressed", String(b === t)); });
      $$(".game-card").forEach(function (c) { c.hidden = t.dataset.gf !== "All" && c.dataset.type !== t.dataset.gf; });
    } else if (t.dataset.cur) { cur = t.dataset.cur; write("cur", cur); showPrices(); }
    else if (t.dataset.qty) setQty(t.dataset.slug, +t.dataset.qty);
    else if (window.innerWidth >= 900) { // phones open the demo as its own full page
      e.preventDefault();
      var box = t.closest(".demo-box"), f = document.createElement("iframe");
      f.src = box.dataset.demo + (t.dataset.start ? "?tour" : "");
      f.title = "Live demo";
      box.innerHTML = ""; box.appendChild(f); box.classList.add("is-live");
      box.insertAdjacentHTML("afterend", '<p class="form-note"><a href="' + box.dataset.demo + '" target="_blank" rel="noopener">Open the demo in a full window</a></p>');
      f.focus();
    }
  });
  window.addEventListener("storage", function () { showCount(); drawCart(); });
  window.addEventListener("pageshow", function (e) { if (e.persisted) { showCount(); showPrices(); } });

  var order = $("#order-form");
  if (order) order.addEventListener("submit", function (e) {
    e.preventDefault();
    var el = order.elements, name = el.name.value.trim(), l = lines();
    el.name.setAttribute("aria-invalid", String(!name));
    $(".form-error", order).hidden = !!name;
    if (!name) { el.name.focus(); return; }
    var text = "Hi Dilawar, I want to order:\n\n" + l.map(function (x) { return "- " + x.p.name + (x.p.kind === "game" ? " (Android game)" : " x " + x.n) + ": " + money(times(x.p, x.n)); }).join("\n") +
      "\n\nTotal: " + money(total(l)) + "\nName: " + name + (el.biz.value.trim() ? "\nBusiness: " + el.biz.value.trim() : "") + (el.note.value.trim() ? "\n\n" + el.note.value.trim() : "");
    send((e.submitter && e.submitter.value) || "whatsapp", "Order", text);
  });

  // ---- Custom project form ----
  var form = $("#project-form");
  if (form) (function () {
    var steps = $$(".wz-step", form), at = 0, err = $(".form-error", form);
    function answers() {
      var out = [], seen = {};
      $$("input,select,textarea", form).forEach(function (f) {
        if (f.closest("[data-game][hidden]") || seen[f.name]) return;
        var v;
        if (f.type === "radio" || f.type === "checkbox") { seen[f.name] = 1; v = $$('[name="' + f.name + '"]:checked', form).map(function (x) { return x.value; }).join(", "); }
        else v = f.value.trim();
        if (v) out.push([f.name, v]);
      });
      return out;
    }
    function show(n, focus) {
      at = n;
      steps.forEach(function (s, i) { s.hidden = i !== n; });
      $("#wz-label").textContent = "Step " + (n + 1) + " of " + steps.length + ": " + steps[n].dataset.title;
      $(".wz-bar i", form).style.width = (n + 1) / steps.length * 100 + "%";
      $("[data-back]", form).hidden = !n;
      $("[data-next]", form).hidden = n === steps.length - 1;
      $$("[data-send]", form).forEach(function (b) { b.hidden = n !== steps.length - 1; });
      err.hidden = true;
      if (n === steps.length - 1) review();
      if (focus) { form.scrollIntoView({ block: "start" }); var f = $("input,textarea,select", steps[n]); if (f) f.focus({ preventScroll: true }); }
    }
    function review() {
      var dl = $(".wz-review", form); dl.textContent = "";
      answers().forEach(function (a) { var t = document.createElement("dt"), d = document.createElement("dd"); t.textContent = a[0]; d.textContent = a[1]; dl.append(t, d); });
    }
    function valid() {
      var bad = null, done = {};
      $$("[required]", steps[at]).forEach(function (f) {
        if (f.closest("[data-game][hidden]") || done[f.name]) return;
        var ok;
        if (f.type === "radio") { done[f.name] = 1; ok = !!$('[name="' + f.name + '"]:checked', form); f.closest("fieldset").classList.toggle("bad", !ok); }
        else { ok = !!f.value.trim(); f.setAttribute("aria-invalid", String(!ok)); }
        if (!ok && !bad) bad = f;
      });
      err.hidden = !bad;
      if (bad) {
        var legend = bad.type === "radio" ? $("legend", bad.closest("fieldset")).textContent : $('label[for="' + bad.id + '"]').textContent;
        err.textContent = "Please answer: " + legend;
        bad.focus();
      }
      return !bad;
    }
    form.addEventListener("change", function (e) {
      var set = e.target.closest("fieldset"); if (set) set.classList.remove("bad");
      if (e.target.value.trim()) e.target.removeAttribute("aria-invalid");
      var w = $('[name="What"]:checked', form);
      $("[data-game]", form).hidden = !w || w.value !== "Android game";
      if (at === steps.length - 1) review();
      write("project", answers());
    });
    form.addEventListener("input", function () { if (at === steps.length - 1) review(); });
    $("[data-next]", form).addEventListener("click", function () { if (valid()) show(at + 1, true); });
    $("[data-back]", form).addEventListener("click", function () { show(at - 1, true); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!valid()) return;
      if (at < steps.length - 1) { show(at + 1, true); return; }
      send((e.submitter && e.submitter.value) || "whatsapp", "Custom project", "Hi Dilawar, I have a custom project.\n\n" + answers().map(function (a) { return a[0] + ": " + a[1]; }).join("\n") + "\n\nPlease send me a price.");
    });
    // Bring back answers from an earlier visit.
    var old = read("project", []);
    if (Array.isArray(old)) old.forEach(function (a) {
      $$('[name="' + String(a[0]).replace(/["\\]/g, "") + '"]', form).forEach(function (f) {
        if (f.type === "radio") f.checked = f.value === a[1];
        else if (f.type === "checkbox") f.checked = a[1].split(", ").indexOf(f.value) !== -1;
        else f.value = a[1];
      });
    });
    var w = $('[name="What"]:checked', form); $("[data-game]", form).hidden = !w || w.value !== "Android game";
    show(0);
  })();

  showCount();
  showPrices();
})();
