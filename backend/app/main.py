from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.pdf_routes import router


app = FastAPI(
    title="Multi PDF RAG Question Answering System"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(
    router,
    prefix="/api",
    tags=["PDF RAG"]
)


@app.get("/")
def home():
    return {
        "message": "PDF RAG API is running"
    }