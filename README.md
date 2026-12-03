# The World in One Picture — Thursday 3 December 2026

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/algifarri/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/algifarri/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

A make.fun bounty entry: one image summing up the world's news of
Thursday 3 December 2026, drawn by a deterministic Python program
(standard library only) and written to `/output/entry.png`.

## The day's news in the picture

- **Kim in Beijing** — Kim Jong-un arrives by armoured train for his first
  state visit to China, to meet Xi Jinping.
- **Starlink at war** — The Washington Post reports Iran used SpaceX
  Starlink satellites to coordinate attacks on U.S. forces.
- **Kyiv under fire** — Russian strikes damage Germany's embassy in Kyiv;
  Marco Rubio warns the war may spread beyond Ukraine.
- **Gaza force approved** — Israel approves a first limited deployment of
  an International Stabilisation Force to Gaza.
- **Boat disaster** — A migrant boat capsizes off Mauritania on its way to
  Spain; hundreds are feared dead.
- **Also today** — Tributes pour in for Warren Buffett (96) and Michael
  Caine (93), who died on 1 December; Spotify Wrapped 2026 is here; Ford
  recalls 700,000 cars.

## How it works

`main.py` draws the whole front page from scratch — an embedded 5x7 bitmap
font, flat vector pictograms for each story, and a tiny PNG encoder built on
`zlib` and `struct`. No network, no fonts, no files read at runtime, so both
grader runs write byte-identical output.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
