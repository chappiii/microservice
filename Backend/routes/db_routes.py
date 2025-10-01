from fastapi import APIRouter, HTTPException
from langchain_community.document_loaders import DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
import chromadb
import os

router = APIRouter()

# Config
DATA_PATH = "data/books"
CHROMA_HOST = os.getenv("CHROMA_HOST", "localhost")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8000"))
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "books_collection")

@router.post("/populate-db")
async def populate_database():
    """Populate the ChromaDB with documents from the data directory"""
    try:
        # Load documents
        loader = DirectoryLoader(DATA_PATH, glob="*.md")
        documents = loader.load()
        print(f"Loaded {len(documents)} documents.")
        
        if not documents:
            raise HTTPException(status_code=404, detail="No documents found in data directory")
        
        # Split text
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=300,
            chunk_overlap=100,
            length_function=len,
            add_start_index=True,
        )
        chunks = text_splitter.split_documents(documents)
        print(f"Split {len(documents)} documents into {len(chunks)} chunks.")
        
        # Connect to Chroma server
        client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
        
        # Create or get the collection
        try:
            collection = client.get_collection(CHROMA_COLLECTION)
            print(f"Using existing collection '{CHROMA_COLLECTION}'.")
        except:
            collection = client.create_collection(CHROMA_COLLECTION)
            print(f"Created new collection '{CHROMA_COLLECTION}'.")
        
        # Save to Chroma
        db = Chroma(
            client=client,
            collection_name=CHROMA_COLLECTION,
            embedding_function=OpenAIEmbeddings(),
        )
        
        db.add_documents(chunks)
        print(f"Saved {len(chunks)} chunks to Chroma server collection '{CHROMA_COLLECTION}'.")
        
        return {
            "message": "Database populated successfully",
            "documents_loaded": len(documents),
            "chunks_created": len(chunks),
            "collection": CHROMA_COLLECTION
        }
        
    except Exception as e:
        print(f"Error populating database: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error populating database: {str(e)}")

@router.get("/db-status")
async def get_db_status():
    """Check the status of the ChromaDB"""
    try:
        client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
        
        # Try to get the collection
        try:
            collection = client.get_collection(CHROMA_COLLECTION)
            count = collection.count()
            return {
                "status": "connected",
                "collection": CHROMA_COLLECTION,
                "document_count": count,
                "chroma_host": CHROMA_HOST,
                "chroma_port": CHROMA_PORT
            }
        except Exception as collection_error:
            return {
                "status": "connected_no_collection",
                "message": f"Connected to ChromaDB but collection '{CHROMA_COLLECTION}' not found",
                "chroma_host": CHROMA_HOST,
                "chroma_port": CHROMA_PORT,
                "error": str(collection_error)
            }
            
    except Exception as e:
        return {
            "status": "error",
            "message": f"Cannot connect to ChromaDB: {str(e)}",
            "chroma_host": CHROMA_HOST,
            "chroma_port": CHROMA_PORT
        }