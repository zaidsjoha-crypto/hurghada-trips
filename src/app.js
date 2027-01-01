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
      let msg = key === "general" ? t.msg_general : t.msg_trip;
      if (SITE.packs && SITE.packs[key]) {
        const p = SITE.packs[key];
        msg = t.msg_pack.replace("{pack}", t[key + "_t"])
          .replace("{trips}", () => p.trips.map(k => t[k + "_t"]).join(", "))
          .replace("{price}", () => price(p.price, lang));
      } else if (key !== "general") {
        msg = t.msg_trip.replace("{trip}", t[key + "_t"]);
      }
      el.href = "https://wa.me/" + SITE.config.whatsapp + "?text=" + encodeURIComponent(msg);
      if (key !== "general") el.setAttribute("aria-label", (SITE.packs && SITE.packs[key] ? t.pack_book : t.book) + " — " + t[key + "_t"]);
    });
    const locale = document.querySelector('meta[property="og:locale"]');
    if (locale) locale.content = {fr:"fr_FR", nl:"nl_BE", en:"en_GB"}[lang];
    if (typeof syncFormLanguage === "function") syncFormLanguage();
    if (updateUrl) {
      try { localStorage.setItem("language", lang); } catch (_) {}
      const url = new URL(location.href);
      if (lang === "fr") url.searchParams.delete("lang");
      else url.searchParams.set("lang", lang);
      history.replaceState(null, "", url);
    }
  }


  const form = document.getElementById("prebook-form");
  const arrival = document.getElementById("pb-arrival");
  const departure = document.getElementById("pb-departure");
  const adults = document.getElementById("pb-adults");
  const children = document.getElementById("pb-children");
  const agesWrap = document.getElementById("pb-ages-wrap");
  const agesBox = document.getElementById("pb-ages");
  const hotel = document.getElementById("pb-hotel");
  const contactLang = document.getElementById("pb-language");
  const errorBox = document.getElementById("pb-error");
  const fallback = document.getElementById("pb-fallback");
  let errorField = null;
  let errorKey = "";

  function today() {
    const d = new Date();
    return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  }

  function ageText(value, t) {
    if (value === "") return t.f_age_choose;
    if (value === "0") return t.f_baby;
    return value + " " + (value === "1" ? t.f_year : t.f_years);
  }

  function renderAges() {
    const t = SITE.text[current];
    const previous = Array.from(agesBox.querySelectorAll("select")).map(el => el.value);
    const count = Number(children.value) || 0;
    agesBox.replaceChildren();
    agesWrap.hidden = count === 0;
    for (let i = 0; i < count; i++) {
      const field = document.createElement("div");
      field.className = "field";
      const label = document.createElement("label");
      const select = document.createElement("select");
      select.id = "pb-age-" + i;
      select.required = true;
      label.htmlFor = select.id;
      label.textContent = t.f_child + " " + (i + 1);
      for (let age = -1; age <= 17; age++) {
        const option = document.createElement("option");
        option.value = age < 0 ? "" : String(age);
        option.textContent = ageText(option.value, t);
        select.appendChild(option);
      }
      select.value = previous[i] || "";
      field.append(label, select);
      agesBox.appendChild(field);
    }
  }

  function clearError() {
    errorBox.hidden = true;
    errorBox.textContent = "";
    errorKey = "";
    if (errorField) {
      errorField.removeAttribute("aria-invalid");
      errorField = null;
    }
  }

  function showError(field, key, nativeMessage) {
    clearError();
    errorField = field;
    errorKey = key || "";
    field.setAttribute("aria-invalid", "true");
    errorBox.textContent = key ? SITE.text[current][key] : nativeMessage;
    errorBox.hidden = false;
    field.focus();
  }

  function syncFormLanguage() {
    const t = SITE.text[current];
    document.querySelectorAll("[data-ip]").forEach(el => { el.placeholder = t[el.dataset.ip]; });
    contactLang.value = current;
    renderAges();
    if (errorField) {
      if (errorKey) errorBox.textContent = t[errorKey];
      else clearError();
    }
  }

  function updateDates() {
    const now = today();
    arrival.min = now;
    departure.min = arrival.value && arrival.value >= now ? arrival.value : now;
  }

  function formatDate(value, lang) {
    const parts = value.split("-").map(Number);
    const locale = {fr:"fr-FR", nl:"nl-BE", en:"en-GB"}[lang];
    return new Intl.DateTimeFormat(locale, {day:"numeric", month:"long", year:"numeric", timeZone:"UTC"})
      .format(new Date(Date.UTC(parts[0], parts[1] - 1, parts[2])));
  }

  children.addEventListener("change", renderAges);
  arrival.addEventListener("change", updateDates);
  form.addEventListener("input", () => {
    clearError();
    fallback.hidden = true;
  });
  form.addEventListener("change", () => {
    clearError();
    fallback.hidden = true;
  });

  document.querySelectorAll("[data-select-pack]").forEach(link => {
    link.addEventListener("click", () => {
      const box = Array.from(form.querySelectorAll('input[name="interest"]'))
        .find(el => el.value === link.dataset.selectPack);
      if (box) box.checked = true;
      clearError();
      fallback.hidden = true;
    });
  });

  form.addEventListener("submit", event => {
    event.preventDefault();
    clearError();
    updateDates();

    const fields = [arrival, departure, adults, children, ...agesBox.querySelectorAll("select"), hotel, contactLang];
    for (const field of fields) {
      if (field === arrival && arrival.value && arrival.value < today()) {
        showError(arrival, "f_err_past");
        return;
      }
      if (field === departure && arrival.value && departure.value && departure.value < arrival.value) {
        showError(departure, "f_err_dates");
        return;
      }
      if (field === hotel && !hotel.value.trim()) {
        showError(hotel, "f_err_hotel");
        return;
      }
      if (!field.checkValidity()) {
        showError(field, "", field.validationMessage);
        return;
      }
    }

    const selected = Array.from(form.querySelectorAll('input[name="interest"]:checked'));
    if (!selected.length) {
      showError(form.querySelector('input[name="interest"]'), "f_err_choice");
      return;
    }

    const lang = contactLang.value;
    const t = SITE.text[lang];
    const ages = Array.from(agesBox.querySelectorAll("select")).map(el => ageText(el.value, t));
    const childCount = Number(children.value);
    const languageNames = {fr:"Français", nl:"Nederlands", en:"English"};
    const colon = lang === "fr" ? " : " : ": ";
    const lines = [
      t.m_intro,
      "",
      t.f_arrival + colon + formatDate(arrival.value, lang),
      t.f_departure + colon + formatDate(departure.value, lang),
      t.f_adults + colon + Number(adults.value),
      t.f_children + colon + (childCount ? childCount + " (" + ages.join(", ") + ")" : t.m_none),
      t.f_hotel + colon + hotel.value.trim(),
      t.f_interest + colon,
      ...selected.map(el => "- " + (el.value === "help" ? t.f_help_me : t[el.value + "_t"])),
      t.f_language + colon + languageNames[lang],
      "",
      t.m_outro
    ];
    const url = "https://wa.me/" + SITE.config.whatsapp + "?text=" + encodeURIComponent(lines.join("\n"));
    fallback.href = url;
    fallback.hidden = false;
    const opened = window.open(url, "_blank");
    if (opened) {
      try { opened.opener = null; } catch (_) {}
    } else {
      window.location.href = url;
    }
  });

  updateDates();
  renderAges();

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
