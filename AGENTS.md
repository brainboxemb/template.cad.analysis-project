# Agent guidance

Read docs/handoff.md, docs/architecture.md and the canonical docs/plan.md on main; inspect live issues/PRs/CI. This repository owns the copy-ready analysis consumer template only. The public analyzer is owned by brainboxemb/tool.cad.analyzer. Keep local Python integration in modules/, native inputs and optional analysis.yml in analysis/. Do not copy the analyzer implementation.

Use the simple Analysis workflow and manual enabled flag. No SCons, custom cache, generic CI migration or per-checkpoint CI configuration. Keep generated output off main. Focus on the quality and usefulness of analysis; keep template maintenance small. Live monitoring is out of scope.
