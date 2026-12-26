"""Read the manual PDF and recover its real structure: sections and clauses."""
import re
from collections import Counter
from dataclasses import dataclass, field

from pypdf import PdfReader

SECTION = re.compile(r"^Section\s+(\d+)\.\s+(.+)$")
CLAUSE = re.compile(r"^Clause\s+(\d+\.\d+)\s+(.+)$")


@dataclass
class Clause:
    number: str
    title: str
    section: int
    section_title: str
    pages: list = field(default_factory=list)
    text: str = ""


def page_lines(path):
    """Lines of each page, with whitespace normalised."""
    pages = []
    for page in PdfReader(str(path)).pages:
        raw = (page.extract_text() or "").replace("\xa0", " ").splitlines()
        pages.append([re.sub(r"\s+", " ", ln).strip() for ln in raw if ln.strip()])
    return pages


def drop_furniture(pages, share=0.6):
    """Remove headers and footers: lines that repeat on most pages, digits masked."""
    def mask(line):
        return re.sub(r"\d+", "#", line)
    seen = Counter(m for lines in pages for m in {mask(ln) for ln in lines})
    limit = max(2, share * len(pages))
    return [[ln for ln in lines if seen[mask(ln)] < limit] for lines in pages]


def parse_manual(path):
    return parse_pages(page_lines(path))


def parse_pages(pages):
    """A state machine. A clause stays open across a page break until a new heading."""
    clauses, orphans, section, title, current = [], [], None, "", None
    for page_no, lines in enumerate(drop_furniture(pages), 1):
        for line in lines:
            if m := SECTION.match(line):
                section, title, current = int(m[1]), m[2], None
            elif m := CLAUSE.match(line):
                current = Clause(m[1], m[2], section, title, [page_no])
                clauses.append(current)
            elif current is not None:
                current.text = f"{current.text} {line}".strip()
                if page_no not in current.pages:
                    current.pages.append(page_no)
            elif section is not None:
                title = f"{title} {line}"            # a section title that wrapped
            else:
                orphans.append((page_no, line))
    return clauses, orphans


def validate(clauses, orphans):
    """Fail loudly. A silent parsing error becomes a wrong legal answer later."""
    problems = [f"line outside any clause, page {p}: {ln[:50]}" for p, ln in orphans]
    expected = {}
    for c in clauses:
        expected[c.section] = expected.get(c.section, 0) + 1
        if c.number != f"{c.section}.{expected[c.section]}":
            problems.append(f"clause {c.number} is out of sequence")
        if len(c.text.split()) < 8:
            problems.append(f"clause {c.number} is suspiciously short")
        if c.text and c.text[-1] not in ".;:":
            problems.append(f"clause {c.number} ends without punctuation")
    return problems
