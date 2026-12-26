# All chapters

Read them in order the first time. Later, jump in where you need something: every chapter names the code that belongs to it.

## The problem and the basics

| | Chapter | You learn | Code |
|---:|---|---|---|
| 0 | [Start here](00_start_here.md) | How to use this repository, and an eight-week plan | |
| 1 | [The client, the problem, the promise](01_the_problem.md) | Turn complaints into requirements that can be tested | |
| 2 | [Five ways simple RAG fails](02_why_simple_rag_fails.md) | Recognise each failure from its symptom | |
| 3 | [RAG from first principles](03_rag_from_first_principles.md) | Why models invent things, and which half to repair first | |
| 4 | [Embeddings and similarity](04_embeddings.md) | Cosine by hand, and what vectors cannot see | `embed.py` |
| 5 | [Keyword search and identifiers](05_keyword_search.md) | BM25 by hand, and why 5.3 is confused with 3.5 | `ids.py` |
| 6 | [Vector indexes and Milvus](06_vector_indexes.md) | Speed against recall, and the filter trap | `store.py` |
| 7 | [Fusion and reranking](07_fusion_and_reranking.md) | Merge two rankings, and measure if it helps | `store.py`, `embed.py` |

## Build it

| | Chapter | You learn | Code |
|---:|---|---|---|
| 8 | [From messy documents to a system of record](08_from_documents_to_data.md) | Parse a PDF, prove that nothing is lost, survive bad scans | `parse.py`, `quality.py`, `db/` |
| 9 | [Chunking: search small, read large](09_chunking.md) | One chunk per clause, one parent per section | `chunk.py` |
| 10 | [Two collections, two stages](10_two_stage_retrieval.md) | Find the rule first, then the cases that cite it | `retrieve.py` |
| 11 | [Rules that change: clause lineage](11_rules_that_change.md) | Follow a rule through its old numbers, in Python and SQL | `lineage.py` |
| 12 | [The context budget](12_context_budget.md) | Decide what the model reads, and in which order | `context.py` |
| 13 | [Answers that carry their proof](13_answers_with_proof.md) | Claims with quotes, checked by code | `answer.py`, `verify.py`, `pipeline.py` |

## Trust it

| | Chapter | You learn | Code |
|---:|---|---|---|
| 14 | [Guardrails: privacy, attacks and rights](14_guardrails.md) | Hide personal data, stop attacks cheaply | `guard.py` |
| 15 | [Evaluation: from opinion to numbers](15_evaluation.md) | Golden set, metrics by hand, intervals, a release gate | `metrics.py`, `scripts/gate.py` |
| 16 | [Seven designs, measured](16_results.md) | What each part is worth | `scripts/ablation.py` |
| 17 | [Debugging: from symptom to stage](17_debugging.md) | Find the broken stage in ten minutes | |

## Ship it

| | Chapter | You learn | Code |
|---:|---|---|---|
| 18 | [The API and the screen](18_api_and_screen.md) | Stream progress, show proof | `api.py`, `ui/` |
| 19 | [Deployment](19_deployment.md) | A cloud drawing with reasons, and a change without downtime | `Dockerfile`, `compose.yaml` |
| 20 | [Running it: updates, audit, cost](20_operations.md) | New rules, monitoring, the price of one answer | |
| 21 | [Build, buy, or use an agent?](21_build_buy_or_agent.md) | When freedom is worth its price | `plan.py` |

## Keep it private

| | Chapter | You learn | Code |
|---:|---|---|---|
| 22 | [When nothing may leave the building](22_private_on_premise.md) | The whole design on one server | `scripts/private_demo.py` |
| 23 | [Choosing the model and the graphics card](23_model_and_gpu.md) | Memory, waiting time, queue | `private/sizing.py` |
| 24 | [Walls between teams and clients](24_walls_between_teams.md) | Rights that survive a change of team | `private/walls.py` |
| 25 | [Deletion that you can prove](25_deletion_you_can_prove.md) | One key per client, and a log that forgets | `private/keys.py`, `private/audit.py` |
| 26 | [Documents that lie](26_hostile_documents.md) | Hidden text, old drafts, wrong dates | `private/hidden_text.py` |

## Get the job done, and get the job

| | Chapter | You learn |
|---:|---|---|
| 27 | [Working with a client](27_working_with_a_client.md) | First meeting, fair test, contract, does it pay |
| 28 | [What remote jobs ask for](28_what_remote_jobs_ask_for.md) | Four advertisements, matched with what you can prove |
| 29 | [The interview](29_interview.md) | Twenty-five questions, answered with a reason and a number |
| 30 | [A project of your own](30_capstone.md) | Six weeks, a rubric, a report |

## To look things up

| Page | Content |
|---|---|
| [Problems](90_problems.md) and [solutions](91_solutions.md) | 28 problems: calculation, judgement, code |
| [RAG from A to Z](92_glossary.md) | Every technical word in plain sentences |
| [Formulas](93_formulas.md) | On one page |
| [Launch checklist](94_launch_checklist.md) | Before real users arrive |
| [Further reading](95_further_reading.md) | The papers behind the chapters |
