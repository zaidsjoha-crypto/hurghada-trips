(function () {
  "use strict";
  const supported = ["fr", "nl", "en"];
  let current = "fr";

  function price(n, lang) {
    return lang === "en" ? "€" + n : lang === "nl" ? "€ " + n : n + " €";
  }

  function setLanguage(lang, updateUrl) {
    if (!supported.includes(lang)) lang = "fr";
    current = lang;
    const t = SITE.text[lang];
    const h = SITE.html[lang];
    document.documentElement.lang = lang;
    document.querySelectorAll("[data-i]").forEach(el => { el.innerHTML = h[el.dataset.i]; });
    document.querySelectorAll("[data-ic]").forEach(el => { el.content = t[el.dataset.ic]; });
    document.querySelectorAll("[data-ia]").forEach(el => { el.setAttribute("aria-label", t[el.dataset.ia]); });
    document.querySelectorAll("[data-ialt]").forEach(el => { el.alt = t[el.dataset.ialt]; });
    document.querySelectorAll("[data-price]").forEach(el => { el.textContent = price(el.dataset.price, lang); });
    document.querySelectorAll("[data-lang]").forEach(el => { el.setAttribute("aria-pressed", String(el.dataset.lang === lang)); });
    document.querySelectorAll("[data-wa]").forEach(el => {
      const key = el.dataset.wa;
      const msg = key === "general" ? t.msg_general : t.msg_trip.replace("{trip}", t[key + "_t"]);
      el.href = "https://wa.me/" + SITE.config.whatsapp + "?text=" + encodeURIComponent(msg);
      if (key !== "general") el.setAttribute("aria-label", t.book + " — " + t[key + "_t"]);
    });
    const locale = document.querySelector('meta[property="og:locale"]');
    if (locale) locale.content = {fr:"fr_FR", nl:"nl_BE", en:"en_GB"}[lang];
    if (updateUrl) {
      try { localStorage.setItem("language", lang); } catch (_) {}
      const url = new URL(location.href);
      if (lang === "fr") url.searchParams.delete("lang");
      else url.searchParams.set("lang", lang);
      history.replaceState(null, "", url);
    }
  }

  document.querySelectorAll("[data-lang]").forEach(btn => {
    btn.addEventListener("click", () => setLanguage(btn.dataset.lang, true));
  });

  const grid = document.getElementById("trip-grid");
  document.querySelectorAll("[data-filter]").forEach(btn => {
    btn.addEventListener("click", () => {
      const filter = btn.dataset.filter;
      document.querySelectorAll("[data-filter]").forEach(b => b.setAttribute("aria-pressed", String(b === btn)));
      document.querySelectorAll(".card").forEach(card => {
        card.hidden = filter !== "all" && card.dataset.group !== filter;
      });
      grid.dataset.filter = filter;
    });
  });

  const params = new URLSearchParams(location.search);
  let initial = params.get("lang");
  if (initial === null && !params.has("lang")) {
    try { initial = localStorage.getItem("language"); } catch (_) {}
  }
  if (supported.includes(initial)) setLanguage(initial, false);
})();
