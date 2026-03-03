from fastapi import FastAPI
from fastapi.responses import JSONResponse
from .rag import get_answer_and_docs
from .qdrant import upload_website_to_collection
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="RAG api",
    description="A simple RAG api",
    version="0.0.1"
)

origins = [
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    message: str

class URLRequest(BaseModel):
    url: str

@app.post("/chat", description="Chat with the RAG API through this endpoint")
def chat(message: Message):
    response = get_answer_and_docs(message.message)
    response_content = {
        "question": message.message,
        "answer": response["answer"],
        "documents": [doc.dict() for doc in response["context"]]
    }
    return JSONResponse(content=response_content, status_code=200)

@app.post("/indexing", description="Index a website through this endpoint")
def indexing(request: URLRequest):
    try:
        response = upload_website_to_collection(request.url)
        return JSONResponse(content={"response": response}, status_code=200)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=400)
    

