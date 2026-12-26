# 94. Launch checklist

*Go through this list with a colleague before real users arrive. An empty box is a decision, so write down who made it.*

## Data

- [ ] Every document has a source address, a retrieval date and a start date
- [ ] The validator runs on every import, and its report is read
- [ ] Bad scans go to a queue and not into the index
- [ ] Citations are stored with their edition, and foreign keys reject impossible ones
- [ ] Every lineage row that is not “same” carries the name of a lawyer
- [ ] The status of each case is checked, or the screen says that it was not

## Search

- [ ] Every clause can be found by its number. A test looks up all of them
- [ ] The date filter is on, and questions about the past give the old law
- [ ] Filtered search was compared with an exact search
- [ ] Laws and cases have their own quotas
- [ ] The full design was compared with the simple baseline, with intervals

## Answers

- [ ] Every claim has a source and an exact quote, checked by a program
- [ ] “Not in the documents” works, and was tested with unanswerable questions
- [ ] Units are never cut. The answer has reserved tokens
- [ ] The model judge was compared with a lawyer
- [ ] The text “not legal advice” is visible, and the contract says who checks

## Security

- [ ] Personal data is replaced before the text leaves your side, also in logs
- [ ] Rights are filtered inside the database query. A user without rights sees nothing
- [ ] Real questions from honest users pass the guard
- [ ] Documents from the other side are scanned and kept apart
- [ ] The model has no tools. The screen shows text and no HTML
- [ ] The provider's contract covers training, storage time and location
- [ ] Length of questions, tokens and requests per user are limited

## If nothing may leave the building

- [ ] Outgoing traffic is blocked at the switch, and somebody has tried to get out
- [ ] One question opens one matter. No screen offers a search over all of them
- [ ] Rights are checked before the search and again before the answer
- [ ] The access history survives the erasure of a matter
- [ ] No readable copy is stored: temporary files, swap and debug logs were checked
- [ ] A withdrawal was rehearsed with a clock, and last night's backup could not be opened
- [ ] Every new file passes the quarantine, and hidden text goes to a person
- [ ] Updates of law, models and software arrive signed, and answers show the date of the law

## Operation

- [ ] Versions are pinned, and model files have checksums
- [ ] A new index is tested before the alias moves, and the way back was tried once
- [ ] The audit record is complete enough to rebuild an answer
- [ ] The restore of a backup was tested, not only the backup
- [ ] Alarms reach a person who knows what to do
- [ ] The cost per question is measured, and there is a daily limit

## People

- [ ] The acceptance test was signed by the client
- [ ] Users were shown a wrong answer, and how to notice one
- [ ] There is a button for “this claim is not supported”, and somebody reads the reports
- [ ] Someone owns the golden set and adds each new failure

---

Previous: [Formulas](93_formulas.md) · [All chapters](README.md) · Next: [Further reading](95_further_reading.md)
