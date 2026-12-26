# 20. Running it: updates, audit, cost

*On the day of the launch, the work changes. It does not end.*

**After this chapter you can**

- handle a new edition of the law as a routine, not an emergency
- decide what to record, what to watch and when to wake somebody
- calculate the cost of one answer

## The law changes on Tuesday

A real example: in the United States, the automatic extension of certain work permits ended on 30 October 2025, the same day on which the change was published ([Federal Register, 30 October 2025](https://www.federalregister.gov/documents/2025/10/30/2025-19702/removal-of-the-automatic-extension-of-employment-authorization-documents)). There was no quiet month to prepare. Your update process must take hours.

1. **Notice.** Subscribe to official feeds. A program compares the source with the stored hash every day.
2. **Ingest** the new edition next to the old one. The validator and the foreign keys must pass.
3. **Propose lineage** with the comparison from [chapter 11](11_rules_that_change.md). A lawyer approves every line that is not “same”.
4. **Check for orphans.** This query must return nothing:

[`db/queries.sql`](../db/queries.sql)

<!-- from: db/queries.sql -->
```sql
-- name: orphans
-- Quality gate: clauses of the newest edition that no lineage row explains.
SELECT c.edition, c.clause_no FROM law_clause c
WHERE  c.edition > (SELECT min(edition) FROM law_edition)
AND NOT EXISTS (SELECT 1 FROM clause_lineage l
                WHERE l.new_edition = c.edition AND l.new_clause = c.clause_no);
```

5. **Add questions.** At least one golden question for each amended clause, with the old and the new answer for the two dates.
6. **Build, test, switch** as in [chapter 19](19_deployment.md).
7. **Look back.** Search the audit log for recent answers that used a clause which has now changed, and tell the lawyers who received them. Few systems do this. Clients remember it.

## Record every answer

The audit record contains the question with placeholders, the date, the keys of all sources, the scores, the versions of prompt, model and index, each check with its result, and the timings. With it you can rebuild any answer months later. Without it you can only apologise.

**One audit record, with the question shortened**

```json
{
  "id": "f734fb9d-23cf-4eaa-b225-edffb49c1836",
  "as_of": 20261225,
  "versions": {"prompt": "3", "model": "quote-only", "index": "v7"},
  "ms": {"guard": 0.2, "retrieve": 432.7, "llm_1": 3.6, "verify": 0.2},
  "guard": ["classifier", true],
  "question": "Receipt [RECEIPT_1]: do I need to wait for the transfer ap ...",
  "best_score": -4.39,
  "sources": [
    "2026:5.1", "2026:5.2", "2026:5.3", "2026:5.4", "2026:5.5", "2026:5.6", "2026:3.5",
    "C24441", "C24485", "C24072", "C24208", "C24034"
  ],
  "tokens": 1237,
  "warnings": [],
  "errors_1": [],
  "status": "answered"
}
```

## What to watch

| Signal | Normal | Wake somebody when |
|---|---|---|
| Time from question to answer, 95th percentile | Agreed with the client | Double the usual value for 10 minutes |
| Answers that fail the first check | Measure it in the first month | It doubles. The model or the prompt has changed |
| “Sources only” results | Rare | More than 5% in an hour |
| “No answer” results | Stable per week | A jump means a broken index, a drop means that the system guesses |
| Best search score | Stable distribution | It moves after an index change |
| Questions with a rating “wrong” | Read every one | Any case where a wrong answer was used |
| Cost per day | Stable | Three times the average |

Ask for feedback at the claim, not at the page. “Is this claim supported?” with yes, no and a comment tells you where the problem is. A star rating tells you nothing.

## The cost of one answer

```math
\text{cost}=\frac{T_{\text{in}}\,p_{\text{in}}+T_{\text{out}}\,p_{\text{out}}}{10^6}\times(1+\text{repairs})+\frac{\text{fixed cost per month}}{\text{questions per month}}
```

#### Worked example: What does a question cost?

Assumptions, to be replaced with your own: 6,000 tokens in, 500 out, a price of USD 2.50 per million tokens in and USD 10 per million out, 10% repairs, USD 600 a month for servers, 3,000 questions a month.

Model: $`\frac{6000\times2.5+500\times10}{10^6}=0.015+0.005=\text{USD }0.020`$. With repairs: $`\text{USD }0.022`$.

Servers: $`600/3000=\text{USD }0.20`$.

Total: about $`\text{USD }0.22`$ per question. The model is one tenth of it. Changing to a model at half the price saves one cent. Doubling the number of users almost halves the price of a question.

At small volumes the servers and the people cost more than the model. Check this before anyone spends a week on saving tokens.

## Caching without disaster

Storing answers saves time, and in law it is dangerous. An answer is only valid for one date, one version of the index, and one user's rights. If you cache, put all three into the key. Avoid “semantic caching”, which returns a stored answer for a *similar* question. [Chapter 4](04_embeddings.md) showed how similar “may” and “may not” look.

You can cache safely: embeddings of identical questions, search results for the same question, date and index version, and the unchanged beginning of the prompt, if the provider offers this.

### Check yourself

1. The share of “no answer” drops from 12% to 3% in one night. Is this good news?
2. Why must the lineage table be approved before the index is built?
3. Which part of the cost falls when the number of users grows?

<details>
<summary>Answers</summary>

1. Probably not. The system may have started to answer questions that it should refuse. Read ten of them.
2. The keys in the case filter come from it. A wrong row returns wrong cases without any error.
3. The fixed cost per question.

</details>

---

Previous: [Deployment](19_deployment.md) · [All chapters](README.md) · Next: [Build, buy, or use an agent?](21_build_buy_or_agent.md)
