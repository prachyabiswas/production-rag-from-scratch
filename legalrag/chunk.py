"""Parent-child chunks. Children are searched, parents are read."""
import re

from .ids import clause_refs, searchable


def split_long(text, max_words=180):
    """Cut an oversized clause at sentence ends only."""
    parts, buf = [], []
    for sentence in re.split(r"(?<=[.;])\s+", text):
        if buf and sum(len(s.split()) for s in buf + [sentence]) > max_words:
            parts.append(" ".join(buf)); buf = []
        buf.append(sentence)
    return parts + [" ".join(buf)] if buf else parts


def build_law_chunks(clauses, edition, valid_from, valid_to):
    """Return (parents, children) for one edition of the manual."""
    parents, children = {}, []
    for c in clauses:
        pid = f"L{edition}-{c.section}"
        head = f"Section {c.section}. {c.section_title}"
        parent = parents.setdefault(
            pid, {"id": pid, "edition": edition, "title": head, "clauses": []})
        parent["clauses"].append({"number": c.number, "title": c.title, "text": c.text})
        for i, piece in enumerate(split_long(c.text)):
            crumb = f"Migration Manual > {head} > Clause {c.number} {c.title}"
            body = f"{crumb}\n{piece}"
            children.append({
                "id": f"L{edition}-{c.number}" + (f"#{i}" if i else ""),
                "parent_id": pid, "key": f"{edition}:{c.number}", "clause": c.number,
                "edition": edition, "valid_from": valid_from, "valid_to": valid_to,
                "refs": clause_refs(piece), "text": body,
                "sparse_text": searchable(body)})
    return parents, children


def build_case_chunks(cases, edition_on):
    """Cases keep their citations as versioned keys: '2020:5.1', never a bare '5.1'."""
    rows = []
    for c in cases:
        edition = edition_on(c["decided"])
        rows.append({
            "id": c["case_id"], "name": c["name"], "edition": edition,
            "decided": int(c["decided"].replace("-", "")), "outcome": c["outcome"],
            "treatment": c.get("treatment", "good"), "text": c["text"],
            "refs": [f"{edition}:{n}" for n in clause_refs(c["text"])],
            "sparse_text": searchable(c["text"])})
    return rows


def fixed_chunks(text, size=100, overlap=20):
    """The tutorial baseline: a window of words that ignores all structure."""
    words, step = text.split(), size - overlap
    starts = range(0, max(1, len(words) - overlap), step)
    return [" ".join(words[i:i + size]) for i in starts]
