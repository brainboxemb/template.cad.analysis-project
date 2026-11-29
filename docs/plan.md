# Analysis project template plan

Canonical unfinished-work plan on main. Initial consumer qualification only.

- #1: bootstrap PR #2 merged as c200abbd. Stable durable CI 46262740477 passed (4 targets built, no errors), generated build@274bb18f and gh-pages@ce6d832f. The saved nested assembly report matches the expected native source SHA-256. Pages deployment still needs repository settings. Next prove no-op durable selection: this documentation-only change must leave existing CAD results untouched.
- Next: qualify two or more revision checkpoints, adding/editing/deleting inputs, disabled items, no-op rebuilds, preview settings and dependency upgrades. Distinguish shared Git-level durable selection from local SCons CacheDir restoration; do not claim cross-runner cache reuse without evidence. If granularity or signature behavior is missing, raise it with shared CI owners.
- Replace candidate dependency with a released analyzer wheel after tool.cad.analyzer #9 is complete. Confirm Pages deployment and qualify a copy of the template as an independent repository.
- Live monitoring belongs to later analyzer work.

No duplicate analyzer or generic CI engine here.
