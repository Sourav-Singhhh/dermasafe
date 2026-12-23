"""Text normalization, clause splitting, negation, boundary matching, and parsers (TECH-02).

Pure Python standard library only. Zero network imports.
"""

from difflib import SequenceMatcher
import re

# Non-numeric dot, semicolon, newline, pipe, and common bullet separators.
_CLAUSE_SPLIT_RE = re.compile(r"(?<!\d)\.(?!\d)|[;\r\n|•·▪◦]+")

# Hyphenated line break across newline: "word-\npart" -> "wordpart"
_HYPHEN_BREAK_RE = re.compile(r"([A-Za-z])-\s*[\r\n]+\s*([A-Za-z])")

_WS_RE = re.compile(r"\s+")

# List-level negation triggers: "free from X, Y and Z", "without X, Y", "no added X, Y"
_LIST_NEGATION_RE = re.compile(
    r"(?<![a-z0-9_])(free\s+from|free\s+of|without|no\s+added)(?![a-z0-9_])\s+"
)

# Immediate single-term prefix negation right before a term: "0% X", "0.0% X", "no X", "zero X", "non-X"
_PREFIX_NEGATION_RE = re.compile(
    r"(?:^|[\s,(/])(?:0+(?:\.0+)?\s*%(?:\s*w/[wv])?|zero|no|non-?)\s*$"
)

# Immediate suffix negation right after a term: "X-free", "X free"
_SUFFIX_NEGATION_RE = re.compile(r"^\s*-?\s*free(?![a-z0-9_])")

# Non-zero concentration pattern that signals a new active ingredient statement.
_NONZERO_CONC_RE = re.compile(
    r"(?<![a-z0-9_.])(?P<num>\d+(?:\.\d+)?)\s*%(?:\s*(?:w/w|w/v|v/v))?(?![a-z0-9_])"
)

_TOKEN_SPAN_RE = re.compile(r"[a-z0-9_]+")

DOSAGE_FORMS: tuple[str, ...] = (
    "cream",
    "gel",
    "ointment",
    "lotion",
    "serum",
    "solution",
    "shampoo",
    "wash",
    "cleanser",
    "powder",
    "spray",
    "foam",
    "suspension",
    "emulsion",
    "paste",
    "balm",
    "oil",
    "soap",
    "bar",
    "drops",
    "scrub",
    "mask",
    "toner",
    "mist",
    "stick",
    "patch",
    "tablet",
    "capsule",
)

_DOSAGE_RE = re.compile(
    r"(?<![a-z0-9_])(" + "|".join(re.escape(f) for f in DOSAGE_FORMS) + r")(?![a-z0-9_])"
)

_STRENGTH_RE = re.compile(
    r"(?<![a-z0-9_.])(\d+(?:\.\d+)?)\s*(%(?:\s*(?:w/w|w/v|v/v))?)(?![a-z0-9_])"
)


def normalize_text(raw_text: str) -> str:
    """Lowercase, join hyphenated line breaks, and collapse whitespace."""
    if not raw_text:
        return ""
    text = _HYPHEN_BREAK_RE.sub(r"\1\2", raw_text)
    text = text.lower()
    text = _WS_RE.sub(" ", text).strip()
    return text


def split_clauses(raw_text: str) -> list[str]:
    """Split text into normalized clauses on '.', ';', newline, pipe, and bullet separators."""
    if not raw_text:
        return []
    text = _HYPHEN_BREAK_RE.sub(r"\1\2", raw_text).lower()
    parts = _CLAUSE_SPLIT_RE.split(text)
    clauses: list[str] = []
    for part in parts:
        cleaned = _WS_RE.sub(" ", part).strip()
        if cleaned:
            clauses.append(cleaned)
    return clauses


def _has_nonzero_concentration(text_slice: str) -> bool:
    """Return True if text_slice contains a non-zero percentage strength (e.g. '0.1% w/w')."""
    for m in _NONZERO_CONC_RE.finditer(text_slice):
        try:
            if float(m.group("num")) > 0.0:
                return True
        except ValueError:
            continue
    return False


def is_span_negated(clause: str, start: int, end: int) -> bool:
    """Determine if a matched span [start:end] inside a normalized clause is negated.

    Rules:
    - Suffix '-free' / ' free' negates only the attached term.
    - Prefix '0%', 'zero', 'no', 'non-' negates the term immediately following it.
    - List negation 'free from X, Y and Z' / 'without X, Y' / 'no added X, Y'
      negates items in that list clause until clause end OR until a non-zero
      concentration statement (e.g. '0.1% w/w') interrupts the list.
    """
    after = clause[end:]
    if _SUFFIX_NEGATION_RE.match(after):
        return True

    before = clause[:start]
    if _PREFIX_NEGATION_RE.search(before):
        return True

    # Check if span sits inside a list-negation window that began earlier in the clause.
    last_trigger_end = -1
    for m in _LIST_NEGATION_RE.finditer(before):
        last_trigger_end = m.end()

    if last_trigger_end != -1:
        between = clause[last_trigger_end:start]
        # A non-zero concentration anywhere between the negation trigger and this term
        # OR immediately attached right after this term indicates an active statement.
        if _has_nonzero_concentration(between):
            return False
        trailing_item = after.split(",", 1)[0]
        if _has_nonzero_concentration(trailing_item):
            return False
        return True

    return False


