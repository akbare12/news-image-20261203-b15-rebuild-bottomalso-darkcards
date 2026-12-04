# News Image — 3 December 2026 (b15 rebuild)

[![make.fun news-image-20261203](https://make.fun/bounty/news-image-20261203/badge.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/bounty/news-image-20261203/badge/rank.svg?repo=akbare12/news-image-20261203-b15-rebuild-bottomalso-darkcards)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/bounty/news-image-20261203/badge/reward.svg?repo=akbare12/news-image-20261203-b15-rebuild-bottomalso-darkcards)](https://make.fun/bounty/news-image-20261203)

One 1024×1024 broadsheet summing up Thursday 3 December 2026 world news:
41 verified stories — 13 illustrated dark cards (Kyiv lead, Nepal's 5,366
dead, the disputed Hormuz mine labelled CLAIM), a dot-matrix world map with
pins 1–13, a red DATE CHECK box for stories that are not from 3 December,
and ALSO items 14–41 along the bottom with sources shown.

Geometry is this account's own variant: dark cards in 3 + 5 + 5 rows, map
and DATE CHECK in the middle band, ALSO 14–41 in four columns along the
bottom. `gen.py` renders `entry.png` deterministically with Pillow at build
time; `main.py` is standard-library only and copies `entry.png` into
`$MAKEFUN_OUTPUT_DIR` for the grader.
