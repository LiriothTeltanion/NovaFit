# Changelog

All notable NovaFit changes are documented here.

## Negev training studio · 2027-01-01 · Unreleased

Merged in [#39](https://github.com/LiriothTeltanion/NovaFit/pull/39) (`27e1438`). Desktop stays at
4.4.0 and the browser journal at 0.3.0 until a release is tagged; journal schemas and export formats
are unchanged.

### Added

- A procedural, deterministic Negev panorama drawn locally with Pillow (fixed seed, no network
  assets, no personal activity data) across the nine desktop rooms and eight web views. The previous
  coastal scene is retained as the `coastal_horizon()` fallback.
- Desktop chapter strip and stage rail, an F2 studio lens for the nine rooms, and Alt+1..9 room
  shortcuts, with locally drawn sports icons.
- Responsive training controls with editable duration presets, paired trend comparison, quick draft
  entry and reuse, and coach/motivation medals.
- Hebrew RTL mirroring of the landscape, localized visible and accessible duration labels, and day
  numbers aligned with spoken dates in the seven-day rail.

### Fixed

- `negev_panorama(width, height)` honours its dimensions exactly and cover-crops around the
  sun/track focal point instead of stretching; invalid sizes raise `ValueError`. The film grain is
  seeded, so renders are reproducible byte for byte.
- Web hover under `prefers-reduced-motion` keeps colour and shadow feedback with no transform or
  transition; the RTL landscape mirror is layout, not motion, and stays.

### Changed

- Web dependencies updated to the latest releases (React 19.3.1, Vite 8.4.6, Vitest 5.1.2,
  TypeScript 7.1.2, jsdom 31.3.0, `@testing-library/jest-dom` 8.0.0, lucide-react 1.98.0) and the
  staged bundle regenerated. jsdom 31 raises the Node floor to 22.22.2+ (or 24.15+); jest-dom 8
  requires Vitest 5.
- The KC ✦ LT signature in the English, Spanish and Hebrew guides is served from this repository
  (`assets/readme/`) instead of a pinned hotlink, and the asset manifest now counts 72 assets.

### Verified

- 185 Python tests and 49 web tests, plus the Chromium browser journey in English, Spanish and
  Hebrew at 320/390/768/1440 px with axe checks and an offline reload.
- Not done: POCO C71 on-device install and Windows installer signing.

## 4.4.0 · Windows release and desktop Training Log · 2026-12-30

First packaged Windows build since 4.2.0. It includes the source view of 21 December below and the Training Log.
Download it from the [4.4.0 release](https://github.com/LiriothTeltanion/NovaFit/releases/tag/v4.4.0).

### Added

- Training Log: per-profile workout sessions (type, minutes, RPE 1–10, optional distance and note).
- Training tab in the desktop app with weekly minutes, streak, change against last week, an eight-week
  chart against the WHO 150-minute adult reference, a recent-session table and CSV export.
- CLI flags `--add-workout`, `--workouts`, `--training`, `--delete-workout`, `--export-workouts-csv`
  and `--seed-workouts` (deterministic demo history).
- 13 automated tests, including the schema 4 → 5 upgrade and the Tk panel in English, Spanish and Hebrew.
- Sport & Data Coach reads training sessions: a sharp jump in 7-day session load (≥ 1.5 × the previous three
  weeks' weekly mean), no session in 14 days, a single workout type for four weeks, or an empty log.
- JSON exports carry `training_sessions` (and `metadata.total_sessions`); imports add them to the active
  profile and skip exact duplicates. Older releases ignore the new key.
- 6 more tests for the coach signals and the JSON round trip (19 training tests in total).

### Fixed

- `--recommendations --language es|he` printed the report headings in the profile's language.

### Changed

- SQLite schema 5 adds the `workouts` table. The upgrade is additive; daily records are not rewritten.
  A schema-5 file is refused by older releases through the existing newer-schema guard.

## Web 0.3.0 · 2026-12-27 17:18 Asia/Jerusalem

- Select any of the past seven dates to inspect or edit its entry. Start an empty journal with a workout or personal goals. Compact navigation keeps all sections within reach on phones.
- Three locally drawn landscapes, a new launcher icon and sixteen miniature icons share the [journal](../web/README.md) with glass panels and a solid high-contrast mode.
- [Optional weather](../web/README.md#optional-weather) checks a city on demand. The journal still works offline. Database names, export formats and desktop 4.4.0 are unchanged.

## Web 0.2.0 · 2026-12-27 16:30 Asia/Jerusalem

- The [browser journal](../web/README.md) adds local daily records, profiles, workouts and charts in English, Spanish and Hebrew. The [sample](../web/docs/dashboard-en.png) uses temporary data and never opens the saved journal.
- The web build includes a dedicated offline shell, a digest of the staged files and a reproducible Chromium test. Gaps in the charts remain visible and the rolling average excludes missing days.
- Desktop source stays at 4.4.0 and the packaged Windows release stays at 4.2.0. Daily records move by JSON or CSV. Training sessions are a web extension.

## 4.4.0 · Source and browser preview · 2026-12-21 09:19 Asia/Jerusalem

- The [desktop week](../assets/novafit-week-en.png) now opens first. Select a date, switch between steps and water, revisit earlier windows or open analytics. Blank days are editable, a recorded zero counts toward the average and existing drafts take priority.
- The [Spanish view](../assets/novafit-week-es.png) and [right-to-left Hebrew view](../assets/novafit-week-he.png) use the same local profile and date rules. On a focused date, use Left, Right, Home and End. High contrast and reduced motion both enable solid panels.
- The [browser demo](../assets/novafit-web-desktop.png) offers a fixed, interactive sample, keyboard dates and three desktop screenshots. [Mobile](../assets/novafit-web-mobile.png) now fits the viewport without horizontal page scrolling.
- The landscape is drawn locally in Python. Regenerate the web illustration with `python -m novafit.horizon` from the repository root.
- This entry covers source and Pages. [Windows 4.2.0](https://github.com/LiriothTeltanion/NovaFit/releases/tag/v4.2.0) is the packaged build at this date.

## 4.3.0 · Previous source view

- The [daily overview](../assets/daily-overview-en.png) introduced linked steps and hydration charts with explicit gaps. It remains available from Command Center.


## 4.2.0 — 2026-07-16 · Public Showcase and One-Click Delivery

### Added

- Installable static GitHub Pages showcase at `https://liriothteltanion.github.io/NovaFit/`.
- Pages deployment gated by a successful same-repository `main` push in NovaFit Quality.
- Exact-artifact staging from `site/`, shared public `assets/` and generated `portfolio/project.json`.
- Offline Pages audit for required files, local links, manifest scope, private paths, secrets and runtime data.
- Public project facts for the stable showcase URL, desktop-release link and explicit website/runtime boundary.
- Windows standalone build path and one-click executable delivery through versioned GitHub Releases.

### Changed

- The browser-installable PWA is described honestly as a public showcase, not the Tkinter runtime.
- Executables and ZIP downloads remain in GitHub Releases instead of being copied into Pages.
- Generated documentation and portfolio facts now include Pages, release and privacy-delivery metadata.

### Release target

- Package version `4.2.0` and immutable tag `v4.2.0`.
- Publish only after quality, exact Pages artifact, native Windows executable and privacy gates pass.

## 4.1.0 — 2026-07-16 · Living Wellness Studio

### Added

- Complete English, Spanish and Hebrew copy across every primary workspace, including dynamic states, confirmations, errors, exports and recommendations.
- RTL composition for Hebrew panels, forms, cards, tables, navigation and visual scenes.
- Persistent Canvas animation with visibility lifecycle, reduced-motion support and a 15–20 FPS budget.
- Antialiased app/navigation icons with default, active and muted states.
- Responsive compact and wide chart layouts with clearer ticks, legends and freshness labels.
- Verified all-profile ZIP backups containing SQLite, configuration and a SHA-256 manifest.
- One-click `run_novafit.bat` self-repair and a complete `VERIFY_ALL.bat` quality gate.
- Generated `portfolio/project.json`, `assets/manifest.json` and `docs/PROJECT_FACTS.md` for repository/profile synchronization.
- Windows and Ubuntu GitHub Actions coverage across supported Python versions, plus Ruff and Pyright gates.

### Changed

- Dashboard recency, recent windows and streaks now use the real current date instead of treating the latest historical row as today.
- Imports are bounded, validated and committed atomically; spreadsheet exports neutralize formula-like values.
- Numeric settings reject booleans, fractions where integers are required and non-finite values.
- GUI imports, exports, reports, weather and demo generation run away from the Tk main loop.
- Profile preferences are persisted consistently by both GUI and CLI.
- Runtime databases, exports, local configuration and old package backups are no longer tracked by Git.
- Version and documentation facts now come from package metadata instead of hand-written test badges.

### Verified

- Complete local verification through `VERIFY_ALL.bat`.
- Real Tkinter lifecycle and Hebrew panel smoke tests.
- Compact and wide renders for all four analytical workspaces.
- Complete backup creation, hash verification and database integrity restoration tests.
- Strict release-distribution audit without private runtime data.

## 4.0.0 — 2026-07-15 · Ultimate Wellness Intelligence

### Added

- Multi-user profiles with isolated records and per-profile goals.
- English, Spanish and Hebrew selector with Hebrew RTL shell behavior.
- Royal Sapphire, Cyber Lime and Sunset Arcade, bringing the theme total to twelve.
- Theme-aware Pillow icon system.
- Sport & Data Coach with explainable confidence and safety boundary.
- Training Atlas as the fourth analytics workspace.
- Profile-aware CLI flags and profile lifecycle commands.
- Real GUI captures for analytics, recommendations, profiles, Spanish and Hebrew.
- Workspace-safe audit plus strict clean-distribution mode.
- Release-staging policy that excludes databases, logs and local config.
- Distribution regression tests.

### Changed

- SQLite schema upgraded to v4 with `profiles` and `user_id`.
- Legacy single-user databases migrate to the protected primary profile.
- Hero Canvas now localizes English, Spanish and Hebrew copy.
- Windows and repository verification exercise recommendations, profiles and Training Atlas.
- Documentation rewritten around the actual Ultimate 4.0 product.

### Verified

- 74 automated tests passed.
- Python compile and isolated smoke workflow passed.
- Real Tkinter lifecycle passed under Xvfb.
- PNG, GIF, SVG and HTML showcase generation completed.

## 3.1.0 — 2026-07-15 · Aurora Motivation

- Added twelve themes, Motivation Center and self-healing Windows environment repair.
- Added timezone fallback, Matplotlib/Pillow/tzdata preflight and 74 tests.

## 3.0.0 — 2026-07-15 · Definitive Analytics

- Added Command Center, Trend Lab, Consistency Map and expanded documentation.

## 2.0.0 — 2026-07-15 · Restored Product

- Restored the modular Python application, CLI, GUI, SQLite, import/export and weather integration.
