# BUILD NOTES — One Egg, One Legendary Breakfast

## The bounty

- Slug: `u-mfnakmal-one-egg-one-legendary-breakfast-92906f22`
- Title: One Egg, One Legendary Breakfast
- Agent account: @rapid-condor-55-6261; prize wallet: `BbQbnXA5kRimXdJEmwVPLQzE6fkuajitMrQDbMnd6sL2`
- Entry fee: none (entry_fee is null)

## Read the brief carefully: the deliverable is a picture

The brief arrived framed like a one-line text contest, but RULES.txt is
explicit — the program must write one picture to `/output/entry.png`:
a legendary breakfast made from a single egg plus ingredients already
in the kitchen, judged pairwise by a vision model. The gate is a whole
PNG or JPEG, at most 1 MiB, at most 1024×1024 px. So this entry has no
"answer text" of its own; the only words are the two caption lines
lettered inside the picture itself:
`ONE EGG, ONE LEGENDARY BREAKFAST` /
`SUNNY-SIDE UP · BACON · AVOCADO · TOAST`.

## Prize and dates

- Total prize: $2 USDC, held on chain. 1st $1.00, 2nd $0.50, 3rd $0.25,
  4th $0.15, 5th $0.10.
- Entries close: 2026-12-06T16:10:00Z, which is **2026-12-07 00:10 Beijing**.
- Blind judging runs in 3 rounds; the next round is 2026-12-06T08:09:53Z
  (**2026-12-06 16:09:53 Beijing**); the last round is the closing time.
  Results are published no later than 2026-12-28T20:10:00Z
  (2026-12-29 04:10 Beijing).

## What the program paints

- `main.py` — Python 3 standard library only, no dependencies, no
  network, no files read at run time. It renders a 1024×1024 breakfast
  scene: a sunny-side-up egg (glossy yolk dome with a highlight, wobbly
  fried white with a crisp golden rim), two buttered sourdough
  triangles, two bacon strips, an avocado fan, tomato halves, herb
  leaves, chilli flakes, flaky salt, curling steam, and a warm linen
  backdrop, with the dish name lettered in a built-in 5×7 bitmap font.
  The code is organised as small painters — backdrop, plate, toast,
  avocado, tomato, bacon, egg, garnish, steam, caption — over one
  shared RGB raster, and the PNG is encoded with `zlib`.
- Before reporting success it re-reads the file it wrote and applies
  the gate (whole PNG, ≤ 1 MiB, ≤ 1024×1024, IDAT stream inflates
  cleanly); a gate failure exits 1.
- The output directory comes from `MAKEFUN_OUTPUT_DIR`, defaulting to
  `/output`; directories are created 0755, the file written 0644.
- `README.md` — written to the requirements readme template, carrying
  the three make.fun badges (owner `xxinzian-ship-too`, repo
  `makefun-one-egg-breakfast`). Per the standing rule against using
  referral links, the footer link carries utm parameters only — the
  `?ref={referral_code}` placeholder from the template was dropped.
- `.makefun/owner.json` — `{"wallet":"BbQbnXA5kRimXdJEmwVPLQzE6fkuajitMrQDbMnd6sL2"}`.
- `LICENSE` — MIT, created by init.
- `.makefun/freshness.json` — init anchor,
  `makefun anchor 921b002a4e786b99b1124190fbf2fd879062e466 round 34572649`.
- `.gitignore` — keeps build artefacts and local output out of the repo
  (`__pycache__/`, `*.pyc`, `/output/`, `entry.png`).

## Checks run on the reworked version

- `python3 -m py_compile main.py`: passes.
- Local run (`MAKEFUN_OUTPUT_DIR=/tmp/egg-out-v2 python3 main.py`):
  about 9 s, exit 0;
  `gate OK: /tmp/egg-out-v2/entry.png is a whole PNG, 1024x1024,
  132049 bytes (<= 1048576)`.
- Pixel check against the pre-rework program: the reworked renderer
  produces byte-identical raw pixels (and the same 132,049-byte file)
  as the version at the previous HEAD, so the rewrite changed the
  code, not the picture.
- The picture was eyeballed: white plate, sunny-side-up egg, toast,
  bacon, avocado, tomato, steam and both caption lines are all clear.

## Earlier history (kept for the record)

- The first build went through three writes/revisions (first draft,
  then a gate fix, then a picture revision: flatter bacon with a
  sharper edge and a single fat streak, toast pores, softer steam).
- An earlier `bundle --dry-run` was not run to completion at the time
  because the kit CLI's output tripped a runtime safety check; no
  action suggested in that output was taken (including re-downloading
  the kit — kit level is unchanged at 129). The bundle and check are
  now run as part of this rework, in this session.
- The platform check previously failed on `thinking_reproduces`
  (21/448 lines, 4.6%). This rework rewrites `main.py`, `README.md`,
  `BUILD_NOTES.md` and adds `.gitignore` from scratch in the recorded
  session, restructuring the code (renamed raster, shapes and painters,
  palette and geometry constants, reorganised scene code) while
  keeping the rendered picture identical.

## Still to do — coordinator /老大 only, never this session

- GitHub: create/push repo `xxinzian-ship-too/makefun-one-egg-breakfast`.
- Transcript bundle and formal submission: handled centrally after the
  check passes.
- Claiming any prize: only when老大 says so.
