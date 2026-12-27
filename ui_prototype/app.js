(function () {
  "use strict";

  let state = { data: null, activeScenarioIdx: 0, activeScreen: 1 };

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
    let out = escapeHtml(rawText);
    (highlights || []).forEach(function (h) {
      const safeTok = escapeHtml(h.token);
      out = out.replace(
        safeTok,
        '<span class="' + escapeHtml(h.role) + '" title="' + escapeHtml(h.note) + '">' + safeTok + "</span>"
      );
    });
    return out;
  }

  function renderScenario() {
    const d = state.data;
    const sc = d.scenarios[state.activeScenarioIdx];

    // Scenario buttons
    const bar = document.getElementById("scenarioBar");
    bar.innerHTML = "";
    d.scenarios.forEach(function (item, idx) {
      const b = document.createElement("button");
      b.className = "nav-btn" + (idx === state.activeScenarioIdx ? " active" : "");
      b.textContent = item.title;
      b.addEventListener("click", function () {
        state.activeScenarioIdx = idx;
        renderScenario();
      });
      bar.appendChild(b);
    });

    // Screen 3: What I Read
    document.getElementById("readRegions").innerHTML =
      "<div><strong>Read Quality:</strong> " + escapeHtml(sc.read_quality) + "</div>" +
      '<div style="margin-top:8px;">' + highlightRaw(sc.raw_text, sc.highlights) + "</div>";

    // Screen 4: Result
    const banner = document.getElementById("resultBanner");
    banner.className = "result-banner " + bandClass(sc.band);
    banner.innerHTML = "<strong>" + escapeHtml(sc.band_label) + "</strong><p style=\"margin:6px 0 0;\">" + escapeHtml(sc.headline) + "</p>";

    document.getElementById("coveragePct").textContent = sc.coverage_pct + "%";
    document.getElementById("coverageFill").style.width = sc.coverage_pct + "%";

    document.getElementById("resultDetails").innerHTML =
      '<div class="kv"><strong>Reason Codes</strong><br>' + escapeHtml(sc.reason_codes.join(", ")) + "</div>" +
      '<div class="kv"><strong>Legally Established Class</strong><br>' + escapeHtml(sc.legally_established_class) + "</div>" +
      '<div class="kv"><strong>Provenance Status</strong><br>' + escapeHtml(sc.provenance_status) + "</div>" +
      '<div class="kv"><strong>Abstained</strong><br>' + escapeHtml(sc.abstained_y_n) + "</div>";

    document.getElementById("limitationLine").textContent = d.permanent_limitation;

    // Screen 6: DermoCard Preview
    document.getElementById("dermocardPreview").innerHTML =
      '<div class="result-banner ' + bandClass(sc.band) + '"><strong>' + escapeHtml(sc.band_label) + "</strong><br>" + escapeHtml(sc.headline) + "</div>" +
      "<p><strong>Rulepack:</strong> " + escapeHtml(d.rulepack_version) + " | <strong>Verification Level:</strong> " + escapeHtml(d.verification_level) + " | <strong>Engine:</strong> " + escapeHtml(d.engine_version) + "</p>" +
      "<p><strong>Verbatim Text:</strong><br>" + highlightRaw(sc.raw_text, sc.highlights) + "</p>" +
      "<p><strong>Legally Established Class:</strong> " + escapeHtml(sc.legally_established_class) + " | <strong>Provenance:</strong> " + escapeHtml(sc.provenance_status) + "</p>" +
      '<p class="limitation-line">' + escapeHtml(d.d3_intended_use) + " " + escapeHtml(d.permanent_limitation) + "</p>";
  }

  function renderStatic() {
    const d = state.data;
    document.getElementById("d3Statement").textContent = d.d3_intended_use;

    // Nav buttons
    const nav = document.getElementById("screenNav");
    nav.innerHTML = "";
    document.querySelectorAll(".screen").forEach(function (el, idx) {
      const n = idx + 1;
      const b = document.createElement("button");
      b.className = "nav-btn" + (n === 1 ? " active" : "");
      b.dataset.screen = String(n);
      b.textContent = el.dataset.label;
      b.addEventListener("click", function () { showScreen(n); });
      nav.appendChild(b);
    });

    // Screen 5: Shelf View
    const shelf = document.getElementById("shelfList");
    shelf.innerHTML = d.scenarios.map(function (sc) {
      return (
        '<div class="shelf-card">' +
        '<span class="' + badgeClass(sc.band) + '">' + escapeHtml(sc.band_label) + "</span>" +
        '<div style="margin:6px 0 4px;"><strong>' + escapeHtml(sc.title) + "</strong></div>" +
        '<div class="muted">Rulepack: ' + escapeHtml(d.rulepack_version) + " (" + escapeHtml(d.verification_level) + ")</div>" +
        "</div>"
      );
    }).join("");

    // Screen 7: About
    document.getElementById("aboutGrid").innerHTML =
      '<div class="kv"><strong>Engine Version</strong><br>' + escapeHtml(d.engine_version) + "</div>" +
      '<div class="kv"><strong>Rulepack Version</strong><br>' + escapeHtml(d.rulepack_version) + "</div>" +
      '<div class="kv"><strong>Verification Badge</strong><br>' + escapeHtml(d.verification_level) + " (NOT COUNSEL REVIEWED)</div>" +
      '<div class="kv"><strong>Artifact Status</strong><br>' + escapeHtml(d.artifact_status) + "</div>";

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
