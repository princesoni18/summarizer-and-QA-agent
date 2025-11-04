from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from agent import DocumentAgent
from config import Config
from utils.logger import app_logger, log_function_call, log_exception
import os
import shutil
from typing import Optional
import uvicorn

# Validate environment variables
app_logger.info("Starting Document Q&A Agent API...")
missing_keys = Config.validate_required_keys()
if missing_keys:
    app_logger.critical(f"Missing required environment variables: {', '.join(missing_keys)}")
    raise ValueError(f"Missing required environment variables: {', '.join(missing_keys)}")

app_logger.info("Environment variables validated successfully")

app = FastAPI(
    title="Document Q&A Agent API",
    description="Advanced AI-powered document analysis and Q&A using LangChain Agents, Google Gemini, and Pinecone",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agent
app_logger.info("Initializing DocumentAgent...")
try:
    document_agent = DocumentAgent()
    app_logger.info("DocumentAgent initialized successfully")
except Exception as e:
    app_logger.error(f"Failed to initialize DocumentAgent: {str(e)}")
    raise

# Request models
class QuestionRequest(BaseModel):
    doc_id: str
    question: str

# Create temp directory
os.makedirs(Config.UPLOAD_DIR, exist_ok=True)
app_logger.info(f"Upload directory created/verified: {Config.UPLOAD_DIR}")

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process a PDF or DOCX document
    Returns: doc_id, summary, conclusion, future_scope
    """
    app_logger.info(f"Upload request received for file: {file.filename}")
    try:
        # Validate file type
        app_logger.info(f"Validating file type for: {file.filename}")
        if not any(file.filename.lower().endswith(ext) for ext in Config.ALLOWED_FILE_TYPES):
            app_logger.warning(f"Invalid file type: {file.filename}")
            raise HTTPException(
                status_code=400, 
                detail=f"Only {', '.join(Config.ALLOWED_FILE_TYPES)} files are supported"
            )
        
        # Check file size
        app_logger.info("Reading and validating file size...")
        content = await file.read()
        file_size_mb = len(content) / (1024 * 1024)
        app_logger.info(f"File size: {file_size_mb:.2f} MB")
        if len(content) > Config.MAX_FILE_SIZE:
            app_logger.warning(f"File too large: {file_size_mb:.2f} MB")
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds maximum limit of {Config.MAX_FILE_SIZE} bytes"
            )
        
        # Save uploaded file
        file_path = os.path.join(Config.UPLOAD_DIR, file.filename)
        app_logger.info(f"Saving file to: {file_path}")
        with open(file_path, "wb") as buffer:
            buffer.write(content)
        app_logger.info("File saved successfully")
        
        # Process document
        app_logger.info("Starting document processing...")
        result = document_agent.process_document(file_path)
        
        # Clean up temp file
        os.remove(file_path)
        
        if result["status"] == "error":
            raise HTTPException(status_code=500, detail=result["error"])
        
        return JSONResponse(content=result)
        
    except Exception as e:
        # Clean up temp file if it exists
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ask")
async def ask_question(request: QuestionRequest):
    """
    Ask a question about a processed document using agent with tools
    Requires: doc_id (from upload), question
    Returns: answer from agent
    """
    app_logger.info(f"Question received for doc_id: {request.doc_id}")
    app_logger.info(f"Question: {request.question}")
    
    try:
        app_logger.info("Calling DocumentAgent.answer_question...")
        result = document_agent.answer_question(request.doc_id, request.question)
        
        app_logger.info(f"Agent response status: {result.get('status', 'unknown')}")
        
        if result["status"] == "error":
            app_logger.error(f"Agent returned error: {result['error']}")
            raise HTTPException(status_code=500, detail=result["error"])
        
        app_logger.info("Question answered successfully")
        return JSONResponse(content=result)
        
    except Exception as e:
        app_logger.exception(f"Exception in ask_question endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy", 
        "service": "Document Q&A Agent",
        "version": "2.0.0",
        "features": {
            "document_types": Config.ALLOWED_FILE_TYPES,
            "max_file_size_mb": Config.MAX_FILE_SIZE / (1024 * 1024),
            "ai_model": Config.MODEL_NAME,
            "embedding_model": Config.EMBEDDING_MODEL
        }
    }

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Document Q&A Agent API",
        "version": "2.0.0",
        "endpoints": {
            "upload": "/upload - Upload PDF/DOCX document for processing",
            "ask": "/ask - Ask questions about processed documents",
            "health": "/health - Health check and system info"
        },
        "workflow": {
            "1": "Upload document via /upload endpoint",
            "2": "Get doc_id and summary from response", 
            "3": "Ask questions via /ask endpoint using doc_id",
            "4": "Agent uses tools to answer from document content"
        }
    }

# Include legacy router for backward compatibility
from routers.pdf_router import router as pdf_router
app.include_router(pdf_router)

