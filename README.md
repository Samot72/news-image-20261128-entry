# The World Today — Saturday 28 November 2026 in one image

[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/c/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Samot72/news-image-20261128-entry/rank.svg)](https://make.fun/c/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Samot72/news-image-20261128-entry/reward.svg)](https://make.fun/c/news-image-20261128)

A program that writes one image summing up the world's news of Saturday
28 November 2026 to `/output/entry.png`.

## The image

`entry.png` — 1024x1024 PNG, 189,054 bytes.

- sha256: `9d6adabd99fabe8895d3e97b9b13bac04abc9dd6b2bc8705e5e52c34b59fb4cb`
- Masthead "THE WORLD TODAY" with the date, Saturday 28 November 2026.
- Lead story: Saudi defences intercepting Houthi missiles aimed at Riyadh,
  with a drawn night-skyline intercept scene.
- Three secondary stories with drawn icons: the Myanmar school airstrike,
  Zelensky on the 'strange' Trump–Putin friendship, and Black Friday / Spain.
- A numbered index of all 50 stories (5–50), plus a source line.

## How it works

`render.py` (Python 3, Pillow only, no network, no clock, no randomness)
draws the broadsheet deterministically from the 50 verified stories in
`STORIES.md`. Running it twice writes byte-identical PNGs.

`main.ts` (Node, standard library only) copies `entry.png` to
`/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png` outside the
grader) and verifies it before returning: PNG magic, 1024x1024
dimensions, size within the 1 MiB gate, and the exact sha256 above.

## Verification

- 50 stories, each happened or first reported on 28 November 2026, with
  named sources in `STORIES.md` (Reuters, BBC News, AP, Al Jazeera, AFP,
  The Guardian, SCMP, Euronews, Gulf News, Fortune, Adobe, LiveScore,
  UKMTO, ZeroHedge).
- `python3 render.py` run twice: identical sha256
  `9d6adabd99fabe8895d3e97b9b13bac04abc9dd6b2bc8705e5e52c34b59fb4cb`.
- `main.ts` run locally writes `/output/entry.png` and passes its own
  verification (PNG magic, 1024x1024, under 1 MiB, sha256 match).
