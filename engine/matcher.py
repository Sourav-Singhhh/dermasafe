"""Config-driven local matcher implementing Track A, Track B, and 3-band UI mapping.

TECH-03 (Track A), TECH-04 (Track B), TECH-05 (3-band UI mapper), TECH-08 (neutrality).
Pure Python standard library only. Zero hardcoded Indian Schedule H / FDC / Rule 34 values.
"""

from difflib import SequenceMatcher
from datetime import datetime, timezone
import json
from pathlib import Path
import time

from engine.normalizer import (
    extract_dosage_forms,
    extract_strengths,
    find_exact_term_matches,
    find_fuzzy_term_matches,
    get_next_token_after_span,
    is_span_negated,
    normalize_text,
    ocr_confusable_skeletons,
    split_clauses,
    strengths_match,
)

DEFAULT_ESTER_SALT_TOKENS: tuple[str, ...] = (
    "furoate",
    "valerate",
    "acetonide",
    "propionate",
    "dipropionate",
    "acetate",
    "butyrate",
)

MODIFIER_GUARD_MESSAGE = (
    "Modifier token follows base ingredient; verify exact derivative on label."
)

DAMAGED_ESTER_MESSAGE = (
    "Base name matched, but adjacent salt/ester token appears OCR-damaged or truncated; "
    "verify exact ingredient on physical pack."
)

STATUS_PRECEDENCE: dict[str, int] = {
    "PROHIBITED_FDC": 5,
    "RX_SCHEDULE_H": 4,
    "PENDING_LEGAL_TEXT": 3,
    "REVIEW_REQUIRED": 2,
    "NONE_DETECTED": 1,
}

BAND_STOP = "[STOP / RED]"
BAND_WARNING = "[WARNING / AMBER]"
BAND_INFO = "[INFO / BLUE-SLATE]"

CONFLICT_WORDING = (
    "Label inconsistency detected — conflicting packaging markers shown below; "
    "app cannot determine legality or misbranding"
)

BAND_INFO_DISCLAIMER = (
    "Checks printed text only; cannot detect undeclared or adulterated ingredients, "
    "counterfeits, or individual skin suitability."
)

PRESCRIBED_RX_TONE = "Use as directed by your prescribing doctor."
PROHIBITED_FDC_MESSAGE = (
    "Exact prohibited combination criteria matched — cannot legally be sold even with a prescription."
)
DEFAULT_RX_MESSAGE = "Prescription-only ingredient criteria matched."
PENDING_LEGAL_MESSAGE = (
    "Matched against draft rulepack with legal_verified=false; verify against primary statutory text."
)

VALID_VERIFICATION_LEVELS: tuple[str, ...] = (
    "DRAFT",
    "PRIMARY_TEXT_VERIFIED",
    "COUNSEL_REVIEWED",
)

DEFAULT_RULES_DIR = Path(__file__).resolve().parent / "rules"


def _load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def resolve_verification_level(entry: object, file_verified: bool = False) -> str:
    """Resolve explicit verification_level for a rule/term entry.

    Supports DRAFT, PRIMARY_TEXT_VERIFIED, and COUNSEL_REVIEWED.
    Falls back to PRIMARY_TEXT_VERIFIED when legal_verified=True and DRAFT otherwise.
    """
    if isinstance(entry, dict):
        raw_level = entry.get("verification_level")
        if raw_level is not None:
            level = str(raw_level).strip().upper()
            if level not in VALID_VERIFICATION_LEVELS:
                raise ValueError(
                    f"Invalid verification_level {raw_level!r}; expected one of {VALID_VERIFICATION_LEVELS}"
                )
            return level
        if "legal_verified" in entry:
            return "PRIMARY_TEXT_VERIFIED" if bool(entry["legal_verified"]) else "DRAFT"
    return "PRIMARY_TEXT_VERIFIED" if file_verified else "DRAFT"


