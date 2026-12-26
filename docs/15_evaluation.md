# 15. Evaluation: from opinion to numbers

*If you cannot measure it, you cannot repair it, and you cannot prove to a client that it got better.*

**After this chapter you can**

- build a golden set together with lawyers
- compute precision, recall, reciprocal rank and nDCG by hand
- decide whether an improvement is real or luck

## No measurement, no engineering

Without a test set, every change is a matter of taste. The client tries three questions on Monday, two on Friday, and the mood of the project follows. With a test set you can say: this change repaired 11 questions and broke 2.

## The golden set

A **golden set** is a list of questions with the answer key that an expert has approved.

| Field | Example |
|---|---|
| Question | “I lost my job. How long can I stay, and when may I start with a new employer?” |
| Kind | multi |
| Clauses that are needed | 2026:5.6 and 2026:5.3 |
| Cases that are relevant | All cases that applied these rules, by any number |
| As of | 25 December 2026 |
| Facts that must appear | 60 days, no work in this period, start when the petition is filed |
| Written by, approved by, date | An associate, a partner |

Build it in this order.

1. Collect 50 real questions from associates. Real ones, with their spelling and their detours.
2. Sort them by kind. We use five: everyday questions (96), questions that name a clause (48), questions that need several clauses (20), questions about the past (10), and questions that the documents cannot answer (15).
3. Let a lawyer mark the needed clauses. Two lawyers mark the same 20 questions. Where they disagree, the question is unclear, not the lawyer.
4. Split into dev and test. Tune on dev. Touch test only before a release.
5. Add every failure from production as a new question. The set grows where the system is weak.

Questions without an answer are the most forgotten kind and the most valuable one. A system that is never tested on them will never learn to stay silent.

## Search metrics

#### Worked example: One ranked list, four metrics

The search returned five cases. Relevant ones are marked ✓. There are 4 relevant cases in the database.

| Place | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| | ✓ | – | ✓ | – | – |

**Precision@5**: relevant among the five. $`2/5=0.40`$.

**Recall@5**: found among all relevant. $`2/4=0.50`$.

**Reciprocal rank**: one over the place of the first relevant result. $`1/1=1`$. The average over all questions is called MRR.

**nDCG@5** rewards good results at the top. Each relevant result counts $`1/\log_2(\text{place}+1)`$:

$`\text{DCG}=\frac{1}{\log_2 2}+\frac{1}{\log_2 4}=1+0.5=1.5`$

The best possible list has the 4 relevant cases first: $`1+0.631+0.5+0.431=2.562`$.

$`\text{nDCG}=1.5/2.562=0.586`$.

| Use | When |
|---|---|
| Law completeness: are **all** needed clauses in the context? | The most important one for legal questions |
| Recall@k | For the wide first stage: did we catch it at all? |
| Precision@k | For the few cases that a person will read |
| nDCG@k | To compare two rankings |

[`legalrag/metrics.py`](../legalrag/metrics.py): The whole file. Metrics should be so short that nobody doubts them.

<!-- from: legalrag/metrics.py -->
```python
"""Retrieval metrics and an honest error bar."""
import math

import numpy as np

def recall_at(ranked, relevant, k):
    return len(set(ranked[:k]) & set(relevant)) / len(relevant)

def precision_at(ranked, relevant, k):
    return len(set(ranked[:k]) & set(relevant)) / k

def reciprocal_rank(ranked, relevant):
    return next((1 / i for i, x in enumerate(ranked, 1) if x in relevant), 0.0)

def ndcg_at(ranked, relevant, k):
    gain = sum(1 / math.log2(i + 1)
               for i, x in enumerate(ranked[:k], 1) if x in relevant)
    best = sum(1 / math.log2(i + 1) for i in range(1, min(k, len(relevant)) + 1))
    return gain / best

def bootstrap_ci(values, rounds=10_000, seed=0):
    """Mean and 95% interval, resampling the QUESTIONS with replacement."""
    x = np.asarray(values, float)
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), (rounds, len(x)))].mean(axis=1)
    return x.mean(), *np.percentile(means, [2.5, 97.5])

def paired_gain(new, old, rounds=10_000, seed=0):
    """Mean improvement on the same questions, with its 95% interval."""
    return bootstrap_ci(np.asarray(new, float) - np.asarray(old, float), rounds, seed)
```

## Answer metrics

| Metric | Question | Who measures it |
|---|---|---|
| Groundedness | Is each claim supported by its source? | Checker, then judge |
| Correctness | Does the answer agree with the approved key? | Judge, with samples checked by a lawyer |
| Completeness | Are all required facts present? | Program, from the list of facts |
| Citation precision | Do the cited sources support the claim? | Checker and judge |
| Correct refusal | Did it stay silent when it had to, and only then? | Program |

