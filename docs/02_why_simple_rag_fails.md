# 2. Five ways simple RAG fails

*The standard recipe is a good first draft. On rules and cases it breaks in five separate places, and each break can be measured.*

**After this chapter you can**

- name the five failures and recognise each one from its symptom
- say which part of the design repairs which failure
- explain why a better language model repairs none of them

The recipe in most tutorials has four steps. Cut the documents into windows of a fixed size. Turn each window into a vector and store it. For each question, fetch the five most similar windows. Paste them into a prompt. This works for a clean PDF about one topic. In a real project the search, the data and the cutting can all be bad at the same time, and then the model fills the holes with likely sentences.

## Crowding

Put laws and cases into one index and ask for the top five. Nothing guarantees a mixture. You may get five cases and no law, or five laws and no case.

![Share of questions whose top five results contain no law, or no case](images/crowding.svg)

*One index with 48 clauses and a growing number of cases, 116 questions, exact search with a small embedding model.*

> [!NOTE]
> **Measured.** With 4,800 cases, 15% of the questions got no law at all in the top five and 17% got no case. Together that is about one question in three with half of the answer missing. The share without any law keeps growing as the firm adds cases, so the system gets worse as it gets bigger.

**Repair:** two collections, each with its own fixed number of places ([chapter 10](10_two_stage_retrieval.md)).

## Broken units

A fixed window does not know where a clause begins. Neither does a page.

![Clause 6.5 broken by a page boundary](images/page_break.svg)

*Clause 6.5 of the Manual runs over a page break. Splitting by page tears the heading from the rule.*

> [!NOTE]
> **Measured.** Windows of 100 words with an overlap of 20 kept only 37 of the 48 clauses in one piece. Windows of 50 words with an overlap of 10 kept 10.

**Repair:** parse the structure and make one chunk per clause ([chapter 9](09_chunking.md)).

## Missing neighbours

Someone asks how to apply. The best match is the clause “How to apply”. The model answers correctly from that clause and never mentions that the person may not qualify, because the rule about who qualifies stands in the clause above. Every sentence of the answer is true and the answer is still wrong.

**Repair:** find the clause, then read its whole section and the clauses that it points to ([chapter 9](09_chunking.md), [chapter 10](10_two_stage_retrieval.md)).

## Numbers that move

The rule about starting work for a new employer is clause 5.3 in the edition of 2026. In 2022 it was clause 5.2, in 2020 it was clause 5.1. Searching old cases for “5.3” does not find the cases on this rule, because in 2020 nobody called it 5.3.

The second half of the problem is worse. Clause 5.3 did exist in 2020. It was a different rule.

![Section 5 of the manual in four editions](images/numbers_move.svg)

*Section 5 of the Manual in four editions. One rule has had three numbers, and one number has meant three rules.*

**Repair:** a lineage table, and citations stored together with their edition ([chapter 11](11_rules_that_change.md)).

## Names that have no meaning

An embedding model turns text into a point in a space of meanings. “5.3”, “12(a)” and “N-210” have almost no meaning. They are names.

> [!NOTE]
> **Measured.** We asked “What does clause X of the Manual say?” for all 48 clauses. Dense vector search put the right clause first in 6% of the questions. A plain lookup by number is right every time.

**Repair:** keyword search with special tokens for identifiers, and a direct lookup when the user names a clause ([chapter 5](05_keyword_search.md)).

## What these five have in common

| Failure | Symptom you see | Repair | Chapter |
|---|---|---|---|
| Crowding | Answers with no law, or no case | Two collections with fixed places | 10 |
| Broken units | Half sentences in the context, wrong clause numbers | One chunk per clause | 8, 9 |
| Missing neighbours | True but incomplete answers | Parent section and cross-references | 9, 10 |
| Moving numbers | Old cases missing, or cases about another rule | Clause lineage | 11 |
| Meaningless names | “Clause 5.3” returns clause 3.5 | Identifier tokens and lookup | 5 |

None of these is a weakness of the language model. In every one, the right text never reached the model, or reached it mixed with wrong text. A larger model reads the wrong text more elegantly.

> [!IMPORTANT]
> Most RAG failures are search failures. Before you change the prompt or the model, look at what was retrieved.

### Check yourself

1. The system gets worse each month although nobody changes the code. Which failure do you suspect first?
2. An answer is correct in every sentence and still misleads the client. Which failure is this?
3. Why does overlap between windows not solve the problem of broken units?

<details>
<summary>Answers</summary>

1. Crowding: the number of cases grows.
2. Missing neighbours.
3. Overlap saves some clauses near a border, but the window still starts and ends at random places, mixes two clauses, and loses the clause number and the section title.

</details>

---

Previous: [The client, the problem, the promise](01_the_problem.md) · [All chapters](README.md) · Next: [RAG from first principles](03_rag_from_first_principles.md)
