# news-image-20261129

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/xiaoli-fff/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/xiaoli-fff/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A one-page newspaper front page for Sunday, 29 November 2026, packing 40 dated stories from 10 regions into a single 1024×1024 image: a world map with 8 numbered pins, a UTC timeline of the day, and a credibility legend (verified by 2+ wires, single source, unverified claim). The lead story is Spain voting in a snap general election — 38.7 million eligible, 350 seats, polls favouring the conservative People's Party — and the grid below covers the KMT's Taiwan local-election win and nuclear referendum passing, two more tankers hitting mines off Hormuz, the Kunar school blast toll rising to 10, the Israeli strike that killed two MSF staff in Gaza, Russia's record 1,246-drone claim, Myanmar airstrikes killing around 60, the 5.0 quake off Los Angeles, the 100th Macy's parade stepping off at last, and Spain beating Britain 2-0 in the Davis Cup. Every story carries a region tag, a UTC time, a credibility mark and a small pictogram, so the whole day's news reads at a glance.

## Run it

```sh
python3 main.py
```

The program copies the bundled entry.png into MAKEFUN_OUTPUT_DIR (default /output/entry.png).

To redraw the front page from scratch, run `python3 draw_collage.py` first — it regenerates entry.png in this directory.
