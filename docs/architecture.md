# Consumer boundary

The public analyzer package is built once by a normal CAD-CI dependency item. The candidate commit and package layout are pinned in modules/analyzer-package/dependency.yml. The wheel is installed in isolated temporary targets, never imported from a source checkout. Native capture and preview invoke the existing SolidCraft image. Offline report generation installs the same wheel on the host. Output is owned by SCons steps, not by a local change detector.

A standalone saved design is an analysis owner; a trajectory is one owner with separately discovered numbered checkpoint items. Local ci.yml provides the builder/dependency selection. Optional analysis.yml controls title/description and preview visibility/enablement. Pages consumes complete accepted durable output and compares adjacent snapshots offline using the analyzer. The initial renderer produces comparison pages and diff downloads; durable per-revision diffs and further stage separation are follow-up qualification work.

Generated native/JSON/PNG assets remain on the build branch. The site links to the immutable build commit rather than copying the evidence into gh-pages. Site rendering has no SolidCraft invocation. Generated scopes, freshness, selection and branch publication are shared CAD-CI concerns.

Initial tradeoffs: the released graph has one target per explicit item step and a linear step chain. Changes to the shared analyzer wheel or builder may invalidate all dependent steps. Root variables participate in all signatures. The initial explicit checkpoint structure avoids rerunning other saved designs on a normal input edit; fine-grained rule-only invalidation and cross-runner cache persistence still require qualification.
