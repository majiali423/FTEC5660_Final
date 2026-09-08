"""FAISS RAG over the NovaTech corpus."""

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .data import NOVATECH_DOCUMENTS


def format_docs(docs) -> str:
    return "\n\n".join(
        f"[{d.metadata.get('title', '?')}]\n{d.page_content}" for d in docs
    )


def build_retriever(embedding, k: int = 2, chunk_size: int = 1000, chunk_overlap: int = 150):
    raw_docs = [
        Document(page_content=d["content"], metadata={"title": d["title"]})
        for d in NOVATECH_DOCUMENTS
    ]
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap
    )
    splits = splitter.split_documents(raw_docs)
    vectorstore = FAISS.from_documents(splits, embedding)
    return vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": k})
