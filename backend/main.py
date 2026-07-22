"""
IBM AI Nutrition Agent — FastAPI Application Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from backend.db.session import init_db
from backend.api.routers import profile, diet, food, nutrition, dashboard, history, agents


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="IBM AI Nutrition Agent",
    description="Production-ready AI Nutrition Agent powered by IBM watsonx, Granite, and RAG",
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

app.include_router(profile.router,    prefix="/api/v1/users",     tags=["Profile"])
app.include_router(diet.router,       prefix="/api/v1/diet",      tags=["Diet"])
app.include_router(food.router,       prefix="/api/v1/food",      tags=["Food Log"])
app.include_router(nutrition.router,  prefix="/api/v1/nutrition", tags=["Nutrition"])
app.include_router(dashboard.router,  prefix="/api/v1/dashboard", tags=["Dashboard"])
app.include_router(history.router,    prefix="/api/v1/history",   tags=["History"])
app.include_router(agents.router,     prefix="/api/v1/agents",    tags=["Agents"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "IBM AI Nutrition Agent"}
