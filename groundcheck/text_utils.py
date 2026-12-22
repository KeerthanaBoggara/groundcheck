import re

NUMBER = re.compile(r"\d+(?:\.\d+)?")
TOKEN = re.compile(r"\d+(?:\.\d+)?|[^\W\d_]+|[^\s]")


def split_claims(text: str) -> list[str]:
    """Keep decimal points intact and strip common list markers."""
    text = re.sub(r"(?m)^[ \t]*(?:[-*•]|\d+[.)])[ \t]+", "", text)
    parts = re.split(r"(?<=[.!?])\s+|[;\n•]+", text)
    return [part.strip() for part in parts if re.search(r"\w", part)]


def tokens(text: str) -> list[str]:
    text = text.replace("’", "'").rstrip(".!")
    # Preserve short unit symbols after values, e.g. MB vs Mb.
    words = TOKEN.findall(text)
    for i, word in enumerate(words):
        if i and NUMBER.fullmatch(words[i - 1]) and word.isalpha() and len(word) <= 3:
            continue
        words[i] = word.casefold()
    text = " ".join(words).replace(" ' ", "'")
    text = re.sub(r"\bcan't\b", "can not", text)
    text = re.sub(r"\bwon't\b", "will not", text)
    text = text.replace("n't", " not ").replace("cannot", "can not")
    return TOKEN.findall(text)
