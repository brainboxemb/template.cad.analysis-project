# Developer manual

## Repository ownership

| Repository | Responsibility |
| --- | --- |
| template.cad.analysis-project | Reusable consumer layout, integration, workflow, manuals |
| 2026-011-03.cad.solidcraft-model-dev | Actual model development, native revisions and reconstruction experiments |
| 2026-011-02.cad.solidcraft | Qualified reusable model catalog |
| tool.cad.analyzer | Public analysis, native inspection, reports, diffs, step visualization |
| lib.py.solidcraft.forge | Public Forge modeling API |
| tool.cad.reference | Versioned native CAD API contracts |
| docker.cad.solidcraft | Native engine runtime |
| lib.py.cad.verification | Independent geometric verification |

## Where to change what

For a model change, update that owner's native checkpoint and revision.yml in the model-development repository. For a generic analysis or feature screenshot change, work in tool.cad.analyzer, qualify against its native integration tests and then update the external pin. For reusable workflow or consumer layout changes, work here first, qualify the example, and propagate to the consumer through a focused PR. Do not vendor analyzer code or duplicate runtime/verification ownership. Do not copy model-specific experiments back into the template.

## External software

dependencies.repos contains the exact analyzer Git commit. modules/analyzer-package/dependency.yml records expected wheel version/layout. Update the pin only after native qualification. Use vcs2l to import into ext/. Check the external checkout for local edits before reconciling; do not silently discard them. Build the wheel and verify metadata. CI starts clean; local runs use the same Python entry points. The pinned native image and expected SolidCraft version are configured in root runtime.yml. The pipeline validates the exact released image tag, compares the expected version to the installed analyzer's supported version, and invokes the analyzer's native CLI version check before inspection. The verified runtime is included in project.json. Update a compatible pair in a PR; a runtime change does not automatically make a new engine supported. Do not use moving main as a dependency.

## Pipeline

The GitHub workflow declares triggers, runner setup, artifact transfers, job dependencies and branch publication. Executable logic belongs in modules/:

- pipeline/setup.py: dependencies and offline tests.
- pipeline/analyze.py, native.py and runtime.py: native container invocation, installed wheel and runtime selection/compatibility checks.
- analyzer/build.py and revisions.py: select models, validate register, call public analyzer and attach revision metadata.
- pages/render.py and verify.py: Hugo rendering and preview checks.
- pages/prepare.py, publish.py and guard.py: offline publication using the accepted build commit and stale-source checks.

Main and short-lived branches. PRs validate without publishing. Main publishes only accepted results. Build output is in build/main/<owner>/<revision>/, including native files, PNG/SVG, capture JSON, reports and revision register. gh-pages contains rendered HTML and site theme assets, not large CAD outputs. Links use immutable build commit URLs. Never publish confidential native designs to a public repo. Previous build commits remain in history; avoid unnecessary large intermediates.

## Qualification

Use offline tests for owner selection and revision validation. Native engine behavior must be qualified by the analyzer against pinned runtime and real designs. Validate generated preview, source hash, revision metadata and links before publication. Keep CI workflow free of inline Python and complex shell scripts. No SCons or separate cache engine.

## Timeline previews

The analyzer owns optional native step views (issue #16 / PR #17). Its qualified candidate produced all 12 Wall Hook images and matched final measured volume without altering the input. The consumer passes enabled owner IDs from analysis.yml step_previews (default false). Each active saved-history prefix is rolled and saved in a disposable session, then rendered; no intermediate native files are published. Empty/sketch-only states and suppressed/rolled-back entries are explicitly identified. Images and manifest are under build/main/<owner>/<revision>/steps/; generated site links them by immutable build commit. Qualify larger assemblies separately. No source-specific screenshot code in this template.

The analyzer owns the reading layout, compact timeline gallery and portable analysis archive. The consumer calls its package_analysis API again after attaching the revision register, so downloaded files match the published reports. All archives and PNGs stay on the build branch; Pages contains presentation and immutable links only.
