"""Public financial datasets, downloaded at runtime and cached locally.

Nothing here is bundled with AutoXGBoost; each loader fetches from the original
publisher the first time and caches under ``~/.cache/autoxgb`` (override with
``AUTOXGB_CACHE``). Check each source's terms before redistributing the data.

- :func:`fetch_credit_default` -- "Default of Credit Card Clients" (Yeh, 2009),
  UCI Machine Learning Repository, licensed CC BY 4.0.
  https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients
- :func:`fetch_treasury_weekly` -- US Treasury constant-maturity yields
  (DGS10, DGS2, DGS3MO; Federal Reserve H.15, public domain) via FRED.
"""

from __future__ import annotations

import io
import os
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

UCI_CREDIT_URL = "https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip"
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10,DGS2,DGS3MO"


def cache_dir() -> Path:
    d = Path(os.environ.get("AUTOXGB_CACHE", Path.home() / ".cache" / "autoxgb")).expanduser()
    d.mkdir(parents=True, exist_ok=True)
    return d


def _download(url: str, timeout: int = 60) -> bytes:
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    return resp.content


def fetch_credit_default(refresh: bool = False) -> pd.DataFrame:
    """30,000 Taiwanese credit-card clients (April-September 2005) and whether
    they defaulted on the next month's payment.

    Columns are lower-cased; the target is ``default`` (1 = defaulted). Source:
    I-Cheng Yeh, UCI Machine Learning Repository, CC BY 4.0.
    """
    cached = cache_dir() / "uci_credit_default.csv"
    if cached.exists() and not refresh:
        return pd.read_csv(cached)

    raw = _download(UCI_CREDIT_URL)
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        name = next(n for n in zf.namelist() if n.endswith(".xls"))
        df = pd.read_excel(io.BytesIO(zf.read(name)), header=1, engine="xlrd")

    df = df.rename(columns={"default payment next month": "default", "PAY_0": "PAY_1"})
    df.columns = [c.lower() for c in df.columns]
    df = df.drop(columns=["id"])
    df.to_csv(cached, index=False)
    return df


def fetch_treasury_weekly(start: str = "1990-01-01", refresh: bool = False) -> pd.DataFrame:
    """Weekly (Friday) yield-curve panel with a next-week direction label.

    Features use only information available at each Friday close: the 10y level,
    10y-2y and 2y-3m slopes, 1/4/13-week changes and 13-week realised volatility.
    ``next_week_sign`` is +1 if the 10y yield rises over the following week,
    else -1. Source: Federal Reserve H.15 via FRED (public domain).
    """
    cached = cache_dir() / "fred_treasury_daily.csv"
    if refresh or not cached.exists():
        cached.write_bytes(_download(FRED_URL))
    raw = pd.read_csv(cached, parse_dates=["observation_date"], na_values=".")
    raw = raw.rename(columns={"observation_date": "date"}).set_index("date")
    weekly = raw.loc[start:].resample("W-FRI").last().dropna()  # type: ignore[misc]  # pandas-stubs: str slice on DatetimeIndex

    df = pd.DataFrame(index=weekly.index)
    df["y10"] = weekly["DGS10"]
    df["slope_10y_2y"] = weekly["DGS10"] - weekly["DGS2"]
    df["slope_2y_3m"] = weekly["DGS2"] - weekly["DGS3MO"]
    for lag in (1, 4, 13):
        df[f"d10_{lag}w"] = weekly["DGS10"].diff(lag)
        df[f"dslope_{lag}w"] = df["slope_10y_2y"].diff(lag)
    df["vol_13w"] = weekly["DGS10"].diff().rolling(13).std()

    next_change = weekly["DGS10"].shift(-1) - weekly["DGS10"]
    df["next_week_sign"] = np.where(next_change > 0, 1, -1)
    df = df.iloc[:-1].dropna()  # the last week has no label yet
    return df.reset_index()
