# 🧠 Retrieval-Augmented Generation (RAG) — *Alice in Wonderland*

A **Retrieval-Augmented Generation (RAG)** system that answers user questions based on *Alice in Wonderland*, built using **React**, **FastAPI**, **LangChain**, **ChromaDB**, and **OpenAI APIs**, deployed as **microservices on Kubernetes**.

---

## 🚀 Overview

This project demonstrates how **semantic retrieval** and **LLM-based generation** can be combined to deliver grounded and explainable answers.

1. The **React frontend** collects user questions.  
2. The **FastAPI backend** retrieves the top-3 relevant chunks from ChromaDB using **LangChain**.  
3. The backend augments the user query with these chunks and prompts the **OpenAI GPT model**.  
4. The system returns a contextual, book-based answer along with the supporting text.

---

## 🧩 Tech Stack

- **Frontend:** React, Vite, TypeScript  
- **Backend:** FastAPI, Python, LangChain  
- **Vector Store:** ChromaDB  
- **LLM API:** OpenAI (`text-embedding-ada-002`, `gpt-3.5-turbo`)  
- **Containerization:** Docker  
- **Orchestration:** Kubernetes (Deployments, StatefulSets, PVCs)

---

## ⚙️ Key Features

- 🔍 **Semantic Retrieval:** OpenAI embeddings + ChromaDB similarity search  
- 🧠 **Grounded Generation:** Context-based answers using RAG pipeline  
- ☁️ **Microservice Architecture:** Independent, scalable services  

---

## 🎥 Demo

Here’s the app in action 👇

![Demo GIF](./demogif/demo.gif)
