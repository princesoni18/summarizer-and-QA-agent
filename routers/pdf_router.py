from fastapi import APIRouter, File, UploadFile, HTTPException
from controllers.pdf_controller import PDFController
from typing import Dict, Any

router = APIRouter(prefix="/api/v1", tags=["pdf-analysis"])

# Initialize controller
pdf_controller = PDFController()

@router.post("/analyze-pdf")
async def analyze_pdf(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Analyze PDF and generate comprehensive analysis including:
    - Summary
    - Conclusion
    - Future Scope
    - Percentage Analysis

    Returns analysis results in JSON format.
    """
    return await pdf_controller.analyze_pdf(file)

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "pdf-analysis"}