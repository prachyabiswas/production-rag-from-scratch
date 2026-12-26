# 7. Fusion and reranking

*Two searches give two lists. A third step decides. More steps are not always better, and the numbers show where they hurt.*

**After this chapter you can**

- merge two rankings with reciprocal rank fusion, on paper
- explain why a reranker sees more than an embedding
- decide from data whether hybrid search or a reranker helps you

## Why you cannot add the scores

A cosine similarity lies between −1 and 1. A BM25 score can be 3 or 30. If you add them, the larger scale wins, whatever it says. **Reciprocal rank fusion** (RRF) ignores scores and uses only positions ([Cormack and others, 2009](https://doi.org/10.1145/1571941.1572114)):

```math
\text{RRF}(d)=\sum_{\text{lists }r}\frac{1}{k+\text{rank}_r(d)}\qquad k=60
```

A document that is missing from a list gets nothing from that list. The constant $`k`$ keeps the first place from dominating: with $`k=60`$, first place is worth $`1/61`$ and second place $`1/62`$, almost the same. What counts is being good on both lists.

![Reciprocal rank fusion of two rankings](images/rrf.svg)

*RRF by hand. Cover the right side and compute it yourself.*

## The surprise: hybrid is not always better

Many articles say “always use hybrid search”. We measured it.

> [!NOTE]
> **Measured.** Share of questions with the right clause in first place, and among the first three:
>
> | Method | Everyday questions, first | first three | Clause numbers, first |
> |---|---:|---:|---:|
> | Dense | 64% | 88% | 6% |
> | BM25 with identifier tokens | 40% | 62% | 94% |
> | Hybrid, RRF | 61% | 76% | 25% |
> | Hybrid + reranker | 69% | 86% | 69% |
> | Lookup + hybrid + reranker | 69% | 86% | 100% |

On everyday questions, hybrid search was **worse** than dense search alone for the first three places. The test questions avoid the words of the law on purpose, so BM25 guesses, and RRF gives its guesses half of the vote. On clause numbers the roles are reversed: the vectors guess, and they drag down a keyword search that was almost perfect.

The conclusion is not “avoid hybrid search”. It is this: equal votes are only right when both voters are about equally good. You have three better options.

- **Route.** If the question names a clause or a form, look it up or trust the keywords. Otherwise trust the vectors.
- **Weight.** Give the better list more weight.
- **Rerank.** Use both lists only to collect candidates, and let a stronger model decide.

## Reranking

A **cross-encoder** reads the question and one candidate together, as one text, and returns a single score. It can notice that the question says “before approval” and the clause says “does not have to wait for approval”. A bi-encoder never sees both texts at once.

The price is one run of the model for each candidate, at question time. So a search is a funnel: cheap and wide first, expensive and narrow last.

| Stage | Looks at | Keeps |
|---|---:|---:|
| Filter by date and rights | everything | what is allowed |
| Dense and keyword search | millions | about 100 |
| Reranker | about 100 (12 here) | 3 to 10 |
| Language model | 3 to 10 | the answer |

> [!NOTE]
> **Measured.** Reranking 12 clauses took 460 ms on two ordinary processor cores, and it is the slowest step of the search. It raised “right clause first” from 61% to 69%.

But look at what happens with the better embedding model from [chapter 4](04_embeddings.md). On the 48 test questions, bge-small alone put the right clause first in 83% of the cases. After the same reranker it was only 75%. The small reranker was trained on web searches. It is weaker than the good embedding model on this text, and it undoes correct decisions.

> [!IMPORTANT]
> Each component must earn its place on your own questions. Add one, measure, and remove it again if the number does not rise.

## Too many copies of the same thing

Long cases are cut into many chunks, and one case can fill all five places with five of its own chunks. Two repairs are common. Keep only the best chunk of each case. Or use **maximal marginal relevance** (MMR), which subtracts a penalty for similarity to what has already been chosen:

```math
\text{next}=\arg\max_{d}\;\Big[\lambda\,\text{sim}(q,d)-(1-\lambda)\max_{c\,\in\,\text{chosen}}\text{sim}(d,c)\Big]
```

With $`\lambda=0.7`$, a candidate with relevance 0.80 that is 0.95 similar to a chosen one scores $`0.56-0.285=0.275`$. Another with relevance 0.70 and similarity 0.30 scores $`0.49-0.09=0.40`$ and is taken first.

### Check yourself

1. A document is second on the dense list and missing from the keyword list. What is its RRF score?
2. Why is a reranker never used on the whole database?
3. Your hybrid search is worse than your dense search. What do you look at first?

<details>
<summary>Answers</summary>

1. 1/62 = 0.0161.
2. It must run once for each question and each document, and nothing can be computed in advance.
3. The quality of each list alone, separately for each type of question.

</details>

---

Previous: [Vector indexes and Milvus](06_vector_indexes.md) · [All chapters](README.md) · Next: [From messy documents to a system of record](08_from_documents_to_data.md)
