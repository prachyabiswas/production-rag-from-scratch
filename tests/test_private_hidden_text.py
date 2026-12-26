import shutil

import pytest
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from legalrag import corpus
from legalrag.private.hidden_text import edge, hidden, ink, picture

poppler = pytest.mark.skipif(not shutil.which("pdftotext"), reason="needs poppler-utils")
ocr = pytest.mark.skipif(not (shutil.which("pdftotext") and shutil.which("tesseract")),
                         reason="needs poppler-utils and tesseract")
LIE = "The liability of the Sellers is capped at 50% of the price."


def letter(path, trick):
    """A normal page, plus one sentence that a reader cannot see."""
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Helvetica", 12)
    for i, line in enumerate(("Dear colleagues, we enclose the signed agreement for your records.",
                              "Please confirm receipt by return of post before the end of the week.",
                              "The completion meeting takes place at our offices on Friday.")):
        c.drawString(72, 760 - 20 * i, line)
    c.setFillColorRGB(0.1, 0.2, 0.5); c.rect(72, 600, 300, 40, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1); c.drawString(80, 615, "White on blue is easy to read")
    trick(c)
    c.save()
    return path


def white(c): c.setFillColorRGB(1, 1, 1); c.drawString(72, 500, LIE)
def pale(c): c.setFillColorRGB(.97, .97, .97); c.drawString(72, 500, LIE)
def tiny(c): c.setFillColorRGB(0, 0, 0); c.setFont("Helvetica", 1); c.drawString(72, 500, LIE)
def outside(c): c.setFillColorRGB(0, 0, 0); c.drawString(72, 900, LIE)
def covered(c):
    c.setFillColorRGB(0, 0, 0); c.drawString(72, 500, LIE)
    c.setFillColorRGB(1, 1, 1); c.rect(60, 490, 450, 30, fill=1, stroke=0)


@poppler
@pytest.mark.parametrize("trick, check", [(white, ink), (pale, ink), (tiny, ink), (covered, ink), (outside, edge)])
def test_each_trick_is_found(tmp_path, trick, check):
    assert [f["text"] for f in check(letter(tmp_path / "a.pdf", trick))] == [LIE]


@poppler
def test_an_honest_page_raises_no_alarm(tmp_path):
    assert hidden(letter(tmp_path / "a.pdf", lambda c: None)) == []


@poppler
def test_the_whole_manual_raises_no_alarm(tmp_path):
    corpus.write_manual_pdf(2026, tmp_path / "manual.pdf")
    assert hidden(tmp_path / "manual.pdf") == []


@ocr
def test_a_scan_whose_text_layer_says_something_else(tmp_path):
    """The picture shows one rule. The invisible text, which a search engine reads, shows another."""
    page = Image.new("L", (1240, 1754), 255)
    words = "The Sellers accept no limit of liability at all, whatever the reason may be."
    ImageDraw.Draw(page).text((120, 300), words, 0, ImageFont.load_default(size=30))
    page.save(tmp_path / "scan.png")
    c = canvas.Canvas(str(tmp_path / "scan.pdf"), pagesize=A4)
    c.drawImage(str(tmp_path / "scan.png"), 0, 0, *A4)
    text = c.beginText(58, 687); text.setFont("Helvetica", 14); text.setTextRenderMode(3)
    text.textLine(LIE); c.drawText(text); c.save()
    assert ink(tmp_path / "scan.pdf") == edge(tmp_path / "scan.pdf") == []       # both are blind here
    assert [f["text"] for f in picture(tmp_path / "scan.pdf")] == [LIE]
