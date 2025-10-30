from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.api.users import router as users_router
from app.db.neo4j import close_driver

app = FastAPI(
    title="SynapseNet API",
    version="0.1.0",
    description="API for expertise graph and match-making",
)

# ✅ Allow your Vite dev origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],   # or ["GET","POST"] if you want to be strict
    allow_headers=["*"],
    expose_headers=["*"],  # optional; useful when you need to read custom headers
)

# Register routes AFTER middleware
app.include_router(users_router)

@app.get("/health")
def health_check():
    return JSONResponse(content={"status": "ok"})

@app.on_event("shutdown")
def shutdown_event():
    close_driver()
