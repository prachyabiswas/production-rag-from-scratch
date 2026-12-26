-- name: in_force
-- The text of clause 5.3 on a given day.
SELECT c.clause_no, c.title, c.body
FROM   law_clause c
JOIN  (SELECT edition, effective_from,
              lead(effective_from, 1, 'infinity') OVER (ORDER BY effective_from) AS effective_to
       FROM law_edition) e USING (edition)
WHERE  %(day)s >= e.effective_from AND %(day)s < e.effective_to AND c.clause_no = %(clause)s;

-- name: cases_through_time
-- Every good case that applied this rule, under any number it ever had.
WITH RECURSIVE history (edition, clause_no) AS (
    SELECT %(edition)s::int, %(clause)s::text
    UNION
    SELECT l.old_edition, l.old_clause
    FROM   clause_lineage l
    JOIN   history h ON l.new_edition = h.edition AND l.new_clause = h.clause_no
    WHERE  l.old_clause IS NOT NULL)
SELECT k.case_id, k.name, k.decided, h.edition, h.clause_no
FROM   history h
JOIN   case_citation USING (edition, clause_no)
JOIN   legal_case k USING (case_id)
WHERE  k.treatment = 'good'
ORDER  BY k.decided DESC;

-- name: orphans
-- Quality gate: clauses of the newest edition that no lineage row explains.
SELECT c.edition, c.clause_no FROM law_clause c
WHERE  c.edition > (SELECT min(edition) FROM law_edition)
AND NOT EXISTS (SELECT 1 FROM clause_lineage l
                WHERE l.new_edition = c.edition AND l.new_clause = c.clause_no);
