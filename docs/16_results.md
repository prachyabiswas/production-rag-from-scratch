# 16. Seven designs, measured

*One part is added at a time. Two numbers say what each part is worth, and an interval says how sure we are.*

**After this chapter you can**

- read an ablation table and name the step that mattered most
- explain the limits of a synthetic test
- predict the effect of a better part, then check it

## The experiment

An **ablation** adds one part at a time and measures after each step, so that every part has to justify itself.

- **Questions:** 164, namely 96 in everyday language, 48 that name a clause, and 20 that need several clauses.
- **Corpus:** the 2026 edition with 48 clauses, and 600 cases from 2020 to 2026.
- **Models:** all-MiniLM-L6-v2 for embeddings, ms-marco-MiniLM-L6-v2 as reranker, both on two processor cores.
- **Law completeness:** the share of questions for which every needed clause stands in the context, whole and current.
- **Case precision:** the share of the cases shown that applied one of the needed rules, under any of its old numbers.

![Seven designs compared](images/systems.svg)

*Each row adds one part to the row above.*

| Design | Law completeness | Case precision | Tokens |
|---|---:|---:|---:|
| 1 Tutorial RAG: one index, 100-word windows, top 8 | 41% | 36% | 961 |
| 2 + one chunk per clause | 63% | 36% | 718 |
| 3 + two collections, 3 laws and 5 cases | 60% | 35% | 754 |
| 4 + clause lookup, hybrid search, reranker | 88% | 35% | 727 |
| 5 + parent section and cross-references | 92% | 35% | 918 |
| 6 + cases linked by today's clause number | 92% | 71% | 923 |
| 7 + clause lineage (the full design) | 92% | 79% | 924 |

From the first to the last row, law completeness rises by 51 points (95% interval 42 to 60) and case precision by 42 points (35 to 50). The context did not grow. The same amount of text became better text.

## Five lessons

**Structure beats size.** Cutting at clauses instead of every 100 words was the cheapest change and brought 23 points, with fewer tokens.

**Two collections are a guarantee, not a boost.** Step 3 did not raise either number. With three fixed places for laws it even lost a little against step 2, where laws could take more. What it buys is safety: no question ends up without any law or without any case, however large the case pile becomes ([chapter 2](02_why_simple_rag_fails.md)).

**Look up what has a name.** Step 4 brought the largest jump, 27 points. Almost all of it comes from the questions that name a clause: they went from 10% to 100%.

**Parents pay for difficult questions.** For questions that need several clauses, step 5 went from 65% to 90%. For simple questions it changed little.

**The clause is the key to the cases.** Linking the cases through the clause number doubled case precision, from 35% to 71%. Lineage added 8 points more.

## What to improve next

Read the last row with the error tree of [chapter 15](15_evaluation.md). Questions that name a clause are at 100%. Everyday questions are at 89%, and the case search cannot be better than the law search in front of it. So the first stage is the bottleneck, and [chapter 4](04_embeddings.md) already showed a better model for it. The prediction: with bge-small, **both** numbers rise.

| Design | Law completeness | Case precision |
|---|---:|---:|
| MiniLM, hybrid, reranker (row 7 above) | 92% | 79% |
| bge-small, hybrid, reranker | 93% | 79% |
| bge-small alone, no keywords, no reranker | 95% | 81% |

Both numbers rose, as predicted. Now apply [chapter 15](15_evaluation.md) to our own result. The best row gains 2.4 points in law completeness, with a 95% interval from −1.8 to 6.7, and 2.7 points in case precision, from −2.4 to 7.9. Both intervals contain zero. With 164 questions we cannot prove that it is better.

We can say something else, and it is worth a lot. The new design is at worst about two points worse, and it needs neither the keyword fusion nor the reranker, which was the slowest step of the search. **When two designs score the same, take the simpler one.** Only the direct lookup by clause number must stay.

## The limits of these numbers

Be as strict with your own results as with a vendor's.

- The corpus is invented and small. It shows how the mechanisms work. It says nothing about the quality you will reach on a real client's documents.
- The questions and the clauses were written by the same author. Real lawyers ask in stranger ways.
- Two design choices favour lineage: 40% of the cases never state their topic, and many clauses change their number. Your data may have less of both.
- Only the search was measured. No hosted language model was available for the experiments, so the quality of written answers was not tested.
- With 164 questions, differences of a few points are noise. Look at the intervals in the figure.

If you write results like this for a client, include such a list. It makes the other numbers believable.

### Check yourself

1. Which single step would you build first if you had only one day?
2. Step 3 did not improve the average. Why keep it?
3. Someone says: “Your repository proves that lineage gives 8 points.” Correct the sentence.

<details>
<summary>Answers</summary>

1. Chunks per clause: large gain, little work, and everything else depends on it.
2. It prevents the worst case, an answer without law or without cases, and this risk grows with the data.
3. “On this synthetic corpus, lineage added about 8 points of case precision. On your data the effect depends on how often clause numbers change.”

</details>

---

Previous: [Evaluation: from opinion to numbers](15_evaluation.md) · [All chapters](README.md) · Next: [Debugging: from symptom to stage](17_debugging.md)
