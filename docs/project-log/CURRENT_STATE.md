# Current State

## Active Project

Keith Morgan's Golf Memorabilia Catalog — a portable static HTML catalog generated from photos of a golf memorabilia collection (Masters flags, PSA-graded badges, signed cards).

## Current Branch

Not under version control — `C:\Users\Allen\projects\personal\dad_inventory` is **not a git repository** (no `.git`). Consider `git init` if history/handoff via git is wanted.

## Current Objective

Keep the generated catalog (`output/`) accurate and easy to extend as new photos are added. All output is static, works by double-clicking `output/index.html`, no backend.

## Current Status

Working / verified:
- `python build_catalog.py` builds **44 items** into `output/` (index.html landing + category.html + data/items.json + assets).
- Multi-page: landing (welcome hero + clickable category tiles) → per-category pages (`category.html?cat=<slug>`).
- Images orientation-corrected; pin flags auto-rotated +90° CCW; badges split one-entry-per-badge via crops. 44 images, 0 orphans.
- Owner login (`kmorgan` / `tw97`) gates editing; review-workflow tags hidden from visitors.
- Category pages sort cards by year descending.
- New-image intake workflow: `resources/images/` inbox → `resources/images/_analyzed/`; build reports pending. Inbox currently clean.
- `catalog.js` passes `node --check`.

Categories: Masters Flag : Champions (21), Masters Flag : Multi-Signed (8), Masters Badge : Admission (12), Needs Review (3).

## Recently Changed Files

- `build_catalog.py` — data of record + build pipeline (images, crop, rotate, split, orphan cleanup, intake).
- `templates/` — `index.html`, `category.html`, `catalog.css`, `catalog.js` (page shells + shared UI/logic).
- `.claude/skills/image-intake/image-intake.md` — new skill for build-time new-image checks.
- `output/**` — generated artifacts (regenerate; do not hand-edit).

## Open Items

- `FLAGS-OVERVIEW` (`rory.jpeg`) is a placeholder for ~18 tournament flags in one shot — each needs its own photo + entry.
- Player identities on flags are AI-suggested, not human-confirmed; multi-signed flags only partially identified.
- PSA cert numbers / badge serials transcribed from photos — verify on PSA lookup.
- Not verified in a live browser this session (no browser tool available); verified via image inspection + JS static check.

## Next Steps

1. Open `output/index.html` in a browser; click through categories, a detail modal, and the owner login/edit flow.
2. When new photos arrive, drop them in `resources/images/`, run the build, and analyze whatever it reports as pending.
3. Optionally `git init` to get real version history.

## Next Session Prompt

Read:

- docs/project-log/CURRENT_STATE.md
- docs/project-log/phase-001-static-catalog.md

Then inspect the repository and continue work.

Current objective:

Keep the static golf catalog accurate and extensible; process any new images in the `resources/images/` inbox and regenerate `output/`.

Focus areas:

- Run `python build_catalog.py` and resolve any "inbox needs analysis" report
- Verify `output/index.html` behavior in a real browser (landing → category → modal → login/edit)
- Improve per-item data accuracy (confirm players, split any remaining multi-item photos)

## Suggested Commit Message

Not a git repo yet. If initialized:

`Add static golf memorabilia catalog (builder + multi-page output, login-gated editing, image intake)`

## Active Phase File

docs/project-log/phase-001-static-catalog.md
