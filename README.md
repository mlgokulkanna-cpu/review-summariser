# Business Intelligence Summarizer — Web App Edition

A standalone **FastAPI + HTML/CSS/JS** version of the multi-agent business intelligence system (no ADK required).

## Features

✨ **Multi-Agent Architecture**
- **Researcher Agent**: Gathers business data via SerpAPI (or mock data for demo)
- **Analyst Agent**: Analyzes sentiment, extracts themes, identifies pros/cons
- **Knowledge Manager**: Manages RAG knowledge base for storing/retrieving insights

🎯 **Core Capabilities**
- Search and analyze any business by name + location
- Find top-rated businesses in a category/city
- Full sentiment analysis with safety alerts
- Knowledge base management (build, search, upload documents)
- Responsive web UI with modern styling

## Project Structure

```
review-summarizer-web-app/
├── backend/
│   ├── main.py                  # FastAPI server
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── orchestrator.py      # Multi-agent router
│   │   ├── researcher.py        # Data gathering agent
│   │   ├── analyst.py           # Analysis agent
│   │   └── knowledge_manager.py # RAG knowledge base
│   └── .env                     # Environment config
├── frontend/
│   ├── index.html               # Main UI
│   ├── styles.css               # Modern styling
│   └── script.js                # API integration & interactivity
├── requirements.txt             # Python dependencies
├── .env                         # API keys config
└── README.md                    # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### 1. Create & Activate Virtual Environment

```bash
# Navigate to project directory
cd review-summarizer-web-app

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

# macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Edit `.env` file:
```env
GOOGLE_API_KEY=your_google_api_key_here  # Optional (for real embeddings)
SERPAPI_KEY=your_serpapi_key_here         # Optional (for real search)
```

**Note**: The app works with **mock data** even without API keys configured — perfect for testing!

### 4. Run the Backend Server

```bash
# Start FastAPI server (runs on http://127.0.0.1:8000)
python backend/main.py

# Or using uvicorn directly:
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

### 5. Open Frontend in Browser

Open **frontend/index.html** in your web browser or serve it with a simple HTTP server:

```bash
# Option 1: Direct file (works in most browsers)
# Just open: frontend/index.html

# Option 2: Use Python's built-in server (recommended)
python -m http.server 8001 --directory frontend
```

Then visit: **http://127.0.0.1:8001**

---

## API Endpoints

### Analyze Business
**POST** `/api/analyze`
```json
{
  "business_name": "McDonald's",
  "location": "Chicago",
  "aspect": "parking",
  "category": null
}
```

**Response**: Full intelligence report with sentiment, pros/cons, safety alerts.

### Search Top Businesses
**GET** `/api/search-top-businesses?category=restaurants&city=Los%20Angeles`

**Response**: List of top-rated businesses with ratings and addresses.

### Knowledge Base Operations
**POST** `/api/knowledge-base`
```json
{
  "operation": "build",     // or "search", "add"
  "query": "optional search query",
  "text": "optional content to add",
  "corpus_path": "data/"
}
```

### Knowledge Base Status
**GET** `/api/knowledge-base/status`

**Response**: Document count and storage type.

### Upload Documents
**POST** `/api/upload-documents` (multipart form data)

Supports: `.txt`, `.md`, `.csv` files.

---

## Usage Examples

### 1. Analyze a Business (from Frontend)

1. Open frontend in browser (http://127.0.0.1:8001)
2. Go to "Analyze Business" tab
3. Enter:
   - Business Name: "Starbucks"
   - Location: "New York"
   - Aspect (optional): "wait times"
4. Click **"Analyze Business"**

You'll see:
- Overall sentiment (Positive/Negative/Mixed)
- Top pros & cons from reviews
- Common themes (wait times, parking, etc.)
- Safety alerts if any
- Final recommendation

### 2. Find Top Businesses

1. Go to "Top Businesses" tab
2. Enter:
   - Category: "coffee shops"
   - City: "Boston"
3. See ranked list of top-rated businesses

### 3. Manage Knowledge Base

**Build Index** (from data/ folder):
- Click "Index Data Files"

**Upload Custom Documents**:
- Upload .txt, .md, or .csv files
- They'll be indexed automatically

**Search Knowledge Base**:
- Enter a search query
- Get relevant stored insights

---

## Demo Mode (No API Keys Needed)

The app runs perfectly in **demo mode** with mock data:

- Leave `GOOGLE_API_KEY` and `SERPAPI_KEY` empty or set to defaults
- Frontend will still work and show realistic sample data
- All UI features are functional
- Perfect for testing and development

**To use real APIs**:
1. Get `GOOGLE_API_KEY` from [ai.google.dev](https://ai.google.dev)
2. Get `SERPAPI_KEY` from [serpapi.com](https://serpapi.com)
3. Add to `.env` file
4. Restart backend server

---

## Customization

### Change Port
Edit `backend/main.py`:
```python
uvicorn.run(app, host="127.0.0.1", port=9000)  # Change 8000 to your port
```

### Add More Agents
Create new file in `backend/agents/` and import in `orchestrator.py`.

### Customize Styling
Edit `frontend/styles.css` to change colors, fonts, layout.

### Extend Frontend
Add more tabs in `frontend/index.html` and handlers in `frontend/script.js`.

---

## Troubleshooting

### Port 8000 Already in Use
```bash
# Kill the process using port 8000 (Windows PowerShell):
Get-Process | Where-Object {$_.Handles -like "*8000*"} | Stop-Process

# Or use a different port:
uvicorn backend.main:app --port 9000
```

### CORS Errors
Ensure backend is running on `http://127.0.0.1:8000` (CORS is enabled for `*`).

### Mock Data Not Showing
Make sure `backend/main.py` is running. Check console for errors.

### Can't Connect to Frontend
- Verify you're opening `frontend/index.html` from a web server (not file://)
- Use Python's http.server: `python -m http.server 8001 --directory frontend`

---

## Technologies Used

- **Backend**: FastAPI, Uvicorn, Pydantic
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (no frameworks)
- **Knowledge Base**: ChromaDB (optional, mock storage used by default)
- **APIs**: SerpAPI (for web search), Google Generative AI
- **Environment**: Python 3.8+

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (HTML/CSS/JS)                    │
│              User-friendly web interface                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ HTTP/REST API
                       ↓
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend                            │
│  /api/analyze  /api/knowledge-base  /api/upload-documents    │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        ↓              ↓              ↓
    ┌────────┐   ┌────────┐   ┌──────────────┐
    │Researcher│ │Analyst │ │Knowledge Mgr│
    │  Agent   │ │ Agent  │ │   Agent      │
    └────────┘   └────────┘   └──────────────┘
        │              │              │
        ↓              ↓              ↓
   ┌────────┐  ┌──────────┐  ┌────────────┐
   │SerpAPI │  │Sentiment │  │ChromaDB /  │
   │Search  │  │Analysis  │  │File Store  │
   └────────┘  └──────────┘  └────────────┘
```

---

## Contributing

Feel free to extend the agents, add new endpoints, or improve the UI!

---

## License

MIT License — Free to use and modify.

---

## Support

For issues or questions:
1. Check troubleshooting section above
2. Verify all dependencies are installed: `pip list`
3. Ensure backend is running: `python backend/main.py`
4. Check browser console for errors (F12)

---

Enjoy analyzing businesses with AI! 🚀
