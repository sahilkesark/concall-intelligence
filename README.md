
# Concall Intelligence

An automated AI-powered pipeline that monitors NSE and BSE
corporate announcements, downloads earnings call transcripts,
extracts financial information and delivers structured summaries
through a live dashboard.

## Features

- Automatic NSE and BSE announcement monitoring
- PDF transcript downloading and caching
- Text extraction using PyMuPDF
- AI summarization using Google Gemini
- Chunk-based processing of long transcripts
- Automatic model fallback and retries
- JSON and Markdown output
- Hash-based duplicate detection
- SQLite database
- FastAPI REST endpoints
- Live WebSocket updates
- React dashboard with company search
- One-command startup

## Companies Monitored

| Company | Symbol | Sector |
|---|---|---|
| TCS | TCS | IT |
| HDFC Bank | HDFCBANK | Banking |
| Mahindra & Mahindra | M&M | Automobile |
| Sun Pharma | SUNPHARMA | Pharmaceuticals |
| Reliance Industries | RELIANCE | Diversified |

## Technology Stack

- Backend: Python, FastAPI
- Frontend: React, Vite, CSS
- Database: SQLite
- AI: Google Gemini API
- PDF Extraction: PyMuPDF
- Networking: Requests, WebSockets

## Architecture

NSE / BSE
    -> Announcement Watcher
    -> PDF Downloader
    -> Text Extraction
    -> Duplicate Detection
    -> Gemini Summarizer
    -> SQLite / JSON / Markdown
    -> FastAPI / WebSocket
    -> React Dashboard

## Installation

Prerequisites:

- Python
- Node.js and npm
- Gemini API key

Create a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Configure environment variables:

    cp .env.example .env

Add your Gemini API key to the .env file.

Install frontend dependencies:

    cd frontend
    npm install
    cd ..

## Running the Application

    chmod +x start.sh
    ./start.sh

Dashboard: http://localhost:5173

API documentation: http://127.0.0.1:8000/docs

## API Endpoints

| Endpoint | Description |
|---|---|
| GET / | API status |
| GET /summaries | All generated summaries |
| GET /stats | Dashboard statistics |
| WS /ws | Live summary updates |

## AI Summarization Approach

Long transcripts are divided into smaller chunks.
Each chunk is processed to extract relevant financial facts.
The extracted information is then combined into a structured
JSON summary and converted into Markdown.

The prompts instruct the model to preserve financial figures
and avoid inventing information.

## Design Decisions and Trade-offs

SQLite was selected to avoid additional database infrastructure.

FastAPI provides lightweight REST and WebSocket support.

Polling was selected because the exchange announcement
endpoints do not provide a directly integrated push feed.

Normalized text hashing helps identify duplicate transcripts.

Multiple Gemini models are configured to handle temporary
model availability issues.

## Sample Outputs

Original transcripts are available in data/transcripts/.

Generated JSON and Markdown summaries are available in
data/summaries/.

## Known Limitations

- Exchange endpoints may return HTTP 403 or rate-limit requests.
- New announcements are detected through five-minute polling.
- Scanned PDFs require an OCR fallback, which is not implemented.
- Different PDF cover pages may affect duplicate detection.
- AI-generated financial information requires verification.
- BSE pagination is currently limited to the first page.
- WebSocket updates use periodic database checks.

## Future Improvements

- OCR support for scanned transcripts
- XBRL metadata extraction
- Improved semantic duplicate detection
- Strict JSON schema validation
- Financial claim verification with page references
- Asynchronous ingestion and processing queues
- Docker-based deployment

## Author

Sahil N Kesarkar
