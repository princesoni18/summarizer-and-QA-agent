from langchain.tools import Tool
from langchain.schema import Document
from typing import List
from utils.embeddings import EmbeddingManager
from utils.logger import setup_logger
import json

class DocumentTools:
    """Tools for the Q&A agent"""
    
    def __init__(self, doc_id: str, embedding_manager: EmbeddingManager):
        self.logger = setup_logger(f"DocumentTools[{doc_id[:8]}]")
        self.doc_id = doc_id
        self.embedding_manager = embedding_manager
        
        self.logger.info(f"🔧 Initializing DocumentTools for {doc_id}")
        try:
            self.vectorstore = embedding_manager.get_vectorstore(doc_id)
            self.logger.info("✅ Vectorstore connection established")
        except Exception as e:
            self.logger.error(f"❌ Failed to get vectorstore: {str(e)}")
            raise
    
    def semantic_search(self, query: str) -> str:
        """
        Perform semantic search on the document
        Returns relevant chunks with metadata
        """
        self.logger.info(f"🔍 SemanticSearch called with query: '{query[:100]}...'")
        try:
            results = self.vectorstore.similarity_search(query, k=4)
            self.logger.info(f"✅ Found {len(results)} results")
            
            output = []
            for i, doc in enumerate(results, 1):
                output.append(f"[Result {i}]")
                output.append(f"Content: {doc.page_content}")
                output.append(f"Metadata: {doc.metadata}")
                output.append("---")
            
            result_text = "\n".join(output)
            self.logger.info(f"📋 Returning {len(result_text)} characters of search results")
            return result_text
        except Exception as e:
            self.logger.error(f"❌ SemanticSearch failed: {str(e)}")
            return f"Error during search: {str(e)}"
    
    def get_document_chunk(self, query: str) -> str:
        """
        Get specific document chunk based on query
        Returns the most relevant single chunk
        """
        self.logger.info(f"📄 GetDocumentChunk called with query: '{query[:100]}...'")
        try:
            results = self.vectorstore.similarity_search(query, k=1)
            
            if results:
                doc = results[0]
                self.logger.info("✅ Found relevant chunk")
                return f"Content: {doc.page_content}\nSource: {doc.metadata.get('source', 'Unknown')}"
            else:
                self.logger.warning("⚠️ No relevant content found")
                return "No relevant content found."
        except Exception as e:
            self.logger.error(f"❌ GetDocumentChunk failed: {str(e)}")
            return f"Error retrieving chunk: {str(e)}"
    
    def get_document_context(self, query: str) -> str:
        """
        Get broader context by retrieving multiple related chunks
        Useful for questions requiring more comprehensive answers
        """
        self.logger.info(f"🌐 GetDocumentContext called with query: '{query[:100]}...'")
        try:
            results = self.vectorstore.similarity_search(query, k=6)
            self.logger.info(f"✅ Retrieved {len(results)} context chunks")
            
            combined_content = "\n\n".join([doc.page_content for doc in results])
            self.logger.info(f"📋 Returning {len(combined_content)} characters of context")
            return combined_content
        except Exception as e:
            self.logger.error(f"❌ GetDocumentContext failed: {str(e)}")
            return f"Error retrieving context: {str(e)}"
    
    def search_with_score(self, query: str) -> str:
        """
        Search with similarity scores to gauge relevance
        """
        self.logger.info(f"🎯 SearchWithScore called with query: '{query[:100]}...'")
        try:
            results = self.vectorstore.similarity_search_with_score(query, k=3)
            self.logger.info(f"✅ Found {len(results)} scored results")
            
            output = []
            for doc, score in results:
                output.append(f"Relevance Score: {score:.4f}")
                output.append(f"Content: {doc.page_content[:300]}...")
                output.append("---")
            
            result_text = "\n".join(output)
            self.logger.info(f"📊 Returning scored search results")
            return result_text
        except Exception as e:
            self.logger.error(f"❌ SearchWithScore failed: {str(e)}")
            return f"Error during scored search: {str(e)}"
    
    def get_tools(self) -> List[Tool]:
        """Return list of tools for the agent"""
        self.logger.info("🔧 Creating tool list for agent")
        tools = [
            Tool(
                name="SemanticSearch",
                func=self.semantic_search,
                description="""Use this tool to search for information in the document using semantic similarity. 
                Input should be a clear question or search query. 
                Returns top 4 most relevant chunks from the document with metadata.
                Best for: Finding specific information, facts, or concepts."""
            ),
            Tool(
                name="GetDocumentChunk",
                func=self.get_document_chunk,
                description="""Use this tool to retrieve the single most relevant chunk for a query.
                Input should be a specific question or topic.
                Returns one highly relevant passage.
                Best for: Precise answers to specific questions."""
            ),
            Tool(
                name="GetDocumentContext",
                func=self.get_document_context,
                description="""Use this tool to get comprehensive context about a topic from the document.
                Input should be a broad question or topic area.
                Returns multiple related chunks for full understanding.
                Best for: Complex questions requiring broader context, explanations, or understanding relationships."""
            ),
            Tool(
                name="SearchWithScore",
                func=self.search_with_score,
                description="""Use this tool to search with relevance scores.
                Input should be a search query.
                Returns results with similarity scores to judge relevance.
                Best for: When you need to assess how confident the answer is based on document content."""
            )
        ]
        
        self.logger.info(f"✅ Created {len(tools)} tools for agent")
        return tools