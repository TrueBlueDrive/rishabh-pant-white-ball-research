# Rishabh Pant's white-ball batting: the IPL slowdown in numbers

CricketDream Research, 29 December 2026.

**Read the original study:** https://www.cricketdream.in/research/rishabh-pant-white-ball

In 2025–26, Pant hit 581 IPL runs from 428 balls at 135.75. We compare
every ball to all other IPL batters from the same season, overs phase
and broad batting-position band. The matched strike rate was 155.20.
The largest deficit was in overs 1–6; at the death he still exceeded
the matched rate. This is a descriptive, observational comparison.

| Fixed overs | Pant balls | Actual SR | Matched SR |
| --- | ---: | ---: | ---: |
| 1–6 | 104 | 95.19 | 146.50 |
| 7–15 | 238 | 130.25 | 147.23 |
| 16–20 | 86 | 200.00 | 187.77 |

![Rishabh Pant IPL scoring split](charts/preview.jpg)

## Files and reproduction
- `data/batting.csv`: year, era, position and phase batting aggregates for IPL, ODI, T20I and Test.
- `data/adjusted.csv`: matched expected strike rate and batter-zero-run rates, IPL and India T20I.
- `data/peers.csv`: 2025–26 IPL batters with at least 200 balls at positions 3–5.
- `METHODS.txt`: definitions, actual archive coverage, scorecard checks, known gaps and limits.
- `INPUT-CHECKSUMS.txt`: exact source ZIP SHA-256.
- `code/`: Python standard library reproducible analysis and original Swift chart source.

Download the four named archives from [Cricsheet](https://cricsheet.org/downloads/) into one folder. The archives are updated in place; use the pinned SHA hashes to reproduce the published snapshot.

```sh
python3 code/audit.py /path/to/zips > /tmp/batting.csv
python3 code/adjust.py /path/to/zips /tmp/peers.csv > /tmp/adjusted.csv
cmp data/batting.csv /tmp/batting.csv
cmp data/adjusted.csv /tmp/adjusted.csv
cmp data/peers.csv /tmp/peers.csv
shasum -a 256 -c SHA256SUMS
```

Data contains information from Cricsheet, licensed under ODC-BY 1.0.
No raw match archives, third-party editorial copy or photography.
Separate independent calculation matched all headline IPL outcomes.
No external peer review, prediction, or causal inference. See the source
ledger for Afghanistan match omissions in T20I and Test and the comparison
method's limitations.
