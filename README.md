[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/huahhhas/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/huahhhas/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# The World in One Picture — Thursday 3 December 2026

A small Python program (standard library only, no network, fully deterministic)
that draws one 1024x1024 picture summing up the world news of Thursday
3 December 2026: Kim Jong Un's state visit to Beijing, tributes to Warren
Buffett (96) and Michael Caine (93), India's Lok Sabha vote for a bigger
parliament, and the Epstein files bill reaching President Trump's desk —
plus a footer strip with the day's other stories.

## Run it

```sh
python3 main.py
```

The picture is written to `/output/entry.png`, or to
`$MAKEFUN_OUTPUT_DIR/entry.png` when that variable is set. Running it twice
produces byte-identical output.
