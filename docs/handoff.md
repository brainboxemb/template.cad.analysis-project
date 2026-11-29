# Handoff

Use this message to continue work:

```text
You are continuing brainboxemb/template.cad.analysis-project.

This repository owns the copy-ready analysis consumer template only.
The exported cad-analyzer Python package is owned by brainboxemb/tool.cad.analyzer.
Generic selection, SCons caching, durable build output and publishing are owned by
lib.py.cad.ci and tool.cad.ci. Do not duplicate those capabilities.

Start by inspecting current GitHub branches, issues, pull requests and CI results,
then read AGENTS.md, docs/plan.md on main and docs/architecture.md. The plan on
main and live GitHub evidence take precedence over this handoff.

Phase 1: stored .sc inputs, declarative owners, per-checkpoint CI targets,
installed analyzer dependency, durable build/main and offline Hugo/Hextra Pages.
Keep Python integration under modules/; no project-specific code in analysis/.
Live monitoring is phase 2 and is not template scope.

Bootstrap PR #2 merged as c200abbd. Stable CI 46262740477 passed: wheel,
native capture, preview, offline report and durable Hugo/Hextra publication.
Generated refs: build@274bb18f, gh-pages@ce6d832f. Pages is not enabled yet;
select gh-pages / (root) in repository settings. The analyzer pin is candidate
ab39bd10, version 0.0.1, not a released package. Next verify no-op durable
selection, then independent checkpoint add/edit/delete, configuration and
dependency changes, and actual cache behavior. Do not promote
the template to a real consumer before these gates and the released package pin
are qualified. Keep generic gaps with the owning repositories.
```
