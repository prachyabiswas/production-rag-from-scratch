"""Is this text, or the noise that a bad scan leaves behind?"""
import re

WORD = re.compile(r"^[(\"'\u201c]*[A-Za-z][a-z'\u2019-]*[)\"'\u201d.,;:?!]*$")
SMALL = set("a i of to in is it or on by be as at an if no we he so do up us my me "
            "go".split())
FINE = re.compile(r"\d{1,4}[.,;:)]*|[(\u201c\"]*[A-Z]{2,6}s?[)\u201d\".,]*")


def readable_share(text):
    """Share of tokens that look like words: letters, a vowel, and no odd fragment."""
    tokens = text.split()
    if not tokens:
        return 0.0
    good = 0
    for t in tokens:
        core = re.sub(r"[^A-Za-z]", "", t).lower()
        whole = len(core) > 2 or core in SMALL
        if WORD.match(t) and re.search(r"[aeiouy]", core) and whole:
            good += 1
        elif FINE.fullmatch(t):              # acronyms, years and list numbers
            good += 1
    return good / len(tokens)
