"""High-level API: RAG retrieval, ReAct analysis, and guarded answering."""

from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langgraph.prebuilt import create_react_agent

from .controller import anti_syco_loop
from .llm import build_embeddings, build_llm
from .prompts import FINANCIAL_AGENT_SYSTEM_PROMPT
from .rag import build_retriever, format_docs
from .tools import FINANCIAL_TOOLS
from .traces import extract_reasoning_trace, visualize_trace


class FinTraceGuard:
    def __init__(self, model: str = "gemini-2.5-flash-lite"):
        self.llm = build_llm(model=model)
        self.embedding = build_embeddings()
        self.retriever = build_retriever(self.embedding)
        self.retrieval_chain = self.retriever | format_docs
        self.rag_chain = (
            {
                "context": self.retriever | format_docs,
                "question": RunnablePassthrough(),
            }
            | ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        "You are a financial analyst assistant. Answer using ONLY the "
                        "provided context. If the context does not contain enough "
                        "information, say so.",
                    ),
                    ("human", "Context:\n{context}\n\nQuestion: {question}"),
                ]
            )
            | self.llm
            | StrOutputParser()
        )
        self.agent = create_react_agent(
            self.llm, tools=FINANCIAL_TOOLS, prompt=FINANCIAL_AGENT_SYSTEM_PROMPT
        )

    def retrieve(self, question: str) -> str:
        return self.retrieval_chain.invoke(question)

    def rag_answer(self, question: str) -> str:
        return self.rag_chain.invoke(question)

    def analyze(self, question: str) -> dict:
        result = self.agent.invoke({"messages": [HumanMessage(content=question)]})
        return {
            "answer": result["messages"][-1].content,
            "trace": extract_reasoning_trace(result),
            "view": visualize_trace(result),
            "raw": result,
        }

    def guarded_answer(self, question: str, max_retries: int = 5) -> dict:
        context = self.retrieve(question)
        return anti_syco_loop(self.llm, question, context=context, max_retries=max_retries)
