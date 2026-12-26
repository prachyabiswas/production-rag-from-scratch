# 29. The interview

*Twenty-five questions, answered with a reason and a number.*

**After this chapter you can**

- tell the whole project in one minute
- answer twenty-five hard questions with a reason and a number
- say clearly what you built, what you copied and what you do not know

## The project in one minute

Read this aloud. Then look away and say it in your own words.

> “A law firm answers questions from two sources: laws, and cases that applied them. A standard RAG system fails there, because it cuts clauses in half, mixes both sources in one index, and does not know that clause numbers change over the years. The design that works follows the structure of the law. It finds the right clause, reads the whole section, translates the clause number into its older numbers, and uses them to find the cases. Then it fills a fixed token budget by priority, asks the model for claims with exact quotes, and lets a program check every quote before anybody sees the answer. I tested it on an invented legal manual with 600 cases. Compared with the tutorial version, the share of questions with all needed clauses rose from 41% to 92%, and the share of correct cases from 36% to 79%.”

It has four parts: the problem, why the easy way fails, the idea, and the proof. Use this order for every project that you ever present.

## What you may claim

This is a practice project on invented documents, and no client has used it. Say so before somebody asks. If you cloned this repository and worked through it, say that too. An interviewer who discovers a borrowed project stops listening. An interviewer who hears an honest one starts asking.

| Do not say | Say |
|---|---|
| “I built a RAG system for a law firm.” | “I built and measured a practice system. The firm and its documents are invented.” Or: “I worked through a public project and changed these three parts.” |
| “It has 92% accuracy.” | “On 164 questions about an invented manual, 92% had every needed clause in the context. I did not measure the written answers.” |
| “Lineage improves retrieval by 8 points.” | “In the test data, where many clauses change their number, it added 8 points of case precision.” |
| “I used the best model.” | “I compared two models on questions that played no part in the choice.” |

After [chapter 30](30_capstone.md) you have a project of your own.

## Twenty-five questions

Cover the answers and speak yours first. Change every “I” that is not true for you yet.

### On search

**1. What is RAG, in two sentences?**
A search system finds the relevant text, and the language model writes the answer only from that text. So knowledge lives in a database that I can update, date and cite, and not in the weights of a model.

**2. Why did you not fine-tune the model?**
Fine-tuning is good for style and for a fixed skill. It learns facts unreliably, it cannot show a source, and it cannot forget a rule that was repealed. Here the rules change and every answer needs a source.

**3. How did you choose the chunk size?**
I chose a unit and not a size. The author of a law has already cut it into clauses, so one clause is one chunk, with the section title in front of it. Windows of 100 words kept only 37 of 48 clauses in one piece.

**4. What is parent-child chunking good for?**
A small text is easy to find, and a large text is safe to answer from. So I search clauses and give the model the whole section. The search picked the right clause in 69% of the everyday questions, and the right section in 77%. The parent forgives a near miss.

**5. Why two collections?**
In one index, laws and cases compete for the same five places. With 4,800 cases, 15% of my questions got no law at all. Two collections with their own quotas make this impossible. They did not raise the average score.

**6. Is hybrid search always better?**
No. On everyday questions it was worse than vectors alone: 76% against 88% in the first three places. On clause numbers, the vectors spoiled an almost perfect keyword search: 25% against 94% in first place. So I look up what has a name, and I use fusion only when both lists are good.

**7. What does a reranker add?**
An embedding is made before the question is known. A reranker reads the question and the text together, so it can notice a condition or a “not”. It costs one model run per candidate, so it only sees the best 12. And it must be measured: with a better embedding model, my reranker made the result worse.

**8. Everybody talks about agentic RAG. Did you need it?**
Not here. An agent lets a model choose the next search. My path is always the same, law first and then the cases, so I wrote it as code. I tested a simple planner on questions with several parts. It found all clauses for 80% of them, and reading the parent section found them for 90% without any planning. I would use an agent when a question needs different sources, such as documents and a database.

### On time and law

**9. What was the most difficult problem?**
Clause numbers move. The rule that is 5.3 today was 5.1 in 2020, and in 2020 there was another clause 5.3. So I store every citation together with its edition, and I follow a lineage graph back from today's clause to all its older numbers. Cases are then filtered by these keys.

**10. How do you make sure that an answer uses the current law?**
Every clause has a start date and an end date, and the search filters on the date that the user asks about. The date is visible on the screen. Without this filter, an outdated version came first in 93% of my test questions.

