# User manual

## 1. Start a project

Create a repository from template.cad.analysis-project using only the default branch. Clone it. Install Python 3.12, Git, Docker and extended Hugo 0.169.0 for local builds. CI installs these automatically. GitHub Pages: Settings > Pages > Deploy from a branch > gh-pages / (root), after the first successful publication.

## 2. Add a model

Use one directory per design under models/<id>/ (lowercase slug). Remove the template example if not needed.

~~~text
models/my-model/
  README.md
  analysis.yml
  revision.yml
  revisions/
    001-baseline.sc
~~~

Save the actual native SolidCraft file. Configure analysis.yml:

~~~yaml
enabled: true
title: My model
description: Design purpose
step_previews: false
~~~

Set enabled: false to omit that owner from the next build. Its revision administration must still be valid.

## 3. Record a revision

Do not overwrite an accepted checkpoint. Save the next native state of the same lineage, for example revisions/002-clearance.sc. Update revision.yml in the same commit:

~~~yaml
revisions:
  - id: 001-baseline
    parent: null
    date: "2026-11-29"
    summary: Import original model.
  - id: 002-clearance
    parent: 001-baseline
    date: "2026-11-30"
    summary: Increase clearance at the mounting hole.
~~~

Dates are recording dates, not inferred creation dates. This is an example, not a second actual design. Use optional source fields repository, commit, path and blob for imported baselines. The register checks the source blob. Independent designs must not be presented as one continuous revision history.

## 4. Run and inspect analysis

Open a PR to validate changes. On main, the Analysis workflow publishes after successful analysis. Use Actions > Analysis > Run workflow for an explicit rerun.

For a fresh local checkout, in an isolated Python environment:

~~~sh
python modules/pipeline/setup.py
python modules/pipeline/analyze.py
python modules/pages/render.py build/site-source build/site --repository OWNER/REPO --verify
~~~

Use a clean build directory for each run. Setup imports externals into ignored ext/ and installs the pinned wheel. Do not delete external local edits. See the developer manual for updates.

View build/site/index.html through a local static server or download the analysis-site-preview artifact. The published site shows the recorded revision history, design overview, feature-by-feature construction, sketches, parameters, assembly and measured differences. At the top of each revision page, download the complete analysis ZIP, the analysis Markdown, or the AI reconstruction context Markdown. The ZIP includes reports, sketches, native previews and capture evidence, plus the revision register; the native .sc is a separate download. The context includes exact evidence for AI-assisted reconstruction. The Repeated design structures section identifies similar features, regular spacing and candidates for shared parameters or patterns. The complete analysis ZIP also includes recognition.json. These findings are hypotheses for review, not automatic model edits or proof of design intent.

## 5. Interpret results

Revision descriptions record human intent; the analyzer measures native changes. A feature ID is not a permanent identity across unrelated files. Review warnings, omitted fields and unsupported sketch curves. A report is not geometric equivalence certification. Set step_previews: true in analysis.yml to generate native timeline views for every step of each saved checkpoint. Default is false. The compact gallery near the top links every native image and a dedicated full-size construction-steps page; they show the model rolled to each feature, not the original editing session. Sketch-only states may show outlines rather than solids; rolled-back entries are identified without advancing beyond the saved marker. Native images are auto-fit per step. The extra render work increases build time; start with small designs. PNGs and a step manifest remain on build, not gh-pages.

## Software configuration

The project root contains [runtime.yml](../runtime.yml) (released SolidCraft Docker image and expected engine version) and [dependencies.repos](../dependencies.repos) (exact analyzer checkout). Edit these files in a PR rather than changing the Python code. The image tag and SolidCraft version are distinct versions; consult [the runtime releases](https://github.com/brainboxemb/docker.cad.solidcraft/releases) for a matching pair. The build rejects moving image tags and checks both the installed analyzer's supported engine version and the actual native CLI version before analyzing models. A new engine version may require a qualified analyzer update first. The actual engine version and selected image are recorded in the build's project.json. No local SolidCraft installation is needed for the Docker build.

The shared CAD Pages appearance is supplied by the pinned analyzer package, following the [Hugo/Hextra styling baseline](https://github.com/brainboxemb/meta.cad.solidcraft/blob/main/docs/hugo-pages-styling.md). Light and dark themes remain available. No project-local stylesheet is needed.

## Optional Forge reproduction

Set `forge_reproduction: true` in a model owner's `analysis.yml` to generate and execute an ordinary Forge `model.py` from supported native history. The default is false; disabled owners do not request the optional toolchain. The existing model page links the Forge reproduction result, including available code, replayed native file, preview and verification evidence. A `pass` requires native measurement/history checks and independent bidirectional sampled surface comparison (0.05 mm tolerance, 0.02 mm STL chord). The page and archive contain surface.json and both directional metrics. This is not exact BREP equivalence. Unsupported histories and blocked execution are explicitly reported. Original constraints and semantic parameter sharing are not automatically recovered. The example assembly leaves this option disabled; a real single-body consumer exercises the positive case.

With reproduction enabled, the analyzer also automatically considers supported parameter-sharing improvements. The independent reproduction stays unchanged; the separate review section records the recognized families, chosen candidate, default verification and controlled edit. No additional settings are required. No suitable candidate is reported as `no_candidate`, not as a failure of the independent reproduction. The bounded policy combines up to four supported diameter families and automatically compacts supported progressive sketch/extrude series into ordinary Forge loops. The review qualifies combined default geometry and independent edits of the selected diameters, and reports code reduction. Profile dimension and count edits remain unqualified; original design intent is not recovered.

Where supported, the analyzer also reuses measured mirrored sketch profiles using local coordinate sign transforms. Mirror-only candidates may qualify default geometry without any diameter edit trials. The review records actual recognized families, verification scope and available files. No extra settings or model-specific recipe are required.
