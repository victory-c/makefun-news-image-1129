# makefun-news-image-1129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/victory-c/makefun-news-image-1129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/victory-c/makefun-news-image-1129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

The World in Brief — an original, deterministic editorial front page summarising seven world news stories reported on Sunday, 29 November 2026. A paper-and-ink palette, serif lead typography and custom geometric illustrations bring clarity to a densely reported day. Frozen edition: 11:50 UTC, not a claim to cover events after that cutoff.

## Run it

```sh
mkdir -p out
MAKEFUN_OUTPUT_DIR="$PWD/out" python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=dsps50bd&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>

## The edition

![The World in Brief — 29 November 2026](preview.png)

Spain's snap election leads the page. Six accompanying reports cover Russian strikes on Ukraine, Pakistan's announced Saudi deployment, Israeli unity talks, Taiwan's local-election aftermath, Google's Belgian data-centre pause and the Cross of Valour awarded to Ahmed al-Ahmed.

Every report is attributed in the image. [SOURCES.md](SOURCES.md) provides article URLs and explains the distinction between today's developments and earlier events referenced as context. No election winner, coalition agreement or troop arrival is invented.

## Runtime design

Python standard library only. The entry is rendered afresh, not downloaded or copied from a news image. It reads its own committed raster typeface atlas, draws all illustrations itself, antialiases at 2× resolution and writes a complete RGB PNG using a custom PNG encoder. There are no runtime font, browser, image-library, model, shell, network or clock dependencies.

The root main.py inserts its own repository directory into sys.path, so the grader's `python3 -P -s /bot/main.py` works with an unrelated working directory. Repository access is read-only; the sole output is `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`). Dimensions are 1024 × 1024, with a hard 1 MiB size assertion.

## Development and verification

Run `python3 -P -s tests/test_entry.py` for stdlib-only structural, layout, PNG-integrity and determinism tests. Development tools are not imported by the entry.

`tools/build_type.py` optionally rebuilds the committed glyph atlas using Pillow and locally installed DejaVu fonts. Pillow is a development-only dependency. The renderer does not require it. The atlas is typeface data, not executable library code; its separate license is in `assets/FONT-LICENSE.txt`. All Python renderer code, illustrations and layout are original to this entry.

`tools/browser_check.mjs` optionally exercises the preview in an installed Chromium headless shell, checks image decoding and layout at 1024 and 300 CSS pixels, and takes screenshots. Its paths and output directory are supplied explicitly as command-line arguments.

`python3 tools/sandbox_check.py --sudo --output "$TMPDIR/news-sandbox-new"` archives the current git commit into a new directory, mounts it read-only in the kit's pinned Python container and runs twice as UID 65534 with no network, an empty environment, a 512 MB limit and a 60-second timeout. It checks both results against the committed preview and retains its artifacts. Omit `--sudo` when your user can access Docker directly. Use a fresh output path for every invocation.

See [VERIFICATION.md](VERIFICATION.md) for observed results and the limitations of the available image-review tools.

Local pre-submit checking is not a news-quality grade. This competition has no local grader. Transcript checks require the recorded session and run metadata; the outer recording wrapper bundles those after the build session ends. No registration, submission, fee payment or funds movement is performed by this program.

## License

MIT (SPDX: MIT) for code and original illustrations. DejaVu-derived glyph masks retain the notice in `assets/FONT-LICENSE.txt`. News facts are paraphrased with source links; no article photographs or downloaded editorial art are used.
