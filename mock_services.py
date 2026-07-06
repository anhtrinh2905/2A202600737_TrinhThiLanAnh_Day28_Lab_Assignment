# mock_services.py
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict, Any
import multiprocessing
import time

# --- vLLM Mock Server (Port 8001) ---
vllm_app = FastAPI(title="Mock vLLM Server")

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    temperature: float = 1.0
    top_p: float = 1.0
    n: int = 1
    max_tokens: int = 1024

@vllm_app.post("/v1/chat/completions")
def chat_completions(request: ChatCompletionRequest):
    query_text = request.messages[-1].content if request.messages else ""
    print(f"[vLLM Mock] Received query: {query_text}")
    
    # Generate some mock context-aware response
    response_content = (
        "Platform engineering is the discipline of designing and building toolchains "
        "and workflows that enable self-service capabilities for software engineering organizations. "
        f"This is a mock reply to: '{query_text[:50]}...'"
    )
    
    return {
        "id": "chatcmpl-mock",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": request.model,
        "choices": [{
            "index": 0,
            "message": {
                "role": "assistant",
                "content": response_content
            },
            "finish_reason": "stop"
        }],
        "usage": {
            "prompt_tokens": 10,
            "completion_tokens": 20,
            "total_tokens": 30
        }
    }

@vllm_app.get("/health")
def vllm_health():
    return {"status": "ok"}

# --- Embedding Mock Server (Port 8002) ---
embed_app = FastAPI(title="Mock Embedding Server")

class EmbedRequest(BaseModel):
    texts: List[str]

@embed_app.post("/embed")
def embed(request: EmbedRequest):
    print(f"[Embed Mock] Embedding {len(request.texts)} texts")
    # Return a 384-dimensional vector for each text
    embeddings = []
    for idx, text in enumerate(request.texts):
        # Deterministic but pseudo-random float vector of size 384
        val = 0.1 + (idx * 0.05)
        vec = [val] * 384
        embeddings.append(vec)
    return {"embeddings": embeddings}

@embed_app.get("/health")
def embed_health():
    return {"status": "ok"}

def run_vllm():
    uvicorn.run(vllm_app, host="0.0.0.0", port=8001)

def run_embed():
    uvicorn.run(embed_app, host="0.0.0.0", port=8002)

if __name__ == "__main__":
    p1 = multiprocessing.Process(target=run_vllm)
    p2 = multiprocessing.Process(target=run_embed)
    p1.start()
    p2.start()
    print("Mock services starting up...")
    try:
        p1.join()
        p2.join()
    except KeyboardInterrupt:
        p1.terminate()
        p2.terminate()
        print("Mock services stopped.")