def load_rules(
    rules_dir: str | Path = DEFAULT_RULES_DIR,
    *,
    production_mode: bool = False,
) -> dict:
    """Load all 4 external rule JSON files and compute governance metadata.

    When `production_mode=True`, any rule/term entry resolving to `DRAFT` is rejected
    with ValueError so unverified entries can never run in production mode.
    """
    rdir = Path(rules_dir)
    schedule_h = _load_json(rdir / "schedule_h_classes.json")
    banned_fdc = _load_json(rdir / "banned_fdc_exact.json")
    review_terms = _load_json(rdir / "review_required_terms.json")
    class_markers = _load_json(rdir / "class_markers.json")

    versions = [
        str(doc.get("rulepack_version", "unknown"))
        for doc in (schedule_h, banned_fdc, review_terms, class_markers)
    ]
    rulepack_version = versions[0] if len(set(versions)) == 1 else "|".join(versions)

    legal_verified_count = 0
    draft_entries_found: list[str] = []
    for doc_name, doc, key in (
        ("schedule_h_classes.json", schedule_h, "rules"),
        ("banned_fdc_exact.json", banned_fdc, "rules"),
        ("review_required_terms.json", review_terms, "terms"),
    ):
        file_verified = bool(doc.get("legal_verified", False))
        for item in doc.get(key, []):
            level = resolve_verification_level(item, file_verified=file_verified)
            if level == "DRAFT":
                label = (
                    item.get("rule_id") or item.get("term") or item.get("canonical") or "unnamed"
                    if isinstance(item, dict)
                    else str(item)
                )
                draft_entries_found.append(f"{doc_name}:{label}")
            else:
                legal_verified_count += 1

    if production_mode and draft_entries_found:
        raise ValueError(
            "Production mode rejects DRAFT rulepack entries: "
            + ", ".join(draft_entries_found[:10])
        )

    return {
        "rules_dir": str(rdir),
        "rulepack_version": rulepack_version,
        "legal_verified_count": legal_verified_count,
        "draft_entry_count": len(draft_entries_found),
        "production_mode": production_mode,
        "schedule_h": schedule_h,
        "banned_fdc": banned_fdc,
        "review_terms": review_terms,
        "class_markers": class_markers,
    }


def _term_variants(entry: str | dict) -> tuple[str, list[str]]:
    if isinstance(entry, str):
        return entry, [entry]
    canonical = entry.get("canonical") or entry.get("canonical_name") or entry.get("name") or entry.get("term") or ""
    aliases = list(entry.get("aliases") or [])
    variants: list[str] = []
    for candidate in [canonical, *aliases]:
        if candidate and candidate not in variants:
            variants.append(candidate)
    return canonical, variants


def _match_variants_in_clauses(
    clauses: list[str],
    variants: list[str],
    fuzzy_threshold: float,
) -> tuple[list[dict], list[dict]]:
    """Return (exact_hits, fuzzy_hits) for non-negated occurrences across clauses."""
    exact_hits: list[dict] = []
    fuzzy_hits: list[dict] = []

    for clause in clauses:
        clause_has_exact = False
        for term in variants:
            for start, end in find_exact_term_matches(clause, term):
                if not is_span_negated(clause, start, end):
                    clause_has_exact = True
                    exact_hits.append(
                        {
                            "term": term,
                            "matched_text": clause[start:end],
                            "clause": clause,
                            "start": start,
                            "end": end,
                        }
                    )
        if not clause_has_exact:
            for term in variants:
                for matched_text, ratio, start, end in find_fuzzy_term_matches(
                    clause, term, threshold=fuzzy_threshold
                ):
                    if not is_span_negated(clause, start, end):
                        fuzzy_hits.append(
                            {
                                "term": term,
                                "matched_text": matched_text,
                                "ratio": ratio,
                                "clause": clause,
                                "start": start,
                                "end": end,
                            }
                        )
    return exact_hits, fuzzy_hits


def _check_strength_condition(
    ing_exact_hits: list[dict],
    required_strength: str,
) -> tuple[bool, str]:
    """Check if any non-negated occurrence of an ingredient has a matching strength in its local segment."""
    saw_any_strength = False
    found_strengths: list[str] = []
    for hit in ing_exact_hits:
        clause = hit["clause"]
        tail = clause[hit["end"] :]
        local_seg = tail
        for sep in ("+", ",", ";", "|"):
            if sep in local_seg:
                local_seg = local_seg.split(sep, 1)[0]
        seg_strengths = extract_strengths(local_seg)
        if not seg_strengths:
            continue
        saw_any_strength = True
        for s in seg_strengths:
            found_strengths.append(s["raw"])
            if strengths_match(s["value"], s["unit"], required_strength):
                return True, f"matched {s['raw']}"
    if saw_any_strength:
        return False, f"strength mismatch (found {found_strengths[0]}, expected {required_strength})"
    return False, f"strength missing (expected {required_strength})"


