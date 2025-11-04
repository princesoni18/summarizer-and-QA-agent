# Document Q&A Agent with Advanced AI Tools

A sophisticated document analysis system using **Google Gemini 2.0 Flash**, **Google Embeddings**, **Pinecone Vector Database**, and **LangChain Agents** for intelligent document processing and Q&A.

## Features

- **PDF Text Extraction**: Extracts text from PDF files using PyPDF2
- **AI Analysis**: Uses LangChain with Google Gemini for intelligent analysis
- **Comprehensive Analysis**: Provides summary, conclusion, future scope, and percentage analysis
- **JSON Response**: Returns structured JSON responses
- **FastAPI Framework**: Built with FastAPI for high performance

## Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd summarizer_agent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your Google Gemini API key:
   ```
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

## API Endpoints

### POST /api/v1/analyze-pdf
Analyze a PDF file and return comprehensive analysis.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: PDF file upload

**Response:**
```json
{
  "id": "unique-analysis-id",
  "file_name": "document.pdf",
  "summary": "Comprehensive summary of the document...",
  "conclusion": "Key conclusions and findings...",
  "future_scope": "Potential future developments and opportunities...",
  "percentage_analysis": {
    "category1": {
      "percentage": 45,
      "description": "Description of category"
    },
    "category2": {
      "percentage": 30,
      "description": "Description of category"
    }
  },
  "created_at": "2025-11-03T10:30:00",
  "processing_time_seconds": 5.23
}
```

### GET /api/v1/health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "pdf-analysis"
}
```

## Usage Example

```python
import requests

# Upload PDF for analysis
files = {'file': open('document.pdf', 'rb')}
response = requests.post('http://localhost:8000/api/v1/analyze-pdf', files=files)

if response.status_code == 200:
    analysis = response.json()
    print(f"Summary: {analysis['summary']}")
    print(f"Conclusion: {analysis['conclusion']}")
    print(f"Future Scope: {analysis['future_scope']}")
    print(f"Percentage Analysis: {analysis['percentage_analysis']}")
```

## Project Structure

```
summarizer_agent/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── controllers/
│   └── pdf_controller.py  # PDF analysis controller
├── models/
│   └── pdf_models.py      # Pydantic models for requests/responses
├── routers/
│   └── pdf_router.py      # API route definitions
└── utils/
    └── pdf_processor.py   # PDF processing and AI analysis utilities
```

## Dependencies

- **FastAPI**: Web framework
- **Uvicorn**: ASGI server
- **PyPDF2**: PDF text extraction
- **LangChain**: AI agent framework
- **Google Generative AI**: Gemini model integration
- **Pydantic**: Data validation

## Environment Variables

- `GOOGLE_API_KEY`: Your Google Gemini API key (required)

## Error Handling

The API includes comprehensive error handling:
- Invalid file types (only PDF supported)
- Missing API keys
- PDF processing errors
- AI analysis failures

All errors return appropriate HTTP status codes and error messages.