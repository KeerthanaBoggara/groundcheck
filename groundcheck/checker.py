from decimal import Decimal

from .text_utils import NUMBER, split_claims, tokens

STOP = set("a an the is are was were does do did not no can will in of for to at on with and".split())
UNCERTAIN = set("up within about around approximately over under least most than between "
                "from until before after or not never no only may might if unless < > ≤ ≥ + - –".split())


def keywords(words):
    # Used only to choose a related excerpt for unsupported claims.
    return {w for w in words if w.isalpha() and w not in STOP}


def positive_form(words):
    """Undo simple English negation for comparison only."""
    if words.count("not") != 1 or "never" in words or "no" in words:
        return None
    i = words.index("not")
    if not i or i + 1 == len(words) or words[i + 1] == "only":
        return None
    auxiliary = words[i - 1]
    if auxiliary in {"is", "are", "was", "were", "can", "will", "must"}:
        return words[:i] + words[i + 1:]
    if auxiliary in {"do", "does"}:
        verb = words[i + 1]
        if auxiliary == "does":
            verb += "es" if verb.endswith(("s", "sh", "ch", "x", "o")) else "s"
        return words[:i - 1] + [verb] + words[i + 2:]
    return None


def conflict(claim, source):
    if "?" in claim or "?" in source:
        return None
    if positive_form(claim) == source or positive_form(source) == claim:
        return "The same statement appears with opposite negation."
    # Replace just one value. Every other token, including the unit, must agree.
    if len(claim) != len(source) or UNCERTAIN.intersection(claim):
        return None
    positions = [i for i, word in enumerate(claim) if NUMBER.fullmatch(word)]
    if len(positions) != 1 or not keywords(claim):
        return None
    # Avoid treating identifiers such as "Room 4" as measured facts.
    prefix = claim[:positions[0]]
    if len(prefix) < 2 or prefix[-1] in {"room", "model", "route", "flight", "version", "id"}:
        return None
    differences = [(a, b) for a, b in zip(claim, source) if a != b]
    if len(differences) == 1:
        a, b = differences[0]
        if NUMBER.fullmatch(a) and NUMBER.fullmatch(b) and Decimal(a) != Decimal(b):
            return f"The claim gives {a}, but the reference gives {b} in the same context."
    return None


def verify(text, sources):
    claim = tokens(text)
    terms = keywords(claim)
    best, overlap = None, 0
    matches, conflicts = [], []
    for sentence, source in sources:
        if claim == source and "?" not in claim:
            matches.append(sentence)
        elif reason := conflict(claim, source):
            conflicts.append((sentence, reason))
        shared = terms & keywords(source)
        if shared:
            score = len(shared) / len(terms | keywords(source))
            if score > overlap:
                best, overlap = sentence, score

    if matches and conflicts:
        return "unsupported", matches[0], f"Reference also contains a conflicting statement: {conflicts[0][0]}"
    if matches:
        return "supported", matches[0], "The full statement matches after normalization."
    if conflicts:
        return "contradicted", *conflicts[0]
    if best:
        extra = [w for w in claim if w not in tokens(best)]
        reason = "Closest passage does not establish the full claim."
        if extra:
            reason += " Unmatched terms: " + " ".join(extra)
        return "unsupported", best, reason
    return "unsupported", None, "No reference sentence shares relevant terms with this claim."


def missing_requirements(sources, claims):
    """Flag explicit obligations absent from the answer, once per normalized sentence."""
    seen = {tuple(tokens(claim)) for claim in claims}
    missing = []
    for sentence, words in sources:
        key = tuple(words)
        if key in seen or "?" in words:
            continue
        phrase = " ".join(words)
        if any(term in phrase for term in ("not required", "not mandatory", "not require", "no need to")):
            continue
        if {"must", "required", "mandatory", "require", "requires"}.intersection(words):
            missing.append(sentence)
            seen.add(key)
    return missing


def check_groundedness(reference: str, answer: str) -> dict:
    """Return a JSON-compatible report. Each claim has equal weight."""
    sources = [(s, tokens(s)) for s in split_claims(reference)]
    claims = split_claims(answer)
    if not sources or not claims:
        raise ValueError("Both reference and answer must contain text.")
    counts = dict(supported=0, unsupported=0, contradicted=0)
    results = []
    for text in claims:
        verdict, evidence, explanation = verify(text, sources)
        counts[verdict] += 1
        results.append(dict(claim=text, verdict=verdict, evidence=evidence, explanation=explanation))
    return {
        "groundedness_score": round(100 * counts["supported"] / len(claims), 2),
        "total_claims": len(claims),
        **counts,
        "claims": results,
        "missing_required_facts": missing_requirements(sources, claims),
    }