def _is_modifier_guarded(
    clause: str,
    term: str,
    end: int,
    variants_norm: set[str],
    modifier_guard: set[str],
) -> str | None:
    """Return the modifier token if term is immediately followed by a guarded modifier not in variants."""
    if not modifier_guard:
        return None
    next_tok = get_next_token_after_span(clause, end)
    if not next_tok or next_tok not in modifier_guard:
        return None
    combined = f"{normalize_text(term)} {next_tok}"
    if combined in variants_norm:
        return None
    return next_tok


def _is_damaged_ester_token(
    clause: str,
    term: str,
    canonical: str,
    end: int,
    variants_norm: set[str],
    ester_tokens: tuple[str, ...],
) -> str | None:
    """Return the adjacent token if a base-name match precedes an OCR-damaged/truncated ester token."""
    term_norm = normalize_text(term)
    canon_norm = normalize_text(canonical)
    if term_norm == canon_norm or len(term_norm.split()) >= len(canon_norm.split()):
        return None
    next_tok = get_next_token_after_span(clause, end)
    if not next_tok:
        return None
    if next_tok in ester_tokens or f"{term_norm} {next_tok}" in variants_norm:
        return None
    next_skels = ocr_confusable_skeletons(next_tok)
    for ester in ester_tokens:
        if next_skels & ocr_confusable_skeletons(ester):
            return next_tok
        if SequenceMatcher(None, next_tok, ester).ratio() >= 0.80:
            return next_tok
    return None


