[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/huahhhas/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/huahhhas/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

# The World Today — 3 December 2026

A newspaper-style front page summing up Thursday 3 December 2026 world news in a single 1024×1024 image, drawn entirely in code.

## What it draws

- **Masthead:** "THE WORLD TODAY" with the date "THURSDAY — 3 DECEMBER 2026" prominent.
- **Kim arrives in Beijing** — Kim Jong Un rolls in by armoured train for his first state visit to China in 15 years, to meet Xi Jinping (train + skyline illustration).
- **Buffett dies at 96** — Warren Buffett, legendary investor and Berkshire Hathaway chairman, dies aged 96; global tributes (Omaha skyline at dusk).
- **7.5 quake hits Alaska** — magnitude 7.5 earthquake near the Aleutian Islands; tsunami warning issued (waves, mountains, warning triangle).
- **Lok Sabha passes Delimitation Bill** — India's parliament raises seats from 790 to 850 (parliament dome + tricolour stripe).
- **Word of the year strip:** Oxford Word of the Year 2026 is "slopaganda".

Everything is drawn procedurally with shapes and a built-in 5×7 bitmap font — no external images, no network access, no dependencies beyond the Python 3 standard library. Output is fully deterministic: run it twice and the PNG is byte-identical.

## How to run

```bash
python3 main.py
```

Writes `/output/entry.png` (creating `/output` if needed) and a local copy `entry.png` next to `main.py`.

## Files

- `main.py` — the generator (stdlib only: `zlib`, `struct`, `math`, `os`)
- `README.md` — this file
- `LICENSE` — MIT
- `entry.png` — a rendered copy of the front page
