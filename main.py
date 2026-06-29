import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from agent import run_agent
from mock_data import EMPLOYEES, TICKETS, DEPARTMENTS
from validators import AskRequest, AskResponse, ErrorResponse, check_guardrails

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("enterprise-assistant")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Enterprise Assistant starting up...")
    yield
    logger.info("👋 Enterprise Assistant shutting down...")

app = FastAPI(
    title="AI Enterprise Assistant",
    description="An AI-powered enterprise assistant with Google Gemini tool calling.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error. Please try again later."},
    )

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def frontend(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={})

@app.get("/employees", response_class=HTMLResponse, include_in_schema=False)
async def employees_page(request: Request):
    return templates.TemplateResponse(request=request, name="employees.html", context={"employees": list(EMPLOYEES.values())})

@app.get("/tickets", response_class=HTMLResponse, include_in_schema=False)
async def tickets_page(request: Request):
    return templates.TemplateResponse(request=request, name="tickets.html", context={"tickets": list(TICKETS.values())})

@app.get("/reports", response_class=HTMLResponse, include_in_schema=False)
async def reports_page(request: Request):
    return templates.TemplateResponse(request=request, name="reports.html", context={"departments": list(DEPARTMENTS.values())})

@app.get("/health", tags=["Health"])
async def health():
    return {
        "status": "healthy",
        "components": {
            "api": "ok",
            "memory": "ok",
            "llm": "gemini-2.5-flash",
        },
    }

@app.post(
    "/ask",
    response_model=AskResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid request"},
        422: {"model": ErrorResponse, "description": "Validation error"},
        500: {"model": ErrorResponse, "description": "Server error"},
    },
    tags=["Assistant"],
)
async def ask(request: AskRequest):
    session_id = request.session_id
    logger.info(f"[{session_id[:8]}] Q: {request.question[:80]}")

    guardrail_error = check_guardrails(request.question)
    if guardrail_error:
        logger.warning(f"[{session_id[:8]}] Guardrail triggered.")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=guardrail_error,
        )

    try:
        result = run_agent(question=request.question, session_id=session_id)
    except Exception as e:
        logger.error(f"[{session_id[:8]}] Agent error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The assistant encountered an error. Please try again.",
        )

    logger.info(f"[{session_id[:8]}] Answered. Tools called: {[t['tool'] for t in result['tool_calls']]}")

    return AskResponse(
        answer=result["answer"],
        session_id=session_id,
        tool_calls=result["tool_calls"],
        turns_in_session=result["turns_in_session"],
    )
