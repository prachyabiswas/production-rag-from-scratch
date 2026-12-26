# 1. The client, the problem, the promise

*Before you choose a model, find out who suffers, from what, and how you will see that it got better.*

**After this chapter you can**

- explain a client's work and its two problems in plain words
- say why a legal answer needs both rules and cases
- turn complaints into requirements that can be measured

## The people

A law firm advises families and companies on immigration. Each client gets a small team: a partner who is responsible, and associates who do the research. When a new question arrives, an associate looks for the rule in the Migration Manual, then for earlier decisions with similar facts, then writes a note. The partner reads the note and advises the client.

One question that comes every week: a skilled worker (W-1) has moved to Northmark with his wife (D-4). She was a nurse at home. May she work here, and what does she have to do?

The answer stands in three places. Clause 1.1 says who qualifies. Clause 1.2 says how to apply. Clause 7.1, in another section, says what it costs. And the decisions of the Review Office show what happened to people whose situation was not so clear.

## Two kinds of knowledge

| | Rule | Case |
|---|---|---|
| What it is | A general rule for everybody | The story of one person and one decision |
| Shape | Sections and numbered clauses, short and dense | Prose: facts, question, reasoning, result |
| How it changes | On a fixed date, by a new edition | The text never changes, but a later decision can reverse it |
| Who points to whom | Clauses point to other clauses | Cases point to clauses, by the number of their time |
| The question it answers | What is the rule? | How was the rule applied to facts like mine? |

> [!IMPORTANT]
> A good legal answer needs both: the rule, and how the rule was applied. This one sentence decides the architecture of the whole system.

This shape is not special to law. A service manual and its repair tickets, a building code and its inspection reports, an API reference and its issues have the same two halves. [Chapter 30](30_capstone.md) has a longer list.

## Sources do not have equal weight

In a real legal system there is an order, from strong to weak: the statute, binding court decisions about it, the agency's regulation, its policy manual, and last the decisions that bind nobody. For our system one rule matters most: a clause in force outranks an old case that says something else.

You are not the person who decides this order. Ask the lawyers, store their answer as a field called `authority`, and use it when you rank results and when you write the prompt.

## The two problems

Ask any firm what is wrong with its research, and you hear two words. **Delay**: searching by hand takes hours. **Accuracy**: people overlook things, above all the exception two pages later and the rule that changed last month.

“Faster and more accurate” is a wish. An engineer turns it into statements that can be tested. The targets below are examples. You agree the real ones with the client before you build ([chapter 27](27_working_with_a_client.md)).

| Complaint | Requirement | How we measure it |
|---|---|---|
| Research takes hours | A checked answer within seconds | 95th percentile time from question to answer |
| We miss a rule | Every needed clause reaches the model | Law completeness on a set of known questions |
| We miss a case | The right cases come first | Case precision and nDCG ([chapter 15](15_evaluation.md)) |
| The rule changed last month | Answers use the law in force on the date asked | Share of answers that quote an old clause, target zero |
| Where did this come from? | Every claim has a source and an exact quote | Pass rate of the citation check |
| A confident wrong answer is dangerous | The system can say “not found” | Refusal rate on questions it cannot answer |

## What you must not promise

The system finds, quotes and drafts. The lawyer decides. In one well-known case two lawyers and their firm were fined USD 5,000 after they filed a brief with decisions that ChatGPT had invented ([Mata v. Avianca](https://en.wikipedia.org/wiki/Mata_v._Avianca,_Inc.)). In July 2024 the American Bar Association stated that a lawyer may not rely on the output of such tools without checking it to a suitable degree ([report on ABA Formal Opinion 512](https://www.lawnext.com/2024/07/in-first-ethics-ruling-on-gen-ai-aba-says-lawyers-must-have-reasonable-understanding-of-the-technology-but-need-not-become-experts.html)). Your design must make that checking easy, and your contract must say who does it.

### Check yourself

1. Why does a legal answer need rules and cases, and not only one of them?
2. A case from 2021 cites “clause 5.1”. Name two things that you must know before you use it today.
3. The firm says: “We want 100% accuracy.” What do you answer?

<details>
<summary>Answers</summary>

1. The rule says what holds for everybody. The cases show how it was applied to facts.
2. Which edition of the Manual was in force in 2021, and whether a later decision reversed the case.
3. No system and no person has that. Offer measurable targets, sources for every claim, and a system that says when it does not know.

</details>

---

Previous: [Start here](00_start_here.md) · [All chapters](README.md) · Next: [Five ways simple RAG fails](02_why_simple_rag_fails.md)
