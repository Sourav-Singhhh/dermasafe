"""Self-contained 1-page printable local HTML DermoCard generator (TECH-06).

Inline CSS only. Zero external fonts, URLs, scripts, brand recommendations, or ads.
"""

import html
from pathlib import Path

DISCLAIMER = (
    "Non-diagnostic, product-level summary only; verify raw OCR text against physical pack."
)

_BAND_CLASS = {
    "[STOP / RED]": "band-stop",
    "[WARNING / AMBER]": "band-warning",
    "[INFO / BLUE-SLATE]": "band-info",
}


def render_dermocard_html(result: dict) -> str:
    """Render a self-contained printable HTML DermoCard from an evaluate_text() dict."""
    ui_band = str(result.get("ui_band", "[WARNING / AMBER]"))
    band_cls = _BAND_CLASS.get(ui_band, "band-warning")

    messages_html = "".join(
        f"<li>{html.escape(str(msg))}</li>"
        for msg in result.get("ui_messages", [])
    )

    findings = result.get("dermocard_findings") or result.get("all_findings") or []
    if findings:
        rows = []
        for f in findings:
            rows.append(
                "<tr>"
                f"<td>{html.escape(str(f.get('rule_id', '')))}</td>"
                f"<td>{html.escape(str(f.get('canonical', '')))}</td>"
                f"<td>{html.escape(str(f.get('status', '')))}</td>"
                f"<td>{html.escape(str(f.get('match_type', '')))}</td>"
                f"<td>{html.escape(str(f.get('legal_verified', False)))}</td>"
                f"<td>{html.escape(str(f.get('message', '')))}</td>"
                "</tr>"
            )
        findings_html = (
            "<table><thead><tr>"
            "<th>Rule ID</th><th>Canonical</th><th>Status</th>"
            "<th>Match</th><th>Verified</th><th>Note</th>"
            "</tr></thead><tbody>"
            + "".join(rows)
            + "</tbody></table>"
        )
    else:
        findings_html = "<p class=\"muted\">No Track A rule hits recorded.</p>"

    inconsistency = result.get("label_inconsistency_evidence") or []
    if inconsistency:
        ev_items = "".join(
            f"<li><strong>{html.escape(str(ev.get('class', '')))}</strong>: "
            f"<code>{html.escape(str(ev.get('matched_text', '')))}</code> "
            f"(clause: {html.escape(str(ev.get('clause', '')))})</li>"
            for ev in inconsistency
        )
        inconsistency_html = (
            "<section><h2>Label Inconsistency Evidence</h2>"
            f"<p>{html.escape(str(result.get('label_inconsistency_message', '')))}</p>"
            f"<ul>{ev_items}</ul></section>"
        )
    else:
        inconsistency_html = ""

    rulepack_version = str(result.get("rulepack_version", ""))
    if "synthetic" in rulepack_version.lower():
        synthetic_banner_html = (
            '<div class="synthetic-watermark">'
            "SYNTHETIC TEST OUTPUT — NOT VERIFIED (fixture rules only)"
            "</div>"
        )
    else:
        synthetic_banner_html = ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>DermaSafe Pass DermoCard</title>
<style>
  body {{ font-family: system-ui, -apple-system, Segoe UI, Arial, sans-serif; color: #1f2933; margin: 24px auto; max-width: 820px; line-height: 1.45; }}
  h1 {{ font-size: 20px; margin: 0 0 6px 0; }}
  h2 {{ font-size: 15px; margin: 18px 0 8px 0; border-bottom: 1px solid #d9e2ec; padding-bottom: 4px; }}
  .meta {{ font-size: 12px; color: #52606d; margin-bottom: 14px; }}
  .banner {{ padding: 12px 14px; border-radius: 6px; border: 2px solid #334e68; margin-bottom: 14px; }}
  .band-stop {{ background: #fde8e8; border-color: #9b1c1c; color: #771d1d; }}
  .band-warning {{ background: #fef3c7; border-color: #92400e; color: #78350f; }}
  .band-info {{ background: #e6f0f8; border-color: #334e68; color: #243b53; }}
  .banner strong {{ font-size: 15px; }}
  .banner ul {{ margin: 6px 0 0 18px; padding: 0; }}
  .disclaimer {{ font-size: 12px; background: #f0f4f8; border-left: 3px solid #627d98; padding: 8px 12px; margin-bottom: 14px; }}
  pre {{ white-space: pre-wrap; background: #f8fafc; border: 1px solid #d9e2ec; padding: 10px; font-size: 13px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ border: 1px solid #d9e2ec; padding: 6px 8px; text-align: left; vertical-align: top; }}
  th {{ background: #f0f4f8; }}
  .grid {{ display: flex; flex-wrap: wrap; gap: 12px; font-size: 13px; }}
  .kv {{ background: #f8fafc; border: 1px solid #d9e2ec; padding: 8px 10px; flex: 1 1 200px; }}
  .muted {{ color: #627d98; font-size: 13px; }}
  .synthetic-watermark {{ background: #f3e8ff; border: 2px dashed #6b21a8; color: #581c87; font-weight: 700; font-size: 13px; padding: 8px 12px; margin-bottom: 12px; text-align: center; letter-spacing: 0.03em; }}
  @media print {{ body {{ margin: 10px; }} }}
</style>
</head>
<body>
  <h1>DermaSafe Pass v2 — DermoCard Summary</h1>
  {synthetic_banner_html}
  <div class="meta">
    Timestamp (UTC): {html.escape(str(result.get("timestamp_utc", "")))} |
    Rulepack Version: {html.escape(str(result.get("rulepack_version", "")))} |
    Legal Verified Rules: {html.escape(str(result.get("legal_verified_count", 0)))} |
    Read Quality: {html.escape(str(result.get("read_quality", "")))}
  </div>

  <div class="banner {band_cls}">
    <strong>{html.escape(ui_band)}</strong>
    <ul>{messages_html}</ul>
  </div>

  <div class="disclaimer">{html.escape(DISCLAIMER)}</div>

  <section>
    <h2>Raw OCR / Input Text (Verbatim)</h2>
    <pre>{html.escape(str(result.get("raw_text", "")))}</pre>
  </section>

  <section>
    <h2>Track A — Ingredient &amp; Combination Findings</h2>
    <p class="muted">Headline ingredient status: <strong>{html.escape(str(result.get("ingredient_status", "NONE_DETECTED")))}</strong>
    (already_prescribed={html.escape(str(bool(result.get("already_prescribed", False))))})</p>
    {findings_html}
  </section>

  <section>
    <h2>Track B — Packaging Class &amp; Provenance Gate</h2>
    <div class="grid">
      <div class="kv"><strong>Inferred Class:</strong><br>{html.escape(str(result.get("inferred_class", "UNDETERMINED")))} ({html.escape(str(result.get("class_evidence", "UNDETERMINED")))})</div>
      <div class="kv"><strong>Legally Established Class:</strong><br>{html.escape(str(result.get("legally_established_class", "UNESTABLISHED")))}</div>
      <div class="kv"><strong>Provenance Status:</strong><br>{html.escape(str(result.get("provenance_status", "NOT_ASSESSED")))}</div>
    </div>
  </section>

  {inconsistency_html}

  <footer class="meta" style="margin-top: 20px;">
    Local-only output generated offline. Contains no brand recommendations, ads, or external links.
  </footer>
</body>
</html>
"""


def write_dermocard_html(result: dict, output_path: str | Path) -> Path:
    """Write a self-contained HTML DermoCard to disk."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_dermocard_html(result), encoding="utf-8")
    return out