def _evaluate_track_a(
    clauses: list[str],
    normalized_text: str,
    rules: dict,
    *,
    dosage_form: str | None = None,
    fuzzy_threshold: float = 0.88,
) -> tuple[str, list[dict]]:
    """Run regime-independent Track A checks across every readable composition."""
    findings: list[dict] = []

    detected_dosage_forms = extract_dosage_forms(normalized_text)
    if dosage_form:
        norm_df = normalize_text(dosage_form)
        if norm_df and norm_df not in detected_dosage_forms:
            detected_dosage_forms.append(norm_df)

    # 1. Schedule H classes
    sched_doc = rules["schedule_h"]
    sched_file_verified = bool(sched_doc.get("legal_verified", False))
    sched_mod_guard = {normalize_text(m) for m in (sched_doc.get("derivative_modifier_guard") or []) if m}
    sched_ester_tokens = tuple(
        normalize_text(e) for e in (sched_doc.get("ester_salt_tokens") or DEFAULT_ESTER_SALT_TOKENS)
    )
    for rule in sched_doc.get("rules", []):
        rule_verified = bool(rule.get("legal_verified", sched_file_verified))
        canonical, variants = _term_variants(rule)
        variants_norm = {normalize_text(v) for v in variants if v}
        rule_mod_guard = sched_mod_guard | {
            normalize_text(m) for m in (rule.get("derivative_modifier_guard") or []) if m
        }
        rule_id = rule.get("rule_id") or rule.get("id") or canonical
        exact_hits, fuzzy_hits = _match_variants_in_clauses(clauses, variants, fuzzy_threshold)

        if exact_hits:
            clean_hits: list[dict] = []
            guarded_mod: str | None = None
            damaged_ester: str | None = None
            first_hit = exact_hits[0]
            for hit in exact_hits:
                mod = _is_modifier_guarded(
                    hit["clause"], hit["term"], hit["end"], variants_norm, rule_mod_guard
                )
                if mod:
                    guarded_mod = mod
                    continue
                est = _is_damaged_ester_token(
                    hit["clause"], hit["term"], canonical, hit["end"], variants_norm, sched_ester_tokens
                )
                if est:
                    damaged_ester = est
                    continue
                clean_hits.append(hit)

            if clean_hits:
                status = "RX_SCHEDULE_H" if rule_verified else "PENDING_LEGAL_TEXT"
                message = DEFAULT_RX_MESSAGE if rule_verified else PENDING_LEGAL_MESSAGE
                findings.append(
                    {
                        "track": "A",
                        "rule_type": "schedule_h",
                        "rule_id": rule_id,
                        "canonical": canonical,
                        "status": status,
                        "match_type": "EXACT",
                        "legal_verified": rule_verified,
                        "matched_text": clean_hits[0]["matched_text"],
                        "clause": clean_hits[0]["clause"],
                        "message": message,
                    }
                )
            elif damaged_ester:
                findings.append(
                    {
                        "track": "A",
                        "rule_type": "schedule_h",
                        "rule_id": rule_id,
                        "canonical": canonical,
                        "status": "REVIEW_REQUIRED",
                        "match_type": "DAMAGED_ESTER",
                        "legal_verified": rule_verified,
                        "matched_text": f"{first_hit['matched_text']} {damaged_ester}",
                        "clause": first_hit["clause"],
                        "message": DAMAGED_ESTER_MESSAGE,
                    }
                )
            elif guarded_mod:
                findings.append(
                    {
                        "track": "A",
                        "rule_type": "schedule_h",
                        "rule_id": rule_id,
                        "canonical": canonical,
                        "status": "REVIEW_REQUIRED",
                        "match_type": "MODIFIER_GUARD",
                        "legal_verified": rule_verified,
                        "matched_text": f"{first_hit['matched_text']} {guarded_mod}",
                        "clause": first_hit["clause"],
                        "message": MODIFIER_GUARD_MESSAGE,
                    }
                )
        elif fuzzy_hits:
            best = max(fuzzy_hits, key=lambda h: h["ratio"])
            findings.append(
                {
                    "track": "A",
                    "rule_type": "schedule_h",
                    "rule_id": rule_id,
                    "canonical": canonical,
                    "status": "REVIEW_REQUIRED",
                    "match_type": "FUZZY",
                    "similarity": best["ratio"],
                    "legal_verified": rule_verified,
                    "matched_text": best["matched_text"],
                    "clause": best["clause"],
                    "message": f"Possible typo/OCR near-miss for {canonical} (similarity {best['ratio']}); manual review required.",
                }
            )

    # 2. Banned FDC exact rules
    fdc_doc = rules["banned_fdc"]
    fdc_file_verified = bool(fdc_doc.get("legal_verified", False))
    fdc_mod_guard = {normalize_text(m) for m in (fdc_doc.get("derivative_modifier_guard") or []) if m}
    for rule in fdc_doc.get("rules", []):
        rule_verified = bool(rule.get("legal_verified", fdc_file_verified))
        req_ings = rule.get("required_ingredients", [])
        rule_id = rule.get("rule_id") or rule.get("id") or "FDC_RULE"
        req_dosage_forms = [normalize_text(df) for df in rule.get("required_dosage_forms", []) if df]
        strength_conditions = rule.get("strength_conditions", {})
        rule_mod_guard = fdc_mod_guard | {
            normalize_text(m) for m in (rule.get("derivative_modifier_guard") or []) if m
        }

        exact_matched_ings: dict[str, list[dict]] = {}
        fuzzy_matched_ings: dict[str, list[dict]] = {}
        modifier_guarded_ings: dict[str, str] = {}

        for ing_entry in req_ings:
            canonical, variants = _term_variants(ing_entry)
            variants_norm = {normalize_text(v) for v in variants if v}
            exact_hits, fuzzy_hits = _match_variants_in_clauses(clauses, variants, fuzzy_threshold)
            if exact_hits:
                clean_hits: list[dict] = []
                mod_hit: str | None = None
                for hit in exact_hits:
                    mod = _is_modifier_guarded(
                        hit["clause"], hit["term"], hit["end"], variants_norm, rule_mod_guard
                    )
                    if mod:
                        mod_hit = mod
                    else:
                        clean_hits.append(hit)
                if clean_hits:
                    exact_matched_ings[canonical] = clean_hits
                elif mod_hit:
                    modifier_guarded_ings[canonical] = mod_hit
            elif fuzzy_hits:
                fuzzy_matched_ings[canonical] = fuzzy_hits

        exact_count = len(exact_matched_ings)
        fuzzy_count = len(fuzzy_matched_ings)
        guarded_count = len(modifier_guarded_ings)
        total_req = len(req_ings)

        if total_req > 0 and exact_count == total_req:
            scope_issues: list[str] = []

            if req_dosage_forms:
                if not detected_dosage_forms:
                    scope_issues.append(f"missing dosage form (expected one of {req_dosage_forms})")
                elif not any(df in req_dosage_forms for df in detected_dosage_forms):
                    scope_issues.append(
                        f"dosage form mismatch (found {detected_dosage_forms}, expected {req_dosage_forms})"
                    )

            if isinstance(strength_conditions, dict):
                for cond_ing, req_strength in strength_conditions.items():
                    cond_key = None
                    for matched_name in exact_matched_ings:
                        if normalize_text(matched_name) == normalize_text(cond_ing):
                            cond_key = matched_name
                            break
                    if cond_key is None:
                        scope_issues.append(f"missing ingredient for strength condition: {cond_ing}")
                        continue
                    ok, detail = _check_strength_condition(exact_matched_ings[cond_key], req_strength)
                    if not ok:
                        scope_issues.append(f"{cond_key}: {detail}")

            if not scope_issues:
                status = "PROHIBITED_FDC" if rule_verified else "PENDING_LEGAL_TEXT"
                message = PROHIBITED_FDC_MESSAGE if rule_verified else PENDING_LEGAL_MESSAGE
                findings.append(
                    {
                        "track": "A",
                        "rule_type": "banned_fdc_exact",
                        "rule_id": rule_id,
                        "canonical": rule.get("name") or rule_id,
                        "status": status,
                        "match_type": "EXACT_SCOPE",
                        "legal_verified": rule_verified,
                        "matched_ingredients": sorted(exact_matched_ings.keys()),
                        "message": message,
                    }
                )
            else:
                findings.append(
                    {
                        "track": "A",
                        "rule_type": "banned_fdc_exact",
                        "rule_id": rule_id,
                        "canonical": rule.get("name") or rule_id,
                        "status": "REVIEW_REQUIRED",
                        "match_type": "SCOPE_INCOMPLETE_OR_MISMATCH",
                        "legal_verified": rule_verified,
                        "matched_ingredients": sorted(exact_matched_ings.keys()),
                        "scope_issues": scope_issues,
                        "message": "Combination ingredients matched, but exact scope was not satisfied: "
                        + "; ".join(scope_issues),
                    }
                )
        elif (
            exact_count >= 2
            or (fuzzy_count >= 1 and (exact_count + fuzzy_count + guarded_count) >= 2)
            or (guarded_count >= 1 and (exact_count + guarded_count) >= 2)
        ):
            if guarded_count:
                reason = MODIFIER_GUARD_MESSAGE
                match_type = "MODIFIER_GUARD"
            elif fuzzy_count:
                reason = "Combination requires manual review (fuzzy near-miss in combination)."
                match_type = "FUZZY"
            else:
                reason = "Combination requires manual review (partial subset matched)."
                match_type = "PARTIAL_SUBSET"
            findings.append(
                {
                    "track": "A",
                    "rule_type": "banned_fdc_exact",
                    "rule_id": rule_id,
                    "canonical": rule.get("name") or rule_id,
                    "status": "REVIEW_REQUIRED",
                    "match_type": match_type,
                    "legal_verified": rule_verified,
                    "matched_ingredients": sorted(exact_matched_ings.keys()),
                    "fuzzy_ingredients": sorted(fuzzy_matched_ings.keys()),
                    "modifier_guarded_ingredients": modifier_guarded_ings,
                    "message": reason,
                }
            )

    # 3. Review-required terms
    rev_doc = rules["review_terms"]
    rev_file_verified = bool(rev_doc.get("legal_verified", False))
    for entry in rev_doc.get("terms", []):
        if isinstance(entry, dict):
            term_verified = bool(entry.get("legal_verified", rev_file_verified))
            reason = entry.get("reason") or "Flagged term requires manual review."
        else:
            term_verified = rev_file_verified
            reason = "Flagged term requires manual review."
        canonical, variants = _term_variants(entry)
        exact_hits, _ = _match_variants_in_clauses(clauses, variants, fuzzy_threshold)
        if exact_hits:
            findings.append(
                {
                    "track": "A",
                    "rule_type": "review_required_term",
                    "rule_id": canonical,
                    "canonical": canonical,
                    "status": "REVIEW_REQUIRED",
                    "match_type": "EXACT",
                    "legal_verified": term_verified,
                    "matched_text": exact_hits[0]["matched_text"],
                    "clause": exact_hits[0]["clause"],
                    "message": reason,
                }
            )

    if not findings:
        return "NONE_DETECTED", []

    headline = max(
        (f["status"] for f in findings),
        key=lambda s: STATUS_PRECEDENCE.get(s, 0),
    )
    return headline, findings


