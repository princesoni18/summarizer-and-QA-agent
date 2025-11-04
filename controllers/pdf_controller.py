import logging
import time
from typing import Dict, Any
from fastapi import UploadFile, HTTPException
from utils.pdf_processor import PDFProcessor
from models.pdf_models import PDFAnalysisResponse, PDFAnalysisStorage
import os
from datetime import datetime

logger = logging.getLogger(__name__)

class PDFController:
    """Controller for PDF analysis operations"""

    def __init__(self):
        # Get API key from environment
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable is required")

        self.pdf_processor = PDFProcessor(api_key)
        self.logger = logging.getLogger(__name__)

    async def analyze_pdf(self, file: UploadFile) -> Dict[str, Any]:
        """
        Analyze uploaded PDF file

        Args:
            file: Uploaded PDF file

        Returns:
            Analysis results in JSON format
        """
        try:
            # Validate file type
            if not file.filename.lower().endswith('.pdf'):
                raise HTTPException(
                    status_code=400,
                    detail="Only PDF files are supported"
                )

            # Read file content
            start_time = time.time()
            content = await file.read()
            file_size = len(content)

            self.logger.info(f"Processing PDF: {file.filename}, Size: {file_size} bytes")

            # Process PDF and get analysis
            analysis_result = self.pdf_processor.analyze_pdf(content)
            processing_time = time.time() - start_time

            # Create response
            response = PDFAnalysisResponse(
                id=analysis_result["id"],
                file_name=file.filename,
                summary=analysis_result["analysis"]["summary"],
                conclusion=analysis_result["analysis"]["conclusion"],
                future_scope=analysis_result["analysis"]["future_scope"],
                percentage_analysis=analysis_result["analysis"]["percentage_analysis"],
                created_at=datetime.utcnow(),
                processing_time_seconds=round(processing_time, 2)
            )

            # Create storage model (for potential database storage)
            storage_model = PDFAnalysisStorage(
                id=response.id,
                file_name=response.file_name,
                original_file_size=file_size,
                extracted_text_length=analysis_result["extracted_text_length"],
                summary=response.summary,
                conclusion=response.conclusion,
                future_scope=response.future_scope,
                percentage_analysis=response.percentage_analysis,
                created_at=response.created_at,
                updated_at=datetime.utcnow()
            )

            self.logger.info(f"Analysis completed for {file.filename} in {processing_time:.2f}s")

            # Return response as dict
            return response.dict()

        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error analyzing PDF: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to analyze PDF: {str(e)}"
            )