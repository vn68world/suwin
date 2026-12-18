"""Identify explicit Word quotation styles without interpreting indentation."""
import re
import unicodedata


def is_quote_style(name):
    normalized = unicodedata.normalize("NFKD", name or "")
    normalized = "".join(c for c in normalized if not unicodedata.combining(c))
    normalized = re.sub(r"[\s_-]+", "", normalized).casefold()
    return normalized in {
        "quote", "intensequote", "blockquote", "quotation",
        "trichdan", "trichđan", "引用", "明显引用", "醒目引用",
    }
