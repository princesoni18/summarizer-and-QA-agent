from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class PDFAnalysisRequest(BaseModel):
    """Request schema for PDF analysis"""
    file_name: str
    content_type: str = "application/pdf"

class PDFAnalysisResponse(BaseModel):
    """Response schema for PDF analysis"""
    id: str
    file_name: str
    summary: str
    conclusion: str
    future_scope: str
    percentage_analysis: Dict[str, Any]  # Flexible structure for percentage breakdowns
    created_at: datetime
    processing_time_seconds: float

class PDFAnalysisStorage(BaseModel):
    """Storage model for PDF analysis results"""
    id: str
    file_name: str
    original_file_size: int
    extracted_text_length: int
    summary: str
    conclusion: str
    future_scope: str
    percentage_analysis: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    status: str = "completed"  # completed, failed, processing
    error_message: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }