"""Legal identifiers: find them, and turn each one into a single search token."""
import re

CLAUSE = re.compile(r"\b(?:clauses?|cl\.)\s*(\d{1,2}\.\d{1,2})", re.I)
FORM = re.compile(r"\b(?:form\s+)?(N-\d{2,3}[A-Z]?)\b", re.I)
ACT = re.compile(r"\bsection\s+(\d{1,3})\(([a-z])\)", re.I)


def clause_refs(text):
    """Clause numbers cited in a text, in order, without repeats."""
    return list(dict.fromkeys(CLAUSE.findall(text)))


def id_tokens(text):
    """clause 5.3 -> cl_5_3, Form N-210 -> form_n210, section 12(a) -> sec_12a"""
    out = ["cl_" + n.replace(".", "_") for n in CLAUSE.findall(text)]
    out += ["form_" + f.lower().replace("-", "") for f in FORM.findall(text)]
    out += [f"sec_{n}{letter.lower()}" for n, letter in ACT.findall(text)]
    return list(dict.fromkeys(out))


def searchable(text):
    """Text for the keyword index: the original words plus the identifier tokens."""
    return " ".join([text, *id_tokens(text)])
