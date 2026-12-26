"""Problem C6: OCR sometimes adds a dot, "Clause 2.3. When studies may begin". Read that heading too."""
import re

from legalrag import parse

TOLERANT = re.compile(r"^Clause\s+(\d+\.\d+)\.?\s+(.+)$")


def parse_scan(pages):
    strict, parse.CLAUSE = parse.CLAUSE, TOLERANT
    try:
        return parse.parse_pages(pages)
    finally:
        parse.CLAUSE = strict
