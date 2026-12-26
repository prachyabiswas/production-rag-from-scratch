"""Context engineering: choose by priority, print by position, keep units whole."""
from dataclasses import dataclass


@dataclass
class Source:
    ref: str          # "2026:5.3" or a case id: what the audit log stores
    kind: str         # "law" or "case"
    label: str        # what the reader sees
    text: str
    priority: int     # 0 is kept longest
    position: int     # order inside the prompt
    cites: tuple = () # for a case: its versioned clause keys, such as ("2020:5.1",)
    sid: str = ""     # "S1", "S2", ...: the only names the model may cite


def candidates(ev, parents):
    """Every unit that could enter the prompt, with a priority and a position."""
    units, seen = [], set()

    def add(ref, kind, label, text, priority, position, cites=()):
        if ref not in seen:
            seen.add(ref)
            units.append(Source(ref, kind, label, text, priority, position,
                                tuple(cites)))

    def add_clause(c, priority, position):
        """The whole clause from its parent, even if the search found only a part."""
        full = next(x for x in parents[c["parent_id"]]["clauses"]
                    if x["number"] == c["clause"])
        add(c["key"], "law", f"Clause {c['clause']} {full['title']}", full["text"],
            priority, position)

    if not ev.laws:
        return units
    top = ev.laws[0]
    section = parents[top["parent_id"]]
    matched = {c["key"] for c in ev.laws}
    for i, c in enumerate(section["clauses"]):        # the whole parent, in order
        key = f"{section['edition']}:{c['number']}"
        rank = 0 if key == top["key"] else 2 if key in matched else 4
        add(key, "law", f"Clause {c['number']} {c['title']}", c["text"], rank, 100 + i)
    for i, c in enumerate(ev.referred):               # clauses the winner points to
        add_clause(c, 1, 200 + i)
    for i, c in enumerate(ev.laws[1:]):               # other matches, clause only
        add_clause(c, 3, 300 + i)
    for i, c in enumerate(ev.linked + ev.related):
        link = "cites this rule" if i < len(ev.linked) else "same topic only"
        d = str(c["decided"])
        label = (f"{c['name']} {c['id']}, {d[:4]}-{d[4:6]}-{d[6:]}, "
                 f"{c['outcome']}, {link}")
        add(c["id"], "case", label, c["text"], 3 if i == 0 else 5 + i, 400 + i,
            c["refs"])
    return units


def assemble(ev, parents, budget, count):
    """Fill the budget from the most important unit down. Whole units only."""
    kept, used = [], 0
    for u in sorted(candidates(ev, parents), key=lambda u: (u.priority, u.position)):
        cost = count(u.label) + count(u.text) + 8     # 8 for the wrapper tags
        if used + cost <= budget:
            kept.append(u); used += cost
    kept.sort(key=lambda u: u.position)
    for i, u in enumerate(kept, 1):
        u.sid = f"S{i}"
    return kept, used


def render(sources):
    """A document that contains "</source>" must not be able to close its own box."""
    return "\n".join(f'<source id="{s.sid}" type="{s.kind}" label="{s.label}">\n'
                     + s.text.replace("<", "\u2039") + "\n</source>" for s in sources)
