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

## 30 December update: Match-level contextual batting pace and outcomes

The original batting and matched-scoring files above are unchanged. The additional study contains derived match and season aggregates, actual team outcomes, recorded Player-of-the-Match awards, first-ten-ball rates, and contextual runs above or below a role/phase/season benchmark. The operational +10-run threshold marks high-surplus contributions and may be changed in the interactive article. It does not attribute wins causally to an individual. No Test pace benchmark or missing-cell imputation is used.

See [detailed extension methodology](IMPACT-METHODS.txt), [match aggregates](data/match-impact.csv), [season aggregates](data/season-impact.csv), and [reproduction script](code/match-impact.py). Original raw archive filenames and checksums are unchanged. Reproduce with `python3 code/match-impact.py /path/to/input/archives /tmp/impact-out pant`. No raw source deliveries are redistributed. The underlying data licence and original code-sharing terms remain as stated in DATA-LICENSE.md.

The new derived match/season aggregates are made available under [ODC-BY 1.0](https://opendatacommons.org/licenses/by/1-0/), containing information from [Cricsheet](https://cricsheet.org/downloads/). Preserve attribution and the [original source licence text](CRICSHEET-ODC-BY-LICENSE.txt); [Cricsheet licensing information](https://cricsheet.org/licensing/). The original repository DATA-LICENSE.md and code-sharing terms are unchanged.

For the independently checked official match and selection statements, see the [supplementary editorial source ledger](EDITORIAL-SOURCE-LEDGER.txt). These are references to factual verification, not an alternative redistributed source database.
