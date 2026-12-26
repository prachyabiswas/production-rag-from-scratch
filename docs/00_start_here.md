# Start here

*What this repository teaches, for whom, and how to use it so that something stays in your hands.*

A demo of retrieval-augmented generation (RAG) takes an afternoon. A system that a client trusts takes a different set of skills: reading messy documents, searching exactly, proving every sentence, keeping data apart, measuring, and saying no. These chapters teach those skills from the first principles to a server that runs without the internet. Every step comes with code that runs and a test that checks it.

You need Python at the level of functions and classes, and school mathematics. You do not need any experience with language models.

## Two projects run through the chapters

**Project A, chapters 1 to 21.** A law firm answers questions from two sources: rules, and the cases that applied those rules. The rules change their numbers every few years. The firm may use a hosted language model, but no personal data may leave.

**Project B, chapters 22 to 26.** A second firm has stricter terms. No document may leave the building, two teams may not see each other's clients, and a client can withdraw everything within minutes. The same design has to run on one server.

The two cases are practice projects. The firms, clients and documents are invented. Project B has its own complete prototype, with real Hong Kong statutes as data, in [private-legal-ai-hk](https://github.com/prachyabiswas/private-legal-ai-hk).

## The country of Northmark

Project A uses the immigration law of Northmark, a country that does not exist. There are three reasons. Nobody can mistake it for legal advice. No language model has ever read it, so a right answer proves that the search worked and not that the model remembered. And every question has a known answer key, so the system can be graded.

| In the documents | What it is |
|---|---|
| Migration Manual | The rules: 10 sections, 48 clauses, in four editions (2020, 2022, 2024, 2026) |
| Review Office decisions | The cases: 600 short decisions that cite clause numbers |
| W-1 and D-4 | A skilled worker, and the husband, wife or child of one |
| Work Permission Card, Form N-210 | What a D-4 spouse needs to work, and how it is requested |
| Form N-88 | The employer's petition for permanent residence |
| Lineage table | Which old clause became which new clause |

You do not have to learn these rules. When an example mentions one, the chapter explains it.

## Three kinds of statement

Always know what kind of claim you are reading.

- **Measured** marks a number that came out of the code in this repository. The script that produced it is in `scripts/`, the raw result in `results/`.
- A **link** after a sentence is its source. Check it when it matters to you, because facts age.
- Everything else is common engineering practice, or advice.

## How to study

1. Read a chapter once, without stopping.
2. Do the worked example again on paper, with the page covered.
3. Run the matching file and change one thing. See which test notices.
4. Answer “Check yourself” aloud before you open the answers. If you cannot say it, you do not know it yet.
5. After chapter 21, solve the [problems](90_problems.md) before you look at the [solutions](91_solutions.md).

## An eight-week plan

Ten hours a week is enough. If you have less time, take longer, but do not skip the right column.

| Week | Chapters | Go on when you have |
|---:|---|---|
| 1 | 1 to 3 | explained to a friend why a better model does not repair a bad search |
| 2 | 4 to 7 | computed one cosine, one BM25 score and one rank fusion by hand |
| 3 | 8 to 10 | broken the parser with a bad scan and repaired it |
| 4 | 11 to 13 | traced one rule through four editions, and made the citation checker fail |
| 5 | 14 to 17 | written ten questions of your own and found out which stage fails |
| 6 | 18 to 21 | run the API, and blocked a release with the gate |
| 7 | 22 to 26 | sized a graphics card, and shown that a deleted client is really gone |
| 8 | 27 to 30 | written a two-page proposal, answered twenty questions aloud, and chosen your own project |

> [!IMPORTANT]
> Reading alone makes nobody an engineer. The skill comes from running the code, solving the problems and finishing a project of your own ([chapter 30](30_capstone.md)). Then you can defend every decision with a number.

Nothing here is legal advice.

---

[All chapters](README.md) · Next: [The client, the problem, the promise](01_the_problem.md)
