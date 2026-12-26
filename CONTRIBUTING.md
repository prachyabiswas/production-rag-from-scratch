# Contributing

Corrections, better explanations and failing examples are welcome. The most useful contribution is a question that the system gets wrong.

## Report a wrong answer or a mistake

Open an issue with three things: the question (or the sentence of the chapter), what you got, and what you expected with its source. Never paste text that belongs to a client or a private person.

## Change something

1. Set the project up as the [README](README.md) says, and create a branch.
2. Write the test first. It should fail before your change and pass after it.
3. Run what the automatic check runs:

   ```bash
   ruff check .
   python -m pytest
   python scripts/gate.py
   ```

4. If you change a listing that a chapter shows, change the chapter too. `tests/test_docs.py` compares them line by line.
5. If a number changes, run the script that produced it, and update the file in `results/` together with the text.

## Style of the text

Short sentences and plain words. Every number has a script or a link behind it. Say what was not tested.
