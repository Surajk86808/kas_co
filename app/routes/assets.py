from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import CryptoAsset
from app.schemas import CryptoAssetOut

router = APIRouter()


@router.get("/", response_model=list[CryptoAssetOut])
def list_assets(category: Optional[str] = None, limit: int = 20, db: Session = Depends(get_db)):
    q = db.query(CryptoAsset)
    if category:
        q = q.filter(CryptoAsset.category == category)
    return q.order_by(CryptoAsset.market_cap.desc()).limit(limit).all()


@router.get("/{symbol}", response_model=CryptoAssetOut)
def get_asset(symbol: str, db: Session = Depends(get_db)):
    asset = db.query(CryptoAsset).filter(CryptoAsset.symbol == symbol.lower()).first()
    if not asset:
        raise HTTPException(status_code=404, detail="not found")
    return asset
