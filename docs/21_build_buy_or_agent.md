# 21. Build, buy, or use an agent?

*Two questions that every client asks in the first month: why not buy it, and why not use an agent?*

**After this chapter you can**

- say when an agent is worth its freedom, and calculate the price
- translate a vendor's words into the parts that you now know
- plan a trial that ends with numbers

## What “agentic” means

In our design the path of a question is fixed: search the law, follow the references, search the cases, write, check. In an **agentic** system, a language model chooses the path while it works. It splits a question into smaller ones, chooses a source for each, looks at what it found, and decides what to do next. **MCP**, the Model Context Protocol, is a common plug through which such a model reaches tools and data.

| Question | Fixed path | Agent |
|---|---|---|
| What does clause 5.3 say? | Lookup, done | The same, after an extra model call |
| Who qualifies, and how do I apply? | One search, the parent section holds both | Two searches |
| How many of **our** cases on 5.3 were won since 2023? | Cannot answer | Writes a query for the case database |
| Did the fee change this week? | Knows only the index | Asks an official website, if you allow it |

The heart of every agent is a small loop:

[`legalrag/plan.py`](../legalrag/plan.py): A planner proposes the next search. The limit stops it. In a real agent, a language model plays the planner.

<!-- from: legalrag/plan.py -->
```python
def split_parts(question, found=()):
    """A planner without a model. A language model would also look at what was found."""
    parts = [p.strip(" ?.,") for p in PART.split(question)]
    return [p for p in parts if len(p.split()) > 2] if len(parts) > 1 else []

def research(question, search, plan=split_parts, budget=4):
    """Ask the planner what is still open, search it, and stop at the budget."""
    found, asked = list(search(question)), [question]
    while len(asked) < budget:
        todo = [q for q in plan(question, found) if q not in asked]
        if not todo:
            break
        asked.append(todo[0])
        have = {c["key"] for c in found}
        found += [c for c in search(todo[0]) if c["key"] not in have]
    return found, asked
```

> [!NOTE]
> **Measured.** On the 20 questions that need several clauses, share with all needed clauses found:
>
> | Method | Searches | Clauses read | Complete |
> |---|---:|---:|---:|
> | One search, 3 clauses | 1.0 | 3.0 | 65% |
> | Planner, 3 clauses per search | 2.5 | 5.0 | 80% |
> | One search, 5 clauses | 1.0 | 5.0 | 85% |
> | One search, parent section and references | 1.0 | 5.9 | 90% |
>
> This planner is a simple rule. A language model would split better. With 20 questions, one question is worth five points.

The planner helped. But reading a little more from **one** search helped as much, and the parent section helped most, without any planning. Try the cheap repair first.

#### Worked example: The price of freedom

An agent makes five decisions for one question: rewrite, split, choose two sources, and decide that it is finished. Suppose that each decision is right in 95% of the cases, independently of the others.

All five are right in $`0.95^5=0.774`$. About one question in four takes a wrong turn somewhere.

With 99% per decision: $`0.99^5=0.951`$.

If each decision takes 1.5 seconds, the user waits $`5\times1.5=7.5`$ seconds before the writing begins.

> [!IMPORTANT]
> If you can write the plan down, write it down as code. “First the law, then the cases that cite it under its old numbers” is a plan that never changes, so it needs no agent. Use an agent for questions whose path nobody can know in advance. Give it a limit on steps, a fixed list of tools, the rights of the user in every tool, and a log of each step.

## Vendor words, translated

You can rent a RAG system. You upload documents or connect a file store, choose settings, and call an interface. The brochures use their own language. After the first twenty chapters none of it is magic.

| You read | It usually means | You know it from |
|---|---|---|
| Knowledge layer | One place that prepares and searches documents for all applications | Chapters 8 to 12 |
| Semantic, keyword and hybrid search | Embeddings, BM25, rank fusion | Chapters 4, 5, 7 |
| Contextual chunks, textual hierarchy | Titles are added to the found passage | Breadcrumbs, [chapter 4](04_embeddings.md) |
| Neighbouring paragraphs | The passage before and after is added | A simple relative of the parent section, [chapter 9](09_chunking.md) |
| Knowledge graph, graph hops | Follow relations between things in the text | Cross-references, [chapter 10](10_two_stage_retrieval.md) |
| Retrieval agents, query planning | A model plans the searches | The section above |
| Permission-aware search, metadata filters | Restrict the search by rights, dates or labels | [chapter 11](11_rules_that_change.md) and [chapter 14](14_guardrails.md) |
| Groundedness score, answer relevance | A model grades each answer | The judge, [chapter 15](15_evaluation.md) |
| Enterprise-ready | Ask what exactly: sign-in, audit log, contract, support hours | [chapter 19](19_deployment.md) and [chapter 20](20_operations.md) |

This is the main reason to learn how to build: you can judge what you buy.

## How to treat a claim in a brochure

| Claim | What you do |
|---|---|
| “More than 30 file formats” | Test your five worst files |
| “Change the language model at any time” | Plausible, because the index depends on the embedding model and not on the writing model |
| “Live in weeks instead of months” | Depends on your data. Measure it in the trial |
| “Encrypted, SOC 2, ISO 27001” | Ask for the current report and its scope, not for the logo |
| “95% accuracy” | On which questions, and who graded the answers? |

## What usually remains your job

Ask a vendor about these five points. The answer is often “you can build that on top”.

- **Lineage** across editions, with splits and merges.
- **Rule first, then the cases** that cite it under its old numbers.
- **Status** of each case: still good, or reversed.
- **An exact-quote check** that blocks an answer.
- **A golden set** made with the client's own people. No vendor can sell you this.

## A two-week trial that ends with a number

| Days | Task | Result |
|---|---|---|
| 1 to 2 | Load one topic: all editions of the rules, 200 cases | Time needed, errors in reading |
| 3 to 4 | Add labels: kind, edition, start and end date, cited clauses with edition | Can your lineage keys be stored and filtered? |
| 5 to 7 | Send the golden set through the interface that returns evidence without an answer | Law completeness and case precision, computed by **your** `metrics.py` |
| 8 to 9 | Improve the settings on the dev questions | One final run on the test questions |
| 10 | Security questions, data location, deletion, export of all data | Written answers |
| 11 to 12 | Price for one year at three sizes | A table |
| 13 to 14 | Write two pages and decide | A recommendation with numbers |

Compute the metrics yourself. A vendor's own quality score is useful for watching trends. It is not a neutral judge of the vendor.

## How to decide

| Situation | Advice |
|---|---|
| Internal search over mixed files, no special structure, small team | Buy |
| The structure of the documents is the value, as in Project A | Build the core |
| Many formats, sound and video, but special search logic | Combine: rent ingestion and storage, build lineage and checks on top |
| No document may leave the building, as in Project B | Build, or a product that runs on the client's own servers |
| A prototype for next week | Buy or use a framework, and keep the golden set for later |

> [!IMPORTANT]
> Buy what is the same for everybody. Build what is different for your client.

### Check yourself

1. Which term in the table is closest to our parent-child chunking, and what is the difference?
2. Why can the writing model be changed without a new index, but not the embedding model?
3. The vendor shows a groundedness of 95%. Which two questions do you ask?

<details>
<summary>Answers</summary>

1. Neighbouring paragraphs. They expand by position, our parent expands to the legal section.
2. Vectors from different embedding models are not comparable. The writing model only reads text.
3. On which questions was it measured, and who or what graded the answers?

</details>

---

Previous: [Running it: updates, audit, cost](20_operations.md) · [All chapters](README.md) · Next: [When nothing may leave the building](22_private_on_premise.md)
