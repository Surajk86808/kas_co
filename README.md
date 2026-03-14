# Crypto ETL Pipeline

Pulls live crypto prices from CoinGecko, merges with a local metadata CSV, stores in Neon (PostgreSQL).

## Setup

```bash
pip install -r requirements.txt
```

Set your Neon DB connection string in .env:
```
DATABASE_URL=postgresql://user:pass@ep-xxx.aws.neon.tech/dbname?sslmode=require
```

Run the server:
```bash
uvicorn app.main:app --reload
```

## Endpoints

| Method | Path | What it does |
|--------|------|--------------|
| POST | /etl/run | Run the ETL pipeline |
| GET | /etl/jobs | ETL run history |
| GET | /assets | All stored assets |
| GET | /assets/{symbol} | Single asset by symbol |

Filter assets by category: `?category=store_of_value`  
Limit results: `?limit=5`

## Data Sources
- **Source 1**: CoinGecko public API (live prices)
- **Source 2**: `data/crypto_metadata.csv` (local metadata with category, founding year, origin country)
