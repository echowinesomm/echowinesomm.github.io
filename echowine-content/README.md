# EchoWine study content

Read by the Echo of the Wine app (1.6 and later).

- `manifest.json` — current content version, its curriculum file and SHA-256, and the essays catalogue.
- `curriculum-<version>.json` — the full question bank, maps and lessons. The version number (yyyymmddNN) must match the file's `contentVersion` and be larger than the last one, or the app ignores it.
- `essays.json` — the spoken-essay catalogue: transcript, chapters and places for each region.
- `essays/<region>.mp4` — the essay videos.

The app checks the manifest at launch (at most every six hours), downloads a newer curriculum, verifies its SHA-256 and checks it before using it.
