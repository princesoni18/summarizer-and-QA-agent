import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
    PINECONE_ENVIRONMENT = os.getenv("PINECONE_ENVIRONMENT", "us-east-1-aws")
    PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "document-embeddings")
    
    # Chunking parameters
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))
    
    # Summary parameters
    SUMMARY_LENGTH = os.getenv("SUMMARY_LENGTH", "200-250 words")
    CONCLUSION_LENGTH = os.getenv("CONCLUSION_LENGTH", "50-70 words")
    
    # Model settings
    MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.0-flash-exp")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "models/text-embedding-004")
    
    # Agent settings
    MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "5"))
    AGENT_TEMPERATURE = float(os.getenv("AGENT_TEMPERATURE", "0.2"))
    
    # File upload settings
    MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", "50000000"))  # 50MB
    ALLOWED_FILE_TYPES = [".pdf", ".docx"]
    
    # Temp directory for file uploads
    UPLOAD_DIR = os.getenv("UPLOAD_DIR", "temp_uploads")
    
    @classmethod
    def validate_required_keys(cls):
        """Validate that all required environment variables are set"""
        required_keys = ["GOOGLE_API_KEY", "PINECONE_API_KEY"]
        missing_keys = []
        
        for key in required_keys:
            if not getattr(cls, key):
                missing_keys.append(key)
        
        return missing_keys