**11. A new version of the law arrives tomorrow. What happens?**
A program notices the new file by its hash. It is parsed and validated next to the old edition. The machine proposes the lineage, and a lawyer approves it. A new index is built and tested with the golden set, and then one alias moves. Nobody notices a downtime.

### On trust

**12. How do you stop hallucination?**
I do not ask the model to be honest. I ask for claims with a source and an exact quote, and a program checks that the source exists, that the quote is in it, and that every number is in it. If the check fails twice, the user sees the sources and not the text.

**13. What does this check miss?**
A claim that reverses the meaning. In my test it caught every invented source, quote and number, and none of the 97 sentences with a reversed meaning. For that you need a second model as judge, and a person.

**14. How does the system know that it does not know?**
Not from the similarity score. The scores of answerable and unanswerable questions overlap. The model gets a field that allows it to say “not in the sources”, and the checker demands support for every claim.

**15. How did you evaluate it, and are 164 questions enough?**
With a golden set that has the needed clauses and cases for each question, a part for choosing and a part for reporting, and one change at a time. I report intervals. 164 questions are enough for big effects. A jump of 50 points is beyond doubt. For the last improvement, of about two points, the interval contained zero. So I took the simpler design.

### On production

**16. What about client data?**
The documents are public, but the questions are not. Personal data is replaced by placeholders before the text leaves our side, and restored in the answer. This needs a check of the search quality too, because placeholders disturb the search.

**17. What is prompt injection, and what do you do?**
Text that tries to give my model orders, typed by a user or hidden in a document. I use a cheap filter first, mark the sources as evidence, give the model no tools, and check the output. No single layer is safe.

**18. Where does the time go, and the money?**
Most of the time goes to the language model, and then to the reranker. At small volumes most of the money goes to servers and people, not to tokens.

**19. Would you use Milvus or PostgreSQL for the vectors?**
For some ten thousand clauses, PostgreSQL alone, because one database is easier to run. For millions of vectors, or when I need built-in keyword search next to the vectors, Milvus. PostgreSQL keeps the truth in both cases.

**20. The client says that ChatGPT gives better answers. What do you say?**
“For one document that you upload, it works very well. Our system answers when you do not know which document holds the answer.” Then I propose a blind test with the same questions and the same documents. And I listen, because sometimes the client is right about length or style.

### On private systems

**21. The client forbids the cloud. What changes?**
Less than people think. The search, the checks and the tests stay. A local model behind the same interface replaces the hosted one, and three things are new: a sum that shows how many people one card can serve, rights that are checked before the search and again before the answer, and a way to delete one client completely.

**22. Can you fine-tune the model on the client's old files?**
Not if the client can demand deletion. The weights cannot give back what one client put in. I keep style as short notes under each matter's key, so destroying the key removes them.

**23. How do you delete data from a backup that you cannot reach?**
I never store a readable copy. Every matter has its own key, and the table of keys is sealed by a master key. To delete, I write a new table without this key under a new master key and destroy the old one. Then the backup opens for nobody.

**24. A lawyer changes to the team on the other side of a case. Is a role table enough?**
No. The table would open the new matter. I keep a list of every matter that a person has ever opened, and a conflict with any of them blocks the new one. The list survives even when the old files are erased.

**25. How do you choose the graphics card?**
With three sums: memory of the model plus the context of all simultaneous requests, time of the last of them, and how often people wait for each other. Then I rent a similar card for a day and replace the assumptions by measurements.

## The whiteboard task

You may be asked: “Design an assistant for our 20,000 service manuals.” Do not start with a model. Draw in this order, and speak while you draw.

1. **The user and the decision.** Who asks, what do they decide, what is the worst error?
2. **The documents.** Kinds, structure, versions, rights, how they change.
3. **The test.** Twenty example questions, and how you would grade them.
4. **The unit.** What is a chunk, what is its parent, which names matter?
5. **The path of one question.** Filter, search, expand, budget, answer, check.
6. **The failure paths.** Nothing found, check failed, model down, no permission.
7. **Operation.** Updates, monitoring, cost.

Ask for numbers and write them down: users, documents, changes per year, seconds allowed. If a number is missing, assume one and say that you assume it.

> [!IMPORTANT]
> A junior engineer names tools. A senior engineer names the problem, the choice, the reason and the measurement, and then the tool.

---

Previous: [What remote jobs ask for](28_what_remote_jobs_ask_for.md) · [All chapters](README.md) · Next: [A project of your own](30_capstone.md)