def find_exact_term_matches(clause: str, term: str) -> list[tuple[int, int]]:
    """Find exact word-boundary matches of term in a normalized clause."""
    term_norm = normalize_text(term)
    if not term_norm or not clause:
        return []
    pattern = re.compile(r"(?<![a-z0-9_])" + re.escape(term_norm) + r"(?![a-z0-9_])")
    return [(m.start(), m.end()) for m in pattern.finditer(clause)]


def ocr_confusable_skeletons(text: str) -> set[str]:
    """Generate OCR-confusable normalized skeletons (0->o, 1->i/l, 5->s).

    Used STRICTLY for REVIEW_REQUIRED candidate flagging — never for exact matches.
    """
    norm = normalize_text(text)
    if not norm:
        return set()
    base = norm.replace("0", "o").replace("5", "s")
    if "1" not in base:
        return {base}
    # Expand '1' ambiguously to 'i' and 'l' (cap expansions defensively).
    skeletons = {base.replace("1", "i"), base.replace("1", "l")}
    if len(base.split()) == 1 and base.count("1") <= 3:
        currents = {base}
        for _ in range(base.count("1")):
            next_set: set[str] = set()
            for cur in currents:
                next_set.add(cur.replace("1", "i", 1))
                next_set.add(cur.replace("1", "l", 1))
            currents = next_set
        skeletons.update(currents)
    return skeletons


def get_next_token_after_span(clause: str, end: int) -> str | None:
    """Return the immediate next word token after clause[end:], or None if separated by punctuation."""
    tail = clause[end:]
    m = re.match(r"^[\s\-]+([a-z0-9_]+)", tail)
    return m.group(1) if m else None


def find_fuzzy_term_matches(
    clause: str,
    term: str,
    threshold: float = 0.88,
) -> list[tuple[str, float, int, int]]:
    """Find near-miss fuzzy or OCR-confusable matches using stdlib SequenceMatcher.

    Returns list of (matched_text, ratio, start, end) strictly for REVIEW_REQUIRED
    candidate flagging — never exact matches.
    """
    term_norm = normalize_text(term)
    if not term_norm or not clause:
        return []
    clamped = max(0.80, min(0.99, float(threshold)))
    term_words = _TOKEN_SPAN_RE.findall(term_norm)
    if not term_words:
        return []
    n_words = len(term_words)

    tokens = [(m.group(0), m.start(), m.end()) for m in _TOKEN_SPAN_RE.finditer(clause)]
    if len(tokens) < n_words:
        return []

    term_skeletons = ocr_confusable_skeletons(term_norm)
    hits: list[tuple[str, float, int, int]] = []
    for i in range(len(tokens) - n_words + 1):
        start = tokens[i][1]
        end = tokens[i + n_words - 1][2]
        candidate = clause[start:end]
        if candidate == term_norm:
            continue
        ratio = SequenceMatcher(None, candidate, term_norm).ratio()
        confusable_hit = bool(ocr_confusable_skeletons(candidate) & term_skeletons)
        if ratio >= clamped or confusable_hit:
            hits.append((candidate, round(ratio, 4), start, end))
    return hits


def extract_dosage_forms(text: str) -> list[str]:
    """Extract unique dosage form tokens from text in order of appearance."""
    norm = normalize_text(text)
    seen: list[str] = []
    for m in _DOSAGE_RE.finditer(norm):
        token = m.group(1)
        if token not in seen:
            seen.append(token)
    return seen


def parse_strength_value(strength_str: str) -> tuple[float | None, str | None]:
    """Parse a strength string like '2.0% w/w' into (numeric_value, normalized_unit)."""
    norm = normalize_text(strength_str)
    m = _STRENGTH_RE.search(norm)
    if not m:
        return None, None
    value = float(m.group(1))
    unit = _WS_RE.sub(" ", m.group(2)).strip()
    return value, unit


def extract_strengths(text: str) -> list[dict]:
    """Extract numeric percentage strength tokens with positions from text."""
    norm = normalize_text(text)
    results: list[dict] = []
    for m in _STRENGTH_RE.finditer(norm):
        unit = _WS_RE.sub(" ", m.group(2)).strip()
        results.append(
            {
                "raw": m.group(0),
                "value": float(m.group(1)),
                "unit": unit,
                "start": m.start(),
                "end": m.end(),
            }
        )
    return results


def strengths_match(found_value: float, found_unit: str, required_str: str) -> bool:
    """Check whether a found strength matches a required strength string."""
    req_val, req_unit = parse_strength_value(required_str)
    if req_val is None or req_unit is None:
        return False
    if abs(found_value - req_val) > 1e-6:
        return False
    if req_unit == "%":
        return found_unit.startswith("%")
    return found_unit == req_unit
