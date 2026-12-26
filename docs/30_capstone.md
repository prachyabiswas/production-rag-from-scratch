# 30. A project of your own

*You own this knowledge when it works on documents that nobody has prepared for you.*

**After this chapter you can**

- plan a complete project with a test at the end of every week
- grade your own work with a strict rubric
- publish it honestly

## Choose documents with the right shape

The lesson of these projects is not about immigration, and not even about law. It fits every area in which rules with numbers meet stories that refer to them.

| Area | The rules | The stories | What moves |
|---|---|---|---|
| Law | Statutes and regulations | Decisions | Clause numbers |
| Building | Building code | Inspection reports, permits | Sections of the code, every few years |
| Industry | Service manual | Repair tickets | Part numbers, chapters |
| Software | API reference | Issues and release notes | Names of functions and options |
| University | Study regulations | Decisions of the examination office | Paragraph numbers, course codes |
| Finance, tax | Tax code, circulars | Rulings | Sections and thresholds |

Choose an area with three properties. The documents are public and you may use them. There are at least two editions. And you know somebody who can judge an answer. If you cannot find such a person, choose another area.

Good first choices are small: 100 to 300 clauses, 200 to 1,000 cases, two editions, one language.

## Six weeks

| Week | Build | You may go on when |
|---|---|---|
| 1 | Read 30 documents by hand. Write 60 questions: 30 everyday, 10 with a number, 10 that need several clauses, 5 about the past, 5 without an answer | A second person finds the answer key clear |
| 2 | Loader, parser, validator, PostgreSQL | 20 random clauses match the original exactly, and the validator reports a clause that you deleted |
| 3 | The tutorial baseline first. Then clause chunks, two collections, lookup | Your design beats the baseline on the dev questions, and the interval does not contain zero |
| 4 | Lineage, parents, references, budget, answer format, checker | Five rules traced by hand agree with the program. No answer quotes an old clause |
| 5 | Placeholders, guard, API, screen, container | Each of the seven states of the screen can be shown |
| 6 | One run on the test questions. Read 30 failures. Write the report | A stranger starts your project from the README within 30 minutes |

Two rules keep the plan alive. **Build the baseline before the clever version**, or you will never know what the clever part was worth. And **finish the thin path first**: one question through all stages, badly, before any stage becomes good.

You may use every file of this repository as a starting point. Replace the parser, the identifier patterns and the golden set. These three carry the knowledge of your area. The rest should need few changes, and where it does, ask why.

## Grade yourself

| Criterion | Points | Full points when |
|---|---:|---|
| Problem and questions | 10 | The golden set was approved by somebody who knows the area |
| Data | 15 | Parser with checks, sources with dates, keys that carry the edition |
| Search | 20 | Two collections or a reasoned alternative, lookup, date filter, lineage |
| Context and answers | 15 | Budget with priorities, claims with quotes, a checker, a path for “not found” |
| Evaluation | 20 | Baseline, one change at a time, dev and test separated, intervals, 30 failures read |
| Security | 10 | Personal data hidden, rights checked before the search, your own users tested against the guard |
| Operation | 5 | Alias switch, audit record, one alarm that makes sense |
| Report | 5 | Limits stated before somebody asks |

Below 60, repeat the weakest part. Above 80, show it to people. If you gave yourself full points for evaluation, ask a colleague to look for the error that you missed.

## The report

Two pages are enough. Use these headings.

1. **Problem.** Who asks what, and what is the worst error?
2. **Baseline.** What the simple version reaches.
3. **Design.** One drawing, five decisions, a reason for each.
4. **Results.** One table with intervals.
5. **Three failures,** with their cause.
6. **Limits,** and what you would do next.

Publish the code with a README that starts with the result and one picture. Say where the design comes from, and which parts are your own. Give the licence of your documents. Do not upload anything that belongs to a client or contains a private person's data.

## Are you ready?

Tick what you can do without notes.

- [ ] Draw the full design in five minutes and explain each box
- [ ] Compute cosine, BM25, RRF and nDCG for a small example
- [ ] Read a structured PDF and prove that no clause was lost
- [ ] Say which edition of a rule applies on a given date, and why
- [ ] Trace a rule through a split and a merge
- [ ] Write a token budget and defend the priorities
- [ ] Explain what a citation check can prove and what it cannot
- [ ] Build a golden set with an expert, and test a model judge against that expert
- [ ] Read an interval and refuse to call noise progress
- [ ] Find the broken stage of a wrong answer within ten minutes
- [ ] Keep personal data and other teams' documents out of an answer
- [ ] Say how one client can be deleted, backups included
- [ ] Calculate whether a model fits on a card, and how long the last of six people waits
- [ ] Replace an index without downtime
- [ ] Calculate the cost of an answer and the point at which the project pays
- [ ] Tell a client what the system will not do

If two or three are missing, you know what to read tomorrow. If all are ticked and your capstone runs, you can take responsibility for such a project, with a colleague who checks your work. Every good engineer has one.

## Where to go next

- **Real legal data.** LegalBench-RAG is a public test set for search in legal documents ([Pipitone and Alami, 2024](https://arxiv.org/abs/2408.10343)). Run your pipeline on it.
- **Query rewriting.** HyDE lets a model write an invented answer and searches with its vector, because an answer looks more like a document than a question does ([Gao and others, 2022](https://arxiv.org/abs/2212.10496)). Test it on the everyday questions.
- **Correction.** Corrective RAG grades the found passages first, and searches again when they look bad ([Yan and others, 2024](https://arxiv.org/abs/2401.15884)).
- **Training your own embedding model** on questions and clauses from your golden set. Keep the test half out of it.
- **Agents.** Replace `split_parts` from [chapter 21](21_build_buy_or_agent.md) by a language model. Begin only when you have a golden set, a limit on steps and a full log, because each free decision is a new way to fail.

> [!IMPORTANT]
> Tools will change every year. The questions will not. What does the user decide with this answer? Which text proves it? Was that text in force? How do I know that the system got better?

---

Previous: [The interview](29_interview.md) · [All chapters](README.md) · Next: [Problems](90_problems.md)
