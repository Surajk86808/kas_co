import httpx
import time
import logging

logger = logging.getLogger(__name__)


def fetch_with_retry(url: str, params: dict) -> list:
    for attempt in range(3):
        try:
            res = httpx.get(url, params=params, timeout=10)
            if res.status_code == 200:
                return res.json()
            if res.status_code == 429:
                logger.warning(f"Rate limited, sleeping 10s (attempt {attempt + 1})")
                time.sleep(10)
            else:
                logger.warning(f"Status {res.status_code}, sleeping {2 ** attempt}s")
                time.sleep(2 ** attempt)
        except Exception as e:
            logger.warning(f"Request failed: {e}, sleeping {2 ** attempt}s")
            time.sleep(2 ** attempt)
    
    raise Exception("CoinGecko fetch failed after 3 attempts")
