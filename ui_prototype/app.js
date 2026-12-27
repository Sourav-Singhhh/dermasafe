(function () {
  "use strict";

  var state = { data: null, activeScenarioIdx: 0, activeScreen: 1 };

  var LOCK_ROWS = [
    "schedule_h_classes.json",
    "banned_fdc_exact.json",
    "review_required_terms.json",
    "class_markers.json"
  ];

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

  function railClass(band) {
    if (band === "A") return "rail-a";
    if (band === "B") return "rail-b";
    return "rail-c";
  }

  // Color-independent geometric SVG icons (zero checkmarks)
  function bandIcon(band) {
    if (band === "A") {
      return '<svg class="band-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><polygon points="7.86 2 16.14 2 22 7.86 22 16.14 16.14 22 7.86 22 2 16.14 2 7.86 7.86 2"></polygon><line x1="12" y1="8" x2="12" y2="12"></line><circle cx="12" cy="16" r="1"></circle></svg>';
    }
    if (band === "B") {
      return '<svg class="band-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3L2 20h20L12 3z"></path><line x1="12" y1="9" x2="12" y2="13"></line><circle cx="12" cy="17" r="1"></circle></svg>';
    }
    return '<svg class="band-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"></circle><line x1="12" y1="11" x2="12" y2="16"></line><circle cx="12" cy="8" r="1"></circle></svg>';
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

    // Screen 3: Annotated label-panel preview with bounding-box overlay & coverage
    document.getElementById("annotatedPanel").innerHTML =
      '<div class="panel-head">' +
        '<span>SCENARIO: ' + escapeHtml(sc.id) + '</span>' +
        '<span class="tabular">READ: ' + escapeHtml(sc.read_quality) + ' · COVERAGE: ' + sc.coverage_pct + '%</span>' +
      '</div>' +
      '<div class="bbox-overlay">' +
        '<span class="bbox-tag">REGION: COMPOSITION_BLOCK</span>' +
        highlightRaw(sc.raw_text, sc.highlights) +
      '</div>';

    document.getElementById("tokenSpanChips").innerHTML = (sc.highlights || []).map(function (h) {
      return '<span class="chip">' + escapeHtml(h.token) + ' — ' + escapeHtml(h.note) + '</span>';
    }).join("") || '<span class="chip">No flagged spans</span>';

    // Screen 4: Result Banner + Coverage + Expandable Reason Codes
    var banner = document.getElementById("resultBanner");
    banner.className = "result-banner " + bandClass(sc.band);
    banner.innerHTML =
      bandIcon(sc.band) +
      '<div><strong>' + escapeHtml(sc.band_label) + '</strong><p>' + escapeHtml(sc.headline) + '</p></div>';

    document.getElementById("coveragePct").textContent = sc.coverage_pct + "%";
    document.getElementById("coverageFill").style.width = sc.coverage_pct + "%";

    document.getElementById("reasonChips").innerHTML = (sc.reason_codes || []).map(function (code) {
      return '<span class="chip">' + escapeHtml(code) + '</span>';
    }).join("");

    document.getElementById("resultDetails").innerHTML =
      '<div class="kv"><div class="kv-label">Legally Established Class</div>' + escapeHtml(sc.legally_established_class) + '</div>' +
      '<div class="kv"><div class="kv-label">Provenance Status</div>' + escapeHtml(sc.provenance_status) + '</div>' +
      '<div class="kv"><div class="kv-label">Read Quality</div>' + escapeHtml(sc.read_quality) + '</div>' +
      '<div class="kv"><div class="kv-label">Abstained</div>' + escapeHtml(sc.abstained_y_n) + '</div>';

    document.getElementById("limitationLine").textContent = d.permanent_limitation;

    // Screen 6: Print-ready DermoCard with Clinician/Pharmacist Handoff Block
    document.getElementById("dermocardPreview").innerHTML =
      '<div class="dc-header">' +
        '<div><div class="dc-title">DermaSafe Pass v2 — DermoCard</div><div class="dc-meta" style="text-align:left;">DRAFT · SAMPLE OUTPUT · NOT LIVE CAPTURE</div></div>' +
        '<div class="dc-meta">Rulepack: ' + escapeHtml(d.rulepack_version) + '<br>Level: ' + escapeHtml(d.verification_level) + ' · Counsel: 0/18</div>' +
      '</div>' +
      '<div class="result-banner ' + bandClass(sc.band) + '">' +
        bandIcon(sc.band) +
        '<div><strong>' + escapeHtml(sc.band_label) + '</strong><p>' + escapeHtml(sc.headline) + '</p></div>' +
      '</div>' +
      '<div class="annotated-panel" style="margin-bottom:14px;">' +
        '<div class="panel-head"><span>VERBATIM PRINTED TEXT</span><span class="tabular">ENGINE ' + escapeHtml(d.engine_version) + ' · COVERAGE ' + sc.coverage_pct + '%</span></div>' +
        highlightRaw(sc.raw_text, sc.highlights) +
      '</div>' +
      '<div class="detail-grid">' +
        '<div class="kv"><div class="kv-label">Reason Codes</div>' + escapeHtml((sc.reason_codes || []).join(", ")) + '</div>' +
        '<div class="kv"><div class="kv-label">Legally Established Class</div>' + escapeHtml(sc.legally_established_class) + '</div>' +
        '<div class="kv"><div class="kv-label">Provenance Status</div>' + escapeHtml(sc.provenance_status) + '</div>' +
      '</div>' +
      '<div class="handoff-box">' +
        '<strong>Pharmacist / Clinician Handoff Note</strong>' +
        'Bring the physical pack to verify printed strength, salt/ester form, and dosage instructions against current statutory schedules. This sheet records printed text only and makes no diagnostic or treatment recommendation.' +
      '</div>' +
      '<p class="limitation-bar">' + escapeHtml(d.d3_intended_use) + " " + escapeHtml(d.permanent_limitation) + '</p>';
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
      var b = document.createElement("button");
      b.type = "button";
      b.className = "nav-btn" + (n === 1 ? " active" : "");
      b.dataset.screen = String(n);
      b.textContent = el.dataset.label;
      b.addEventListener("click", function () { showScreen(n); });
      nav.appendChild(b);

      var li = document.createElement("li");
      var rb = document.createElement("button");
      rb.type = "button";
      rb.className = "rail-step" + (n === 1 ? " active" : "");
      rb.dataset.screen = String(n);
      rb.innerHTML =
        '<span class="rail-num">' + n + '</span>' +
        '<span><div class="rail-step-title">' + escapeHtml(el.dataset.short || el.dataset.label) + '</div>' +
        '<div class="rail-step-desc">' + escapeHtml(el.dataset.desc || "") + '</div></span>';
      rb.addEventListener("click", function () { showScreen(n); });
      li.appendChild(rb);
      rail.appendChild(li);
    });

    // Screen 5: Balanced 3-Column Shelf View
    document.getElementById("shelfList").innerHTML = d.scenarios.map(function (sc, idx) {
      return (
        '<div class="shelf-card ' + railClass(sc.band) + '">' +
          '<div>' +
            '<span class="' + badgeClass(sc.band) + '">BAND ' + escapeHtml(sc.band) + '</span>' +
            '<div class="shelf-card-title">' + escapeHtml(sc.title) + '</div>' +
            '<div class="shelf-meta">' +
              '<span>Tag: ' + escapeHtml(sc.id) + '</span>' +
              '<span>Rulepack: ' + escapeHtml(d.rulepack_version) + '</span>' +
              '<span>Coverage: ' + sc.coverage_pct + '%</span>' +
            '</div>' +
          '</div>' +
          '<button type="button" class="btn" data-open-scenario="' + idx + '">Inspect</button>' +
        '</div>'
      );
    }).join("");

    document.querySelectorAll("[data-open-scenario]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        state.activeScenarioIdx = Number(btn.dataset.openScenario);
        renderScenario();
        showScreen(4);
      });
    });

    // Screen 7: About & Lock Table
    document.getElementById("aboutGrid").innerHTML =
      '<div class="kv"><div class="kv-label">Engine Version</div>' + escapeHtml(d.engine_version) + '</div>' +
      '<div class="kv"><div class="kv-label">Rulepack Version</div>' + escapeHtml(d.rulepack_version) + '</div>' +
      '<div class="kv"><div class="kv-label">Verification Level</div>' + escapeHtml(d.verification_level) + '</div>' +
      '<div class="kv"><div class="kv-label">Counsel Reviewed</div>0 / 18 rows</div>';

    document.getElementById("lockTableBody").innerHTML = LOCK_ROWS.map(function (fname) {
      return (
        '<tr>' +
          '<td>' + escapeHtml(fname) + '</td>' +
          '<td>0.0.1-draft</td>' +
          '<td>0</td>' +
          '<td>false</td>' +
          '<td>0</td>' +
        '</tr>'
      );
    }).join("");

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
