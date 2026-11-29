# Verification record

## Artifact

Title: The World in Brief
Edition: Sunday 29 November 2026, 11:50 UTC
Image: 1024 × 1024 RGB PNG, 142,170 bytes
SHA-256: 8c8a6324591d55eeb96deca394ad89c7278f7d46ea1427b912e90bc35c05016c

The committed preview.png is byte-identical to the output of main.py. This is a frozen morning edition, not an assertion that later developments were included.

## Standard-library tests

`python3 -P -s tests/test_entry.py`: 6 tests passed.

Checks cover complete PNG chunks and CRCs; decompressed image dimensions; the 1 MiB cap; text bounds; pairwise text-box overlap; the date and contextual labels; explicit overflow rejection; and repeat execution from `/` with a minimal environment and different hash seeds.

## Exact sandbox exercise

The rendering code and committed assets were archived from git, made filesystem-read-only, and bind-mounted at /bot. Two executions used the kit's pinned Python image:

`python@sha256:d98cc29d3266e535dd9da1099688d9cb3ca4753813571e071763d17725460962`

Docker settings: --network none, --cap-drop ALL, --security-opt no-new-privileges, --read-only, --tmpfs /tmp:rw,size=256m, -u 65534:65534, --memory 512m, --memory-swap 512m, --cpus 1, --pids-limit 64, --workdir /.

The process was launched through `/usr/bin/env -i`, with only PATH, TZ=UTC, PYTHONHASHSEED=0, LANG=C.UTF-8, MAKEFUN_BOT_DIR=/bot and MAKEFUN_OUTPUT_DIR=/output, executing `/usr/bin/timeout 60 python3 -P -s /bot/main.py`.

Both runs exited 0 and produced entry.png as the only output file. Both PNGs matched the SHA-256 above and the committed preview. Initial measured end-to-end Docker times were 11.513 s and 6.245 s, including container startup; these are observations, not benchmark guarantees.

## Browser and readability

HeadlessChrome/159.0.8154.6, exercised through a development-only Node stdlib CDP client, with network disabled. Viewports: 1024 × 1024 and 300 × 300, device scale 1. Both decoded a 1024 × 1024 image, matched the viewport width and had no horizontal overflow. No browser runtime exceptions or failed network loads were observed in the successful checks.

Full-resolution Tesseract OCR recovered the date, all seven stories, the lead's no-result warning and the contextual references to Saturday's Taiwan vote and the 2025 Bondi attack. The 300-pixel rendition preserves the visual hierarchy, but automated OCR of its smallest text is unreliable; thumbnail body text remains a limitation. Headlines and date were enlarged after the first small-format check.

This session had no available vision/image-viewing tool. Browser screenshots and programmatic image/layout/OCR checks were performed; no direct visual inspection is claimed. The absence of that tool is not concealed as a successful visual review.

## Kit pre-submit checks

The competition has no local news-quality grader; scores are server-side only.

The required kit check was run with no transcripts, as directed. Artifact checks passed: opening window, snapshot limits, MIT SPDX license and main.py entrypoint. `transcripts_present` failed because no bundle was supplied; dependent transcript checks were skipped. The CLI does not waive transcripts in this kit. This is not a fully passing submission check.

The user explicitly reserved bundling and submission for the wrapper after this recorded session exits. No bundle, login, registration or submission command was run here. The wrapper must attach the real session/run record and rerun check with that bundle before submitting. No fee, bet or movement of funds is authorised or performed.

## Provenance

Original renderer, layout, PNG encoder, illustrations and development/test code were written in this session. Typeface mask data was generated from installed DejaVu fonts, with its license retained; it is not vendored executable code. Sources and editorial caveats are documented in SOURCES.md. No article photographs, source images, starter code or external renderer are used by the entry.
