# 28. What remote jobs ask for

*Four real advertisements, taken apart like any other document: what do they require, and what can you show?*

**After this chapter you can**

- match the requirements of an advertisement with work that you can prove
- read the line that decides whether you can apply at all
- send an application that sounds like an engineer

## Four advertisements from 2026

These are four remote job advertisements for people who build RAG systems, read in December 2026. Advertisements disappear, so look at the pattern and not at the companies.

| | Role | Who can apply | Years asked |
|---|---|---|---|
| A | [NetSpeek, Senior AI Engineer](https://apply.workable.com/netspeek/jobs/view/C203BEAACA.md) | United States | 5, of which 2 with language models |
| B | [Rockstar, Senior AI Engineer](https://apply.workable.com/rockstar-3/jobs/view/DBA1DB9ECF.md) | United States | 5, of which 2 with language models |
| C | [DISHER, Senior AI Application Engineer](https://jobs.lever.co/disher/a9a16022-5a78-46e0-9ba0-1abd9ac5acfa) | Right to work in the United States | None named |
| D | [VECTRA International, Lead AI Systems Engineer](https://wellfound.com/jobs/4985527-lead-ai-systems-engineer) | Everywhere, close to Central European time | 6, of which 3 with language models |

## What they ask for, and where you learn it here

| Requirement | A | B | C | D | Chapters | What you can show |
|---|:-:|:-:|:-:|:-:|---|---|
| Search: chunking, vectors, hybrid, reranking, filters | x | x | x | x | 4 to 12 | A table in which each part had to earn its place |
| Evaluation of search and answers | x | x | x | (x) | 15, 16 | A golden set, intervals, a release gate |
| Operating it: latency, cost, tracing, monitoring | x | x | x | | 20, 23 | An audit record, a cost sum, a waiting-time sum |
| Answers that are grounded and cited | x | | x | | 13 | A checker, and the lie that it cannot catch |
| Guardrails, and a clear border between model and code | x | | x | x | 14, 22 | Tests for every “may not” |
| Agents with tools | x | x | x | | 21 | A measured reason for or against one |
| Containers and delivery pipelines | | x | | x | 19 | Tests on every push, and containers that an automatic check starts and asks |
| Serving open models yourself, isolation between clients | | x | | x | 22 to 25 | The story script, the key table, the sizing sum |
| Logs that survive an audit | x | | | | 20, 25 | A log that proves and forgets |
| Explaining it to people who are not engineers | | x | x | | 27 | A two-page proposal |

Search is in all four. Evaluation is in three, and the fourth asks for something close to it: limits of confidence that send unclear answers to a person. If your time is short, become very good at these two. Most candidates can show a demo. Few can show a table with an interval next to each number.

**Not covered here**, and asked for by some: fine-tuning (B, D), Kubernetes (B), frameworks for agents (B), and the search service of one particular cloud (C). Learn them when an advertisement that you really want asks for them.

## Read the location line first

“Remote” often means “remote inside one country”. Three of these four need the right to work in the United States. Before you spend an evening on an application, look for four things:

1. **Country.** “Worldwide”, “anywhere” or a list of countries. If it says nothing, ask in one sentence.
2. **Hours.** How many hours of overlap with which time zone? Offer yours in numbers: “I can work from 14:00 to 22:00 Dhaka time, which is 9:00 to 17:00 in Berlin in winter.”
3. **Form.** Employee, or contractor who sends invoices? As a contractor you handle tax and insurance yourself. Ask somebody local who knows the rules.
4. **Money.** Currency, payment service, and when the first payment comes.

## “Five years of experience”

Three of the four name five years or more. A student does not have them, and a sentence like “I am a fast learner” does not replace them. Four ways are open.

- **Work with a small border.** Freelance platforms and small firms buy results. “I will measure your current RAG system on 50 of your questions and tell you which stage fails” is a job of one week that you can do after chapter 17.
- **Evidence instead of years.** Advertisement A tells applicants to begin with a case study: the assistant was wrong, find out why. That is the content of [chapter 17](17_debugging.md). Some companies care more about this than about the CV.
- **The job next door.** Data engineer, backend developer or support engineer in a company that builds such systems. The step inside is shorter than the step through the door.
- **Public work.** One good issue with a failing test in a library that everybody uses says more than ten certificates.

## A folder of proof

Prepare these five things once. They fit almost every application.

| Item | Length | From |
|---|---|---|
| A repository that a stranger can start in 30 minutes | README starts with the result | [chapter 30](30_capstone.md) |
| One table with intervals, and one sentence on what it does not prove | Half a page | [chapter 16](16_results.md) |
| An error report: 30 failures, sorted by stage | Two pages | [chapter 17](17_debugging.md) |
| A design note: one drawing, five decisions, a reason for each | Two pages | [chapter 22](22_private_on_premise.md) |
| A video in which you show one correct answer and one refusal | Three minutes | [chapter 18](18_api_and_screen.md) |

## The message

An application in seven parts, each one or two sentences long:

> 1. Your advertisement says that you want fewer invented answers in *(product)*.
> 2. In a system like that, the expensive error is probably *(the error you think of)*.
> 3. I built a RAG system in public that blocks such answers: every claim needs a quote that code can check.
> 4. On 164 test questions, the share with all needed sources in the context went from 41% to 92%. The table shows what each step was worth.
> 5. Here is the report on what still fails: *(link)*.
> 6. I have not yet run such a system for paying users. I have run the tests, the release gate and the cost calculation for it.
> 7. If you send me ten questions that your assistant gets wrong, I will tell you which stage I would look at first.

Change every part that is not true for you. If you worked through this repository instead of building your own, say that ([chapter 29](29_interview.md)). Part 6 costs nothing: they will find out anyway, and it makes the other parts believable. The last one offers something small and useful, and it starts a conversation about their problem.

## Protect yourself

People who look for remote work are a target.

- **Test projects can be traps.** Criminals pose as recruiters and send a “coding test” that steals passwords and keys when you run it. Hundreds of such repositories have been taken down ([Atlassian, 2026](https://www.atlassian.com/blog/how-we-build/disrupting-contagious-interview)). Open an unknown project only in a fresh virtual machine or a cloud workspace without your accounts in it.
- **Never pay** for a job, for training before the job, or for equipment that will be “refunded”.
- **Check the person,** not only the company. Does the mail come from the company's own domain? Is the position on the company's own site?
- **Send identity documents** only after a signed contract, through a channel that the company names on its own website.
- **Unpaid tests** of two hours are normal. Unpaid work of two weeks is work.

### Check yourself

1. Which two rows of the table deserve most of your time, and why?
2. An advertisement says “remote” and names no country. What do you do?
3. Why is it clever to name what you have not done?

<details>
<summary>Answers</summary>

1. Search and evaluation. Nearly every advertisement asks for both, and few candidates can show measurements.
2. Ask in one sentence before you write the application, and look for the time zone.
3. It will come out in the first interview. Said early, it makes your other claims believable.

</details>

---

Previous: [Working with a client](27_working_with_a_client.md) · [All chapters](README.md) · Next: [The interview](29_interview.md)
