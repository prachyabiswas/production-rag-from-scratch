import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import private_demo


def test_the_story_ends_as_told():
    lines = []
    private_demo.main(show=lambda *parts: lines.append(" ".join(" ".join(map(str, parts)).split())))
    text = "\n".join(lines)
    assert "1. Amy asks: “The total liability of the Sellers shall not exceed HK$88,000,000.”" in text
    assert "his answer: refused" in text and "the opposing side: refused" in text
    assert "an unrelated matter: opened" in text
    assert "Amy asks again: refused" in text and "backup: cannot be read" in text
    assert "amy, M-014, clause 8.2, page 41" in text and "the words: erased with the matter" in text
    assert text.endswith("the chain of records: complete")
