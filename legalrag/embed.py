"""Embedding model and reranker. Two back ends, one interface."""
import os

import numpy as np

EMBED_NAME = "sentence-transformers/all-MiniLM-L6-v2"
RERANK_NAME = "cross-encoder/ms-marco-MiniLM-L6-v2"


class _Onnx:
    """Runs a local ONNX export: <dir>/model.onnx and <dir>/tokenizer.json."""
    def __init__(self, path, max_len):
        import onnxruntime as ort
        from tokenizers import Tokenizer
        self.net = ort.InferenceSession(f"{path}/model.onnx",
                                        providers=["CPUExecutionProvider"])
        self.tok = Tokenizer.from_file(f"{path}/tokenizer.json")
        self.tok.enable_padding(); self.tok.enable_truncation(max_len)

    def __call__(self, batch):
        enc = self.tok.encode_batch(batch)
        feed = {"input_ids": [e.ids for e in enc],
                "attention_mask": [e.attention_mask for e in enc],
                "token_type_ids": [e.type_ids for e in enc]}
        feed = {k: np.array(v, dtype=np.int64) for k, v in feed.items()}
        return self.net.run(None, feed)[0], feed["attention_mask"]


class Embedder:
    dim = 384

    def __init__(self, path=os.getenv("EMBED_DIR"), pool="mean", prefix=""):
        self.pool, self.prefix = pool, prefix     # both fixed by the model's authors
        self.onnx = _Onnx(path, 256) if path else None
        if not path:
            from sentence_transformers import SentenceTransformer
            self.st = SentenceTransformer(EMBED_NAME)

    def __call__(self, texts, batch=32):
        """Embed documents. Every vector has length 1."""
        if not self.onnx:
            return self.st.encode(list(texts), normalize_embeddings=True,
                                  batch_size=batch)
        out = []
        for i in range(0, len(texts), batch):
            hidden, mask = self.onnx(list(texts[i:i + batch]))
            v = hidden[:, 0] if self.pool == "cls" else (
                (hidden * mask[..., None]).sum(1) / mask.sum(1, keepdims=True))
            out.append(v / np.linalg.norm(v, axis=1, keepdims=True))
        return np.vstack(out).astype(np.float32)

    def query(self, text):
        """Embed a question. Some models need a prefix here, and only here."""
        return self([self.prefix + text])[0]


class Reranker:
    def __init__(self, path=os.getenv("RERANK_DIR")):
        self.onnx = _Onnx(path, 512) if path else None
        if not path:
            from sentence_transformers import CrossEncoder
            self.ce = CrossEncoder(RERANK_NAME)

    def scores(self, query, texts):
        pairs = [(query, t) for t in texts]
        if self.onnx:
            return self.onnx(pairs)[0].ravel()
        return np.asarray(self.ce.predict(pairs))
