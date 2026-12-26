"""Every hand calculation of the chapters and of the problems, done again by the computer."""
import math

import numpy as np
import pytest


def near(value, printed, places=3):
    assert value == pytest.approx(printed, abs=0.51 * 10**-places)


def cosine(a, b):
    a, b = np.array(a, float), np.array(b, float)
    return float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))


def bm25(docs, query, k1=1.5, b=0.75):
    docs = [d.split() for d in docs]
    n, average, scores = len(docs), sum(map(len, docs)) / len(docs), []
    for d in docs:
        score = 0
        for t in query.split():
            have, f = sum(t in x for x in docs), d.count(t)
            idf = math.log((n - have + 0.5) / (have + 0.5) + 1)
            score += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * len(d) / average))
        scores.append(score)
    return scores


def dcg(places):
    return sum(1 / math.log2(p + 1) for p in places)


def kappa(both, only_a, only_b, none):
    n = both + only_a + only_b + none
    seen = (both + none) / n
    chance = ((both + only_a) * (both + only_b) + (none + only_a) * (none + only_b)) / n**2
    return seen, chance, (seen - chance) / (1 - chance)


def coin_test(better, worse):
    n = better + worse
    return 2 * sum(math.comb(n, i) for i in range(min(better, worse) + 1)) / 2**n


# ---------------------------------------------------------------- examples inside the chapters
def test_chapter_3_where_to_spend_the_week():
    correct = lambda r, a, b: r * a + (1 - r) * b
    near(correct(.80, .95, .10), 0.78); near(correct(.80, .99, .10), 0.812); near(correct(.92, .95, .10), 0.882)


def test_chapter_4_why_vectors_are_normalised():
    near(cosine((1, 2, 2), (2, 2, 1)), 0.889); near(cosine((1, 2, 2), (6, 3, 2)), 0.762)


def test_chapter_5_bm25_by_hand():
    docs = ["fee schedule fee waiver", "extension of stay", "extension fee", "travel permission rules"]
    for got, printed in zip(bm25(docs, "extension fee"), (0.894, 0.693, 1.631, 0)):
        near(got, printed)


def test_chapter_6_memory_of_an_index():
    size = lambda d, m: 4 * d + 8 * m
    assert size(384, 16) == 1664 and size(1536, 16) == 6272 and size(768, 16) == 3200
    near(2e6 * size(384, 16) / 1e9, 3.3, 1); near(2e6 * size(1536, 16) / 1e9, 12.5, 1)


def test_chapter_7_fusion_and_mmr():
    near(1 / 61 + 1 / 63, 0.03227, 5); near(2 / 62, 0.03226, 5)
    near(.7 * .80 - .3 * .95, 0.275); near(.7 * .70 - .3 * .30, 0.40)


def test_chapter_12_a_budget():
    left = 8000 - (700 + 800 + 100 + 1200 + 200)
    assert left == 5000 and (left - 1500 - 500) / 600 == 5


def test_chapter_14_cascade():
    near(.01 + .99 * .02 + .99 * .15 * 400, 59.4, 1)


def test_chapter_15_metrics_kappa_and_luck():
    near(dcg([1, 3]), 1.5); near(dcg([1, 2, 3, 4]), 2.562); near(dcg([1, 3]) / dcg([1, 2, 3, 4]), 0.586)
    seen, chance, k = kappa(32, 3, 6, 9)
    near(seen, 0.82); near(chance, 0.604); near(k, 0.545)
    near(math.sqrt(.86 * .14 / 100 + .90 * .10 / 100), 0.046); near(coin_test(6, 2), 0.29, 2)
    near(16 * .88 * .12 / .05**2, 676, 0)


def test_chapter_20_cost_of_an_answer():
    model = (6000 * 2.5 + 500 * 10) / 1e6
    near(model, 0.020); near(model * 1.1, 0.022); near(model * 1.1 + 600 / 3000, 0.222)


def test_chapter_21_the_price_of_freedom():
    near(.95**5, 0.774); near(.99**5, 0.951)


def test_chapter_27_does_it_pay():
    saving = lambda share: 10 * 6 * share * 46 * 90
    running = 600 * 12 + 4 * 500 * 12
    near(saving(.25), 62_100, 0); assert running == 31_200
    near(saving(.25) - running, 30_900, 0); near(saving(.10), 24_840, 0); near(40_000 / 30_900, 1.3, 1)


# ---------------------------------------------------------------- the problems, group A
def test_a1_and_a2():
    near(cosine((3, 4, 0), (4, 3, 0)), 0.96); near(cosine((3, 4, 0), (6, 8, 24)), 0.385)
    docs = ["grace period after job loss", "period of stay", "job change", "job offer letter and job title"]
    for got, printed in zip(bm25(docs, "job period"), (0.944, 0.781, 0.460, 0.439)):
        near(got, printed)


def test_a3_to_a6():
    lists = ("PQRS", "QTPS", "TQ")
    score = {d: sum(1 / (61 + r.index(d)) for r in lists if d in r) for d in "PQRST"}
    assert "".join(sorted(score, key=lambda d: -score[d])) == "QTPSR"; near(score["Q"], 0.04865, 5)
    near(dcg([2, 3]) / dcg([1, 2, 3]), 0.531); near((1 / 2 + 1 + 0) / 3, 0.5)
    near(8e6 * (4 * 1024 + 256) / 1e9, 34.8, 1); near(8e6 * (1024 + 256) / 1e9, 10.2, 1)
    correct = lambda r, a, b: r * a + (1 - r) * b
    near(correct(.70, .92, .05), 0.659); near(correct(.70, .97, .05), 0.694)
    near(correct(.85, .92, .05), 0.7895, 4); near(correct(.70, .92, .02), 0.650)


def test_a8_filling_the_budget():
    used, kept = 0, []
    for name, tokens in (("winner", 180), ("reference", 90), ("second", 160), ("case 1", 240), ("sibling a", 150),
                         ("sibling b", 130), ("case 2", 230), ("case 3", 75)):
        if used + tokens <= 900:
            used += tokens; kept.append(name)
    assert used == 895 and kept == ["winner", "reference", "second", "case 1", "sibling a", "case 3"]


def test_a9_to_a13():
    near(.01 + .97 * .02 + .97 * .10 * 500, 48.5, 1)
    seen, chance, k = kappa(40, 2, 5, 3)
    near(seen, 0.86); near(chance, 0.772); near(k, 0.386)
    near(coin_test(9, 1), 0.021); near(coin_test(12, 5), 0.143); near(16 * .9 * .1 / .03**2, 1600, 0)
    model = (3500 * 1 + 300 * 5) / 1e6 * 1.05
    near(model + 450 / 2500, 0.185); near(model + 450 / 10_000, 0.050)
    per_token = 2 * 32 * 8 * 128 * 2
    assert per_token == 131_072 and int(17 * 2**30 / (8000 * per_token)) == 17
