# 17. Debugging: from symptom to stage

*A wrong answer is a symptom. Find the stage that caused it before you change anything.*

**After this chapter you can**

- go from a user's complaint to one concrete test within minutes
- stop changing the prompt when the search is broken

Use the table like a doctor: symptom, test, and only then treatment.

| Symptom | Likely cause | Test that proves it | Repair |
|---|---|---|---|
| The answer uses an old fee | Old edition in the results, or no date filter | Print the `edition` of every source | Filter by date, check `valid_to` |
| “Clause 5.3” returns clause 3.5 | The tokenizer split the number | Search “5.3” in the keyword index alone | Identifier tokens, lookup |
| No case is found for a rule that has many | The clause number changed | Search with the number of an older edition | Lineage keys |
| Cases are about another rule, but the numbers match | Citations stored without their edition | Look at `refs` of a wrong case | Store `2020:5.3`, not `5.3` |
| True but incomplete answer | Only the child was given to the model | Is the missing rule in the same section? | Parent section, cross-references |
| All results come from one kind of source | One shared index | Count laws and cases in the top five | Two collections with quotas |
| The filtered search returns too few rows | Approximate index behind a narrow filter | Compare with an exact query | `exact()`, or an exact index |
| Results changed after an update, and nobody changed the code | A library or a model was updated | Compare versions in two audit records | Pin versions, use the release gate |
| Good in the demo, bad with real users | Real questions look different | Read 30 real questions | Add them to the golden set |
| The answer stops in mid-sentence | No tokens reserved for the answer | Look at the token count of the request | Budget: reserve the answer first |
| The citation check fails often | The model paraphrases inside the quote | Compare quote and source, letter by letter | Shorter quotes, clearer rule, another model |
| Invented case names | The sources contained no fitting case | Look at the sources of that answer | Allow “not found”, block unknown ids |
| A follow-up question finds the wrong clause | The search saw only “And how much is it?” | Print the text that was searched | Previous question in front, or a rewrite |
| Slow only for some users | Unsure inputs go to the LLM guard | 95th percentile per stage | Better classifier, faster judge |
| The model obeys a sentence from a document | Indirect injection | Search the sources for that sentence | Ingestion scan, marked sources, no tools |
| A user sees a document of another team | Rights were checked after the search, or by the model | Repeat the search as that user, directly in the database | Filter by rights inside the query |

## The ten-minute method

1. Take **one** failed question. Do not discuss averages.
2. Open its audit record. Read the sources that the model received, before you read the answer.
3. Ask: could **I** answer correctly from these sources? If not, it is a search problem. If yes, it is a writing problem.
4. For a search problem, follow [chapter 15](15_evaluation.md): in the index, in the 12 candidates, in the context?
5. Write a test that fails for this question.
6. Repair, and watch the test pass.
7. Run the whole golden set, because repairs break other things.

> [!WARNING]
> **Common mistake.** Repairing one question with a sentence in the prompt: “If the question is about fees, always look at clause 7.1.” After forty such sentences nobody understands the system any more. Repair the stage that failed.

## Four real cases

These happened while the code in this repository was being written.

**The search that returned nothing.** Three of 48 clause lookups came back empty. The clause was in the database. The cause was the approximate index behind a filter. The test that found it was boring: look up every clause once. Boring tests find expensive bugs.

**The model that did not load.** The exported classifier worked on one machine and crashed on another with a message about a “locale”. A text-cleaning step inside the file needed a language setting that small servers lack. It moved into Python.

**The dot that ate a clause.** A clean scan was read with OCR, and one of 48 clauses was missing. OCR had added a dot after a number, so the heading was not recognised. The answer to every question about that clause would have been “not found”. The validator reported it, because the next number did not fit ([chapter 8](08_from_documents_to_data.md)).

**The contradiction in the test data.** Some invented decisions said that a petition was filed on day 71, and one sentence later on day 44. Every program ran without an error. Only a person who read the text noticed. **Read your data.**

---

Previous: [Seven designs, measured](16_results.md) · [All chapters](README.md) · Next: [The API and the screen](18_api_and_screen.md)
