import pytest

from legalrag.metrics import bootstrap_ci, ndcg_at, paired_gain, precision_at, recall_at, reciprocal_rank

RANKED, RELEVANT = ["a", "x", "b", "y", "z"], {"a", "b", "c", "d"}       # the example of chapter 15


def test_the_example_of_the_chapter():
    assert precision_at(RANKED, RELEVANT, 5) == 0.4
    assert recall_at(RANKED, RELEVANT, 5) == 0.5
    assert reciprocal_rank(RANKED, RELEVANT) == 1.0
    assert ndcg_at(RANKED, RELEVANT, 5) == pytest.approx(0.586, abs=0.001)


def test_no_hit_counts_zero():
    assert reciprocal_rank(["x"], {"a"}) == 0.0 and ndcg_at(["x"], {"a"}, 5) == 0.0


def test_the_interval_is_wide_for_few_questions_and_narrow_for_many():
    few, many = bootstrap_ci([1, 0, 1, 1, 0] * 4), bootstrap_ci([1, 0, 1, 1, 0] * 400)
    assert few[0] == many[0] == pytest.approx(0.6)
    assert few[2] - few[1] > 5 * (many[2] - many[1])


def test_paired_gain_uses_the_same_questions():
    mean, low, high = paired_gain([1, 1, 1, 1], [0, 1, 0, 1])
    assert mean == 0.5 and low >= 0 and high <= 1
