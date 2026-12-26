"""Deterministic citation checks. No model grades its own homework here."""
import re

NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
WORDS = dict(zip(("one two three four five six seven eight nine ten eleven "
                  "twelve").split(), map(str, range(1, 13))))


def plain(text):
    for fancy, simple in {"\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-",
                          "\u2039": "<"}.items():
        text = text.replace(fancy, simple)
    return re.sub(r"\s+", " ", text.lower()).strip()


def numbers(text):
    """Digits and small number words, so that 'three years' supports '3 years'."""
    low = plain(text)
    return ({n.rstrip(".,") for n in NUMBER.findall(low)}
            | {WORDS[w] for w in re.findall(r"[a-z]+", low) if w in WORDS})


def check(answer, sources, lineage=None, treatment=None):
    """Return (errors, warnings). Any error blocks the answer."""
    known, errors, warnings = {s.sid: s for s in sources}, [], []
    rules = set()
    for s in sources:
        if s.kind == "law":
            rules |= lineage.history(s.ref) if lineage else {s.ref}
    if answer.answerable and not answer.claims:
        errors.append("an answer was given without any claims")
    for i, c in enumerate(answer.claims, 1):
        ghosts = [s for s in c.sources if s not in known]
        if ghosts:                                         # 1. the source must exist
            errors.append(f"claim {i} cites {', '.join(ghosts)}, which does not exist")
            continue
        cited = [known[s] for s in c.sources]
        body = plain(" ".join(f"{s.label} {s.text}" for s in cited))
        if len(c.quote.split()) < 4 or plain(c.quote).rstrip(".") not in body:
            errors.append(f"claim {i}: the quote is not in the source")    # 2. quote
        extra = numbers(c.text) - numbers(body)
        if extra:                                          # 3. numbers need a source
            errors.append(f"claim {i}: {', '.join(sorted(extra))} is not in the source")
        for s in (s for s in cited if s.kind == "case"):
            status = (treatment or {}).get(s.ref, "good")
            if status != "good":                           # 4. still good law today
                errors.append(f"claim {i} relies on {s.ref}, which is {status}")
            if not set(s.cites) & rules:                   # 5. the case is on this rule
                warnings.append(f"claim {i}: {s.ref} never cites a rule shown here")
        if all(s.kind == "case" for s in cited):           # 6. law first
            warnings.append(f"claim {i} rests on a case alone")
    return errors, warnings
