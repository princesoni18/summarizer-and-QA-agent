from typing import List
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain.schema import Document
from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from utils.logger import setup_logger
from config import Config

class EmbeddingManager:
    """Manage document embeddings and Pinecone storage"""
    
    def __init__(self):
        self.logger = setup_logger("EmbeddingManager")
        self.logger.info("🚀 Initializing EmbeddingManager...")
        
        try:
            self.logger.info(f"🧠 Creating embeddings with model: {Config.EMBEDDING_MODEL}")
            self.embeddings = GoogleGenerativeAIEmbeddings(
                model=Config.EMBEDDING_MODEL,
                google_api_key=Config.GOOGLE_API_KEY
            )
            
            self.logger.info("🌲 Connecting to Pinecone...")
            self.pc = Pinecone(api_key=Config.PINECONE_API_KEY)
            
            self.logger.info("📋 Initializing Pinecone index...")
            self._init_index()
            
            self.logger.info("✅ EmbeddingManager initialized successfully")
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize EmbeddingManager: {str(e)}")
            raise
    
    def _init_index(self):
        """Initialize Pinecone index"""
        index_name = Config.PINECONE_INDEX_NAME
        self.logger.info(f"🔍 Checking if index '{index_name}' exists...")
        
        try:
            # Check if index exists
            existing_indexes = self.pc.list_indexes().names()
            self.logger.info(f"📋 Found existing indexes: {existing_indexes}")
            
            if index_name not in existing_indexes:
                self.logger.info(f"🆕 Creating new index '{index_name}'...")
                self.pc.create_index(
                    name=index_name,
                    dimension=768,  # Google embedding dimension
                    metric='cosine',
                    spec=ServerlessSpec(
                        cloud='aws',
                        region=Config.PINECONE_ENVIRONMENT
                    )
                )
                self.logger.info(f"✅ Index '{index_name}' created successfully")
            else:
                self.logger.info(f"✅ Index '{index_name}' already exists")
                
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize index: {str(e)}")
            raise
    
    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into chunks"""
        self.logger.info(f"✂️ Chunking {len(documents)} documents...")
        self.logger.info(f"📏 Chunk settings: size={Config.CHUNK_SIZE}, overlap={Config.CHUNK_OVERLAP}")
        
        try:
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=Config.CHUNK_SIZE,
                chunk_overlap=Config.CHUNK_OVERLAP,
                length_function=len,
                separators=["\n\n", "\n", ". ", " ", ""]
            )
            
            chunks = text_splitter.split_documents(documents)
            self.logger.info(f"✅ Created {len(chunks)} chunks from {len(documents)} documents")
            return chunks
            
        except Exception as e:
            self.logger.error(f"❌ Failed to chunk documents: {str(e)}")
            raise
    
    def store_embeddings(self, chunks: List[Document], doc_id: str) -> str:
        """Store document chunks in Pinecone with unique document ID"""
        self.logger.info(f"💾 Storing {len(chunks)} chunks for doc_id: {doc_id}")
        
        try:
            # Add document ID to metadata
            self.logger.info("🏷️ Adding doc_id to chunk metadata...")
            for chunk in chunks:
                chunk.metadata['doc_id'] = doc_id
            
            # Create vector store
            self.logger.info(f"🌲 Creating vector store in namespace: {doc_id}")
            PineconeVectorStore.from_documents(
                documents=chunks,
                embedding=self.embeddings,
                index_name=Config.PINECONE_INDEX_NAME,
                namespace=doc_id  # Use namespace for document isolation
            )
            
            self.logger.info(f"✅ Successfully stored embeddings for {doc_id}")
            return doc_id
            
        except Exception as e:
            self.logger.error(f"❌ Failed to store embeddings for {doc_id}: {str(e)}")
            raise
    
    def get_vectorstore(self, doc_id: str):
        """Get vector store for specific document"""
        self.logger.info(f"🔗 Getting vectorstore for doc_id: {doc_id}")
        
        try:
            vectorstore = PineconeVectorStore(
                index_name=Config.PINECONE_INDEX_NAME,
                embedding=self.embeddings,
                namespace=doc_id
            )
            
            self.logger.info(f"✅ Vectorstore connection established for {doc_id}")
            return vectorstore
            
        except Exception as e:
            self.logger.error(f"❌ Failed to get vectorstore for {doc_id}: {str(e)}")
            raise