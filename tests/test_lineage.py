import pytest

from legalrag import corpus
from legalrag.lineage import Lineage


@pytest.fixture(scope="module")
def lineage():
    return Lineage(corpus.lineage_rows())


def test_one_rule_had_four_numbers(lineage):
    assert lineage.history("2026:5.3") == {"2026:5.3", "2024:5.2", "2022:5.2", "2020:5.1"}


def test_same_number_is_not_the_same_rule(lineage):
    assert "2020:5.3" not in lineage.history("2026:5.3")          # in 2020, 5.3 was another rule


def test_split_merge_and_repeal(lineage):
    assert "2020:3.1" in lineage.history("2026:3.1") and "2020:3.1" in lineage.history("2026:3.2")
    assert {"2020:9.1", "2020:9.2"} <= lineage.history("2026:9.1")
    assert lineage.successors("2020:2.3") == {"2020:2.3"}         # repealed: it has no heir


def test_a_circle_in_the_table_does_not_hang_the_program():
    loop = Lineage([(2020, "1.1", 2022, "1.2", "renumbered"), (2022, "1.2", 2020, "1.1", "renumbered")])
    assert loop.history("2022:1.2") == {"2020:1.1", "2022:1.2"}
