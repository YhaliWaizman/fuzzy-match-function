import re
from rapidfuzz import fuzz


class HebrewOCRMatcher:
    def __init__(self):
        # 1. Map lookalikes AND collapse Final Letters (Sofiot) to standard letters
        self.trans_table = str.maketrans(
            {
            # Vertical cluster → Vav
            "1": "ו", "ן": "ו", "י": "ו", "ז": "ו", "l": "ו", "I": "ו", "ן": "ו", "i": "ו",
            # Square cluster → Samekh
            "0": "ס", "O": "ס", "ם": "ס", "D": "ס",
            # Open cluster → Het
            "n": "ח", "ה": "ח", "ת": "ח",
            # Corner cluster → Resh
            "7": "ר", "ד": "ר", "ך": "ר",
            # Final letters
            "ף": "פ", "ץ": "צ",
            # Punctuation
            ".": "/", "״": '"', "׳": "'",
            }
        )

    def _preprocess(self, text):
        if not text:
            return ""
        # Apply character mapping
        text = text.translate(self.trans_table)
        # Remove non-alphanumeric except for forward slash (for dates)
        # This fixes the 'נ-ן' vs 'נןן' failure by removing the hyphen
        text = re.sub(r"[^\w/]", "", text)

        return text.strip()

    def get_match_confidence(self, user_val, ocr_val):
        u = self._preprocess(user_val)
        o = self._preprocess(ocr_val)

        if not u or not o:
            return 0.0
        if u == o:
            return 100.0

        # token_sort_ratio handles word order and structural typos
        return fuzz.token_sort_ratio(u, o)


# --- Usage ---
matcher = HebrewOCRMatcher()

# Scenario: User wrote "משה כהן", OCR saw "משה כ1ן"
matches = [
  {
    "description": "Visual Lookalike - Name (Vav vs 1 and Yod)",
    "userdata": "לירון אברהם",
    "ocrdata": "ל1רן אברהם",
    "expected": "High Match (Normalization should handle '1' and 'ו')"
  },
  {
    "description": "Structural Error - Word Order Swap",
    "userdata": "ישראל ישראלי",
    "ocrdata": "ישראלי ישראל",
    "expected": "High Match (token_sort_ratio should handle the swap)"
  },
  {
    "description": "Visual Lookalike - Sentence (Final letters and digits)",
    "userdata": "רחוב המזכרת 10",
    "ocrdata": "רחןב המזכרת ס1",
    "expected": "Medium-High Match (Lookalikes: ן->ו, ס->0, 1->ו)"
  },
  {
    "description": "OCR Noise - Punctuation and Gaps",
    "userdata": "צה״ל 12, אילת",
    "ocrdata": "צה\"ל ו2 אילת",
    "expected": "High Match (Should handle Gershayim vs Double Quote)"
  },
  {
    "description": "Date Formatting - Slash vs Dot vs Lookalikes",
    "userdata": "01/05/2026",
    "ocrdata": "סו.ס5.2026",
    "expected": "Medium Match (OCR often reads '/' as '.' or '1' as 'ו')"
  },
  {
    "description": "Complex Mix - Address with typos",
    "userdata": "שדרות רוטשילד 42 תל אביב",
    "ocrdata": "שדרןת רןטשילד 4ב תל אבוב",
    "expected": "Medium Match (Multiple Vav/Yod/Nun/Bet swaps)"
  },
  {
    "description": "Total Mismatch - Security Check",
    "userdata": "יוסי לוי",
    "ocrdata": "אלכס כהן",
    "expected": "Low Match (Fail Gate Test)"
  },
  {
    "description": "Handwriting Artifacts - Missing letters",
    "userdata": "מדינת ישראל",
    "ocrdata": "מדית יראל",
    "expected": "Medium Match (Testing Levenshtein distance for missing chars)"
  }
]

for match in matches:
    confidence = matcher.get_match_confidence(match["userdata"], match["ocrdata"])
    print(f"{match['description']}: {confidence:.2f}% confidence - Expected: {match['expected']}")

user_data = "משה כהן"
ocr_data = "משה כ1ן"

confidence = matcher.get_match_confidence(user_data, ocr_data)

if confidence >= 85:
    print(f"✅ Validated ({confidence}%)")
elif confidence >= 70:
    print(f"⚠️ Flag for Review ({confidence}%)")
else:
    print(f"❌ Mismatch ({confidence}%)")
