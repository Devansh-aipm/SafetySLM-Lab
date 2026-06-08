from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from memory_store import MemoryStore
from model import SafeSLMEngine


BASE_DIR = Path(__file__).resolve().parent
CHECKPOINT_PATH = BASE_DIR / "safeslm_v2_42m_best.pt"
TOKENIZER_PATH = BASE_DIR / "safeslm_v2_final_bpe_tokenizer_16k.json"
MEMORY_DIR = BASE_DIR.parent / "memory"

app = FastAPI(title="SafeSLM v2 Local API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = SafeSLMEngine(CHECKPOINT_PATH, TOKENIZER_PATH)
memory = MemoryStore(MEMORY_DIR)


class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4000)
    max_new_tokens: int = Field(160, ge=20, le=400)
    temperature: float = Field(0.45, ge=0.1, le=1.2)
    top_k: int = Field(30, ge=1, le=200)


class MemoryAddRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    source: str = Field("User memory", max_length=200)
    text: str = Field(..., min_length=20, max_length=250000)


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/model-info")
def model_info():
    return engine.info()


@app.post("/chat")
def chat(request: ChatRequest):
    response = engine.chat(
        prompt=request.prompt,
        max_new_tokens=request.max_new_tokens,
        temperature=request.temperature,
        top_k=request.top_k,
    )
    return {"response": response}


@app.get("/memory/docs")
def memory_docs():
    return {"docs": memory.list_docs()}


@app.post("/memory/add-text")
def memory_add_text(request: MemoryAddRequest):
    doc = memory.add_text(title=request.title, source=request.source, text=request.text)
    return {"doc": doc}


@app.get("/memory/search")
def memory_search(q: str, limit: int = 5):
    results = memory.search(q, limit=max(1, min(limit, 10)))
    answer = memory.build_answer(q, results)
    return {"query": q, "results": results, **answer}
