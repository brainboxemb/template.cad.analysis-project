# Consumer boundary

The analyzer is installed from an exact pinned Python wheel. A small project adapter selects enabled owners and invokes the public analyzer build. Each owner has model.sc or flat numbered revisions. Optional analysis.yml enables/disables an owner and provides presentation metadata. The pipeline builds all enabled owners; disabled owners are omitted from current output rather than presenting stale analysis.

One native container runs the public analyzer. Hugo/Hextra renders its generated Markdown. A successful main run publishes native files, capture evidence and reports to build/main; a separate offline rendering step links those assets by immutable build commit and publishes gh-pages. PRs do not publish. No scheduler, SCons, automatic incremental cache, per-revision CI or duplicate analysis implementation. Previous generated commits remain in Git history.

The earlier shared CAD-CI integration was a working prototype; the owner explicitly chose the simpler path. No changes to shared CAD-CI repositories.
