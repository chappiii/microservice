from langchain_community.document_loaders import DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
import chromadb
import openai
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()
openai.api_key = os.environ["OPENAI_API_KEY"]

# ---- Config ----
DATA_PATH = "data/books"
CHROMA_HOST = os.getenv("CHROMA_HOST", "localhost")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8000"))
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "books_collection")


def main():
    generate_data_store()


def generate_data_store():
    documents = load_documents()
    chunks = split_text(documents)
    save_to_chroma(chunks)


def load_documents():
    loader = DirectoryLoader(DATA_PATH, glob="*.md")
    documents = loader.load()
    print(f"Loaded {len(documents)} documents.")
    return documents


def split_text(documents: list[Document]):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=300,
        chunk_overlap=100,
        length_function=len,
        add_start_index=True,
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Split {len(documents)} documents into {len(chunks)} chunks.")
    return chunks


def save_to_chroma(chunks: list[Document]):
    # Connect to Chroma server
    client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)

    # NOTE: The collection must already exist in the server!
    db = Chroma(
        client=client,
        collection_name=CHROMA_COLLECTION,
        embedding_function=OpenAIEmbeddings(),
    )

    db.add_documents(chunks)
    print(f"Saved {len(chunks)} chunks to Chroma server collection '{CHROMA_COLLECTION}'.")


if __name__ == "__main__":
    main()
