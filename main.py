from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.requests import Request

from database.db import create_tables
from modules.module1_categorizer.router import router as module1_router
from modules.module2_b2b_proposal.router import router as module2_router

# ─────────────────────────────────────────
# App Initialization
# ─────────────────────────────────────────
app = FastAPI(
    title="Rayeva AI Systems",
    description=(
        "AI-powered modules for sustainable commerce. "
        "Includes product categorization, B2B proposal generation, "
        "impact reporting, and WhatsApp support bot."
    ),
    version="1.0.0",
)

# ─────────────────────────────────────────
# CORS Middleware
# ─────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────
# Database Setup — create tables on startup
# ─────────────────────────────────────────
@app.on_event("startup")
def on_startup():
    create_tables()
    from database.models import ProposalResult  # ensure table is registered
    print("✅ Database tables created successfully.")


# ─────────────────────────────────────────
# Global Error Handler
# ─────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"}
    )


# ─────────────────────────────────────────
# Register Routers
# ─────────────────────────────────────────
app.include_router(module1_router)
app.include_router(module2_router)


# ─────────────────────────────────────────
# Root Health Check
# ─────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {
        "status": "running",
        "app": "Rayeva AI Systems",
        "version": "1.0.0",
        "docs": "/docs"
    }
