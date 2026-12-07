---
license: cc-by-4.0
pretty_name: NSE F&O ban history (2018-2026)
language:
  - en
tags:
  - finance
  - india
  - nse
  - stock-market
  - derivatives
  - time-series
size_categories:
  - 1K<n<10K
configs:
  - config_name: daily
    data_files: data/fno_ban_daily.csv
    default: true
  - config_name: episodes
    data_files: data/ban_episodes.csv
  - config_name: sessions
    data_files: data/sessions.csv
---

# NSE F&O ban history (1 Jan 2018 to 8 Dec 2026)

Every stock that the National Stock Exchange of India (NSE) placed in the **F&O ban
period**, for every trading session from 1 January 2018 to 8 December 2026, taken from
NSE's public daily ban-list files.

Compiled by Abhishek Lalwani, [tietiy.in](https://tietiy.in). Last updated 8 December 2026.

- Source code and the same files: https://github.com/tietiy/nse-fno-ban-history
- Write-up: [Which stocks land in the F&O ban most often?](https://tietiy.in/articles/fno-ban-history-most-banned-stocks/)

## Configurations

| Config | File | Rows | Columns |
|---|---|---|---|
| `daily` (default) | `data/fno_ban_daily.csv` | 6,903 | `date`, `symbol` |
| `episodes` | `data/ban_episodes.csv` | 1,302 | `symbol`, `start`, `end`, `days` |
| `sessions` | `data/sessions.csv` | 2,214 | `date`, `banned` |

```python
from datasets import load_dataset

daily = load_dataset("tietiy/nse-fno-ban-history", "daily", split="train")
episodes = load_dataset("tietiy/nse-fno-ban-history", "episodes", split="train")
```

## Fields

- `date`, `start`, `end`: ISO dates, the trade date printed in NSE's file.
- `symbol`: NSE symbol as printed on that date (renamed companies keep their old symbol
  for old dates, e.g. `IBULHSGFIN`, `GMRINFRA`, `L&TFH`).
- `days`: sessions in the episode. An episode is a run of consecutive sessions in the ban
  (a ban on Friday and the next Monday is one episode).
- `banned`: number of stocks on that session's list (0 = NSE's "NIL").

## What the F&O ban is

NSE sets a market-wide position limit (MWPL) for each stock in the futures and options
segment. When open interest crosses 95% of it, the stock enters the ban period: no new
F&O positions may be opened, existing ones can only be reduced. The ban ends once open
interest falls below 80% of the limit.

## Source and method

NSE daily files `https://nsearchives.nseindia.com/archives/fo/sec_ban/fo_secban_DDMMYYYY.csv`,
one per session; each file's header date was checked against its file name. The session
list matches NSE's daily index-closing files. The repository's `scripts/` folder downloads
the files and rebuilds the three CSVs. Only the ban-list facts are included; there is no
price data.

## Limits

Facts only: when a stock was in the ban, not why, and nothing about its price. Symbols are
not joined across renames or mergers. An episode still open on the last date may continue.
NSE is the authoritative source.

## Licence and citation

CC BY 4.0. Credit "Abhishek Lalwani, tietiy.in" and link the dataset. The underlying ban
lists are published by NSE. Historical data, not investment advice.

```bibtex
@misc{lalwani_nse_fno_ban_history,
  author       = {Lalwani, Abhishek},
  title        = {NSE F\&O ban history: daily ban list and ban episodes, 2018--2026},
  year         = {2026},
  publisher    = {tietiy.in},
  howpublished = {\url{https://github.com/tietiy/nse-fno-ban-history}},
  note         = {Compiled from NSE daily F\&O ban-list files. Data up to 2026-12-08. Licence CC BY 4.0}
}
```
