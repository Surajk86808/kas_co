from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, BigInteger, DateTime, Text
from app.database import Base


class CryptoAsset(Base):
    __tablename__ = "crypto_assets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String, unique=True, nullable=False, index=True)
    name = Column(String)
    price = Column(Float)
    market_cap = Column(BigInteger)
    price_change_24h = Column(Float)
    category = Column(String, nullable=True)
    founding_year = Column(Integer, nullable=True)
    origin_country = Column(String, nullable=True)
    last_updated = Column(DateTime, default=datetime.utcnow)


class ETLJob(Base):
    __tablename__ = "etl_jobs"

    job_id = Column(String, primary_key=True)
    status = Column(String)
    records_processed = Column(Integer, nullable=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
