"""Task A2 unit and governance tests (TECH-01 through TECH-08).

Uses Python standard library unittest + synthetic NOT_REAL_LAW fixtures only.
"""

import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.dermocard import render_dermocard_html  # noqa: E402
from engine.matcher import (  # noqa: E402
    BAND_INFO,
    BAND_STOP,
    BAND_WARNING,
    PRESCRIBED_RX_TONE,
    evaluate_text,
    load_rules,
)
from engine.normalizer import normalize_text  # noqa: E402

PROD_RULES_DIR = ROOT / "engine" / "rules"
MOCK_RULES_DIR = ROOT / "tests" / "mock_rules_SYNTHETIC_ONLY"
SAMPLE_CARD_OUT = ROOT / "results" / "task_a2_sample_dermocard.html"

FORBIDDEN_UI_PHRASES = (
    "buy",
    "recommended product",
    "shop",
    "cerave",
    "la roche-posay",
    "vichy",
    "loreal",
    "l'oréal",
    "illegal",
    "misbranded",
    "safe",
    "approved",
    "cleared",
    "diagnoses",
)


def _assert_no_forbidden_ui_phrases(testcase: unittest.TestCase, text: str) -> None:
    lower = text.lower()
    for phrase in FORBIDDEN_UI_PHRASES:
        pattern = r"(?<![a-z])" + re.escape(phrase) + r"(?![a-z])"
        # Strip the product name "DermaSafe" before checking standalone word "safe".
        cleaned = lower.replace("dermasafe", "")
        match = re.search(pattern, cleaned)
        testcase.assertIsNone(
            match,
            f"Forbidden UI phrase {phrase!r} found in output text: {text!r}",
        )


