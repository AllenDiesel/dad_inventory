# Phase 001 - Static Golf Memorabilia Catalog

## Objective

Generate a portable, static HTML catalog of Keith Morgan's golf memorabilia from photos, with per-item data, categories, images, and owner-gated editing — no backend, works by double-clicking `output/index.html`.

## Summary

Built a Python generator (`build_catalog.py`) that is the single source of record. It preps images (EXIF + rotate + crop), assigns collector categories, records AI-suggested (never confirmed) autographs, and emits a multi-page static site plus `items.json`. Added login-gated editing, a new-image intake workflow, and per-physical-item splitting.

## Files Changed

- `build_catalog.py` — ITEMS data + build pipeline.
- `templates/index.html`, `templates/category.html` — page shells.
- `templates/catalog.css`, `templates/catalog.js` — shared styles + logic.
- `.claude/skills/image-intake/image-intake.md` — new skill.
- `output/**` — generated (index.html, category.html, data/items.json, assets/*).
- `resources/images/_analyzed/`, `resources/analyzed.json` — intake archive + manifest.

## Work Completed

- Multi-page: landing (welcome hero with Keith Morgan bio + `dad1.JPG`) → clickable category tiles → `category.html?cat=<slug>`.
- 44 items across 4 categories; data of record in `build_catalog.py`, mirrored to `items.json`, embedded via `assets/data.js` (works over `file://`).
- Image prep: bake EXIF, strip it; auto +90° CCW for pin flags (EXIF unreliable on top-down shots); `crop=(l,t,r,b)` to cut one physical item from a shared photo; orphan-image cleanup each build.
- One entry per physical item: 4 grouped PSA-badge photos split into 9 individual badge entries (independently filterable).
- Owner login (`kmorgan`/`tw97`, client-side gate only) → edit title/category/players/notes/status via `localStorage` overrides + "Export items.json".
- Review-workflow tags hidden from visitors; authentication + "AI SUGGESTED" honesty kept.
- Category pages sort cards by year descending.
- Intake workflow: `resources/images/` inbox → `_analyzed/`; build reports pending images.

## Current Status

Build is clean: 44 items, 44 images, 0 orphans, inbox clean. `catalog.js` passes `node --check`. Flags verified landscape/upright; badge crops verified single-badge.

## Open Items

- `FLAGS-OVERVIEW` (`rory.jpeg`) placeholder — split into per-flag entries once each is photographed individually.
- Confirm AI-suggested player identities; complete multi-signed flag signer lists.
- Verify PSA cert numbers / serials.
- Live-browser click-through not done this session.

## Next Steps

1. Browser test `output/index.html` (nav, modal, login/edit).
2. Process new inbox images as they arrive.
3. Consider `git init`.

## Notes for Next Session

- Never hand-edit `output/`; edit `build_catalog.py` / `templates/` and rebuild.
- Originals live in `resources/images/_analyzed/`; never overwrite them.
- Login is a convenience gate, not real security; edits are browser-local until exported.

## Session Updates

### 2026-07-01 - Session Summary

#### Changes Made

- Rebuilt catalog to the revised `CLAUDE.md` workflow (output/ layout, categories, items.json, image orientation).
- Went multi-page; added welcome hero, login-gated editing, year-desc sort, review-tag hiding.
- Analyzed 5 new images (PSA badges + flags overview); split grouped badges into 9 per-badge entries with crops.
- Fixed sideways flags (+90° CCW) via new `rotate` mechanism; added orphan cleanup and the `image-intake` skill.

#### Files Touched

`build_catalog.py`, `templates/*`, `.claude/skills/image-intake/image-intake.md`, generated `output/*`, `resources/analyzed.json`.

#### Validation / Testing

- `python build_catalog.py` → 44 items, 0 orphans, inbox clean.
- `node --check output/assets/catalog.js` → OK.
- Visual checks: flag orientation, 9 badge crops, card orientation via contact sheets.
- Not tested in a live browser (no browser tool available).

#### Open Questions

- Should `FLAGS-OVERVIEW` be broken out now or wait for individual photos?
- Is authentication status okay to keep public (currently yes)?

#### Next Recommended Steps

- Browser click-through of `output/index.html`.
- Continue improving per-item accuracy; process new inbox images.

## Next Session Prompt

Read:

- docs/project-log/CURRENT_STATE.md
- docs/project-log/phase-001-static-catalog.md

Then inspect:

- build_catalog.py (ITEMS + pipeline)
- templates/catalog.js (UI logic, login/edit, sorting, tag visibility)
- resources/images/ (inbox — any new photos to analyze?)

Current goal:

Keep the static catalog accurate and extensible; process new inbox images and regenerate `output/`.

## Suggested Commit Message

Not a git repo yet. If initialized:

`Add static golf memorabilia catalog: builder, multi-page output, login-gated editing, image intake`
