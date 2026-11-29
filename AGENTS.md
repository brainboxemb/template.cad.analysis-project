# Agent guidance

Read docs/handoff.md, docs/architecture.md and docs/plan.md on main and inspect issues/PRs/branches before modifying the template. This repository owns the copy-ready analysis consumer layout and thin integration only. The public Python analyzer is owned by brainboxemb/tool.cad.analyzer; shared planning, SCons and durable publication are owned by brainboxemb/lib.py.cad.ci and tool.cad.ci. Never copy those implementations here.

Keep executable consumer Python under modules/. Analysis owners contain saved native designs and declarative metadata only. Use main and short-lived branches. Keep source separate from generated build and gh-pages branches. Never commit generated reports/cache to source. Qualify changes here before propagating to independent projects. No live monitoring in this template.
