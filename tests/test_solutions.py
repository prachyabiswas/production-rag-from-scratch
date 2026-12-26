import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "solutions"))
from c1_polarity import polarity_differs
from c2_weights import weighted_rrf
from c5_as_of import as_of
from c6_ocr_headings import parse_scan

from legalrag import corpus


def test_c1_reversed_meaning():
    assert polarity_differs("The spouse may not work.", "The spouse may work.")
    assert not polarity_differs("Approval is not needed.", "The worker does not have to wait")


def test_c2_weights_change_the_winner():
    dense, words = ["a", "b"], ["b", "c"]
    assert weighted_rrf([dense, words], [1, 0])[0] == "a"
    assert weighted_rrf([dense, words], [0.5, 0.5])[0] == "b"


def test_c5_right_or_silent():
    assert as_of("How much did it cost in March 2021?") == 20210315
    assert as_of("What did it cost on 1 February 2024?") == 20240201
    assert as_of("In 2022, before July, was the person in lawful status?") is None
    assert not any(as_of(g["q"]) for g in corpus.golden() if g["as_of"] is None)


def test_c6_the_dot_that_ocr_adds():
    page = ["Section 2. Studies", "Clause 2.1 First", "Some text.", "Clause 2.2. Second", "Some text."]
    assert [c.number for c in parse_scan([page])[0]] == ["2.1", "2.2"]