Tools such as Ragas compute similar scores with a language model as judge ([Es and others, 2023](https://arxiv.org/abs/2309.15217)). They save time. They do not replace the next section.

## Can you trust the judge?

Model judges have known habits: they prefer long answers, the first of two options, and their own style ([Zheng and others, 2023](https://arxiv.org/abs/2306.05685)). So test the judge. Let a lawyer and the judge grade the same 50 answers. Do not report simple agreement, because two graders agree often by chance. Report **Cohen's kappa**.

#### Worked example: Cohen's kappa

| | Judge: correct | Judge: wrong |
|---|---:|---:|
| **Lawyer: correct** | 32 | 3 |
| **Lawyer: wrong** | 6 | 9 |

Observed agreement: $`p_o=(32+9)/50=0.82`$. This looks good.

Agreement by chance: the lawyer says “correct” in $`35/50=0.70`$, the judge in $`38/50=0.76`$. So $`p_e=0.70\times0.76+0.30\times0.24=0.532+0.072=0.604`$.

```math
\kappa=\frac{p_o-p_e}{1-p_e}=\frac{0.82-0.604}{1-0.604}=0.545
```

This is only moderate. And look at the 6: the judge accepted six wrong answers. For a law firm this is the expensive kind of error. Improve the judge's instructions, give it the answer key, and measure again. A common goal is 0.7 or more.

## Is the improvement real?

Version A answers 86 of 100 questions correctly, version B 90. Is B better?

#### Worked example: Luck or progress?

**Treating them as two separate exams.** The standard error of the difference is $`\sqrt{\frac{0.86\cdot0.14}{100}+\frac{0.90\cdot0.10}{100}}=0.046`$. The 95% interval is $`4\pm9`$ points, from −5 to +13. It contains zero, so we do not know.

**Using that both answered the same questions.** Look only at the questions on which they differ. Suppose B repaired 6 and broke 2. If the versions were equally good, each of the 8 changes would be a coin toss. The chance of a result at least this uneven is $`2\cdot\frac{1+8+28}{256}=0.29`$. Still no proof.

You need more questions, or a bigger improvement.

The **bootstrap** gives an interval without formulas. Draw a new set of the same size from your questions, with repetition. Compute the mean. Do this 10,000 times. The middle 95% of the means is your interval. For two versions, do it with the difference per question. This is `paired_gain` above.

How many questions do you need? To detect a change of size $`\delta`$ around a success rate $`p`$, plan for about $`n\approx16\,p(1-p)/\delta^2`$ per version if the versions are tested on different questions. For $`p=0.88`$ and $`\delta=0.05`$ this is 676. Testing both versions on the same questions needs fewer. This is why small test sets can only show large effects, and why you should say so.

## A gate, not a report

Put the evaluation into the release process. A change that lowers a number does not ship.

[`scripts/gate.py`](../scripts/gate.py): The heart of the release gate. It runs on every push, and it takes about a minute.

<!-- from: scripts/gate.py -->
```python
FLOOR = {"law_complete": 0.88, "case_precision": 0.75, "past_law_found": 1.0}
NEVER = ("old_law_shown", "future_cases_shown")       # these have no floor: one is too many

def verdict(new, old):
    failed = [f"{k} is {new[k]:.2f}, the floor is {v:.2f}" for k, v in FLOOR.items() if new[k] < v]
    failed += [f"{k} fell from {old[k]:.2f} to {new[k]:.2f}"
               for k in FLOOR if k in old and new[k] < old[k] - SLACK]
    return failed + [f"{k} happened {new[k]} times" for k in NEVER if new[k]]
```

There are two kinds of limit. A **floor** is a percentage that must be reached, because search is never perfect. **Never** means never: one old clause in an answer about today blocks the release, because code can guarantee that it does not happen.

**Run it yourself**

```bash
python scripts/gate.py            # compare with the floors and with the last accepted numbers
python scripts/gate.py --accept   # the new numbers become the ones to beat
```

> [!NOTE]
> **Measured.** The numbers of this repository today: law completeness 92%, case precision 79%, right edition for questions about the past 100%, old clauses shown 0, cases from the future shown 0.

## Find the broken stage

A wrong answer is a symptom. Ask five questions, from the back of the system to the front.

![Where did a wrong answer go wrong?](images/error_tree.svg)

*Follow the first “no”. It names the stage that needs work.*

Do this for 30 failures and count. The stage with the highest count is your plan for next week. This hour of reading failures is worth more than any new technique.

### Check yourself

1. Precision@5 is 0.2 and there is exactly one relevant case. Is this a bad result?
2. Why are dev and test separated?
3. The judge and the lawyer agree on 90% of 100 answers. 88 of these answers are correct according to both. Is the judge good?

<details>
<summary>Answers</summary>

1. No, 1 of 5 is the best possible value. Use recall or reciprocal rank here.
2. You fit your decisions to dev, so its score is too kind.
3. Not proven. Both say “correct” almost always, so they agree by chance very often. Compute kappa and look at the few wrong answers.

</details>

---

Previous: [Guardrails: privacy, attacks and rights](14_guardrails.md) · [All chapters](README.md) · Next: [Seven designs, measured](16_results.md)
