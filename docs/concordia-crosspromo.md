# Concordia cross-promotion (artificial-gravity-calculator.html)

`artificial-gravity-calculator.html` is a spin-gravity calculator and reference that uses **Concordia** (https://concordia.davidveksler.com/, David's browser-explorable 1 g settlement design study; repo `~/Projects/Habitat`) as its worked example. The page must stay fully useful without a click out. Built 2026-10-14 from a spec that is now deleted; this file keeps what the spec knew and the page cannot show.

## Honesty contract

- Concordia is a **design study set in 2045**, never "planned", "proposed by" or "will be built". Every Concordia number carries the `design value` tag (`.dv`, one style). The disclosure sits in the masthead and the Explore block.
- Concordia numbers come only from Habitat `docs/site/facts.md` sections 2, 5, 15 and `site/js/widgets/core.mjs`; if they disagree with the live site, the live site wins. Leave out its economy and backstory (AGI, charter, dividends).
- Real physics and history carry primary sources (listed in the page's Sources section). Anything unverified is left out, not shipped as an anchor: von Braun wheel and Nautilus-X figures, Island One shield mass and diameter beyond "about a mile round", Island Three rpm, the Gemini XI rotation rate, the vector form of the Coriolis term.
- Never embed or iframe the simulation (WebGL, heavy). Plain links, no `nofollow` (same owner). At most one Concordia link per section (two per field-guide card); extras only in the Explore block and the Quick Reference line.

## Outbound link shape and measurement

Link the clean canonical URL: `https://concordia.davidveksler.com/<path>` with only the parameters the scene needs, then the `#fragment`. No `utm_` parameters (changed 2026-12-15; `scripts/check_concordia_links.py` fails on them). Search Console reported none of the five tagged data-centers URLs checked as known to Google on that day, and the target page itself had never been crawled, although Google had crawled the Starlink sheet that links to it. The tags may not be the cause, but the clean URL removes the doubt and costs nothing: referring visits are counted by referrer host with `python scripts/analytics/search-kpi.py` in the Concordia repo. Also track organic entries on the primary query "artificial gravity calculator" in Search Console (baseline in `seo-progress.md` once the page is live).

## Volatile facts (re-verify on each freshness pass)

| Fact | Rot | How |
| --- | --- | --- |
| Concordia deep links (`viewpoint`, `chapter`, `overlay` ids; `/discover/`, `/science/`, `/glossary/#slug`) | Months (site under active development) | `python3 scripts/check_concordia_links.py [--live]` (reads `~/Projects/concordia-space-habitat/site/data/sim-index.json`; set `HABITAT_REPO` to override) |
| Concordia design values (radius 2,500 m, 0.0626 rad/s, sky 450 m, metro 2,455 m, air-pressure ratios) | Slow (canon change) | Diff `docs/site/facts.md` sections 2, 5, 15; re-run the page's acceptance values (below) |
| Historical designs, comfort limits | Stable | Source links only |

The page's `spinDesign`, `comfortBand`, `metroWeight` and `gravityAtHeight` are ported from Habitat `site/js/widgets/core.mjs` with the same names so the two stay diffable. Acceptance values the port must reproduce: `spinDesign(2500, 1)` gives 0.598 rpm, 100.3 s, 156.6 m/s, 0.072 % gradient, 0.0179 g Coriolis; `spinDesign(10, 1)` 9.46 rpm, 18 %, 0.283 g; `spinDesign(224, 1)` 2.00 rpm, 46.9 m/s, 0.80 %; `metroWeight(100, 'antispinward')` 0.658 g, `metroWeight(90, 'spinward')` 1.326 g; gravity at 0, 250, 450, 1,000, 1,250, 2,000, 2,500 m up 0.999, 0.899, 0.819, 0.599, 0.500, 0.200, 0.000 g. In a browser they are on `window.spinChart`.

## Verified corrections to the original spec (source wins)

- Hall's SpinCalc column is **minimum** tangential velocity, not maximum; Gilruth's row carries "optimum 2 rpm".
- SP-413 gives the torus tube diameter (130 m) and six 15 m spokes in chapter 5; shield 9.9 Mt, 4.5 t/m², described as passive and rotated far below 1 rpm or not at all (not strictly "non-rotating").
- O'Neill 1974: 7.5 t/m² is the averaged surface density of the structure, not a separate shield; Table 1 radii 100, 320, 1,000, 3,200 m, periods 21, 36, 63, 114 s.
- Globus and Hall do not use the phrase "universally agreed" for 2 rpm, so the page does not either. NSS's Island Three page does not quote *The High Frontier* or give an rpm.
- The wording "absence of gravitation" for Bernal 1929 was not found; the page says the 1929 globe is generally described as non-rotating and that the book text was not checked.

## Files

`artificial-gravity-calculator.html`; `images/artificial-gravity-calculator.png` (og, from `python3 scripts/render_og_artificial_gravity.py`, which redraws the live chart); `images/concordia-park-800.webp`, `images/concordia-sky-800.webp` (Concordia's published hero stills, 800 px); `scripts/check_concordia_links.py`.

## Open follow-up (not part of this build, behind David's deploy gate)

Done 2026-10-30: `/science/artificial-gravity/` links to `#tolerance` and `/station/generations/` to `#designs` on this page. The same run added five Concordia deep links to `space-habitats-life-support.html` and six links back from Concordia to that sheet and this one (registry: `~/Projects/seo-crosslinking/crosslinks.tsv`, phase P6). Inbound links from Concordia carried UTM tags until 2026-12-15 and are clean since.

## Original graphics (2026-10-24)

The sheet embeds a masthead diagram, a live rotor section driven by its existing
calculator results, six shared reference plates and eleven distinct field-guide
illustrations. Reference plates come from the sibling Habitat repo's
`scripts/site/build-editorial-graphics.py`; the published sheet has no runtime
dependency on that repo. Figures explicitly identify conceptual drawing scales
and the pressure model. The original formulas and historical tables remain.

- Rebuild: `python scripts/build_gravity_illustrations.py` (`HABITAT_REPO` can
  override the sibling checkout); `--check` verifies the embedded drawings.
- Browser acceptance: start `python -m http.server 8765`, then run
  `python scripts/check_gravity_illustrations.py`. It checks live presets, edits,
  invalid-input preservation, SVG label bounds, duplicate IDs, page overflow and
  serious/critical accessibility findings at 360 and 1440 pixels in both themes.
  Screenshots and the report go to `.visual-qa/gravity-illustrations/`.
- Scrolling illustrations and existing reference-table containers accept keyboard
  focus on narrow screens. No animation or remote runtime asset is required.

## Diagram improvements (2026-11-04)

The masthead and eleven field-guide diagrams were edited from their existing SVG
references with the built-in image API. They retain the original subjects, labels
and explanatory layouts. They are scientific diagrams, not newly imagined orbital
environments. The original masthead and live-rotor rotation arrows opposed the
rightward bottom velocity; both now show counterclockwise rotation. The force label
in the masthead sits beside the orange inward arrow.

Published assets are lossless WebP under `images/artificial-gravity/`. A transparent
human symbol also replaces the stick figures in the native reference plates and
live rotor. The numeric text, chart curves and calculator outputs stay native SVG.
The four-radius plate's people stand on the midpoints of its existing floor curves.
Prompts, input selectors, dimensions and provenance: `design/gravity-art/manifest.json`.
Repeatable import/encoding procedure: `design/gravity-art/README.md` and
`scripts/prepare_gravity_art.py`. Browser acceptance also checks image decoding,
SVG symbol assets and the Titan deep link. Future changes follow the same deploy gate.

The counter-rotation field-guide card links to Titan's
`/system/spin-gravity/#why-the-drums-come-in-pairs`, with the standard
`titan_crosspromo` UTMs and `utm_content=gravity-counter-rotation`. The paragraph
identifies Long Passage as a fictional ship and uses its 56 m / 3 rpm / 0.56 g
worked design. Owning sources: sibling `titan-2095/content/explainers/spin-gravity.md`,
`assets/data/vehicles.json`, and the route/heading generators in `scripts/site/`.
Source and heading were checked on 2026-11-04. A live Chromium visit returned HTTP
200 and found the exact `why-the-drums-come-in-pairs` heading. The web-fetch tool
could not access the destination, so browser verification supplied the live check.

Published with David's approval on 2026-11-04: content commit `62d9728`, Cloudflare
version `06b83b00-5768-4211-a0ea-d593721b817e` at 100%. The guarded deploy passed
345-path parity and live verification. Acceptance against the public calculator
passed image decoding, calculator edits/presets/invalid input, the Titan link,
and mobile/desktop layout and accessibility in both themes.

## Data centers in space cluster (2026-11-14)

Six sheets link to Concordia's present-day research page `/research/data-centers-in-space/` (not a design-study page, so the "design value" tag does not apply): `ai-datacenter-infrastructure.html` (`#conditions`), `ai-infrastructure-numbers.html` and `datacenter-power-chain.html` (`#ceiling`), `datacenter-cooling-thresholds.html` (`#radiator-size`), `starlink-satellite-anatomy.html` (`#state-of-play`), `orbital-rockets-comparison.html` (`#launch-threshold`). The page links back to nine deep sections of these sheets. `scripts/check_concordia_links.py` now accepts `/research/` paths. Registry: `~/Projects/seo-crosslinking/crosslinks.tsv`, phase P6.

## Search links (2026-12-15)

Five contextual links: the O'Neill page from this calculator's design list (was the glossary) and from the rotating-habitat row of `space-habitats-life-support.html`; the leak-time page from that sheet's cabin-pressure row; the skyhook page from `rocket-equation-calculator.html` (tethers) and `rockets-and-spaceflight.html` (Beyond). `/science/oneill-cylinder/` is new: deploy Concordia before this site, and run `python scripts/check_concordia_links.py --live` first, which fails while the page is missing.

## Photorealism guide (2026-12-21)

`photorealism-blender-threejs.html` uses Concordia as its case study (rendering and performance, so the "design value" tag does not apply). Concordia's `/about/#performance` section links back to it.

- `photorealism-blender-threejs.txt` is the twin to give coding agents. It is generated from the HTML by `python scripts/build_agent_text.py`; never edit it. The site build fails when it is stale.
- Figures come from the Concordia repo: `docs/18_qa_performance.md`, `docs/performance/`, `docs/08_visual_fidelity.md`, and `docs/specs/` (aerial-photorealism, exterior-longrange-photoreal, exterior-realism, tree-closeup-realism, ascender-photoreal, near-detail-pass, express-cabin, express-interior-photoreal, character-regen, habitat2100-performance-study), plus `docs/launch/spinward-look-gap.md` and `spinward-style-gap-audit.md`.
- Code blocks were run on 2026-12-21: Three.js 0.188 (Chromium, RTX 3060), Blender 4.5.10 LTS, Playwright. Re-run them when the version table is refreshed; that table rots with each Three.js release.
- Images: `images/photorealism/` (Concordia stills and QA pairs). OG card: `python scripts/render_og_photorealism.py`.
- Deploy this site before Concordia, or the About link returns 404.

### Screenshot map for a future refresh

The following maps the eight figures in `photorealism-blender-threejs.html`. Paths in the first column are relative to this repo; Concordia paths are relative to `~/Projects/concordia-space-habitat`. The five viewpoint IDs are linked from the figures themselves and defined in Concordia's `src/viewpoints.ts`. They identify the intended scene, but do not establish the original capture settings or guarantee the same framing in a newer build.

| Cheatsheet image | Concordia viewpoint or QA pose | Notes |
| --- | --- | --- |
| `images/photorealism/street.webp` | `street-first-light` | Opening figure; also the source for `images/photorealism-blender-threejs.png` via `scripts/render_og_photorealism.py`. |
| `images/photorealism/shipyard.webp` | `shipyard-open-section` | Shipyard open pressure section. |
| `images/photorealism/cabin.webp` | `ascender-cabin` | Ascender cabin interior. |
| `images/photorealism/farm.webp` | `farm-grow-deck` | Farm grow deck. |
| `images/photorealism/express.webp` | `express-interior` | Axial express interior. Use the reported pose in scripts/express-interior-views.mjs to hold car 2 at the port. |
| `images/photorealism/leaf-light-pair.avif` | Tree close-up QA, C2 | Historical lighting comparison; `scripts/tree-closeup-views.mjs` defines the C1 to C4 custom poses and compares `foliageLight=legacy` with current lighting. `docs/specs/tree-closeup-realism-spec.md` documents the C2 crop. The panel matches the composition of `docs/img/tree-closeup/t1-c2-crop.avif` after resizing. The link carries the C2 pose based at `underframe-entrance`. |
| `images/photorealism/lod-match.avif` | Tree LOD QA at `groundside-park` | The documented three-way columnar comparison is `docs/img/tree-closeup/columnar-lod-match.avif`; `scripts/tree-lod-match-qa.mjs` sets up the isolated tree row. The cheatsheet file is not byte-identical to that sheet, so its exact crop or encoding is unverified. |
| `images/photorealism/terrace-pair.webp` | Public realm QA, `pr-cafe-terrace` | `scripts/poses/public-realm.json` defines the custom pose; `docs/specs/public-realm-spec.md` documents the before/after capture and terrace sheet. Capture at 10050.36 s with publicRealm off then on. Link via residential-street with the full pose. |

The last three figures illustrate historical before/after or LOD comparisons. A future refresh must retain the controls and the meaning of their captions, or update the captions to match newly captured evidence. Do not replace them with a single current viewpoint screenshot.
