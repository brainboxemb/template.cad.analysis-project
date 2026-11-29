# CAD analysis project template

Saved SolidCraft designs in, analysis reports and GitHub Pages out. This repository is a consumer of the independently packaged CAD analyzer and released shared CAD-CI stack, not another analyzer implementation.

## Quick start

Create a repository from this template. Replace or add an example under analysis/. The current example is a native nested assembly captured by the analyzer qualification run. Use the root configuration as the dependency lock and keep local Python only in modules/.

```text
cad-ci.yml
modules/
  analyzer-package/     # build exact dependency wheel once per graph
  analyzer/             # thin native / offline build adapter
  pages/                # offline presentation from accepted output
analysis/
  example/
    ci.yml
    analysis.yml        # optional presentation/preview settings
    model.sc
```

For incremental design, use one explicit CAD-CI item per checkpoint:

```text
analysis/display-frame/
  analysis.yml
  revisions/
    001-base/
      ci.yml
      model.sc
    002-holes/
      ci.yml
      model.sc
```

Use the checkpoint ci.yml below for each new checkpoint, with an optional unique id (the default derives from its path). The numbered folders declare lineage, not independent alternatives. Do not mix model.sc and revisions in one owner. Native files must be named model.sc inside each checkpoint. The explicit item boundary is necessary for the current shared CAD-CI release; flat numbered files cannot yet create independent SCons targets.

```yaml
builder: analyzer
needs: [analyzer-package]
```

Commit and push to main. Pull requests verify affected items; main calls released durable CAD-CI to update build/main and render gh-pages. For GitHub Pages select gh-pages / (root) in repository settings, or use the shared Pages deployment mechanism when available. The generated branch is not source. All inputs and evidence in a public repo/build branch are public; presentation options do not provide confidentiality.

## Local development

Use the exact tool.cad.ci release v0.36.1 and SolidCraft runtime pinned in cad-ci.yml. From an environment with the released CAD-CI CLI and Docker:

```sh
cad-ci plan --repo .
cad-ci run --repo .
cad-ci run --repo . --item analysis-example
cad-ci run --repo . --item analysis-example --from preview
```

The analyzer is initially pinned to a qualified **candidate commit**, not a released package. See [plan](docs/plan.md) for qualification status. A released analyzer dependency and cross-runner incremental acceptance are required before copying this template into production projects.
