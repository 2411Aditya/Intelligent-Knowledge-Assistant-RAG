# 🤖 Intelligent Knowledge Assistant (IKA) Pro

A production-grade **Retrieval-Augmented Generation (RAG)** system powered by **Google Gemini**, **FastAPI**, and **Pinecone**. IKA features high-relevance hybrid search, automated hallucination detection, and a premium React interface.

---

## 🚀 Key Features

### 🛡️ Quality & Governance
- **Self-Correction Guardrails**: Every answer undergoes a secondary LLM verification pass to ensure it is strictly grounded in the retrieved context.
- **Hallucination Detection**: Automated checks to flag and prevent speculative or ungrounded responses.
- **Evaluation with RAGAS**: Integrated RAGAS framework to measure "Faithfulness" and "Answer Relevance" for every query.

### ⚡ Performance & Relevance
- **Hybrid Search Strategy**: Combines **Semantic Search** (Google Gemini Embeddings) with **Keyword Search** (BM25) to ensure high-precision retrieval.
- **Deep Metadata Filtering**: Tracks and displays source pages for every answer part, ensuring full auditability.

### 🔒 Secure-by-Design
- **Isolated Data Handling**: Document processing is handled in memory/secure temporary storage.
- **Environment Driven**: All sensitive credentials (API keys, DB URIs) are managed via encrypted `.env` files.

---

## 📂 Project Structure
- `/app`: FastAPI backend logic, Gemini-powered RAG engine, and API endpoints.
- `/ui`: React + Vite frontend for a premium user experience.
- `/evals`: RAGAS evaluation scripts and benchmarking logic.
- `/docs`: Project documentation and architecture diagrams.

---

## 🛠️ Setup Instructions

### 1️⃣ Backend Setup
1. `cd app`
2. `python -m venv venv`
3. `.\venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Mac/Linux)
4. `pip install -r requirements.txt`
5. Create a `.env` file with:
   ```env
   GOOGLE_API_KEY=your_gemini_key
   PINECONE_API_KEY=your_pinecone_key
   PINECONE_INDEX_NAME=intelligent-knowledge-assistant
   ```
6. `uvicorn main:app --reload`

### 2️⃣ Frontend Setup
1. `cd ui`
2. `npm install`
3. `npm run dev`

---

## 🛡️ License
Proprietary - Global Tech Leader Engineering Standard.
