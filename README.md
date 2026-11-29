# CAD analysis project template

Saved SolidCraft designs in, analysis reports and GitHub Pages out. The analyzer is a separately installed Python dependency. This template has no SCons, CAD-CI configuration, cache engine or per-revision CI items.

```text
analysis/
  example/
    analysis.yml    # optional
    model.sc
  display-frame/
    analysis.yml
    revisions/
      001-base.sc
      002-holes.sc
modules/
  analyzer-package/
  analyzer/
  pages/
.github/workflows/analysis.yml
```

An owner may contain one model.sc or numbered revision files, never both. Numbered revisions declare a single saved lineage. Unrelated designs use separate owners.

Optional owner-local analysis.yml:

```yaml
enabled: true
title: Display frame
description: Analysis of the frame.
```

Set enabled: false to omit that owner from the next build and its published output. Missing settings default to enabled. Every run rebuilds enabled owners; there is deliberately no automatic cache or stale-result reuse. Disabled owners are not deleted from the source branch.

Push to main or manually run Analysis. The workflow analyzes enabled owners with the pinned analyzer package and SolidCraft runtime, produces reports and previews, then publishes successful output to build/main and a Hugo/Hextra site to gh-pages. The site links to immutable build evidence, not duplicated native files. PRs validate without publishing. For Pages choose Deploy from a branch, gh-pages / (root). Public build output includes native files and raw evidence; do not commit confidential designs.

The analyzer dependency pin is an exact qualified candidate commit, not a formal release. See docs/plan.md for remaining qualification.
