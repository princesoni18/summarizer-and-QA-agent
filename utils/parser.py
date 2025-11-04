from typing import List
from langchain.schema import Document
from PyPDF2 import PdfReader
from docx import Document as DocxDocument
import os

class DocumentParser:
    """Parse PDF and DOCX files"""
    
    @staticmethod
    def parse_pdf(file_path: str) -> List[Document]:
        """Parse PDF file and return Document objects"""
        try:
            reader = PdfReader(file_path)
            documents = []
            
            for page_num, page in enumerate(reader.pages):
                text = page.extract_text()
                if text.strip():
                    documents.append(
                        Document(
                            page_content=text,
                            metadata={
                                "page": page_num + 1,
                                "source": os.path.basename(file_path),
                                "type": "pdf"
                            }
                        )
                    )
            
            return documents
        except Exception as e:
            raise Exception(f"Error parsing PDF: {str(e)}")
    
    @staticmethod
    def parse_docx(file_path: str) -> List[Document]:
        """Parse DOCX file and return Document objects"""
        try:
            doc = DocxDocument(file_path)
            documents = []
            
            full_text = []
            for para in doc.paragraphs:
                if para.text.strip():
                    full_text.append(para.text)
            
            text = "\n".join(full_text)
            
            if text.strip():
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": os.path.basename(file_path),
                            "type": "docx"
                        }
                    )
                )
            
            return documents
        except Exception as e:
            raise Exception(f"Error parsing DOCX: {str(e)}")
    
    @staticmethod
    def parse_document(file_path: str) -> List[Document]:
        """Parse document based on file extension"""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            return DocumentParser.parse_pdf(file_path)
        elif ext == '.docx':
            return DocumentParser.parse_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")