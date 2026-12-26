"""What does a bad scan do to the parser? Print the manual, spoil the pages like an old scanner,
read them back with OCR, and count what is left. Results go to results/scans.json.

Needs two programs: pdftoppm (package poppler-utils) and tesseract (package tesseract-ocr)."""
import json
import pathlib
import statistics
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from legalrag import corpus, parse
from legalrag.quality import readable_share

LEVELS = [("good scan, 200 dpi", 200, 0.0, 0), ("office scan, 100 dpi", 100, 0.6, 25),
          ("fax, 72 dpi", 72, 0.6, 30), ("bad fax, 60 dpi", 60, 0.5, 35)]


def scan(pdf, dpi, blur, noise, folder):
    """One picture per page: blurred, speckled, then enlarged for the OCR program."""
    subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", "-png", str(pdf), f"{folder}/p"], check=True)
    rng = np.random.default_rng(4)
    for file in sorted(pathlib.Path(folder).glob("p-*.png")):
        page = Image.open(file).convert("L").filter(ImageFilter.GaussianBlur(blur))
        dots = np.asarray(page, float) + rng.normal(0, noise, (page.height, page.width))
        page = Image.fromarray(np.clip(dots, 0, 255).astype("uint8"))
        yield page if dpi >= 200 else page.resize((page.width * 3, page.height * 3), Image.BICUBIC)


def read(page, folder):
    page.save(f"{folder}/now.png")
    text = subprocess.run(["tesseract", f"{folder}/now.png", "-", "-l", "eng", "--psm", "6"],
                          capture_output=True, text=True, check=True).stdout
    return [" ".join(line.split()) for line in text.splitlines() if line.strip()]


def grade(name, pages, truth):
    clauses, orphans = parse.parse_pages(pages)
    found = {c.number: c.text for c in clauses}
    return {"source": name, "readable_median": statistics.median(readable_share(" ".join(p)) for p in pages),
            "readable_worst": min(readable_share(" ".join(p)) for p in pages),
            "clauses_found": len(set(found) & set(truth)),
            "text_exact": sum(found.get(n) == t for n, t in truth.items()),
            "validator_messages": len(parse.validate(clauses, orphans))}


def main():
    truth = {c["clause"]: c["text"] for c in corpus.clauses(2026)}
    with tempfile.TemporaryDirectory() as folder:
        pdf = pathlib.Path(folder) / "manual.pdf"
        corpus.write_manual_pdf(2026, pdf)
        rows = [grade("text layer of the PDF", parse.page_lines(pdf), truth)]
        for name, dpi, blur, noise in LEVELS:
            for old in pathlib.Path(folder).glob("p-*.png"):
                old.unlink()
            pages = [read(p, folder) for p in scan(pdf, dpi, blur, noise, folder)]
            rows.append(grade(name, pages, truth))
            rows[-1]["sample"] = " ".join(" ".join(pages[1]).split()[40:62])
    for r in rows:
        print(json.dumps(r))
    pathlib.Path("results").mkdir(exist_ok=True)
    pathlib.Path("results/scans.json").write_text(json.dumps({"clauses": len(truth), "rows": rows}, indent=1))


if __name__ == "__main__":
    main()