def _evaluate_track_b(
    clauses: list[str],
    rules: dict,
    *,
    pack_size_g: float | None = None,
    pack_size_ml: float | None = None,
) -> dict:
    """Run Track B label classifier and provenance gate (decoupled from Track A)."""
    cm_doc = rules["class_markers"]
    markers_map: dict[str, list[str]] = cm_doc.get("markers", {}) or {}
    matched_by_class: dict[str, list[dict]] = {}

    for class_name, marker_list in markers_map.items():
        distinct_hits: list[dict] = []
        seen_markers: set[str] = set()
        for marker in marker_list:
            m_norm = normalize_text(marker)
            if not m_norm or m_norm in seen_markers:
                continue
            for clause in clauses:
                spans = find_exact_term_matches(clause, m_norm)
                found_pos = False
                for start, end in spans:
                    if not is_span_negated(clause, start, end):
                        distinct_hits.append(
                            {
                                "class": class_name,
                                "marker": marker,
                                "matched_text": clause[start:end],
                                "clause": clause,
                            }
                        )
                        seen_markers.add(m_norm)
                        found_pos = True
                        break
                if found_pos:
                    break
        if distinct_hits:
            matched_by_class[class_name] = distinct_hits

    classes_with_hits = list(matched_by_class.keys())
    label_inconsistency_evidence: list[dict] = []
    label_inconsistency_message = ""

    if len(classes_with_hits) >= 2:
        inferred_class = "CONFLICTING"
        class_evidence = "CONFLICTING"
        for hits in matched_by_class.values():
            label_inconsistency_evidence.extend(hits)
        label_inconsistency_message = CONFLICT_WORDING
    elif len(classes_with_hits) == 1 and len(matched_by_class[classes_with_hits[0]]) >= 2:
        inferred_class = classes_with_hits[0]
        class_evidence = "ESTABLISHED_INFERRED"
    else:
        inferred_class = "UNDETERMINED"
        class_evidence = "UNDETERMINED"

    # ALWAYS keep legally_established_class separate, defaulting to UNESTABLISHED.
    legally_established_class = "UNESTABLISHED"

    small_pack = cm_doc.get("small_pack_exemptions", {}) or {}
    if class_evidence != "ESTABLISHED_INFERRED":
        provenance_status = "NOT_ASSESSED"
    elif inferred_class == "Cosmetic":
        sp_verified = bool(small_pack.get("legal_verified", False))
        thresholds = small_pack.get("thresholds", {})
        if not sp_verified or not thresholds:
            provenance_status = "PENDING_EXEMPTION_CHECK"
        elif pack_size_g is None and pack_size_ml is None:
            provenance_status = "MISSING_MANDATORY_FIELDS"
        else:
            max_g = thresholds.get("max_g")
            max_ml = thresholds.get("max_ml")
            is_small = (
                (pack_size_g is not None and max_g is not None and pack_size_g <= float(max_g))
                or (pack_size_ml is not None and max_ml is not None and pack_size_ml <= float(max_ml))
            )
            provenance_status = "EXEMPT_SMALL_PACK" if is_small else "STANDARD_PACK_CHECK"
    else:
        provenance_status = "NOT_ASSESSED"

    return {
        "inferred_class": inferred_class,
        "class_evidence": class_evidence,
        "legally_established_class": legally_established_class,
        "provenance_status": provenance_status,
        "matched_markers_by_class": matched_by_class,
        "label_inconsistency_evidence": label_inconsistency_evidence,
        "label_inconsistency_message": label_inconsistency_message,
    }


