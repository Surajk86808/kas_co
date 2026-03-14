from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import engine, Base
from app.routes import jobs, assets
import logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        logger.warning(f"DB not available on startup: {e}")
    yield


app = FastAPI(title="Crypto ETL", lifespan=lifespan)

app.include_router(jobs.router, prefix="/etl", tags=["etl"])
app.include_router(assets.router, prefix="/assets", tags=["assets"])


@app.get("/")
def root():
    return {"status": "ok"}
