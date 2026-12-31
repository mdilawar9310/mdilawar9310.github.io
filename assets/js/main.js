(function () {
  "use strict";

  var WHATSAPP_NUMBER = "923321709310";
  var EMAIL = "mdilawar9310@gmail.com";

  // ---- Theme toggle ----
  var root = document.documentElement;
  var themeBtn = document.querySelector(".theme-toggle");
  function applyThemeLabel() {
    var dark = root.getAttribute("data-theme") !== "light";
    themeBtn.setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
    document.querySelector('meta[name="theme-color"]').setAttribute("content", dark ? "#0d0f14" : "#f7f6f2");
  }
  try {
    if (!localStorage.getItem("theme") && window.matchMedia("(prefers-color-scheme: light)").matches) {
      root.setAttribute("data-theme", "light");
    }
  } catch (e) {}
  applyThemeLabel();
  themeBtn.addEventListener("click", function () {
    var next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem("theme", next); } catch (e) {}
    applyThemeLabel();
  });

  // ---- Mobile nav ----
  var navToggle = document.querySelector(".nav-toggle");
  var navLinks = document.getElementById("nav-links");
  function closeNav() {
    navLinks.classList.remove("open");
    navToggle.setAttribute("aria-expanded", "false");
    navToggle.setAttribute("aria-label", "Open menu");
  }
  navToggle.addEventListener("click", function () {
    var open = navLinks.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", String(open));
    navToggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
  });
  navLinks.addEventListener("click", function (e) { if (e.target.tagName === "A") closeNav(); });

  // ---- Header border on scroll ----
  var header = document.querySelector(".site-header");
  var scrolled = false;
  window.addEventListener("scroll", function () {
    var s = window.scrollY > 8;
    if (s !== scrolled) { scrolled = s; header.classList.toggle("scrolled", s); }
  }, { passive: true });

  // ---- App filters ----
  var grid = document.getElementById("apps-grid");
  var filters = document.querySelectorAll(".filter[data-filter]");
  filters.forEach(function (f) {
    f.addEventListener("click", function () {
      var type = f.getAttribute("data-filter");
      filters.forEach(function (o) {
        var on = o === f;
        o.classList.toggle("is-active", on);
        o.setAttribute("aria-pressed", String(on));
      });
      grid.querySelectorAll(".app-card").forEach(function (c) {
        c.hidden = !(type === "all" || c.getAttribute("data-type") === type);
      });
    });
  });

  if (!grid) return; // service pages have no app grid, screenshot viewer or quote form

  // ---- Screenshot lightbox ----
  var lb = document.getElementById("lightbox");
  var lbImg = document.getElementById("lb-img");
  var lbCap = document.getElementById("lb-caption");
  var current = null, lastFocus = null;

  function showShot() {
    var c = current;
    lbImg.src = "assets/apps/" + c.slug + "/shot-" + (c.shot + 1) + ".webp";
    lbImg.alt = c.name + " screenshot " + (c.shot + 1);
    lbCap.textContent = c.name + " · " + (c.shot + 1) + " / " + c.count;
  }
  function openLb(card, shot) {
    current = { slug: card.dataset.slug, name: card.dataset.name, count: +card.dataset.shots, shot: shot };
    lastFocus = document.activeElement;
    showShot();
    lb.hidden = false;
    document.body.style.overflow = "hidden";
    lb.querySelector(".lb-close").focus();
  }
  function closeLb() {
    lb.hidden = true;
    document.body.style.overflow = "";
    if (lastFocus) lastFocus.focus();
  }
  function step(d) {
    current.shot = (current.shot + d + current.count) % current.count;
    showShot();
  }
  grid.addEventListener("click", function (e) {
    var b = e.target.closest(".shot-btn");
    if (b) openLb(b.closest(".app-card"), +b.dataset.shot);
  });
  lb.querySelector(".lb-close").addEventListener("click", closeLb);
  lb.querySelector(".lb-prev").addEventListener("click", function () { step(-1); });
  lb.querySelector(".lb-next").addEventListener("click", function () { step(1); });
  lb.addEventListener("click", function (e) { if (e.target === lb) closeLb(); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") closeNav();
    if (lb.hidden) return;
    if (e.key === "Escape") closeLb();
    else if (e.key === "ArrowLeft") step(-1);
    else if (e.key === "ArrowRight") step(1);
    else if (e.key === "Tab") {
      var f = lb.querySelectorAll("button");
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  // ---- Review form: opens WhatsApp or email; approved reviews go in data/reviews.json ----
  var rForm = document.getElementById("review-form");
  if (rForm) rForm.addEventListener("submit", function (e) {
    e.preventDefault();
    var via = (e.submitter && e.submitter.value) || "whatsapp", f = rForm.elements;
    var rating = f.rating.value, rBox = document.getElementById("r-rating");
    var checks = [[f.name, f.name.value.trim(), f.name], [rBox, rating, f.rating[0]], [f.text, f.text.value.trim(), f.text]];
    checks.forEach(function (c) { c[0].setAttribute("aria-invalid", String(!c[1])); });
    var bad = checks.filter(function (c) { return !c[1]; });
    document.getElementById("r-error").hidden = bad.length === 0;
    if (bad.length) { bad[0][2].focus(); return; }

    var text = "Hi Dilawar, here is my review.\n\n" +
      "Name: " + f.name.value.trim() + "\n" +
      (f.project.value.trim() ? "Project: " + f.project.value.trim() + "\n" : "") +
      "Rating: " + rating + "/5\n\n" +
      f.text.value.trim();
    if (via === "email") window.location.href = "mailto:" + EMAIL + "?subject=" + encodeURIComponent("Review from " + f.name.value.trim()) + "&body=" + encodeURIComponent(text);
    else window.open("https://wa.me/" + WHATSAPP_NUMBER + "?text=" + encodeURIComponent(text), "_blank", "noopener");
  });

  // ---- Quote form: compose a WhatsApp or email message ----
  var form = document.getElementById("quote-form");
  var err = document.getElementById("q-error");
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var via = (e.submitter && e.submitter.value) || "whatsapp";
    var name = form.elements.name, details = form.elements.details;
    var missing = [name, details].filter(function (f) { return !f.value.trim(); });
    [name, details].forEach(function (f) { f.setAttribute("aria-invalid", String(missing.indexOf(f) !== -1)); });
    err.hidden = missing.length === 0;
    if (missing.length) { missing[0].focus(); return; }

    var text = "Hi Dilawar, I'd like a quote.\n\n" +
      "Name: " + name.value.trim() + "\n" +
      "Project type: " + form.elements.type.value + "\n" +
      "Budget: " + form.elements.budget.value + "\n\n" +
      details.value.trim();
    var url = via === "email"
      ? "mailto:" + EMAIL + "?subject=" + encodeURIComponent("Quote request: " + form.elements.type.value) + "&body=" + encodeURIComponent(text)
      : "https://wa.me/" + WHATSAPP_NUMBER + "?text=" + encodeURIComponent(text);
    if (via === "email") window.location.href = url;
    else window.open(url, "_blank", "noopener");
  });

  // ---- Active nav link ----
  if ("IntersectionObserver" in window) {
    var links = navLinks.querySelectorAll("a");
    var navIo = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (a) { a.classList.toggle("active", a.getAttribute("href") === "#" + en.target.id); });
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    links.forEach(function (a) { var s = document.querySelector(a.getAttribute("href")); if (s) navIo.observe(s); });
  }
})();
