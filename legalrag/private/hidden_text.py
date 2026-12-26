"""Does the text inside a PDF say more than a person can see on the page?

    python -m legalrag.private.hidden_text file.pdf

Three checks, because each one misses a trick that another one finds:
  ink       every word of the text layer must have something visible at its place
  edge      the parser must not read lines that stand outside the page
  picture   the page is read again with OCR, and lines that the picture lacks are reported
Needs pdftotext and pdftoppm (package poppler-utils), and tesseract for the last check."""
import html
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image
from pypdf import PdfReader

PAGE = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', re.S)
WORD = re.compile(r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">(.*?)</word>')
DPI, CONTRAST, TINY = 150, 60, 3.0           # contrast in steps of 255, height in points


def _run(*command):
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout


def _pictures(pdf, folder):
    _run("pdftoppm", "-r", str(DPI), "-gray", "-png", str(pdf), f"{folder}/p")
    return sorted(pathlib.Path(folder).glob("p-*.png"))


def _words(text):
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", text.lower()).split()


def _missing(lines, seen, page, why, need=0.6):
    """Lines with a number that was not seen, or with fewer than `need` of their longer words."""
    for line in lines:
        words = [w for w in _words(line) if len(w) > 3 or w.isdigit()]
        numbers = {w for w in words if w.isdigit()}
        if words and (numbers - seen or sum(w in seen for w in words) / len(words) < need):
            yield {"page": page, "text": " ".join(line.split()), "why": why}


def ink(pdf):
    """Words in the colour of the paper, too small to read, or covered by a box."""
    found = []
    with tempfile.TemporaryDirectory() as folder:
        files, layer = _pictures(pdf, folder), _run("pdftotext", "-bbox", str(pdf), "-")
        for n, ((width, _, body), file) in enumerate(zip(PAGE.findall(layer), files), 1):
            page = Image.open(file).convert("L")
            dots, scale, last = np.asarray(page, int), page.width / float(width), None
            for place, (*box, text) in enumerate(WORD.findall(body)):
                x0, y0, x1, y1 = (max(0, int(float(v) * scale)) for v in box)
                area = dots[y0:y1 + 1, x0:x1 + 1]
                if (y1 - y0) / scale < TINY:
                    why = "too small to read"
                elif area.size == 0 or area.max() - area.min() < CONTRAST:
                    why = "no ink at its place"
                else:
                    continue
                text = html.unescape(text)
                if last == (place - 1, why):                   # the same sentence goes on
                    found[-1]["text"] += f" {text}"
                else:
                    found.append({"page": n, "text": text, "why": why})
                last = (place, why)
    return found


def edge(pdf):
    """What our own parser reads, minus what stands on the page. pdftotext leaves out text beyond
    the edge of the page. pypdf, which this project uses, does not."""
    found = []
    for n, page in enumerate(PdfReader(str(pdf)).pages, 1):
        seen = set(_words(_run("pdftotext", "-f", str(n), "-l", str(n), str(pdf), "-")))
        found += _missing((page.extract_text() or "").splitlines(), seen, n, "outside the page")
    return found


def picture(pdf, languages="eng"):
    """For text behind a photo, and for a scan whose invisible text says something else than the scan."""
    found = []
    with tempfile.TemporaryDirectory() as folder:
        for n, file in enumerate(_pictures(pdf, folder), 1):
            seen = set(_words(_run("tesseract", str(file), "-", "-l", languages)))
            layer = _run("pdftotext", "-f", str(n), "-l", str(n), "-layout", str(pdf), "-")
            found += _missing(layer.splitlines(), seen, n, "not in the picture")
    return found


def hidden(pdf):
    """Everything that a reader would not see. A person decides what happens with it."""
    return ink(pdf) + edge(pdf) + (picture(pdf) if shutil.which("tesseract") else [])


if __name__ == "__main__":
    for item in hidden(sys.argv[1]):
        print(f"page {item['page']}, {item['why']}: {item['text']}")
