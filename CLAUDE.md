# Golf Memorabilia Catalog Workflow

## Primary Goal

Analyze golf memorabilia images, identify likely autograph matches, organize items into useful collector categories, and generate a clean static HTML catalog.

Accuracy matters more than appearance. The catalog is the final presentation layer, but the research and organization should come first.

## Workflow Order

For every new batch of files:

1. Inspect all new images in the input folder.
2. Fix obvious image orientation issues.
3. Identify the memorabilia item type.
4. Assign the item to a catalog category.
5. Analyze visible autographs.
6. Research likely autograph matches.
7. Save structured item data.
8. Regenerate the static HTML catalog output.

## Important Rules

* Do not overwrite human-confirmed information.
* Do not treat AI autograph matches as confirmed.
* If an autograph is uncertain, mark it as AI Suggested or Needs Review.
* If an image is sideways, rotate it before using it in the catalog.
* Preserve the original image when possible.
* Use corrected copies in the output catalog.
* Group items by collector-friendly category, not just raw product type.
* Every generated output should be portable and work by double-clicking `index.html`.

## Skills To Use

Use the following skills when applicable:

* `skills/image-prep.md`
* `skills/autograph-research.md`
* `skills/categorization.md`
* `skills/catalog-generation.md`

## Output Requirements

Generate or update:

* `output/index.html`
* `output/data/items.json`
* `output/assets/images/`

The catalog should include:

* Search
* Filters
* Category grouping
* Responsive cards
* Detail modal
* Autograph suggestion badges
* Review status
* Storage location
* Notes
* Image gallery

## Main Categories

Use these category examples unless a better one clearly fits:

* Masters Pin Flags
* Masters Scorecard : Signed
* Masters Scorecard : Multi-Signed
* Masters Scorecard : Unknown / Needs Review
* Score Cards
* Tournament Flag : Signed
* Tournament Flag : Multi-Signed
* Golf Ball : Signed
* Photograph : Signed
* Program / Ticket : Signed
* Pin Flag : Signed
* Miscellaneous Memorabilia
* Misc

`Masters Pin Flags` is one category holding both single-champion and multi-signed
Masters flags; they are split into `Champions` and `Multi-Signed` sub-sections on the
category page (drive this with each item's internal `C_CHAMP` / `C_MULTI` marker, which
`SUBCATEGORY` maps to the sub-section label). `Score Cards` holds signed scorecards
(e.g. Augusta National Golf Club scorecards), including ones where the signer is not yet
identified. `Misc` is the catch-all for items that don't fit a specific category or
still need to be broken out individually.

## Category Rules

Use the most specific useful category.

Examples:

* A Masters flag signed by one known Masters champion:

  * `Masters Pin Flags` (Champions sub-section)

* A Masters flag with several autographs:

  * `Masters Pin Flags` (Multi-Signed sub-section)

* A Masters scorecard with one autograph:

  * `Masters Scorecard : Signed`

* A signed item where the player is unclear:

  * Keep the item type if known, but use `Unknown / Needs Review`

* A non-Masters tournament flag:

  * `Tournament Flag : Signed` or `Tournament Flag : Multi-Signed`

## Review Statuses

Use:

* Unknown
* AI Suggested
* Needs Review
* Confirmed
* Rejected

## Final Instruction

When new files are added, analyze the new files, merge them into the existing structured inventory, and regenerate the catalog without deleting prior reviewed data.
