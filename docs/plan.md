# Analysis project template plan

Canonical unfinished-work plan on main. Initial consumer qualification only.

- #1: initial PR #2 passed shared CAD-CI run 46260626758 (4 targets built: wheel, capture, preview, report). Next qualify the stable durable workflow. Build a real .sc example using the shared CAD-CI release v0.36.1, an exact analyzer wheel candidate and native runtime; publish durable build and offline Hugo/Hextra site. Validate native hashes, generated links and report.
- Next: qualify two or more revision checkpoints, adding/editing/deleting inputs, disabled items, no-op rebuilds, preview settings and dependency upgrades. Distinguish shared Git-level durable selection from local SCons CacheDir restoration; do not claim cross-runner cache reuse without evidence. If granularity or signature behavior is missing, raise it with shared CI owners.
- Replace candidate dependency with a released analyzer wheel after tool.cad.analyzer #9 is complete. Confirm Pages deployment and qualify a copy of the template as an independent repository.
- Live monitoring belongs to later analyzer work.

No duplicate analyzer or generic CI engine here.
