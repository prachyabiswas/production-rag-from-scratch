"""Download the three small models as ONNX files into models/. Needs: pip install huggingface_hub

The first twelve digits of each file's SHA-256 are compared with the files behind the numbers
in the chapters. A different file is not an error, but then your numbers may differ a little.
"""
import hashlib
import pathlib
import shutil

MODELS = {   # folder: repository, file, checksum of the file behind the chapters
    "minilm": ("Xenova/all-MiniLM-L6-v2", "onnx/model.onnx", "759c3cd2b7fe"),
    "reranker": ("Xenova/ms-marco-MiniLM-L-6-v2", "onnx/model.onnx", "c623d0bcb99f"),
    # only for the experiments "bakeoff" and "upgrade"; the chapters used another 8-bit export
    "bge": ("Xenova/bge-small-en-v1.5", "onnx/model_quantized.onnx", "bf490cda80c5"),
}


def main(root="models"):
    from huggingface_hub import hf_hub_download
    for folder, (repo, name, expected) in MODELS.items():
        out = pathlib.Path(root) / folder
        out.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(hf_hub_download(repo, name), out / "model.onnx")
        shutil.copyfile(hf_hub_download(repo, "tokenizer.json"), out / "tokenizer.json")
        digest = hashlib.sha256((out / "model.onnx").read_bytes()).hexdigest()[:12]
        same = "same file as in the chapters" if digest == expected else "another version of the file"
        print(f"{folder:9s} {digest}  {same}")


if __name__ == "__main__":
    main()
