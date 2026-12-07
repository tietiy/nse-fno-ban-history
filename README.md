# NSE F&O ban history (daily ban list, 1 Jan 2018 to 8 Dec 2026)

Every stock that NSE placed in the **F&O ban period**, for every trading session from
1 Jan 2018 to 8 Dec 2026, taken from NSE's public daily ban-list files. Free to use under
CC BY 4.0.

Compiled by Abhishek Lalwani, [tietiy.in](https://tietiy.in).
Last updated: **8 December 2026** (ban list for the session of 8 Dec 2026).

Write-up with charts and tables: [Which stocks land in the F&O ban most often? 8 years of NSE data](https://tietiy.in/articles/fno-ban-history-most-banned-stocks/)

## What the F&O ban is

NSE sets a market-wide position limit (MWPL) for every stock in the futures and
options segment. When the open interest in a stock's futures and options crosses
95% of that limit, the stock enters the **ban period**: no new F&O positions may be
opened in it, and existing positions can only be reduced. The ban ends once open
interest falls below 80% of the limit. NSE publishes the list of stocks in the ban
for each session.

## Files

| File | Rows | Columns | What one row is |
|---|---|---|---|
| `data/fno_ban_daily.csv` | 6,903 | `date`, `symbol` | One stock in the ban on one session |
| `data/ban_episodes.csv` | 1,302 | `symbol`, `start`, `end`, `days` | One unbroken run of sessions in the ban |
| `data/sessions.csv` | 2,214 | `date`, `banned` | One session with an NSE ban-list file, and how many stocks were on it (0 = "NIL") |

- `date`, `start`, `end`: ISO dates (`YYYY-MM-DD`), the trade date printed in NSE's file.
- `symbol`: the NSE symbol exactly as printed in that day's file. Renamed companies
  keep their old symbol for the old dates (for example `IBULHSGFIN`, `GMRINFRA`,
  `L&TFH`); the dataset does not map old symbols to new ones.
- `days`: number of sessions in the episode.
- An **episode** is a run of consecutive sessions on which the stock was in the ban.
  "Consecutive" counts sessions, not calendar days: a ban on Friday and the next
  Monday is one episode. `sessions.csv` is the session list used.

## Summary (1 Jan 2018 to 8 Dec 2026)

- 2,214 sessions, 1,731 with at least one stock in the ban.
- 129 different stocks were in the ban at least once.
- 6,903 stock-sessions in the ban, in 1,302 episodes.
- Most ban sessions: SAIL (464 sessions, 76 episodes), IBULHSGFIN (343 sessions, 54 episodes), PNB (271 sessions, 61 episodes).

## Source

National Stock Exchange of India (NSE), daily F&O "securities in ban period" files:

```
https://nsearchives.nseindia.com/archives/fo/sec_ban/fo_secban_DDMMYYYY.csv
```

One file per session. The file for a weekday holiday does not exist (HTTP 404). NSE
also published files for a few weekend sessions (Budget day and Muhurat trading), and
those are included. Each file's header date was checked against its file name.

This repository holds only the facts read from those files (which stock was in the
ban on which date) and the episode table built from them. It does not contain NSE
price data. NSE remains the authoritative source; if this dataset and NSE's own file
disagree, NSE's file is right.

## How it was built

```bash
pip install curl_cffi
python scripts/fetch_ban_lists.py --out raw --start 2018-01-01 --end 2026-12-08
python scripts/build_dataset.py --raw raw --out data
```

`fetch_ban_lists.py` downloads the files (NSE's archive host expects a browser-like
TLS fingerprint, hence `curl_cffi`). `build_dataset.py` parses them with the standard
library and writes the three CSVs. See the comments in each script.

### Checks done

- Every weekday from 1 Jan 2018 to 8 Dec 2026 was requested; each one either returned
  a ban-list file or a 404. Weekend days were requested too.
- The session list matches the dates of NSE's daily index-closing files over the same
  period (the only difference is the latest session, whose closing file is published
  after market hours).
- Cross-check: an independent count built from NSE's NSCCL `combineoi` (MWPL) files,
  where a "No Fresh Positions" flag on one session means a ban on the next, gives the
  same 1,277 episodes for 2 Jan 2018 to 23 Jul 2026, with the same count for
  every stock. At the level of single days the two sources differ on 54
  stock-sessions out of about 6,700: 40 fall on weekend special sessions
  that the `combineoi` set did not include, and the rest on a few dates (for example,
  the `combineoi` flag of 20 Mar 2020 lists 9 stocks for the next session, but NSE's
  ban list for 23 Mar 2020 reads NIL and the 9 appear from 24 Mar). This dataset
  follows the ban lists.

## Limits

- Facts only. The data says when a stock was in the ban, not why, and nothing about
  what its price did.
- Symbols are as printed on each date. Mergers and renames are not joined up.
- The latest episode of a stock that is in the ban on the last date may continue.

## Licence

The compilation (the CSV files and the scripts) is released under
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
See `LICENSE`. Please credit **"Abhishek Lalwani, tietiy.in"** and link this
repository. The underlying ban lists are published by NSE.

This is a historical dataset. It is not investment advice and not a recommendation
about any security.

## Citation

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

Plain text: Lalwani, Abhishek (tietiy.in). *NSE F&O ban history: daily ban list and
ban episodes, 2018–2026.* 8 December 2026. https://github.com/tietiy/nse-fno-ban-history. CC BY 4.0.

## Hugging Face

A dataset card for a Hugging Face copy is in `huggingface/README.md`.
