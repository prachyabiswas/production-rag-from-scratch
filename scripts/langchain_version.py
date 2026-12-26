"""The same parent-child idea with LangChain parts, on our own clause boundaries."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from langchain_classic.retrievers import MultiVectorRetriever
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.stores import InMemoryStore
from langchain_milvus import Milvus

from legalrag import chunk, parse
from legalrag.embed import Embedder


class LabEmbeddings(Embeddings):
    def __init__(self):
        self.model = Embedder()

    def embed_documents(self, texts):
        return self.model(texts).tolist()

    def embed_query(self, text):
        return self.model([text])[0].tolist()


clauses, _ = parse.parse_manual("data/manual_2026.pdf")
parents, children = chunk.build_law_chunks(clauses, 2026, 20260101, 99991231)

vectors = Milvus(LabEmbeddings(), collection_name="lc_laws", drop_old=True,
                 connection_args={"uri": "data/langchain.db"},
                 index_params={"index_type": "FLAT", "metric_type": "COSINE"})
retriever = MultiVectorRetriever(vectorstore=vectors, docstore=InMemoryStore(),
                                 id_key="parent_id", search_kwargs={"k": 1})


def whole(parent):
    text = "\n\n".join(f"Clause {c['number']} {c['title']}\n{c['text']}"
                       for c in parent["clauses"])
    return Document(text, metadata={"title": parent["title"]})


vectors.add_documents([
    Document(c["text"], metadata={"parent_id": c["parent_id"], "clause": c["clause"]})
    for c in children])
retriever.docstore.mset([(pid, whole(p)) for pid, p in parents.items()])

if __name__ == "__main__":
    for q in ("Can the wife of a W-1 holder start her own business?",
              "Do I need to wait for the transfer approval before my first day at the new firm?"):
        child = vectors.similarity_search(q, k=1)[0]
        parent = retriever.invoke(q)[0]
        print(f"{q}\n  child found : clause {child.metadata['clause']}\n  parent read : "
              f"{parent.metadata['title']} ({len(parent.page_content.split())} words)")
