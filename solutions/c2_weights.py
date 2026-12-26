"""Problem C2: weighted rank fusion, tuned on dev and reported on test."""


def weighted_rrf(rankings, weights, k=60):
    score = {}
    for ranked, w in zip(rankings, weights):
        for place, doc in enumerate(ranked, 1):
            score[doc] = score.get(doc, 0.0) + w / (k + place)
    return sorted(score, key=lambda d: -score[d])
