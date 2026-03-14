import os
import traceback
from datetime import datetime

import numpy as np
import pandas as pd
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.models import CryptoAsset
from app.retry import fetch_with_retry

CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "crypto_metadata.csv")


def run_etl(db: Session) -> int:
    try:
        url = "https://api.coingecko.com/api/v3/coins/markets"
        params = {"vs_currency": "usd", "order": "market_cap_desc", "per_page": 10, "page": 1}
        raw = fetch_with_retry(url, params)

        df_api = pd.DataFrame(raw)
        df_api = df_api[["id", "symbol", "name", "current_price", "market_cap", "price_change_percentage_24h"]]
        df_api["symbol"] = df_api["symbol"].str.lower().str.strip()

        df_meta = pd.read_csv(CSV_PATH)
        df_meta["symbol"] = df_meta["symbol"].str.lower().str.strip()

        df = df_api.merge(df_meta, on="symbol", how="left")
        df["category"] = df["category"].fillna("unknown")
        df["founding_year"] = df["founding_year"].fillna(0).astype(int)
        df["origin_country"] = df["origin_country"].fillna("unknown")
        df = df.rename(columns={
            "current_price": "price",
            "price_change_percentage_24h": "price_change_24h"
        })

        df = df.drop(columns=["id"], errors="ignore")

        df["last_updated"] = datetime.utcnow()
        df = df.drop_duplicates(subset=["symbol"])
        df = df.replace({np.nan: None})
        df = df.where(pd.notnull(df), None)

        def safe_int(x):
            try:
                if pd.isna(x):
                    return None
                return int(x)
            except (ValueError, TypeError):
                return None

        df["founding_year"] = df["founding_year"].apply(safe_int)
        df["market_cap"] = df["market_cap"].apply(safe_int)

        cols = ["name", "price", "market_cap", "price_change_24h",
                "category", "founding_year", "origin_country", "last_updated"]

        for _, row in df.iterrows():
            row_dict = row.to_dict()
            # Convert pandas types to Python types, replace NaN with None
            clean_dict = {}
            for k, v in row_dict.items():
                if pd.isna(v):
                    clean_dict[k] = None
                elif hasattr(v, 'item'):  # numpy/pandas scalar
                    clean_dict[k] = v.item()
                else:
                    clean_dict[k] = v
            
            stmt = pg_insert(CryptoAsset).values(**clean_dict)
            stmt = stmt.on_conflict_do_update(
                index_elements=["symbol"],
                set_={k: stmt.excluded[k] for k in cols}
            )
            db.execute(stmt)

        db.commit()
        return len(df)

    except Exception:
        traceback.print_exc()
        raise
