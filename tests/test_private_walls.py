import pytest

from legalrag.private.walls import NO, Refused, Walls, answer


@pytest.fixture()
def firm():
    """M-014 and M-021 are the two sides of one deal that went wrong."""
    return Walls(team_of={"edward": "deals", "amy": "deals", "ben": "disputes"},
                 owner={"M-014": "deals", "M-030": "deals", "M-031": "deals",
                        "M-021": "disputes", "M-050": "disputes"},
                 conflicts={frozenset(("M-014", "M-021"))})


def refused(call):
    with pytest.raises(Refused) as e:
        call()
    return str(e.value)


def test_a_person_who_changes_team_loses_the_old_matters_at_once(firm):
    firm.open("edward", "M-014")
    firm.move("edward", "disputes")
    assert not firm.may_read("edward", "M-014")


def test_and_can_never_join_the_opposing_side(firm):
    firm.open("edward", "M-014")
    firm.move("edward", "disputes")
    refused(lambda: firm.open("edward", "M-021"))
    firm.open("edward", "M-050")                     # an unrelated matter of the new team is fine
    firm.open("ben", "M-021")                        # and so is a colleague without that history


def test_the_wall_outlives_the_files(firm):
    firm.open("edward", "M-014")
    firm.erase("M-014")
    firm.move("edward", "disputes")
    refused(lambda: firm.open("edward", "M-021"))


def test_a_conflict_that_is_found_later_closes_both_matters(firm):
    firm.open("amy", "M-030"); firm.open("amy", "M-031")
    firm.add_conflict("M-030", "M-031")
    assert not firm.may_read("amy", "M-030") and not firm.may_read("amy", "M-031")


def test_every_refusal_says_the_same(firm):
    firm.open("edward", "M-014"); firm.move("edward", "disputes")
    not_there = refused(lambda: firm.open("edward", "M-999"))
    not_yours = refused(lambda: firm.open("edward", "M-030"))
    conflict = refused(lambda: firm.open("edward", "M-021"))
    assert not_there == not_yours == conflict == NO


def test_an_unfinished_answer_is_withheld(firm):
    firm.open("edward", "M-014")

    def slow_model():
        firm.move("edward", "disputes")              # it happens while the model is writing
        return "the cap is 88 million"
    refused(lambda: answer(firm, "edward", "M-014", slow_model))


def test_someone_who_left_the_firm_can_open_nothing(firm):
    firm.open("amy", "M-030"); firm.leave("amy")
    assert not firm.may_read("amy", "M-030")
    refused(lambda: firm.open("amy", "M-030"))
