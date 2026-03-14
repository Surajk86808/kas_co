import os
import pandas as pd
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert as pg_insert
from app.retry import fetch_with_retry
from app.models import CryptoAsset


def run_etl(db: Session) -> int:
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {"vs_currency": "usd", "order": "market_cap_desc", "per_page": 10, "page": 1}
    raw = fetch_with_retry(url, params)

    df_api = pd.DataFrame(raw)
    df_api = df_api[["id", "symbol", "name", "current_price", "market_cap", "price_change_percentage_24h"]]
    df_api["symbol"] = df_api["symbol"].str.lower().str.strip()

    csv_path = os.path.join(os.path.dirname(__file__), "..", "data", "crypto_metadata.csv")
    df_meta = pd.read_csv(csv_path)
    df_meta["symbol"] = df_meta["symbol"].str.lower().str.strip()

    df = df_api.merge(df_meta, on="symbol", how="left")
    df = df.rename(columns={"current_price": "price", "price_change_percentage_24h": "price_change_24h"})
    df["last_updated"] = datetime.utcnow()
    df = df.where(pd.notnull(df), None)
    df["founding_year"] = df["founding_year"].apply(lambda x: int(x) if x is not None else None)

    cols = ["symbol", "name", "price", "market_cap", "price_change_24h", "category", "founding_year", "origin_country", "last_updated"]
    for _, row in df[cols].iterrows():
        stmt = pg_insert(CryptoAsset).values(**row.to_dict())
        stmt = stmt.on_conflict_do_update(
            index_elements=["symbol"],
            set_={k: stmt.excluded[k] for k in cols[1:]}
        )
        db.execute(stmt)
    
    db.commit()
    return len(df)
