# 27. Working with a client

*The project succeeds or fails in the conversations before the first line of code.*

**After this chapter you can**

- run a first conversation that uncovers the real risks
- answer “ChatGPT did it better” calmly and with a fair test
- write acceptance criteria and a calculation that you can defend

In most firms a case has a partner, a senior associate and a junior associate, and the junior digs through documents. The client does not want “AI”. The client wants fewer hours of digging and fewer missed rules. Every sentence that you write should be about that.

## Fifteen questions for the first meeting

**The work.** Who asks a question, and what do they do with the answer? Show me the last three questions you researched. How long did each take? What does a very good answer look like on paper?

**The documents.** Where are they, in which formats, and how many? Who owns the rights? Which of them are scans? What is missing?

**Change.** How often do the rules change, and who notices? Do you have a table that maps old clause numbers to new ones? Who can approve one?

**Risk.** What is the worst thing this system could do? Which data must never leave the building? Who may not see what?

**Success.** If we meet again in six months and you are happy, what has changed? Who decides whether we have reached it?

The last three questions you researched are the start of your golden set. The worst thing it could do is the start of your guardrails.

## “ChatGPT gave me a better answer”

You will hear this sentence. Somebody without a technical background compares your system with a chat window and sees a big difference. In the chat window there was one uploaded document. Your system has to search thousands.

Do not become defensive. Three sentences are enough:

> “You are right, for one document that works very well, and you should use it that way. Our system answers when you do **not** know which document contains the answer. Let us test both on the same questions and the same documents.”

Then run a fair test.

| Rule | Reason |
|---|---|
| The same questions, chosen before the test | Nobody picks the questions that suit one side |
| The same documents for both, all of them | This is where the chat window ends |
| Answers without names, in random order | The grader must not know which is which |
| Two graders, one form: correct, complete, source correct | “I like it” is not a grade |
| Include five questions without an answer | It shows which system admits it |

And listen. Sometimes the client is right, because your answer is too long, too careful or hard to read. That is a real defect.

## Scope in phases

| Phase | Content | The client gets |
|---|---|---|
| 1 Discovery, 2 weeks | Fifteen questions, sample documents, 50 golden questions | A short plan with risks and a price |
| 2 Pilot, 4 to 6 weeks | One legal topic, five users, all checks | A measured result, a decision to stop or continue |
| 3 Production, 6 to 10 weeks | Sign-in, rights, monitoring, update process | A system in daily use |
| 4 Care, monthly | New editions, failures, new questions | Numbers every month |

The lengths are examples. The important point is that phase 2 can end with “stop”, and that this is a cheap and honourable result.

## Acceptance criteria

Never sign “the system answers accurately”. Sign sentences that a program or a person can test.

**A model clause for the contract**

```text
On the agreed set of 200 questions, of which 30 have no answer in the documents:
1. All required clauses appear in the sources for at least 90% of the answerable ones.
2. No answer quotes a clause that was not in force on the date asked.
3. Every claim shown to a user has a source that exists and a quote that is exact.
4. The system declines at least 90% of the 30 questions without an answer.
5. 95% of answers appear within 12 seconds with 10 users at the same time.
The firm supplies and approves the questions. An attorney reviews every answer before use.
```

Number 2 and 3 are absolute, because code can guarantee them. The others have a percentage, because nothing based on language is perfect. The last line protects both sides.

## Does it pay?

#### Worked example: A calculation with open assumptions

10 associates, 6 hours of research per week each, cost USD 90 per hour, 46 working weeks. The pilot measured a saving of 25%.

**Saving:** $`10\times6\times0.25\times46\times90=\text{USD }62{,}100`$ per year.

**Running cost:** servers $`600\times12=\text{USD }7{,}200`$, care $`4\text{ days}\times\text{USD }500\times12=\text{USD }24{,}000`$. Together $`\text{USD }31{,}200`$ per year.

**Gain:** $`62{,}100-31{,}200=\text{USD }30{,}900`$ per year. If the project cost $`\text{USD }40{,}000`$, it is paid back after $`40{,}000/30{,}900=1.3`$ years.

**If the saving is only 10%:** $`\text{USD }24{,}840`$ per year, less than the running cost. The project loses money.

So the whole case depends on one number, and only a pilot can measure it. Show the client both lines. A consultant who shows the bad case is believed on the good one.

There is also a benefit that is hard to count: a missed rule or an invented citation can cost a firm its reputation.

## The advice on data

Good answers begin with curated data ([chapter 8](08_from_documents_to_data.md)). Put this into the plan as work with a price. Clients often expect that “AI reads everything”. Ask for an associate for two hours a week to approve lineage rows and golden questions. A client who cannot spare two hours is telling you something important about the project.

### Check yourself

1. The client asks for “99% accuracy” in the contract. What do you offer?
2. In the calculation, which assumption would you test first?
3. Why is “stop after the pilot” a good result?

<details>
<summary>Answers</summary>

1. Separate promises: absolute ones for sources, dates and quotes, percentages for completeness and refusal, on an agreed test set, plus review by an attorney.
2. The share of time saved.
3. The client has spent little and learned the truth, and he will call you again.

</details>

---

Previous: [Documents that lie](26_hostile_documents.md) · [All chapters](README.md) · Next: [What remote jobs ask for](28_what_remote_jobs_ask_for.md)
