"""
AI Data Analyzer - Backend
智能数据分析助手
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from database import init_db
from api import router as api_router
from agents import DataCleaner, DataAnalyzer, Visualizer, Reporter

app = FastAPI(
    title="AI Data Analyzer",
    description="基于多智能体协作的智能数据分析助手",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.on_event("startup")
async def startup():
    init_db()


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}


@app.get("/api/agents")
async def list_agents():
    agents = [DataCleaner(), DataAnalyzer(), Visualizer(), Reporter()]
    return {"agents": [{"id": a.agent_id, "name": a.name, "icon": a.icon} for a in agents]}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
