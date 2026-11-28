# The Saturday Dispatch — The World in One Day

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/sofyanadirs-sketch/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/sofyanadirs-sketch/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

An entry for the [make.fun](https://make.fun/c/news-image-20261128)
bounty `news-image-20261128`: sum up 28 November 2026's world news in a
single image. Prize $100 (~Rp1,65 jt) across 50 paid places. Entries close
30 November 2026, 07:00 WIB.

Built for make.fun by **@sofyan-adi** (GitHub: sofyanadirs-sketch).
Referral code: `h9b99srf`.

## The image

`main.py` draws a one-page newspaper front page, 1024x1024, using only the
Python standard library. No network calls, no outside files, no downloaded
fonts — every letter comes from a small 5x7 bitmap font defined in the
script, and the PNG bytes are assembled by hand, so the output is identical
on every run.

What's on the page:

- **Masthead** — "THE SATURDAY DISPATCH" over "THE WORLD IN ONE DAY", with a
  crimson date strip: SATURDAY 28 NOVEMBER 2026.
- **The Day in Numbers** — six figures that set the day: 128 dead in the
  Hong Kong fire, 170+ dead in the Sumatra floods, 140+ dead in the Thailand
  floods, 19 countries in the US green-card review, Gukesh–Sindarov 2–2
  after Game 4, and 12 years of Labor rule ending in Victoria.
- **Lead story** — the Hong Kong tower fire: toll 128, rescue ended, around
  200 still missing, tower smoke alarms not working.
- **Floods Sweep Southeast Asia** — Cyclone Senyar's floods: 140+ dead in
  southern Thailand and 170+ dead in Sumatra, millions affected.
- **The Day in UTC** — an eight-event timeline from midnight to midnight,
  from the Hong Kong toll to Spain's final election rallies. (This edition
  puts the timeline before the map, unlike the 27 Nov entry.)
- **World map** — ten pins: Hong Kong, Bangkok, Sumatra, Madrid, Washington,
  Geneva, Kabul, Yangon, Tehran and Melbourne.
- **Around the World** — 36 short stories from 8 regions, each in the
  entry's own wording.
- **Sport footer** — Gukesh–Sindarov Game 4 drawn in 34 moves (2–2), Akash
  Deep's five wickets in Christchurch, India vs China in the hockey final,
  and Nathan Lyon dropped after 13 years.

## Run it

```sh
python3 main.py
# wrote output/entry.png (33709 bytes) sha256=109a9b142d0437d3d085bd3091964d230e7ca10d7f622fce2e6b6078a1b6c11b
```

Run it twice and the SHA-256 matches: the render is fully deterministic.

## Files

| File | What it is |
| --- | --- |
| `main.py` | The renderer (stdlib only: `struct`, `zlib`, `os`, `hashlib`, `math`) |
| `output/entry.png` | The rendered front page, 1024x1024 RGB, under 1 MiB |
| `news-sources.md` | Every story checked against reporting from 28 November 2026 |
| `LICENSE` | MIT |
| `.makefun/owner.json` | Payout wallet for the entry |

## Sources

Headlines are the entry's own wording of facts reported on 28 November
2026 by BBC, Reuters, Chess.com, AP and the day's roundups — the full
list, story by story, is in `news-sources.md`.
