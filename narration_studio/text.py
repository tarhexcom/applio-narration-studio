"""Conservative Persian text normalization for TTS."""
import re

_ARABIC_TO_PERSIAN = str.maketrans({
    "ي": "ی", "ى": "ی", "ك": "ک", "ۀ": "هٔ", "ة": "ه",
    "ؤ": "ؤ", "إ": "ا", "أ": "ا", "ٱ": "ا",
})
_ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "۰۱۲۳۴۵۶۷۸۹")

def normalize_persian_text(text: str, *, convert_digits: bool = True) -> str:
    """Normalize glyph variants and spacing; preserve Latin words and punctuation."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    value = text.replace("\ufeff", "").replace("\u200e", "").replace("\u200f", "")
    value = value.translate(_ARABIC_TO_PERSIAN)
    if convert_digits:
        value = value.translate(_ARABIC_DIGITS)
    value = value.replace("\u0640", "")
    value = re.sub(r"[\\t\\r\\f\\v ]+", " ", value)
    value = re.sub(r" *\\n *", "\\n", value)
    value = re.sub(r"\\n{3,}", "\\n\\n", value)
    value = re.sub(r" +([،؛؟.!:])", r"\\1", value)
    return value.strip()
