from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate
from utils.parser import DocumentParser
from utils.embeddings import EmbeddingManager
from utils.summarizer import DocumentSummarizer
from utils.tools import DocumentTools
from utils.logger import setup_logger, log_function_call, log_exception
from config import Config
import uuid
from typing import Dict

class DocumentAgent:
    """Main agent for document processing and Q&A"""
    
    def __init__(self):
        self.logger = setup_logger("DocumentAgent")
        self.logger.info("Initializing DocumentAgent...")
        
        try:
            self.logger.info("Creating DocumentParser...")
            self.parser = DocumentParser()
            
            self.logger.info("Creating EmbeddingManager...")
            self.embedding_manager = EmbeddingManager()
            
            self.logger.info("Creating DocumentSummarizer...")
            self.summarizer = DocumentSummarizer()
            
            self.logger.info(f"Initializing LLM with model: {Config.MODEL_NAME}")
            self.llm = ChatGoogleGenerativeAI(
                model=Config.MODEL_NAME,
                google_api_key=Config.GOOGLE_API_KEY,
                temperature=Config.AGENT_TEMPERATURE
            )
            
            # Store active document tools
            self.active_tools = {}
            self.logger.info("DocumentAgent initialization complete")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize DocumentAgent: {str(e)}")
            raise
    
    def process_document(self, file_path: str) -> Dict:
        """
        Process document: parse, embed, summarize
        Returns document ID and summary
        """
        try:
            # Generate unique document ID
            doc_id = str(uuid.uuid4())
            self.logger.info(f"Generated doc_id: {doc_id}")
            self.logger.info(f"Processing document: {file_path}")
            
            # Step 1: Parse document
            self.logger.info("Step 1: Parsing document...")
            documents = self.parser.parse_document(file_path)
            self.logger.info(f"Parsed {len(documents)} document sections")
            
            # Step 2: Chunk and embed
            self.logger.info("Step 2: Chunking documents...")
            chunks = self.embedding_manager.chunk_documents(documents)
            self.logger.info(f"Created {len(chunks)} chunks")
            
            # Step 3: Store in Pinecone
            self.logger.info("Step 3: Storing embeddings in Pinecone...")
            self.embedding_manager.store_embeddings(chunks, doc_id)
            self.logger.info(f"Stored embeddings for document: {doc_id}")
            
            # Step 4: Generate summary (single API call)
            self.logger.info("Step 4: Generating comprehensive summary...")
            summary_result = self.summarizer.generate_comprehensive_summary(documents)
            self.logger.info("Generated summary, conclusion, and future scope")
            
            # Create tools for this document
            self.logger.info("Step 5: Creating document tools...")
            doc_tools = DocumentTools(doc_id, self.embedding_manager)
            self.active_tools[doc_id] = doc_tools
            self.logger.info("Document tools created and cached")
            
            result = {
                "doc_id": doc_id,
                "status": "success",
                "summary": summary_result["summary"],
                "conclusion": summary_result["conclusion"],
                "future_scope": summary_result["future_scope"],
                "chunks_count": len(chunks)
            }
            
            self.logger.info(f"🎉 Document processing completed successfully for {doc_id}")
            return result
            
        except Exception as e:
            self.logger.exception(f"💥 Error processing document: {str(e)}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    def answer_question(self, doc_id: str, question: str) -> Dict:
        """
        Answer question using agent with tools
        """
        try:
            self.logger.info(f"Answering question for doc_id: {doc_id}")
            self.logger.info(f"Question: {question}")
            
            if doc_id not in self.active_tools:
                self.logger.warning(f"Tools not cached for {doc_id}, recreating...")
                # Recreate tools if not in memory
                doc_tools = DocumentTools(doc_id, self.embedding_manager)
                self.active_tools[doc_id] = doc_tools
                self.logger.info("Tools recreated successfully")
            else:
                self.logger.info("Using cached tools")
            
            # Get tools for this document
            self.logger.info("Retrieving document tools...")
            tools = self.active_tools[doc_id].get_tools()
            self.logger.info(f"Retrieved {len(tools)} tools: {[tool.name for tool in tools]}")
            
            # Create agent prompt
            self.logger.info("Creating agent prompt template...")
            
            template = """You are a helpful AI assistant that answers questions about documents using available tools.

You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Important Guidelines:
- Use tools to search the document before answering
- If the document doesn't contain the answer, say so clearly
- Provide specific, accurate answers based on the document content
- Cite relevant parts of the document when possible
- Use GetDocumentContext for complex questions requiring broader understanding
- Use SemanticSearch or GetDocumentChunk for specific facts

Begin!

Question: {input}
Thought:{agent_scratchpad}"""
            
            prompt = PromptTemplate(
                template=template,
                input_variables=["input", "agent_scratchpad", "tools", "tool_names"]
            )
            self.logger.info("Prompt template created successfully")
            
            # Create agent
            self.logger.info("Creating ReAct agent...")
            agent = create_react_agent(
                llm=self.llm,
                tools=tools,
                prompt=prompt
            )
            self.logger.info("Agent created successfully")
            
            # Create agent executor
            self.logger.info("Creating agent executor...")
            agent_executor = AgentExecutor(
                agent=agent,
                tools=tools,
                verbose=True,
                max_iterations=Config.MAX_ITERATIONS,
                handle_parsing_errors=True
            )
            self.logger.info(f"✅ Agent executor created with max_iterations: {Config.MAX_ITERATIONS}")
            
            # Run agent
            self.logger.info("🚀 Running agent to answer question...")
            result = agent_executor.invoke({"input": question})
            self.logger.info("✅ Agent execution completed")
            
            response = {
                "doc_id": doc_id,
                "question": question,
                "answer": result["output"],
                "status": "success"
            }
            
            self.logger.info(f"🎉 Question answered successfully for {doc_id}")
            return response
            
        except Exception as e:
            self.logger.exception(f"💥 Error answering question for {doc_id}: {str(e)}")
            return {
                "doc_id": doc_id,
                "question": question,
                "status": "error",
                "error": str(e)
            }