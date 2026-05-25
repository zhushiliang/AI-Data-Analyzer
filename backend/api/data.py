"""Data upload and management API."""
import json
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from database import get_db
from models import Dataset
from engine import parse_csv, parse_json, analyze_columns, get_preview, detect_anomalies

router = APIRouter()

datasets_store: dict[int, list[dict]] = {}


@router.post("/upload")
async def upload_data(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    text = content.decode("utf-8", errors="ignore")

    if file.filename.endswith(".json"):
        data = parse_json(text)
    else:
        data = parse_csv(text)

    summary = analyze_columns(data)
    preview = get_preview(data)
    anomalies = detect_anomalies(data)

    ds = Dataset(
        filename=file.filename,
        row_count=summary["row_count"],
        columns_json=json.dumps(list(summary["columns"].keys())),
        preview_json=json.dumps(preview, ensure_ascii=False),
    )
    db.add(ds)
    db.commit()
    db.refresh(ds)

    datasets_store[ds.id] = data

    return {
        "id": ds.id,
        "filename": ds.filename,
        "row_count": summary["row_count"],
        "columns": summary["columns"],
        "preview": preview,
        "anomalies": anomalies,
    }


@router.get("")
async def list_datasets(db: Session = Depends(get_db)):
    items = db.query(Dataset).order_by(Dataset.created_at.desc()).all()
    return {"datasets": [{"id": d.id, "filename": d.filename, "row_count": d.row_count, "created_at": d.created_at.isoformat()} for d in items]}


@router.get("/{dataset_id}")
async def get_dataset(dataset_id: int, db: Session = Depends(get_db)):
    ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not ds:
        return {"error": "not found"}

    data = datasets_store.get(ds.id, [])
    summary = analyze_columns(data) if data else {"columns": {}, "row_count": 0}
    preview = get_preview(data) if data else []

    return {
        "id": ds.id,
        "filename": ds.filename,
        "row_count": ds.row_count,
        "columns": summary["columns"],
        "preview": preview,
    }
