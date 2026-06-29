# Acme Ops — Enterprise Assistant

An AI-powered Enterprise Assistant that helps employees with HR, IT, and Sales operations by integrating with the Google Gemini API for function calling.

## Features
- **AI Chat Interface**: A modern, interactive web UI built with plain HTML/CSS/JS.
- **Function Calling**: Natively uses Gemini's function calling to fetch real-time mock data.
- **Tools Included**: 
  - Employee Lookup
  - Ticket Creation & Status Tracking
  - Department Headcount & Overviews
- **FastAPI Backend**: Fast, asynchronous backend routing with robust error handling.

## Setup & Installation

1. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Rename `.env.example` to `.env` and add your Google Gemini API key:
   ```env
   GEMINI_API_KEY=your_actual_api_key
   APP_ENV=development
   SESSION_TTL_MINUTES=30
   MAX_HISTORY_TURNS=10
   ```

4. **Run the server**:
   ```bash
   uvicorn main:app --reload
   ```

5. **Access the application**:
   Open your browser and navigate to [http://127.0.0.1:8000](http://127.0.0.1:8000).

## Project Structure
- `templates/` - Frontend HTML files.
- `main.py` - FastAPI application entry point.
- `agent.py` - AI agent loop logic connecting to Gemini.
- `tools.py` - Python functions that Gemini can invoke natively.
- `memory.py` - Session-based chat history management.
- `mock_data.py` - Simulated databases for employees and tickets.
