/* PJ Limpezas — interações e medição (GTM/GA4 via dataLayer) */
(function () {
  "use strict";
  document.documentElement.classList.remove("no-js");
  window.dataLayer = window.dataLayer || [];
  var track = function (event, data) { window.dataLayer.push(Object.assign({ event: event }, data || {})); };

  // Cabeçalho com vidro ao rolar
  var header = document.querySelector(".header");
  var onScroll = function () { if (header) header.classList.toggle("is-scrolled", window.scrollY > 12); };
  onScroll(); window.addEventListener("scroll", onScroll, { passive: true });

  // Dropdown de serviços (teclado + mouse)
  document.querySelectorAll(".dd").forEach(function (dd) {
    var btn = dd.querySelector("button");
    var set = function (v) { dd.dataset.open = v; btn.setAttribute("aria-expanded", v); };
    btn.addEventListener("click", function () { set(dd.dataset.open !== "true"); });
    dd.addEventListener("mouseenter", function () { if (matchMedia("(hover:hover)").matches) set(true); });
    dd.addEventListener("mouseleave", function () { if (matchMedia("(hover:hover)").matches) set(false); });
    dd.addEventListener("keydown", function (e) { if (e.key === "Escape") { set(false); btn.focus(); } });
    document.addEventListener("click", function (e) { if (!dd.contains(e.target)) set(false); });
  });

  // Menu mobile
  var mnav = document.querySelector(".mobile-nav");
  document.querySelectorAll("[data-menu]").forEach(function (b) {
    b.addEventListener("click", function () {
      var open = b.dataset.menu === "open";
      mnav.dataset.open = open;
      document.body.style.overflow = open ? "hidden" : "";
      document.querySelectorAll('[data-menu="open"]').forEach(function (x) { x.setAttribute("aria-expanded", open); });
      if (open) mnav.querySelector('[data-menu="close"]').focus();
    });
  });
  if (mnav) mnav.querySelectorAll('a[href*="#"]').forEach(function (a) {
    a.addEventListener("click", function () { mnav.dataset.open = false; document.body.style.overflow = ""; });
  });
  // Âncora ativa no menu
  var navLinks = document.querySelectorAll('.nav a[href^="#"]');
  if (navLinks.length && "IntersectionObserver" in window) {
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        navLinks.forEach(function (l) { if (l.getAttribute("href") === "#" + en.target.id) l.setAttribute("aria-current", "true"); else l.removeAttribute("aria-current"); });
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    navLinks.forEach(function (l) { var t = document.querySelector(l.getAttribute("href")); if (t) spy.observe(t); });
  }
  // Abrir a política ao seguir o link #privacidade
  document.querySelectorAll('a[href$="#privacidade"]').forEach(function (a) {
    a.addEventListener("click", function () { var d = document.querySelector("#privacidade details"); if (d) d.open = true; });
  });
  if (mnav) mnav.addEventListener("keydown", function (e) { if (e.key === "Escape") mnav.querySelector('[data-menu="close"]').click(); });

  // Comparador antes/depois
  document.querySelectorAll(".compare input").forEach(function (r) {
    var c = r.closest(".compare");
    var upd = function () { c.style.setProperty("--pos", r.value + "%"); };
    r.addEventListener("input", upd); upd();
  });

  // Revelar ao rolar
  var els = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    els.forEach(function (el) { io.observe(el); });
  } else { els.forEach(function (el) { el.classList.add("in"); }); }

  // Eventos: clique no WhatsApp e no telefone
  document.addEventListener("click", function (e) {
    var a = e.target.closest("a"); if (!a) return;
    var href = a.getAttribute("href") || "";
    if (href.indexOf("wa.me/") > -1) track("whatsapp_click", { link_location: a.dataset.loc || "", page_path: location.pathname });
    else if (href.indexOf("tel:") === 0) track("phone_click", { link_location: a.dataset.loc || "", page_path: location.pathname });
  });

  // Formulário -> WhatsApp (sem banco de dados no site)
  var form = document.getElementById("form-orcamento");
  if (form) form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!form.reportValidity()) return;
    var f = new FormData(form);
    var msg = "Olá! Vim pelo site da PJ Limpezas e quero um orçamento de " + (f.get("servico") || "limpeza").toLowerCase() + ".\n\n" +
      "Nome: " + f.get("nome") + "\nTelefone: " + f.get("telefone") + "\nCidade: " + f.get("cidade") +
      (f.get("mensagem") ? "\nDetalhes: " + f.get("mensagem") : "");
    track("form_submit", { form_name: "orcamento", servico: f.get("servico"), cidade: f.get("cidade") });
    window.open("https://wa.me/5547999450287?text=" + encodeURIComponent(msg), "_blank", "noopener");
  });

  // Ano no rodapé
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
