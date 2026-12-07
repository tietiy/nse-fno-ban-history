#!/usr/bin/env python3
"""Download NSE's public daily F&O ban-list files into a local folder.

NSE publishes one file per trading session:
    https://nsearchives.nseindia.com/archives/fo/sec_ban/fo_secban_DDMMYYYY.csv
It starts "Securities in Ban For Trade Date DD-MON-YYYY:" and lists "n,SYMBOL" rows
(or ends in "NIL" when no stock is in the ban). Every calendar day is tried, because
NSE also published files for a few weekend sessions (Budget day, Muhurat trading);
days without a file (holidays, most weekends) return HTTP 404 and are skipped.

NSE's archive host expects a browser-like TLS fingerprint, so this uses curl_cffi:
    pip install curl_cffi

Usage:
    python scripts/fetch_ban_lists.py --out raw --start 2018-01-01 --end 2026-12-08
"""

from __future__ import annotations

import argparse
import os
import time
from datetime import date, timedelta

from curl_cffi import requests

URL = "https://nsearchives.nseindia.com/archives/fo/sec_ban/fo_secban_{d:%d%m%Y}.csv"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="raw", help="folder for the downloaded files")
    ap.add_argument("--start", default="2018-01-01")
    ap.add_argument("--end", default=date.today().isoformat())
    ap.add_argument("--pause", type=float, default=0.2, help="seconds between requests")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    s = requests.Session(impersonate="chrome")
    d, end = date.fromisoformat(a.start), date.fromisoformat(a.end)
    got = missing = 0
    while d <= end:
        path = os.path.join(a.out, f"fo_secban_{d:%d%m%Y}.csv")
        if not os.path.exists(path):
            for _ in range(4):
                try:
                    r = s.get(URL.format(d=d), timeout=30)
                except Exception as e:  # network hiccup: retry
                    print("retry", d, e)
                    time.sleep(3)
                    continue
                if r.status_code == 200 and r.content.lstrip().startswith(b"Securities"):
                    with open(path, "wb") as fh:
                        fh.write(r.content)
                    got += 1
                elif r.status_code == 404:
                    missing += 1
                else:
                    print("unexpected", d, r.status_code)
                    time.sleep(3)
                    continue
                break
            time.sleep(a.pause)
        d += timedelta(days=1)
    print(f"downloaded {got} files, {missing} days without a file")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
