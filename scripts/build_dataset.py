#!/usr/bin/env python3
"""Turn a folder of NSE fo_secban_DDMMYYYY.csv files into the three CSVs in data/.

    data/sessions.csv        date, banned        one row per ban-list file (= trading session)
    data/fno_ban_daily.csv   date, symbol        one row per stock per session in the ban
    data/ban_episodes.csv    symbol, start, end, days
                             an episode = a run of consecutive sessions in the ban

Standard library only.

Usage:
    python scripts/build_dataset.py --raw raw --out data
"""

from __future__ import annotations

import argparse
import csv
import os
import re
from collections import defaultdict
from datetime import datetime

HEADER = re.compile(r"Securities in Ban For Trade Date\s+(\d{2}-[A-Za-z]{3}-\d{4})\s*:\s*(NIL)?", re.I)
ROW = re.compile(r"^\s*\d+\s*,\s*([A-Za-z0-9&\-_.]+)\s*$")


def parse(text: str) -> tuple[str, list[str]]:
    lines = [ln for ln in text.replace("\r", "").split("\n") if ln.strip()]
    m = HEADER.search(lines[0])
    if not m:
        raise ValueError(f"unexpected header: {lines[0]!r}")
    day = datetime.strptime(m.group(1).upper(), "%d-%b-%Y").date().isoformat()
    symbols = []
    for ln in lines[1:]:
        r = ROW.match(ln)
        if not r:
            raise ValueError(f"unexpected row: {ln!r}")
        symbols.append(r.group(1).upper())
    return day, symbols


def episodes(sessions: list[str], daily: list[tuple[str, str]]) -> list[tuple[str, str, str, int]]:
    pos = {d: i for i, d in enumerate(sessions)}
    by_symbol: dict[str, list[int]] = defaultdict(list)
    for d, s in daily:
        by_symbol[s].append(pos[d])
    out = []
    for s, idx in by_symbol.items():
        idx = sorted(idx)
        start = prev = idx[0]
        for i in idx[1:] + [None]:
            if i is not None and i == prev + 1:
                prev = i
                continue
            out.append((s, sessions[start], sessions[prev], prev - start + 1))
            if i is not None:
                start = prev = i
    return sorted(out, key=lambda e: (e[1], e[0]))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--raw", default="raw")
    ap.add_argument("--out", default="data")
    a = ap.parse_args()
    sessions, daily = [], []
    for name in sorted(os.listdir(a.raw)):
        if not (name.startswith("fo_secban_") and name.endswith(".csv")):
            continue
        with open(os.path.join(a.raw, name), encoding="latin-1") as fh:
            day, symbols = parse(fh.read())
        if day != datetime.strptime(name[10:18], "%d%m%Y").date().isoformat():
            raise ValueError(f"{name}: header date {day} does not match the file name")
        sessions.append(day)
        daily += [(day, s) for s in symbols]
    sessions.sort()
    daily.sort()
    count = defaultdict(int)
    for d, _ in daily:
        count[d] += 1
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "sessions.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["date", "banned"])
        w.writerows((d, count[d]) for d in sessions)
    with open(os.path.join(a.out, "fno_ban_daily.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["date", "symbol"])
        w.writerows(daily)
    eps = episodes(sessions, daily)
    with open(os.path.join(a.out, "ban_episodes.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["symbol", "start", "end", "days"])
        w.writerows(eps)
    print(f"{len(sessions)} sessions ({sessions[0]} to {sessions[-1]}), {len(daily)} ban days, "
          f"{len(eps)} episodes, {len({s for _, s in daily})} stocks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