def _map_ui_band(
    ingredient_status: str,
    read_quality: str,
    track_b: dict,
    *,
    already_prescribed: bool = False,
) -> tuple[str, list[str]]:
    """Map orthogonal Track A / Track B / read_quality states into 3 UI bands."""
    messages: list[str] = []
    class_evidence = track_b["class_evidence"]
    provenance_status = track_b["provenance_status"]

    # Band 1: [STOP / RED]
    stop_reasons = []
    if ingredient_status == "PROHIBITED_FDC":
        stop_reasons.append("PROHIBITED_FDC")
        messages.append(PROHIBITED_FDC_MESSAGE)
    if ingredient_status == "RX_SCHEDULE_H":
        stop_reasons.append("RX_SCHEDULE_H")
        if already_prescribed:
            messages.append(PRESCRIBED_RX_TONE)
        else:
            messages.append(DEFAULT_RX_MESSAGE)
    if class_evidence == "CONFLICTING":
        stop_reasons.append("LABEL_INCONSISTENCY")
        messages.append(track_b["label_inconsistency_message"])

    if stop_reasons:
        return BAND_STOP, messages

    # Band 2: [WARNING / AMBER]
    warning_reasons = []
    if read_quality in ("UNREADABLE", "PARTIAL_READ"):
        warning_reasons.append(read_quality)
        messages.append(f"Image/text read quality is {read_quality}; verify against the physical pack.")
    if ingredient_status == "PENDING_LEGAL_TEXT":
        warning_reasons.append("PENDING_LEGAL_TEXT")
        messages.append(PENDING_LEGAL_MESSAGE)
    if ingredient_status == "REVIEW_REQUIRED":
        warning_reasons.append("REVIEW_REQUIRED")
        messages.append("Manual review required for flagged or incomplete ingredient match.")
    if provenance_status in ("PENDING_EXEMPTION_CHECK", "MISSING_MANDATORY_FIELDS"):
        warning_reasons.append(provenance_status)
        messages.append(f"Provenance status: {provenance_status}.")
    if class_evidence == "UNDETERMINED":
        warning_reasons.append("UNDETERMINED")
        messages.append("Packaging class could not be inferred from printed markers alone.")

    if warning_reasons:
        return BAND_WARNING, messages

    # Band 3: [INFO / BLUE-SLATE]
    messages.append(BAND_INFO_DISCLAIMER)
    return BAND_INFO, messages


