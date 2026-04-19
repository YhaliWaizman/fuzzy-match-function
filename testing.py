import pytest
from rapidfuzz import fuzz
from fuzzy_match import HebrewOCRMatcher  # Assuming your class is in fuzzy_match.py


@pytest.fixture
def matcher():
    return HebrewOCRMatcher()


# Test data curated for Hebrew OCR scenarios
test_cases = [
    # Format: (User Data, OCR Data, Expected Status, Description)
    ("לירון אברהם", "ל1רן אברהם", "PASS", "Lookalike: Vav vs 1"),
    ("ישראל ישראלי", "ישראלי ישראל", "PASS", "Structural: Word order swap"),
    (
        "רחוב המזכרת 10",
        "רחןב המזכרת ס1",
        "PASS",
        "Complex: Mix of Nun/Vav and 0/Samekh",
    ),
    ("צה״ל 12, אילת", 'צה"ל ו2 אילת', "PASS", "Punctuation: Gershayim vs Double Quote"),
    ("01/05/2026", "סו.ס5.2026", "PASS", "Dates: Slashes to dots and digit lookalikes"),
    ("יוסי לוי", "אלכס כהן", "FAIL", "Security: Total mismatch"),
    (
        "שדרות רוטשילד 42",
        "שדרןת רןטשילד 4ב",
        "PASS",
        "OCR: Typical handwriting/scan artifacts",
    ),
]


@pytest.mark.parametrize("userdata, ocrdata, expected_status, desc", test_cases)
def test_hebrew_ocr_matching(matcher, userdata, ocrdata, expected_status, desc):
    """
    Validates that normalized fuzzy matching correctly identifies or
    rejects OCR strings based on a threshold of 80.
    """
    threshold = 80
    score = matcher.get_match_confidence(userdata, ocrdata)

    if expected_status == "PASS":
        assert score >= threshold, (
            f"FAILED {desc}: Expected >= {threshold}, got {score}"
        )
    else:
        assert score < threshold, f"FAILED {desc}: Expected < {threshold}, got {score}"


def test_normalization_is_consistent(matcher):
    """
    Specific test to ensure the 'Vertical Cluster' is flattened correctly.
    """
    # All these should normalize to the same string
    variations = ["נון", "נ1ן", "נןן", "נiן"]
    normalized_results = [matcher._preprocess(v) for v in variations]

    # Check if all variations are equal to the first one
    assert all(res == normalized_results[0] for res in normalized_results)
