# The World on One Page — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/contact-nathanealphi/news-image-20261203-v2/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/contact-nathanealphi/news-image-20261203-v2/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

An entry for the make.fun bounty **news-image-20261203** ("Sum up 3 December's
world news in one image"): one 1024×1024 picture that sums up the world news
first reported on Thursday 3 December 2026.

## What the entry shows

A newspaper front page drawn entirely in code:

- a masthead naming the day, with counts computed from the story data
  (48 dated stories, 12 regions, 21 fields),
- a six-cell strip of the day's biggest numbers (5 dead in Kyiv, Brent
  $92.94, Nepal's 5,366 toll, November +2.05°C, 181K jobless claims,
  gold $3,756),
- three lead stories — the Kyiv mall strike (5 dead, 36 injured), Kim Jong
  Un ending his China visit and heading home by train, and the Hormuz
  tanker explosion as Brent settled at $92.94,
- eleven pictured cards (Papua, November's 2°C month and the record El
  Niño, Estonia's closed border, Israel's seat arithmetic, Hajjah, the
  Kalahari elephants, La Paz, Gaza's flooded tents, Nepal's toll, the
  Jubilee convention, India's 850-seat vote),
- 34 one-line briefs, a DATE CHECK box naming stories deliberately left
  out because they belong to other days, and a Thursday-in-UTC strip.

Every story carries a specific number and a named source, with a status
pill (OFFICIAL / CONFIRMED / REPORTED / CLAIM) marking how firmly it is
sourced. Scenes are vector drawings made by the code, not photographs.

## How it runs

`draw_entry.py` renders `entry.png` at build time (Pillow + DejaVu fonts
on the build machine). The submitted program is `main.py`: standard
library only, it validates the PNG (signature, size, dimensions, chunk
CRCs, final IEND) and copies it to the grader's output path
(`/output/entry.png`, or `$MAKEFUN_OUTPUT_DIR/entry.png` locally). Two
runs write byte-identical output.

```sh
python3 draw_entry.py        # rebuild entry.png
python3 main.py              # place entry.png for the grader
```

## License

MIT — see `LICENSE`.
