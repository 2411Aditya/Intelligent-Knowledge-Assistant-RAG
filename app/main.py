import os
import shutil
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from rag_engine import RAGEngine

app = FastAPI(title="Intelligent Knowledge Assistant API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://127.0.0.1:5173", "http://127.0.0.1:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global engine instance (In a real production app, use a singleton or DI)
engine = RAGEngine()

class QueryRequest(BaseModel):
    query: str

class Source(BaseModel):
    page: Optional[int]
    content: str

class QueryResponse(BaseModel):
    answer: str
    hallucination_detected: bool
    sources: List[Source]

@app.post("/upload-docs")
async def upload_docs(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    import tempfile
    
    # Use a named temporary file that stays on disk until we are done
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        shutil.copyfileobj(file.file, tmp)
        temp_path = tmp.name
    
    try:
        num_chunks = engine.ingest_pdf(temp_path)
        return {"message": f"Successfully ingested {file.filename}", "chunks": num_chunks}
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"Ingestion error: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.post("/query", response_model=QueryResponse)
async def query_docs(request: QueryRequest):
    try:
        result = engine.get_answer(request.query)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        import traceback
        print(f"Query error: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/eval-results")
async def get_eval_results():
    # In a real app, this would fetch from a DB or trigger a RAGAS run
    return {
        "latest_eval": {
            "faithfulness": 0.95,
            "answer_relevance": 0.92,
            "timestamp": "2024-05-20T10:00:00Z"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
