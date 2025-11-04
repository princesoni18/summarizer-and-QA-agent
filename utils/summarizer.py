from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from typing import List, Dict
from langchain.schema import Document
from config import Config

class DocumentSummarizer:
    """Generate summary, conclusion, and future scope"""
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=Config.MODEL_NAME,
            google_api_key=Config.GOOGLE_API_KEY,
            temperature=0.3
        )
    
    def generate_comprehensive_summary(self, documents: List[Document]) -> Dict[str, str]:
        """
        Generate summary, conclusion, and future scope in ONE API call
        """
        
        # Combine all document text
        full_text = "\n\n".join([doc.page_content for doc in documents])
        
        # Truncate if too long (Gemini context limit)
        max_chars = 30000
        if len(full_text) > max_chars:
            full_text = full_text[:max_chars] + "..."
        
        # Single prompt for all outputs
        prompt = PromptTemplate(
            input_variables=["text"],
            template="""Analyze the following document and provide:

1. SUMMARY (200-250 words): A comprehensive overview covering the main points, key findings, and important details.

2. CONCLUSION (50-70 words): A concise conclusion highlighting the core takeaways and significance.

3. FUTURE SCOPE: Identify 4-5 areas for future development with realistic percentage estimates for:
   - Implementation Feasibility (0-100%)
   - Expected Impact (0-100%)
   - Resource Requirements (0-100%)
   - Time to Market (0-100%)

Format your response EXACTLY as follows:

SUMMARY:
[Your 200-250 word summary here]

CONCLUSION:
[Your 50-70 word conclusion here]

FUTURE SCOPE:
1. [Area Name]
   - Implementation Feasibility: [X]%
   - Expected Impact: [X]%
   - Resource Requirements: [X]%
   - Time to Market: [X]%

2. [Area Name]
   - Implementation Feasibility: [X]%
   - Expected Impact: [X]%
   - Resource Requirements: [X]%
   - Time to Market: [X]%

[Continue for 4-5 areas]

DOCUMENT TEXT:
{text}
"""
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        
        # Single API call
        result = chain.run(text=full_text)
        
        # Parse the result
        parsed = self._parse_summary_response(result)
        
        return parsed
    
    def _parse_summary_response(self, response: str) -> Dict:
        """Parse the structured response"""
        result = {
            "summary": "",
            "conclusion": "",
            "future_scope": []
        }
        
        sections = response.split("CONCLUSION:")
        if len(sections) >= 2:
            summary_part = sections[0].replace("SUMMARY:", "").strip()
            result["summary"] = summary_part
            
            conclusion_and_scope = sections[1].split("FUTURE SCOPE:")
            if len(conclusion_and_scope) >= 2:
                result["conclusion"] = conclusion_and_scope[0].strip()
                
                # Parse future scope
                scope_text = conclusion_and_scope[1].strip()
                result["future_scope"] = self._parse_future_scope(scope_text)
        
        return result
    
    def _parse_future_scope(self, scope_text: str) -> List[Dict]:
        """Parse future scope from text"""
        import re
        scopes = []
        
        # Split by numbered items
        items = re.split(r'\n\d+\.\s+', scope_text)
        
        for item in items[1:]:  # Skip first empty split
            if item.strip():
                lines = item.strip().split('\n')
                area_name = lines[0].strip()
                
                # Extract percentages
                metrics = {}
                for line in lines[1:]:
                    if ':' in line and '%' in line:
                        key = line.split(':')[0].strip().replace('- ', '')
                        value = re.search(r'(\d+)%', line)
                        if value:
                            metrics[key] = int(value.group(1))
                
                if metrics:
                    scopes.append({
                        "area": area_name,
                        **metrics
                    })
        
        return scopes