import re

from legalrag import corpus


def test_four_editions_and_their_sizes():
    assert corpus.YEARS == [2020, 2022, 2024, 2026]
    assert [len(list(corpus.clauses(y))) for y in corpus.YEARS] == [43, 47, 47, 48]


def test_every_case_cites_the_number_that_was_valid_on_its_own_date():
    for case in corpus.make_cases(200):
        edition = corpus.edition_on(case["decided"])
        cited = set(re.findall(r"(?:[Cc]lause|cl\.) (\d+\.\d+)", case["text"]))
        assert cited == {corpus.number_of(c, edition) for c in case["_concepts"]}


def test_no_clause_text_has_an_open_placeholder():
    for year in corpus.YEARS:
        assert not any("{" in c["text"] or "(none)" in c["text"] for c in corpus.clauses(year))


def test_every_question_has_an_answer_key_or_is_meant_to_have_none():
    for g in corpus.golden():
        assert bool(g["need"]) == (g["kind"] != "none")
