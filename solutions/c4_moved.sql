-- Problem C4: rules whose number changed between the 2022 and the 2026 edition.
WITH RECURSIVE path (start_no, edition, clause_no) AS (
    SELECT clause_no, edition, clause_no FROM law_clause WHERE edition = 2022
    UNION
    SELECT p.start_no, l.new_edition, l.new_clause
    FROM   path p
    JOIN   clause_lineage l ON l.old_edition = p.edition AND l.old_clause = p.clause_no
    WHERE  l.new_clause IS NOT NULL)
SELECT p.start_no AS number_2022, p.clause_no AS number_2026, c.title
FROM   path p
JOIN   law_clause c ON c.edition = p.edition AND c.clause_no = p.clause_no
WHERE  p.edition = 2026 AND p.start_no <> p.clause_no
ORDER  BY string_to_array(p.start_no, '.')::int[];
