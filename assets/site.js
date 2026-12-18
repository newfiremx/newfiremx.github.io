(function () {
  // Videos menu: platforms dropdown (tap to open on phones).
  document.querySelectorAll(".navdd .dd-btn").forEach(function (b) {
    b.addEventListener("click", function (ev) {
      ev.stopPropagation();
      var dd = b.parentNode, open = !dd.classList.contains("open");
      document.querySelectorAll(".navdd.open").forEach(function (x) { x.classList.remove("open"); });
      dd.classList.toggle("open", open); b.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });
  document.addEventListener("click", function () {
    document.querySelectorAll(".navdd.open").forEach(function (x) { x.classList.remove("open"); x.querySelector(".dd-btn").setAttribute("aria-expanded", "false"); });
  });

  // Videos: the picture shows first; the YouTube player loads when the button is pressed.
  document.querySelectorAll(".video[data-id]").forEach(function (box) {
    var btn = box.querySelector("button");
    if (!btn) return;
    btn.addEventListener("click", function () {
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + box.getAttribute("data-id") + "?autoplay=1&rel=0";
      f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
      f.allowFullscreen = true;
      f.title = box.getAttribute("data-title");
      box.replaceChild(f, btn);
      f.focus();
    });
  });

  // Image of the day: a different pin each day, chosen by the visitor's date.
  var ps = document.querySelector("[data-pins]");
  if (ps) {
    try {
      var list = JSON.parse(ps.getAttribute("data-pins")), base = ps.getAttribute("data-base");
      var now = new Date();
      var day = Math.floor(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 86400000);
      var x = list[day % list.length];
      var img = ps.querySelector(".pin-day img");
      img.src = base + "assets/pines/" + x.f; img.alt = x.t;
      ps.querySelector(".pin-day").href = base + "pines/" + x.f;
      ps.querySelector(".pin-big").href = base + "pines/" + x.f;
      ps.querySelector(".pin-t").textContent = x.t;
      ps.querySelector(".pin-r").textContent = x.r;
      var lang = document.documentElement.lang === "en" ? "en-US" : "es-MX";
      ps.querySelector(".pin-date").textContent = now.toLocaleDateString(lang, { weekday: "long", day: "numeric", month: "long" });
    } catch (err) {}
  }

  // Contact form.
  var form = document.querySelector("form.form");
  if (!form) return;
  var params = new URLSearchParams(location.search);
  if (params.get("asunto")) form.subject.value = params.get("asunto");
  var url = form.getAttribute("data-brevo");
  var note = form.querySelector(".note");
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var topic = form.subject.selectedOptions[0].text;
    if (!url) {
      var body = form.message.value + "\n\n" + form.fullname.value + "\n" + form.email.value + (form.phone.value ? "\n" + form.phone.value : "");
      location.href = "mailto:info@newfire.mx?subject=" + encodeURIComponent("[newfire.mx] " + topic) + "&body=" + encodeURIComponent(body);
      return;
    }
    if (form.email_address_check.value) return;
    var mail = form.email.value.trim();
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(mail)) {
      note.textContent = form.getAttribute("data-bad"); note.className = "note err"; form.email.focus(); return;
    }
    var btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    note.textContent = form.getAttribute("data-wait"); note.className = "note";
    var data = new URLSearchParams();
    data.append("EMAIL", mail);
    data.append("FIRSTNAME", form.fullname.value.trim());
    data.append("TELEFONO", form.phone.value.trim() || "-");
    data.append("ASUNTO", topic);
    data.append("MENSAJE", form.message.value.trim());
    data.append("email_address_check", "");
    data.append("locale", form.getAttribute("data-lang")); data.append("html_type", "simple");
    fetch(url, { method: "POST", mode: "no-cors", body: data }).then(function () {
      form.reset();
      note.textContent = form.getAttribute("data-ok"); note.className = "note ok";
      note.scrollIntoView({ behavior: "smooth", block: "center" });
    }).catch(function () {
      note.textContent = form.getAttribute("data-err"); note.className = "note err";
    }).then(function () { btn.disabled = false; });
  });
})();

// Capítulo gratis: envía el correo al formulario de Brevo sin salir de la página.
(function () {
  var forms = document.querySelectorAll("form.chform");
  Array.prototype.forEach.call(forms, function (form) {
    var note = form.querySelector(".note");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (form.email_address_check.value) return;
      var mail = form.EMAIL.value.trim();
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(mail)) {
        note.textContent = form.getAttribute("data-err"); note.className = "note err"; return;
      }
      var btn = form.querySelector("button[type=submit]");
      btn.disabled = true;
      var data = new URLSearchParams();
      data.append("EMAIL", mail); data.append("email_address_check", "");
      data.append("locale", form.locale.value); data.append("html_type", "simple");
      fetch(form.action, { method: "POST", mode: "no-cors", body: data }).then(function () {
        form.reset();
        note.textContent = form.getAttribute("data-ok"); note.className = "note ok";
      }).catch(function () {
        note.textContent = form.getAttribute("data-err"); note.className = "note err";
      }).then(function () { btn.disabled = false; });
    });
  });
})();