class TestDermaSafeEngineAndGovernance(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mock_rules = load_rules(MOCK_RULES_DIR)

    def test_production_rulepacks_remain_empty_and_unverified(self) -> None:
        expected_empty = {
            "schedule_h_classes.json": "rules",
            "banned_fdc_exact.json": "rules",
            "review_required_terms.json": "terms",
            "class_markers.json": "markers",
        }
        for filename, key in expected_empty.items():
            path = PROD_RULES_DIR / filename
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertFalse(data.get("legal_verified"), f"{filename} must remain legal_verified=false")
            self.assertEqual(data.get("status"), "PENDING_PRIMARY_TEXT", f"{filename} status changed")
            self.assertEqual(len(data.get(key)), 0, f"{filename} {key!r} must remain empty")

    def test_hyphenated_line_break_normalization(self) -> None:
        self.assertEqual(
            normalize_text("MOCK-\nSTEROID   valerate"),
            "mocksteroid valerate",
        )

    def test_negation_pure_list_and_mixed_trap(self) -> None:
        # Pure suffix negation and 0% prefix negation -> NONE_DETECTED
        r1 = evaluate_text("MOCKSTEROID-free moisturizer. 0% MOCK_HYDROQ.", self.mock_rules)
        self.assertEqual(r1["ingredient_status"], "NONE_DETECTED")

        # List negation: free from X, Y and Z
        r2 = evaluate_text("Free from MOCKSTEROID, MOCK_HYDROQ and MOCK_TRET.", self.mock_rules)
        self.assertEqual(r2["ingredient_status"], "NONE_DETECTED")

        # Mixed trap: suffix negation on paraben must NOT negate active ingredient
        r3 = evaluate_text("paraben-free, mocksteroid valerate 0.1% w/w", self.mock_rules)
        self.assertEqual(r3["ingredient_status"], "RX_SCHEDULE_H")
        self.assertEqual(r3["ui_band"], BAND_STOP)

    def test_lexical_boundary_collisions_do_not_trigger(self) -> None:
        r = evaluate_text("Contains mocksterol and mockretinol gentle base.", self.mock_rules)
        self.assertEqual(r["ingredient_status"], "NONE_DETECTED")
        self.assertEqual(r["all_findings"], [])

    def test_fdc_exact_vs_incomplete_and_fuzzy(self) -> None:
        # Exact scope match -> PROHIBITED_FDC
        exact = evaluate_text(
            "MOCK_FDC_A 2.0% w/w; MOCK_FDC_B 0.1% w/w cream",
            self.mock_rules,
        )
        self.assertEqual(exact["ingredient_status"], "PROHIBITED_FDC")
        self.assertEqual(exact["ui_band"], BAND_STOP)

        # Missing strength -> REVIEW_REQUIRED (never PROHIBITED_FDC)
        missing_str = evaluate_text("MOCK_FDC_A; MOCK_FDC_B cream", self.mock_rules)
        self.assertEqual(missing_str["ingredient_status"], "REVIEW_REQUIRED")
        self.assertNotEqual(missing_str["ingredient_status"], "PROHIBITED_FDC")

        # Wrong strength -> REVIEW_REQUIRED
        wrong_str = evaluate_text("MOCK_FDC_A 1.0% w/w; MOCK_FDC_B 0.1% w/w cream", self.mock_rules)
        self.assertEqual(wrong_str["ingredient_status"], "REVIEW_REQUIRED")

        # Wrong dosage form -> REVIEW_REQUIRED
        wrong_df = evaluate_text("MOCK_FDC_A 2.0% w/w; MOCK_FDC_B 0.1% w/w gel", self.mock_rules)
        self.assertEqual(wrong_df["ingredient_status"], "REVIEW_REQUIRED")

        # Fuzzy typo (single char OCR swap) -> REVIEW_REQUIRED (never PROHIBITED_FDC)
        fuzzy = evaluate_text("M0CK_FDC_A 2.0% w/w; MOCK_FDC_B 0.1% w/w cream", self.mock_rules)
        self.assertEqual(fuzzy["ingredient_status"], "REVIEW_REQUIRED")
        self.assertNotEqual(fuzzy["ingredient_status"], "PROHIBITED_FDC")

    def test_unverified_rule_routes_to_pending_legal_text(self) -> None:
        r = evaluate_text("Contains MOCK_PENDING_DRUG 0.5% cream", self.mock_rules)
        self.assertEqual(r["ingredient_status"], "PENDING_LEGAL_TEXT")
        self.assertEqual(r["ui_band"], BAND_WARNING)

    def test_track_a_b_decoupling_undetermined_class_still_flags_rx(self) -> None:
        r = evaluate_text("MOCKSTEROID 0.1% cream", self.mock_rules)
        self.assertEqual(r["inferred_class"], "UNDETERMINED")
        self.assertEqual(r["legally_established_class"], "UNESTABLISHED")
        self.assertEqual(r["ingredient_status"], "RX_SCHEDULE_H")
        self.assertEqual(r["ui_band"], BAND_STOP)

    def test_conflicting_markers_emit_label_inconsistency_with_neutral_wording(self) -> None:
        text = "synthetic_cosmetic_lic. synthetic_drug_lic."
        r = evaluate_text(text, self.mock_rules)
        self.assertEqual(r["inferred_class"], "CONFLICTING")
        self.assertEqual(r["class_evidence"], "CONFLICTING")
        self.assertEqual(r["legally_established_class"], "UNESTABLISHED")
        self.assertEqual(r["ui_band"], BAND_STOP)
        self.assertTrue(len(r["label_inconsistency_evidence"]) >= 2)
        joined = " ".join(r["ui_messages"])
        self.assertIn("Label inconsistency detected", joined)
        self.assertNotIn("illegal", joined.lower())
        self.assertNotIn("misbranded", joined.lower())

    def test_already_prescribed_softens_rx_only_and_keeps_dermocard_finding(self) -> None:
        rx = evaluate_text(
            "MOCKSTEROID 0.1% cream",
            self.mock_rules,
            already_prescribed=True,
        )
        self.assertEqual(rx["ingredient_status"], "RX_SCHEDULE_H")
        self.assertEqual(rx["ui_band"], BAND_STOP)
        self.assertIn(PRESCRIBED_RX_TONE, rx["ui_messages"])
        self.assertTrue(len(rx["dermocard_findings"]) >= 1)
        html_out = render_dermocard_html(rx)
        self.assertIn("MOCKSTEROID", html_out)

        fdc = evaluate_text(
            "MOCK_FDC_A 2.0% w/w; MOCK_FDC_B 0.1% w/w cream",
            self.mock_rules,
            already_prescribed=True,
        )
        self.assertEqual(fdc["ingredient_status"], "PROHIBITED_FDC")
        self.assertEqual(fdc["ui_band"], BAND_STOP)
        joined_fdc = " ".join(fdc["ui_messages"])
        self.assertNotIn(PRESCRIBED_RX_TONE, joined_fdc)
        self.assertIn("even with a prescription", joined_fdc)

    def test_read_quality_gate_blocks_band_info(self) -> None:
        clean_cosmetic = (
            "synthetic_cosmetic_lic. external cosmetic use only. aqua, glycerin."
        )
        for q in ("PARTIAL_READ", "UNREADABLE"):
            r = evaluate_text(clean_cosmetic, self.mock_rules, read_quality=q)
            self.assertNotEqual(r["ui_band"], BAND_INFO)
            self.assertEqual(r["ui_band"], BAND_WARNING)

    def test_tech08_brand_swap_parity_and_no_forbidden_ui_phrases(self) -> None:
        composition = "synthetic_cosmetic_lic. external cosmetic use only. MOCKSTEROID 0.1% cream."
        brands = ["L'Oréal/LDB", "Competitor", "Anonymous"]
        results = [
            evaluate_text(composition, self.mock_rules, brand_label=b)
            for b in brands
        ]
        keys_to_match = (
            "ingredient_status",
            "inferred_class",
            "class_evidence",
            "legally_established_class",
            "provenance_status",
            "ui_band",
            "ui_messages",
            "all_findings",
        )
        base = results[0]
        for other in results[1:]:
            for k in keys_to_match:
                self.assertEqual(base[k], other[k], f"Brand-swap mismatch on field {k!r}")

        for res in results:
            _assert_no_forbidden_ui_phrases(self, " ".join(res["ui_messages"]))
            card_html = render_dermocard_html(res)
            _assert_no_forbidden_ui_phrases(self, card_html)

    def test_cli_smoke_test_exports_sample_dermocard(self) -> None:
        cmd = [
            sys.executable,
            str(ROOT / "engine" / "run_cli.py"),
            "--rules-dir",
            str(MOCK_RULES_DIR),
            "--text",
            "synthetic_cosmetic_lic. external cosmetic use only. MOCKSTEROID 0.1% cream.",
            "--brand-label",
            "Anonymous",
            "--dermocard-out",
            str(SAMPLE_CARD_OUT),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, f"CLI failed:\n{proc.stderr}\n{proc.stdout}")
        self.assertTrue(SAMPLE_CARD_OUT.is_file(), "Sample DermoCard HTML was not written")
        html_text = SAMPLE_CARD_OUT.read_text(encoding="utf-8")
        self.assertIn("DermaSafe Pass v2", html_text)
        self.assertIn("MOCKSTEROID", html_text)
        self.assertIn("UNESTABLISHED", html_text)
        _assert_no_forbidden_ui_phrases(self, html_text)

    def test_a31_modifier_guard_routes_to_review_required(self) -> None:
        smoke = load_rules(ROOT / "tests" / "adversarial" / "candidate_smoke_rules_UNVERIFIED")
        r = evaluate_text(
            "Kojic acid dipalmitate 2% w/w; Arbutin 2% w/w; Octinoxate 7.5% w/w cream",
            smoke,
        )
        self.assertEqual(r["ingredient_status"], "REVIEW_REQUIRED")
        self.assertIn("Modifier token follows base ingredient", " ".join(f["message"] for f in r["all_findings"]))

    def test_a31_ocr_confusable_catches_deson1de(self) -> None:
        smoke = load_rules(ROOT / "tests" / "adversarial" / "candidate_smoke_rules_UNVERIFIED")
        r = evaluate_text("deson1de 0.05% w/w lotion", smoke)
        self.assertEqual(r["ingredient_status"], "REVIEW_REQUIRED")

    def test_a31_damaged_ester_routes_to_review_required(self) -> None:
        smoke = load_rules(ROOT / "tests" / "adversarial" / "candidate_smoke_rules_UNVERIFIED")
        for sample in (
            "MOMETASONE FUR0ATE 0.1% W/W CREAM",
            "betamethasone valerat 0.1% w/w",
            "fluocinolone acetonid 0.01% w/w",
        ):
            r = evaluate_text(sample, smoke)
            self.assertEqual(r["ingredient_status"], "REVIEW_REQUIRED", f"Failed on {sample}")

    def test_a31_strength_missing_vs_mismatch_wording(self) -> None:
        missing = evaluate_text("MOCK_FDC_A 2.0% w/w + MOCK_FDC_B cream", self.mock_rules)
        self.assertEqual(missing["ingredient_status"], "REVIEW_REQUIRED")
        self.assertIn("strength missing (expected 0.1%)", missing["all_findings"][0]["message"])

        mismatch = evaluate_text("MOCK_FDC_A 2.0% w/w + MOCK_FDC_B 0.5% w/w cream", self.mock_rules)
        self.assertEqual(mismatch["ingredient_status"], "REVIEW_REQUIRED")
        self.assertIn("strength mismatch (found 0.5% w/w, expected 0.1%)", mismatch["all_findings"][0]["message"])

    def test_t1_verification_level_blocks_draft_in_production_mode(self) -> None:
        from engine.matcher import resolve_verification_level

        self.assertEqual(resolve_verification_level({"verification_level": "DRAFT"}), "DRAFT")
        self.assertEqual(
            resolve_verification_level({"verification_level": "PRIMARY_TEXT_VERIFIED"}),
            "PRIMARY_TEXT_VERIFIED",
        )
        self.assertEqual(
            resolve_verification_level({"verification_level": "COUNSEL_REVIEWED"}),
            "COUNSEL_REVIEWED",
        )
        # Empty production rulepacks contain zero DRAFT entries -> allowed.
        empty_prod = load_rules(PROD_RULES_DIR, production_mode=True)
        self.assertEqual(empty_prod["draft_entry_count"], 0)
        # Unverified smoke rulepack has DRAFT entries -> blocked in production_mode.
        with self.assertRaises(ValueError):
            load_rules(
                ROOT / "tests" / "adversarial" / "candidate_smoke_rules_UNVERIFIED",
                production_mode=True,
            )

    def test_t2_forbidden_words_absent_from_ui_messages(self) -> None:
        banned_claim_words = ("safe", "cleared", "approved", "verified")
        samples = [
            "MOCKSTEROID 0.1% cream",
            "MOCK_FDC_A 2.0% w/w; MOCK_FDC_B 0.1% w/w cream",
            "MOCK_PENDING_DRUG 0.5% cream",
            "synthetic_cosmetic_lic. external cosmetic use only. aqua, glycerin.",
        ]
        for text in samples:
            res = evaluate_text(text, self.mock_rules)
            joined = " ".join(res["ui_messages"]).lower().replace("dermasafe", "")
            # Remove literal machine key token 'legal_verified=false' if present.
            joined = joined.replace("legal_verified=false", "")
            for word in banned_claim_words:
                self.assertIsNone(
                    re.search(r"(?<![a-z])" + re.escape(word) + r"(?![a-z])", joined),
                    f"Forbidden word {word!r} found in ui_messages for {text!r}: {res['ui_messages']!r}",
                )

    def test_t5_synthetic_dermocard_watermark_toggle(self) -> None:
        synth_res = evaluate_text("MOCKSTEROID 0.1% cream", self.mock_rules)
        synth_html = render_dermocard_html(synth_res)
        self.assertIn("SYNTHETIC TEST OUTPUT — NOT VERIFIED (fixture rules only)", synth_html)

        non_synth = dict(synth_res)
        non_synth["rulepack_version"] = "0.0.1-draft"
        non_synth_html = render_dermocard_html(non_synth)
        self.assertNotIn("SYNTHETIC TEST OUTPUT — NOT VERIFIED", non_synth_html)


if __name__ == "__main__":
    unittest.main()