def evaluate_text(
    raw_text: str,
    rules: dict,
    *,
    read_quality: str = "FULL_READ",
    dosage_form: str | None = None,
    already_prescribed: bool = False,
    brand_label: str | None = None,
    fuzzy_threshold: float = 0.88,
    pack_size_g: float | None = None,
    pack_size_ml: float | None = None,
    ocr_latency_s: float = 0.0,
) -> dict:
    """Evaluate a raw composition/label text against loaded rules.

    Note: `brand_label` is strictly pass-through metadata for logging/auditing
    and is NEVER inspected by any rule, classifier, or UI-band branch.
    """
    t0 = time.perf_counter()
    normalized = normalize_text(raw_text)
    clauses = split_clauses(raw_text)

    if read_quality == "UNREADABLE":
        ingredient_status = "NONE_DETECTED"
        all_findings: list[dict] = []
    else:
        ingredient_status, all_findings = _evaluate_track_a(
            clauses,
            normalized,
            rules,
            dosage_form=dosage_form,
            fuzzy_threshold=fuzzy_threshold,
        )

    track_b = _evaluate_track_b(
        clauses,
        rules,
        pack_size_g=pack_size_g,
        pack_size_ml=pack_size_ml,
    )

    ui_band, ui_messages = _map_ui_band(
        ingredient_status,
        read_quality,
        track_b,
        already_prescribed=already_prescribed,
    )

    eval_latency_s = time.perf_counter() - t0
    total_latency_s = round(ocr_latency_s + eval_latency_s, 6)

    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "brand_label": brand_label or "",
        "rulepack_version": rules["rulepack_version"],
        "legal_verified_count": rules["legal_verified_count"],
        "raw_text": raw_text,
        "normalized_text": normalized,
        "read_quality": read_quality,
        "already_prescribed": bool(already_prescribed),
        "ingredient_status": ingredient_status,
        "all_findings": all_findings,
        "dermocard_findings": list(all_findings),
        "inferred_class": track_b["inferred_class"],
        "class_evidence": track_b["class_evidence"],
        "legally_established_class": track_b["legally_established_class"],
        "provenance_status": track_b["provenance_status"],
        "label_inconsistency_evidence": track_b["label_inconsistency_evidence"],
        "label_inconsistency_message": track_b["label_inconsistency_message"],
        "ui_band": ui_band,
        "ui_messages": ui_messages,
        "latency_s": total_latency_s,
    }
