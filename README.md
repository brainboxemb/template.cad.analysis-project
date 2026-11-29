# CAD model development template

Create a model-development repository from this template. Native saved models, explicit revision registers and analysis settings live under `models/`; the analyzer is an external pinned dependency. Generated analysis data live on `build`, while `gh-pages` contains the rendered site with immutable links to that data.

- [User manual](docs/user-manual.md): setup, add models, record revisions, run analyses, view results.
- [Developer manual](docs/developer-manual.md): repository boundaries, software updates, workflow modules, qualification and publication.
- [Architecture](docs/architecture.md) · [Plan](docs/plan.md) · [Handoff](docs/handoff.md)

## Software versions

- [runtime.yml](runtime.yml) — SolidCraft engine version and released Docker image.
- [dependencies.repos](dependencies.repos) — pinned external analyzer source.
- [modules/analyzer-package/dependency.yml](modules/analyzer-package/dependency.yml) — expected wheel metadata.
