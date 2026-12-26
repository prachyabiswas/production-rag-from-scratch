import os
import pathlib

import numpy as np
import pytest

FOLDER = os.getenv("EMBED_DIR", "")


@pytest.fixture(scope="module")
def embed():
    if not pathlib.Path(FOLDER, "model.onnx").exists():
        pytest.skip("run scripts/get_models.py and set EMBED_DIR")
    from legalrag.embed import Embedder
    return Embedder(FOLDER)


def test_every_vector_has_length_one(embed):
    assert np.allclose(np.linalg.norm(embed(["short", "a longer sentence about visas"]), axis=1), 1, atol=1e-5)


def test_near_means_similar(embed):
    question, about_work, about_paper = embed(["Can my wife take a job?", "A dependent spouse may apply for a work card.",
                                               "Translations need a certificate."])
    assert question @ about_work > question @ about_paper + 0.2


def test_opposite_sentences_look_almost_the_same(embed):
    """This test documents a limit. Chapter 4 says what follows from it."""
    may, may_not = embed(["The spouse may work while the renewal is pending.",
                          "The spouse may not work while the renewal is pending."])
    assert may @ may_not > 0.9
