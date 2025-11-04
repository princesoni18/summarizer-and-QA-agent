from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.pdf_router import router as pdf_router
import uvicorn

app = FastAPI(
    title="PDF Analysis API",
    description="AI-powered PDF analysis using LangChain and Gemini",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(pdf_router)

@app.get("/")
async def root():
    return {
        "message": "PDF Analysis API",
        "endpoints": {
            "analyze": "/api/v1/analyze-pdf",
            "health": "/api/v1/health"
        }
    }

# if __name__ == "__main__":
#     uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)