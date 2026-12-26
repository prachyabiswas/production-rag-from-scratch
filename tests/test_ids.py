from legalrag import ids


def test_identifier_tokens():
    text = "See clause 5.3, Form N-210 and section 12(a)."
    assert ids.id_tokens(text) == ["cl_5_3", "form_n210", "sec_12a"]
    assert ids.clause_refs("cl. 5.1; Clauses 3.2") == ["5.1", "3.2"]


def test_question_and_document_get_the_same_token():
    question, document = ids.searchable("What does clause 5.3 say?"), ids.searchable("Under Clause 5.3 a worker may")
    assert "cl_5_3" in question.split() and "cl_5_3" in document.split()
    assert "cl_3_5" not in question.split()
