-- The system of record. Milvus can always be rebuilt from these tables.

CREATE TABLE law_edition (
    edition        int  PRIMARY KEY,
    effective_from date NOT NULL UNIQUE
);

CREATE TABLE law_clause (
    edition     int  REFERENCES law_edition,
    clause_no   text CHECK (clause_no ~ '^\d+\.\d+$'),
    section_no  int  NOT NULL,
    section_title text NOT NULL,
    title       text NOT NULL,
    body        text NOT NULL,
    sha256      text NOT NULL,              -- unchanged text is not embedded again
    source_file text NOT NULL,
    PRIMARY KEY (edition, clause_no)
);

CREATE TABLE clause_lineage (               -- the client's mapping, one row per step
    old_edition int,
    old_clause  text,                       -- NULL: the clause is new
    new_edition int NOT NULL,
    new_clause  text,                       -- NULL: the clause was repealed
    kind        text NOT NULL CHECK (kind IN
                ('same','renumbered','amended','split','merged','new','repealed')),
    approved_by text,                       -- a lawyer signs every row except 'same'
    FOREIGN KEY (old_edition, old_clause) REFERENCES law_clause (edition, clause_no),
    FOREIGN KEY (new_edition, new_clause) REFERENCES law_clause (edition, clause_no),
    CHECK (old_clause IS NOT NULL OR new_clause IS NOT NULL)
);
CREATE INDEX ON clause_lineage (new_edition, new_clause);

CREATE TABLE legal_case (
    case_id   text PRIMARY KEY,
    name      text NOT NULL,
    decided   date NOT NULL,
    outcome   text NOT NULL,
    authority text NOT NULL DEFAULT 'persuasive'
              CHECK (authority IN ('binding','persuasive')),
    treatment text NOT NULL DEFAULT 'good' CHECK (treatment IN
              ('good','questioned','reversed','overruled')),
    body      text NOT NULL,
    sha256    text NOT NULL
);

CREATE TABLE case_citation (                -- which rule of which edition was applied
    case_id   text REFERENCES legal_case ON DELETE CASCADE,
    edition   int,
    clause_no text,
    PRIMARY KEY (case_id, edition, clause_no),
    FOREIGN KEY (edition, clause_no) REFERENCES law_clause   -- a typo fails here
);
CREATE INDEX ON case_citation (edition, clause_no);

CREATE TABLE answer_log (
    id          uuid PRIMARY KEY,
    asked_at    timestamptz NOT NULL DEFAULT now(),
    user_id     text  NOT NULL,
    as_of       date  NOT NULL,
    question    text  NOT NULL,             -- placeholders only, never raw personal data
    source_refs text[] NOT NULL,
    status      text  NOT NULL,
    record      jsonb NOT NULL              -- versions of prompt, model and index; checks; timings
);
