(function () {
  "use strict";

  var state = { data: null, activeScenarioIdx: 0, activeScreen: 1 };

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function showScreen(num) {
    state.activeScreen = num;
    document.querySelectorAll(".screen").forEach(function (el) {
      el.classList.toggle("active", el.id === "screen-" + num);
    });
    document.querySelectorAll(".nav-btn").forEach(function (btn) {
      btn.classList.toggle("active", Number(btn.dataset.screen) === num);
    });
    document.querySelectorAll(".rail-step").forEach(function (btn) {
      btn.classList.toggle("active", Number(btn.dataset.screen) === num);
    });
  }

  function bandClass(band) {
    if (band === "A") return "band-a";
    if (band === "B") return "band-b";
    return "band-c";
  }

  function badgeClass(band) {
    if (band === "A") return "badge badge-a";
    if (band === "B") return "badge badge-b";
    return "badge badge-c";
  }

  function highlightRaw(rawText, highlights) {
    var out = escapeHtml(rawText);
    (highlights || []).forEach(function (h) {
      var tok = escapeHtml(h.token);
      out = out.replace(
        tok,
        '<span class="' + escapeHtml(h.role) + '" title="' + escapeHtml(h.note) + '">' + tok + "</span>"
      );
    });
    return out;
  }

  function renderScenario() {
    var d = state.data;
    var sc = d.scenarios[state.activeScenarioIdx];

    var bar = document.getElementById("scenarioBar");
    bar.innerHTML = "";
    d.scenarios.forEach(function (item, idx) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "scenario-btn" + (idx === state.activeScenarioIdx ? " active" : "");
      b.textContent = item.title;
      b.addEventListener("click", function () {
        state.activeScenarioIdx = idx;
        renderScenario();
      });
      bar.appendChild(b);
    });

    // Screen 3: What I Read
    document.getElementById("readRegions").innerHTML =
      '<div class="read-meta">READ QUALITY: ' + escapeHtml(sc.read_quality) + " · SCENARIO: " + escapeHtml(sc.id) + "</div>" +
      "<div>" + highlightRaw(sc.raw_text, sc.highlights) + "</div>";

    // Screen 4: Result Banner + Coverage + Chips
    var banner = document.getElementById("resultBanner");
    banner.className = "result-banner " + bandClass(sc.band);
    banner.innerHTML =
      "<strong>" + escapeHtml(sc.band_label) + "</strong>" +
      "<p>" + escapeHtml(sc.headline) + "</p>";

    document.getElementById("coveragePct").textContent = sc.coverage_pct + "%";
    document.getElementById("coverageFill").style.width = sc.coverage_pct + "%";

    document.getElementById("reasonChips").innerHTML = (sc.reason_codes || []).map(function (code) {
      return '<span class="chip">' + escapeHtml(code) + "</span>";
    }).join("");

    document.getElementById("resultDetails").innerHTML =
      '<div class="kv"><div class="kv-label">Legally Established Class</div>' + escapeHtml(sc.legally_established_class) + "</div>" +
      '<div class="kv"><div class="kv-label">Provenance Status</div>' + escapeHtml(sc.provenance_status) + "</div>" +
      '<div class="kv"><div class="kv-label">Read Quality</div>' + escapeHtml(sc.read_quality) + "</div>" +
      '<div class="kv"><div class="kv-label">Abstained</div>' + escapeHtml(sc.abstained_y_n) + "</div>";

    document.getElementById("limitationLine").textContent = d.permanent_limitation;

    // Screen 6: Print-ready DermoCard
    document.getElementById("dermocardPreview").innerHTML =
      '<div class="dc-header">' +
        '<div><div class="dc-title">DermaSafe Pass v2 — DermoCard</div><div class="dc-meta">DRAFT · SAMPLE OUTPUT · NOT LIVE CAPTURE</div></div>' +
        '<div class="dc-meta">Rulepack: ' + escapeHtml(d.rulepack_version) + "<br>Level: " + escapeHtml(d.verification_level) + "</div>" +
      "</div>" +
      '<div class="result-banner ' + bandClass(sc.band) + '"><strong>' + escapeHtml(sc.band_label) + "</strong><p>" + escapeHtml(sc.headline) + "</p></div>" +
      '<div class="read-card" style="margin-bottom:14px;"><div class="read-meta">VERBATIM PRINTED TEXT · ENGINE ' + escapeHtml(d.engine_version) + "</div>" +
        highlightRaw(sc.raw_text, sc.highlights) +
      "</div>" +
      '<div class="detail-grid">' +
        '<div class="kv"><div class="kv-label">Reason Codes</div>' + escapeHtml((sc.reason_codes || []).join(", ")) + "</div>" +
        '<div class="kv"><div class="kv-label">Legally Established Class</div>' + escapeHtml(sc.legally_established_class) + "</div>" +
        '<div class="kv"><div class="kv-label">Provenance Status</div>' + escapeHtml(sc.provenance_status) + "</div>" +
      "</div>" +
      '<p class="limitation-bar">' + escapeHtml(d.d3_intended_use) + " " + escapeHtml(d.permanent_limitation) + "</p>";
  }

  function renderStatic() {
    var d = state.data;
    document.getElementById("d3Statement").textContent = d.d3_intended_use;
    document.getElementById("aboutD3").textContent = d.d3_intended_use;

    var nav = document.getElementById("screenNav");
    var rail = document.getElementById("railSteps");
    nav.innerHTML = "";
    rail.innerHTML = "";

    document.querySelectorAll(".screen").forEach(function (el, idx) {
      var n = idx + 1;

      // Topbar pill
      var b = document.createElement("button");
      b.type = "button";
      b.className = "nav-btn" + (n === 1 ? " active" : "");
      b.dataset.screen = String(n);
      b.textContent = el.dataset.label;
      b.addEventListener("click", function () { showScreen(n); });
      nav.appendChild(b);

      // Left-rail step
      var li = document.createElement("li");
      var rb = document.createElement("button");
      rb.type = "button";
      rb.className = "rail-step" + (n === 1 ? " active" : "");
      rb.dataset.screen = String(n);
      rb.innerHTML =
        '<span class="rail-num">' + n + "</span>" +
        '<span><div class="rail-step-title">' + escapeHtml(el.dataset.short || el.dataset.label) + "</div>" +
        '<div class="rail-step-desc">' + escapeHtml(el.dataset.desc || "") + "</div></span>";
      rb.addEventListener("click", function () { showScreen(n); });
      li.appendChild(rb);
      rail.appendChild(li);
    });

    // Screen 5: Shelf View
    document.getElementById("shelfList").innerHTML = d.scenarios.map(function (sc, idx) {
      return (
        '<div class="shelf-card">' +
          '<span class="' + badgeClass(sc.band) + '">' + escapeHtml(sc.band_label) + "</span>" +
          '<div class="shelf-card-title">' + escapeHtml(sc.title) + "</div>" +
          '<div class="muted" style="margin:0 0 10px;">Rulepack ' + escapeHtml(d.rulepack_version) + " · " + escapeHtml(d.verification_level) + "</div>" +
          '<button type="button" class="btn" data-open-scenario="' + idx + '">Inspect</button>' +
        "</div>"
      );
    }).join("");

    document.querySelectorAll("[data-open-scenario]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        state.activeScenarioIdx = Number(btn.dataset.openScenario);
        renderScenario();
        showScreen(4);
      });
    });

    // Screen 7: About
    document.getElementById("aboutGrid").innerHTML =
      '<div class="kv"><div class="kv-label">Engine Version</div>' + escapeHtml(d.engine_version) + "</div>" +
      '<div class="kv"><div class="kv-label">Rulepack Version</div>' + escapeHtml(d.rulepack_version) + "</div>" +
      '<div class="kv"><div class="kv-label">Verification Badge</div>' + escapeHtml(d.verification_level) + " (NOT COUNSEL REVIEWED)</div>" +
      '<div class="kv"><div class="kv-label">Artifact Status</div>' + escapeHtml(d.artifact_status) + "</div>";

    document.getElementById("changelogList").innerHTML = d.changelog.map(function (item) {
      return "<li>" + escapeHtml(item) + "</li>";
    }).join("");

    renderScenario();
  }

  document.getElementById("ageGateCheckbox").addEventListener("change", function (ev) {
    document.getElementById("startBtn").disabled = !ev.target.checked;
  });
  document.getElementById("startBtn").addEventListener("click", function () { showScreen(2); });
  document.querySelectorAll("[data-goto]").forEach(function (btn) {
    btn.addEventListener("click", function () { showScreen(Number(btn.dataset.goto)); });
  });
  document.getElementById("printBtn").addEventListener("click", function () { window.print(); });

  var stage = document.getElementById("viewportStage");
  var deskBtn = document.getElementById("viewDesktopBtn");
  var mobBtn = document.getElementById("viewMobileBtn");
  deskBtn.addEventListener("click", function () {
    stage.classList.remove("mobile-mode");
    deskBtn.classList.add("active");
    mobBtn.classList.remove("active");
  });
  mobBtn.addEventListener("click", function () {
    stage.classList.add("mobile-mode");
    mobBtn.classList.add("active");
    deskBtn.classList.remove("active");
  });

  fetch("sample_output.json")
    .then(function (r) { return r.json(); })
    .then(function (json) {
      state.data = json;
      renderStatic();
    })
    .catch(function (err) {
      document.getElementById("d3Statement").textContent =
        "Unable to load sample_output.json locally (open via a local static server). Error: " + err.message;
    });
})();
