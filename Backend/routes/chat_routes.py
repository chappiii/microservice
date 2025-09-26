from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import chromadb
import os


load_dotenv()

router = APIRouter()

# ---- Config ----
# CHROMA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "chroma"))
CHROMA_HOST = os.getenv("CHROMA_HOST", "localhost")
CHROMA_PORT = os.getenv("CHROMA_PORT", "8001")
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "books_collection")

PROMPT_TEMPLATE = """
Answer the question based only on the following context:

{context}

---

Answer the question based on the above context: {question}
"""

# ---- Request/Response Models ----
class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str
    chunks: list[str]


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        # Prepare DB + embeddings
        embedding_function = OpenAIEmbeddings()
        # db = Chroma(
        #     persist_directory=CHROMA_PATH,
        #     embedding_function=embedding_function
        # )
        client = chromadb.HttpClient(host=CHROMA_HOST, port=int(CHROMA_PORT))
        db = Chroma(
            client=client,
            collection_name=CHROMA_COLLECTION,
            embedding_function=embedding_function,
        )

        # Search vector DB
        results = db.similarity_search_with_relevance_scores(request.question, k=3)
        if len(results) == 0 or results[0][1] < 0.7:
            raise HTTPException(status_code=404, detail="No relevant results found.")

        # Build context from top results
        context_text = "\n\n---\n\n".join([doc.page_content for doc, _ in results])
        prompt_template = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
        prompt = prompt_template.format(context=context_text, question=request.question)

        # Call LLM
        model = ChatOpenAI()
        msg = model.invoke(prompt)
        response_text = msg.content

        # Collect sources
        sources = [doc.metadata.get("source", None) for doc, _ in results]
        chunks = [doc.page_content for doc, _ in results]

        return ChatResponse(answer=response_text, chunks=chunks)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
