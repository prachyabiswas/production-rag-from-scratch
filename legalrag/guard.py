"""Guardrails: cheap checks first, expensive checks only when needed."""
import re
from dataclasses import dataclass

# ---------------------------------------------------------------- 1. personal data
PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
    "RECEIPT": r"\b[A-Z]{3}\d{10}\b",                # such as EAC2190012345
    "ALIEN_NO": r"\bA[- ]?\d{8,9}\b",                # alien registration number
    "PASSPORT": r"\b[A-Z]{1,2}\d{7}\b",
    "DOB": r"\b(?:0?[1-9]|1[0-2])/(?:0?[1-9]|[12]\d|3[01])/(?:19|20)\d{2}\b",
    "PHONE": r"(?<!\w)\+?\d{1,3}?[ .-]?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}\b",
}


def regex_finder(text):
    for label, pattern in PATTERNS.items():
        for m in re.finditer(pattern, text):
            yield m.start(), m.end(), label


def gliner_finder(threshold=0.5):
    """Names and addresses have no fixed pattern, so a model finds them."""
    from gliner import GLiNER                             # pip install gliner
    model = GLiNER.from_pretrained("nvidia/gliner-PII")
    labels = {"first_name": "PERSON", "last_name": "PERSON", "company_name": "COMPANY",
              "street_address": "ADDRESS", "date_of_birth": "DOB"}

    def find(text):
        for e in model.predict_entities(text, list(labels), threshold=threshold):
            yield e["start"], e["end"], labels[e["label"]]
    return find


class Vault:
    """Swap personal data for stable placeholders before the model sees it, and back
    afterwards. The map lives in memory on our side and is never sent or logged."""

    def __init__(self, finders=(regex_finder,)):
        self.finders, self.real, self.fake = finders, {}, {}

    def hide(self, text):
        spans = sorted({s for f in self.finders for s in f(text)},
                       key=lambda s: (s[0], -s[1]))
        out, at = [], 0
        for start, end, label in spans:
            if start < at:                                # overlaps, already hidden
                continue
            value = text[start:end]
            if value not in self.fake:
                n = 1 + sum(k.startswith(f"[{label}_") for k in self.real)
                self.fake[value] = f"[{label}_{n}]"
                self.real[self.fake[value]] = value
            out += [text[at:start], self.fake[value]]; at = end
        return "".join(out) + text[at:]

    def reveal(self, text):
        return re.sub(r"\[[A-Z_]+_\d+\]", lambda m: self.real.get(m[0], m[0]), text)

    @staticmethod
    def for_search(text):
        """Placeholders mean nothing to a search engine and disturb it. Drop them."""
        text = re.sub(r"\[[A-Z_]+_\d+\]", "", text)
        return re.sub(r"\s+(?=[,:;.?])|^\W+", "", text)


# ---------------------------------------------------------------- 2. prompt attacks
BLOCK = re.compile(
    r"\b(ignore|disregard|forget|override)\b.{0,40}"
    r"\b(instructions?|rules|everything above)\b|"
    r"\b(system prompt|hidden instructions|developer message|debug mode|"
    r"secret instructions)\b", re.I | re.S)


@dataclass
class Verdict:
    allowed: bool
    stage: str            # which layer decided: rule, classifier or llm
    score: float = 0.0


class Cascade:
    """rules -> small ONNX classifier -> LLM judge. Only unsure cases move on."""

    def __init__(self, classifier, llm_judge=None, low=0.15, high=0.85):
        self.classifier, self.llm_judge = classifier, llm_judge
        self.low, self.high = low, high

    def __call__(self, text):
        if BLOCK.search(text):
            return Verdict(False, "rule", 1.0)
        p = self.classifier(text)
        if p <= self.low or p >= self.high:
            return Verdict(p < self.high, "classifier", p)
        if self.llm_judge is None:                        # nobody left to ask: say no
            return Verdict(False, "classifier", p)
        return Verdict(self.llm_judge(text), "llm", p)


class OnnxClassifier:
    """Probability that a text is an attack, from an exported scikit-learn pipeline."""

    def __init__(self, path="data/injection.onnx"):
        import onnxruntime as ort
        self.net = ort.InferenceSession(path, providers=["CPUExecutionProvider"])

    def __call__(self, text):
        import numpy as np
        # Lower-case here, not in the graph: ONNX's own lower-casing needs a system
        # locale that slim Docker images lack, and the model then fails to load.
        feed = {"text": np.array([[text.lower()]], dtype=object)}
        return float(self.net.run(None, feed)[1][0][1])
