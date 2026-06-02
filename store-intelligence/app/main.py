from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from .db import init_db, get_db
from .models import IngestRequest, IngestResponse, ErrorItem
from .ingestion import save_events
from .metrics import compute_metrics, heatmap
from .funnel import compute_funnel
from .anomalies import active_anomalies
from .health import health_status
from .logging_config import StructuredLoggingMiddleware

app = FastAPI(title="Store Intelligence API", version="1.0.0")
app.add_middleware(StructuredLoggingMiddleware)

@app.on_event("startup")
def startup():
    init_db()

@app.post("/events/ingest", response_model=IngestResponse)
def ingest(payload: IngestRequest, db: Session = Depends(get_db)):
    try:
        accepted, duplicate, errors = save_events(db, payload.events)
        return IngestResponse(accepted=accepted, duplicate=duplicate, failed=len(errors), errors=[ErrorItem(**e) for e in errors])
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail={"error": "DATABASE_UNAVAILABLE", "message": str(exc)})

@app.get("/stores/{id}/metrics")
def metrics(id: str, db: Session = Depends(get_db)):
    return compute_metrics(db, id)

@app.get("/stores/{id}/funnel")
def funnel(id: str, db: Session = Depends(get_db)):
    return compute_funnel(db, id)

@app.get("/stores/{id}/heatmap")
def store_heatmap(id: str, db: Session = Depends(get_db)):
    return heatmap(db, id)

@app.get("/stores/{id}/anomalies")
def anomalies(id: str, db: Session = Depends(get_db)):
    return active_anomalies(db, id)

@app.get("/health")
def health(db: Session = Depends(get_db)):
    return health_status(db)
