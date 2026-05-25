"""Analysis API with SSE streaming."""
import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import AnalysisRecord
from engine import AnalysisEngine, analyze_columns
from agents import DataCleaner, DataAnalyzer, Visualizer, Reporter
from api.data import datasets_store

router = APIRouter()

agents = {
    "cleaner": DataCleaner(),
    "analyzer": DataAnalyzer(),
    "visualizer": Visualizer(),
    "reporter": Reporter(),
}
engine = AnalysisEngine(agents)


class AnalyzeRequest(BaseModel):
    dataset_id: int
    question: str


@router.post("")
async def analyze(request: AnalyzeRequest, db: Session = Depends(get_db)):
    data = datasets_store.get(request.dataset_id, [])
    if not data:
        return {"error": "Dataset not found. Please upload first."}

    summary = analyze_columns(data)
    preview_str = json.dumps(data[:5], ensure_ascii=False, indent=2)
    summary_str = json.dumps(summary, ensure_ascii=False, indent=2)

    record = AnalysisRecord(dataset_id=request.dataset_id, question=request.question)
    db.add(record)
    db.commit()
    db.refresh(record)

    return StreamingResponse(
        _stream(record.id, summary_str, preview_str, request.question, db),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


async def _stream(record_id: int, summary: str, preview: str, question: str, db: Session):
    try:
        async for event in engine.analyze(summary, preview, question):
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

            if event["type"] == "done":
                report = event["data"].get("report", "")
                record = db.query(AnalysisRecord).filter(AnalysisRecord.id == record_id).first()
                if record:
                    record.result_json = json.dumps(event["data"], ensure_ascii=False)
                    db.commit()

        yield f"data: {json.dumps({'type': 'complete'}, ensure_ascii=False)}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'type': 'error', 'data': {'message': str(e)}}, ensure_ascii=False)}\n\n"


@router.get("/history")
async def get_history(limit: int = 20, db: Session = Depends(get_db)):
    records = db.query(AnalysisRecord).order_by(AnalysisRecord.created_at.desc()).limit(limit).all()
    return {"analyses": [{"id": r.id, "dataset_id": r.dataset_id, "question": r.question, "created_at": r.created_at.isoformat()} for r in records]}
