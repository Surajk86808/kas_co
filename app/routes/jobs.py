from uuid import uuid4
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ETLJob
from app.schemas import ETLRunOut, ETLJobOut
from app.etl import run_etl

router = APIRouter()


@router.post("/run", response_model=ETLRunOut)
def run_job(db: Session = Depends(get_db)):
    job_id = str(uuid4())
    job = ETLJob(job_id=job_id, status="running", started_at=datetime.utcnow())
    db.add(job)
    db.commit()

    try:
        count = run_etl(db)
        job.status = "success"
        job.records_processed = count
    except Exception as e:
        db.rollback()
        job.status = "failed"
        job.error_message = str(e)
    finally:
        job.finished_at = datetime.utcnow()
        db.commit()

    return ETLRunOut(job_id=job_id, status=job.status)


@router.get("/jobs", response_model=list[ETLJobOut])
def list_jobs(limit: int = 20, db: Session = Depends(get_db)):
    return db.query(ETLJob).order_by(ETLJob.started_at.desc()).limit(limit).all()
