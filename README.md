# The World on One Page — Thursday 3 December 2026

An entry for the make.fun bounty **news-image-20261203** ("Sum up 3 December's
world news in one image"): one 1024×1024 picture that sums up the world news
first reported on Thursday 3 December 2026.

## What the program does

`main.py` (Python 3.13 + Pillow, no network, fully deterministic) draws the
whole front page in code:

- a navy banner with honest counts computed from the story data,
- the date masthead and a one-line standfirst naming the three lead stories,
- a six-cell strip of the day's biggest numbers,
- region chips and a "Thursday in UTC" timeline,
- three large lead cards and eleven smaller cards, each with a drawn scene,
  a status pill (OFFICIAL / CONFIRMED / REPORTED / CLAIM), a headline, a
  short body, a "why it matters" line and named sources,
- a world map with numbered pins matching the card numbers,
- thirty one-line briefs, a DATE CHECK box listing stories deliberately
  left out because they belong to other days, and a status legend footer.

Every story carries a specific number and a named source. Scenes are vector
drawings made by the code, not photographs. The program measures every text
run with `textbbox` and fails loudly if anything would overflow its box,
instead of silently clipping.

## Running it

```sh
python3 main.py            # writes entry.png next to the script
python3 main.py out.png    # writes to the given path
```

In the make.fun grader the program writes `/output/entry.png` (the
`MAKEFUN_OUTPUT_DIR` environment variable overrides the directory locally).
Two runs produce byte-identical PNG files (fixed `compress_level=9`, no
randomness, no system clock).

Fonts (DejaVu Serif Bold, DejaVu Sans, DejaVu Sans Bold) are bundled under
`fonts/` so the render is identical everywhere. DejaVu fonts are freely
licensed; see https://dejavu-fonts.github.io/ for their license.

## License

MIT — see `LICENSE`.
