from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class CryptoAssetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    symbol: str
    name: Optional[str] = None
    price: Optional[float] = None
    market_cap: Optional[int] = None
    price_change_24h: Optional[float] = None
    category: Optional[str] = None
    founding_year: Optional[int] = None
    origin_country: Optional[str] = None
    last_updated: Optional[datetime] = None


class ETLJobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    job_id: str
    status: str
    records_processed: Optional[int] = None
    started_at: datetime
    finished_at: Optional[datetime] = None
    error_message: Optional[str] = None


class ETLRunOut(BaseModel):
    job_id: str
    status: str
