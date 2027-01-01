# NovaFit Web 0.3.0

[Try the seven-week demo](https://liriothteltanion.github.io/NovaFit/app/?demo=1) · [Open my journal](https://liriothteltanion.github.io/NovaFit/app/) · [Español](../README_ES.md) · [עברית](../README_HE.md)

NovaFit is an offline-capable journal for daily records and workouts. Run it in English, Spanish or right-to-left Hebrew. All twelve desktop themes are available.

[![A sunrise over a lake above seven dates and a summary of sample records](docs/dashboard-en.png)](https://liriothteltanion.github.io/NovaFit/app/?demo=1)

## Take a quick tour

1. Select a date under the lake, then choose **Edit this day**. The form opens with that day’s values. Return to **Command Center** (**Today** on a phone) to see the change. Reload to restore the sample. A blank date opens an empty form.
2. Open **Trend Lab** and switch between 30, 60 and 90 days. A recorded zero counts. An untracked date leaves a gap. The trailing average includes recorded days within each seven-day window.
3. In **Training Log**, add a session and compare the weekly totals. The general reference and rule-based suggestions are descriptive. NovaFit does not provide medical advice.
4. Choose **Open my journal** for saved records. **User Profiles** and **Tools & Settings** are available in this mode. Each profile has its own goals, preferences, records and workouts.

[Mobile](docs/dashboard-en-mobile.png) · [Spanish dashboard](docs/dashboard-es.png) · [Spanish trends](docs/trends-es.png) · [Hebrew dashboard](docs/dashboard-he.png) · [Hebrew training log](docs/training-he.png)

_Captured in Chromium on 27 December 2026 using generated sample records._

## The view from the lake

**Sunrise** cycles through a lagoon and the northern lights. The [canvas renderer](src/components/Landscape.tsx) uses the calendar date to vary the ridgelines, trees, light and ripples. It paints once when the scene changes. It uses no journal data or external assets. A high-contrast or reduced-transparency preference switches to solid panels.

The [miniature renderer](scripts/charms.mjs) projects bevelled surfaces with two light sources into a transparent 4×4 sprite. Run `node scripts/charms.mjs` from this directory to regenerate it and the two launcher sizes. The PWA ships the resulting PNGs and needs no rendering library at runtime.

## Optional weather

Choose **Weather**, select one of the 14 cities and press **Check weather**. The request includes fixed city-centre coordinates, the requested fields and format options. [Open-Meteo](https://open-meteo.com/) receives the connection’s IP address. The browser sends no referrer, credentials, journal fields or GPS readings.

The temperature, wind speed and time appear in the dialog. The timestamp uses the device time zone. Closing the dialog clears the selection and reading. Offline mode disables the action. A stalled request times out after eight seconds and never retries automatically. Weather results stay out of storage, exports and the service worker cache.

Weather data © [Open-Meteo](https://open-meteo.com/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The public forecast endpoint is intended for non-commercial use. Review [service terms](https://open-meteo.com/en/terms) before deploying the lookup commercially.

## Storage and offline behavior

| Mode | Records | Lifetime |
| --- | --- | --- |
| `?demo=1` | Synthetic records in React state. The app skips stored profiles and preferences. | Changes disappear on reload. |
| Journal | Dexie stores each profile in a separate IndexedDB database. localStorage holds names, preferences and goals. | Data stays in this browser profile until removed or evicted. |
| Export | JSON carries daily records and workouts. CSV carries daily records. A self-contained HTML report includes an inline chart. | Downloaded files are readable. Keep them private. |

Anyone with access to the same browser profile can see the journal. NovaFit profiles organize data without authentication or encryption. Sites hosted under the same origin share browser storage. For private use, choose a trusted dedicated origin and a private browser profile. Export a backup before clearing site data. [Privacy boundaries](../docs/SECURITY.md)

The journal uses a separate service worker under `/NovaFit/app/`. Wait for the first online visit to complete before going offline. The worker precaches the page, hashed JS and CSS, manifest and icons. It never caches journal entries or query strings. An updated worker waits for open tabs to close.

### Import safety

The web journal supports the `health_data` records from the desktop JSON export and CSV columns beginning with `Date,Steps,Water (L)`. Web JSON adds `training_sessions`. The desktop app reads and writes them too, in its own Training Log; Windows builds before 4.4.0 ignore them. There is no automatic synchronization.

An import keeps existing dates, takes the first row for a repeated input date and skips duplicate sessions. It commits both tables in one transaction. Change an existing date with the record editor. When switching profiles, controls wait for the new snapshot and late responses cannot replace it.

## Verification

Use Node.js 22.22.2+ (or 24.15+) and Python 3.10–3.14. Run the following from `web/` with the rest of the repository available.

```bash
npm ci
npm test
npm run check:stage
npx playwright install chromium
npm run test:browser
```

- `npm run dev` starts Vite. Append `?demo=1&lang=es` or `?demo=1&lang=he&theme=solar` to its URL for a temporary journal.
- `npm test` runs Vitest with at most two workers. It covers data validation, calculations, imports, report escaping, profile changes and temporary demo state.
- `npm run check:stage` validates the catalogue, runs strict TypeScript checks, builds production files and compares them with the tracked Pages copy.
- `npm run test:browser` stages Pages, serves the result on loopback and checks 320, 390, 768 and 1440 px. It exercises offline reloads, language and direction, demo isolation, JSON export and reimport, form validation and axe checks. An isolated context intercepts the forecast request to exercise failure, retry, focus return, offline mode and the date editor without contacting the provider. Append `-- --capture` to refresh the screenshots.
- The existing Python CI checks catalogue freshness, the source digest and the staged file hashes. The Node and Chromium checks above run locally.

### Updating the public build

Run `python scripts/export_from_python.py` after changing shared Python translations or the web-specific labels in `scripts/web_catalogue.json`. Run `npm run stage` and review the changes to `../site/app/` and `pages-lock.json`. The staging script refuses to replace a manually edited build.

The [Pages workflow](../docs/PAGES_AND_RELEASES.md) copies the verified journal alongside the showcase after a successful push to `main`. The [desktop app](../README.md) and its [Windows build](https://github.com/LiriothTeltanion/NovaFit/releases/tag/v4.4.0) are version 4.4.0.
