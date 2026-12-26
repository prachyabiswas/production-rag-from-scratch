# 90. Problems

*Twenty-eight problems, from ten-minute calculations to code. Solve them before you look.*

Group A needs paper and a calculator. Group B needs judgement: write your answer in five to ten sentences. Group C needs the code in this repository.

## Calculation

**A1.** Question $`u=(3,4,0)`$, chunks $`v=(4,3,0)`$ and $`w=(6,8,24)`$. Rank the chunks by dot product and by cosine. Then give the squared distance between $`u`$ and $`v`$ after both have been scaled to length 1.

**A2.** Four documents: D1 “grace period after job loss”, D2 “period of stay”, D3 “job change”, D4 “job offer letter and job title”. The question is “job period”. Compute all BM25 scores with $`k_1=1.5`$ and $`b=0.75`$, and rank the documents.

**A3.** Three rankings: dense P, Q, R, S. Keywords Q, T, P, S. Titles T, Q. Fuse them with RRF, $`k=60`$.

**A4.** Question 1 has its relevant results at places 2 and 3, and there are 3 relevant documents in total. Compute nDCG@5. Then compute MRR for three questions whose first relevant results are at place 2, at place 1, and nowhere.

**A5.** You plan 8 million chunks with 1,024 dimensions and $`M=32`$. How much memory does HNSW need? How much if you store one byte per number instead of four?

**A6.** Today $`R=0.70`$, $`a=0.92`$, $`b=0.05`$. You can afford one project. (A) A better writing model, $`a=0.97`$. (B) Better chunking and lineage, $`R=0.85`$. (C) A strict citation check. It blocks answers without support, so lucky guesses disappear too, and $`b`$ falls to $`0.02`$. Which project gives the highest share of correct answers? Which argument speaks for C anyway?

**A7.** Use the lineage of the Manual: 2020:3.1 was split into 2022:3.1 and 2022:3.2. 2020:9.1 and 2020:9.2 were merged into 2022:9.1. After that the numbers stayed the same until 2026. Write down the history of 2026:3.2 and of 2026:9.1. Which case keys do both rules 3.1 and 3.2 of 2026 share, and what does this mean for the search?

**A8.** The budget is 900 tokens. The units in order of priority are: winning clause 180, referenced clause 90, second match 160, case 1 with 240, sibling clause a 150, sibling clause b 130, case 2 with 230, case 3 with 75. Which units does `assemble` keep, and how many tokens are used?

**A9.** A rule layer takes 0.01 ms and settles 3%. A classifier takes 0.02 ms and settles 90% of the rest. A judge takes 500 ms. What is the average time? What share of requests waits for the judge? What is the 95th percentile, roughly?

**A10.** A lawyer and a model judge grade 50 answers. Both say correct: 40. Lawyer correct, judge wrong: 2. Lawyer wrong, judge correct: 5. Both wrong: 3. Compute agreement and kappa. Would you use this judge?

**A11.** Version B repairs 9 questions and breaks 1. Version C repairs 12 and breaks 5. For which one is the improvement convincing? How many questions per version do you need to detect a change of 3 points around 90%, if the versions are tested on different questions?

**A12.** 3,500 tokens in at USD 1 per million, 300 tokens out at USD 5 per million, 5% repairs, fixed cost USD 450 a month. What does a question cost at 2,500 questions a month, and at 10,000?

**A13.** A client wants everything on one server with a 24 GB graphics card. The writing model has 8 billion parameters and is stored in 4 bits, which takes about 5 GB with overhead. While it reads, it needs memory for each token: $`2\times32\text{ layers}\times8\text{ heads}\times128\times2`$ bytes. Keep 2 GB free. How many requests of 8,000 tokens fit at the same time? And of 4,000 tokens?

## Judgement

**B1.** The assistant says that Form N-210 costs 410 marks. The correct value today is 520 on paper. Name three different places in the system where this error can arise, and the test for each.

**B2.** A new client gives advice on employment law in three countries, with documents in two languages. Design the collections, the fields and the filters. What do you ask the client before you draw anything?

**B3.** Sections in a real law have a median of 800 tokens, but the largest has 14,000. Your source budget is 5,000. Write the rule that decides what the model reads when the winning clause stands in a giant section.

**B4.** A reviewer approved a wrong row in the lineage table: 2024:7.2 to 2026:7.3. What do users see? Which automatic check could have found it?

**B5.** Two teams of one firm represent opposing interests. Describe exactly where in the program the wall between them stands, and name two places where it must not stand.

**B6.** The client's managing partner says: “The other vendor shows answers word by word, and it feels faster. Yours makes me wait.” Answer him in five sentences.

**B7.** A client with 400 matters asks for an assistant without the cloud. The managing partner wants one search box over all matters “like in our document system”. Explain in five sentences why you advise against it, and what you offer instead.

**B8.** The person in charge of IT says: “Deletion within 15 minutes is easy, we run a script over all servers.” Write down five places that the script will miss.

## Code

**C1.** The citation checker does not notice a reversed meaning. Write `polarity_differs(claim, quote)`, which is true when only one of them contains a negation. Measure how many reversed sentences it catches and how often it raises a false alarm on honest paraphrases. Decide: error or warning?

**C2.** Write `weighted_rrf(rankings, weights)`. Find the best weight for the dense list on the dev half of the everyday questions, and report the result on the test half.

**C3.** When the first two clauses have almost the same reranker score, give three places to cases of the first and two to cases of the second. Measure case precision, and the share of questions with at least one right case.

**C4.** Write an SQL query that lists every rule whose number changed between the 2022 and the 2026 edition, with both numbers and the title.

**C5.** Write `as_of(question)`, which reads the date out of questions such as “How much did it cost in March 2021?”. It must return `None` when it is not sure. Test it on the ten historical questions, and check that it never finds a date in the other 164.

**C6.** OCR sometimes adds a dot to a heading: “Clause 2.3. When studies may begin”. Change the pattern of the parser so that it accepts this heading too. How many clauses of the good scan are found before and after? Which check told you that one was missing?

**C7.** Extend `Walls` with a time limit: a partner may open a matter of another team for seven days when a second partner has approved it. Write the tests for what is **not** allowed first.

---

Previous: [A project of your own](30_capstone.md) · [All chapters](README.md) · Next: [Solutions](91_solutions.md)
