import pytest

from legalrag import corpus, parse


@pytest.fixture(scope="module")
def manual(tmp_path_factory):
    path = tmp_path_factory.mktemp("pdf") / "manual.pdf"

    def write(edition):
        corpus.write_manual_pdf(edition, path)
        return parse.parse_manual(path)
    return write


@pytest.mark.parametrize("edition", corpus.YEARS)
def test_parser_recovers_every_clause_exactly(manual, edition):
    clauses, orphans = manual(edition)
    truth = {c["clause"]: c["text"] for c in corpus.clauses(edition)}
    assert {c.number: c.text for c in clauses} == truth
    assert parse.validate(clauses, orphans) == []


def test_some_clauses_really_run_over_a_page_break(manual):
    clauses, _ = manual(2026)
    assert any(len(c.pages) == 2 for c in clauses)


def test_validator_catches_a_missing_clause(manual):
    clauses, _ = manual(2026)
    del clauses[3]
    assert any("out of sequence" in p for p in parse.validate(clauses, []))


def test_validator_catches_the_dot_that_ocr_adds():
    page = ["Section 2. Studies", "Clause 2.1 First", "One two three four five six seven eight.",
            "Clause 2.2. Second", "One two three four five six seven eight.",
            "Clause 2.3 Third", "One two three four five six seven eight."]
    clauses, orphans = parse.parse_pages([page])
    assert [c.number for c in clauses] == ["2.1", "2.3"]          # 2.2 fell into the text of 2.1
    assert parse.validate(clauses, orphans) == ["clause 2.3 is out of sequence"]
