<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./assets/readme/novafit-identity.svg">
    <img src="./assets/readme/novafit-identity-animated.svg" width="100%" alt="NovaFit — a daily overview with fourteen days of step bars and a water line on one shared date">
  </picture>
</p>

<div align="center">

# NovaFit · Desktop 4.4 & Web 0.3 💙

**Keep a daily journal of steps, water and workouts. Explore a seven-week sample without creating an account.**

[**Try the demo →**](https://liriothteltanion.github.io/NovaFit/app/?demo=1) · [Open my journal](https://liriothteltanion.github.io/NovaFit/app/) · [Build the PWA](web/README.md)

[![CI](https://img.shields.io/github/actions/workflow/status/LiriothTeltanion/NovaFit/quality.yml?branch=main&label=CI&logo=githubactions&logoColor=white)](https://github.com/LiriothTeltanion/NovaFit/actions/workflows/quality.yml)
[![Live](https://img.shields.io/badge/live-browser%20sample-0e7490?logo=googlechrome&logoColor=white)](https://liriothteltanion.github.io/NovaFit/)
[![Latest release](https://img.shields.io/github/v/release/LiriothTeltanion/NovaFit?label=release&logo=github&color=2563eb)](https://github.com/LiriothTeltanion/NovaFit/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-475569?logo=opensourceinitiative&logoColor=white)](LICENSE)
[![Repository size](https://img.shields.io/github/repo-size/LiriothTeltanion/NovaFit?label=repo%20size&logo=github&color=7c3aed)](https://github.com/LiriothTeltanion/NovaFit)
[![Last commit](https://img.shields.io/github/last-commit/LiriothTeltanion/NovaFit?logo=git&logoColor=white&color=ea580c)](https://github.com/LiriothTeltanion/NovaFit/commits/main)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Languages](https://img.shields.io/badge/languages-EN%20%C2%B7%20ES%20%C2%B7%20HE-be185d?logo=googletranslate&logoColor=white)

**Turn daily signals into a sustainable, understandable system — without sending personal wellness records to a server.**

[English](README.md) · [Español](README_ES.md) · [עברית](README_HE.md)

[Live showcase](https://liriothteltanion.github.io/NovaFit/) · [Quickstart](#-windows-quickstart) · [GUI](#%EF%B8%8F-desktop-experience) · [CLI](#%EF%B8%8F-expanded-cli) · [Architecture](#%EF%B8%8F-architecture) · [Testing](#-quality-and-verification) · [Docs](#-documentation-map)

</div>

---

## A week on the desktop

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/negev/steps-material-ii-still.svg">
  <img src="docs/negev/steps-material-ii.svg" width="100%" alt="צעדים · tze’adim · steps. Textured running shoes and a fitness watch over the Negev running trail.">
</picture>
<br><sub>Material Studio II · 2027-01-02 · original artwork retained below</sub><br>
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/negev/steps-still.svg" />
  <img src="docs/negev/steps.svg" width="100%" alt="צעדים · tze’adim · steps. Seven daily markers light a running trail across the Negev." />
</picture>
<br><sub>Edition I · 2027-01-02 · visible historical artwork</sub>

The weekly view puts today's progress beside the previous week. Select **Water** to change the chart, or open **Command Center** to compare daily totals with the goal. The desktop journal stores its records in SQLite.

[![A week of sample steps with six logged days and a comparison to the previous week](docs/desktop/2027-01-01/week.png)](docs/desktop/2027-01-01/week.png)

[<img src="docs/desktop/2027-01-01/trends.png" width="49%" alt="Command Center showing step and water trends in a fictional journal">](docs/desktop/2027-01-01/trends.png) [<img src="docs/desktop/2027-01-01/coach.png" width="49%" alt="The coach explains recommendations using a seeded training journal">](docs/desktop/2027-01-01/coach.png)

*Windows source preview with synthetic profiles. The 4.4.0 download and browser sample have their own layouts.*

## At a glance

| | |
|---|---|
| **Storage** | Windows uses local SQLite files. The web journal uses IndexedDB. Move daily records and training sessions between the current clients with a JSON file. |
| **Try it** | [Browser sample](https://liriothteltanion.github.io/NovaFit/) · [Windows build 4.4.0](https://github.com/LiriothTeltanion/NovaFit/releases/tag/v4.4.0) · [run from source](#-windows-quickstart) |
| **My part** | Product, Python code, interface in English, Spanish and Hebrew, analytics, backups, tests and releases. |
| **Built with** | Python, Tkinter and SQLite on desktop. React 19, TypeScript, Dexie and Vite on the web. |
| **Checks** | 185 Python tests in the Windows and Ubuntu matrix, 49 web tests, and a [workout transfer check](scripts/verify_workout_transfer.py). [Run the browser checks](web/README.md#verification). |
| **Limits** | The demo resets on reload. The journal keeps records in this browser profile. NovaFit gives no medical advice. |

## 🌄 Browser journal · 0.3.0

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/negev/water-material-ii-still.svg">
  <img src="docs/negev/water-material-ii.svg" width="100%" alt="מים · mayim · water. Glass bottle, translucent water level, drinking glass and hydration dial in the Negev.">
</picture>
<br><sub>Material Studio II · 2027-01-02 · original artwork retained below</sub><br>
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/negev/water-still.svg" />
  <img src="docs/negev/water.svg" width="100%" alt="מים · mayim · water. A drop touches a desert pool and sends ripples across the surface." />
</picture>
<br><sub>Edition I · 2027-01-02 · visible historical artwork</sub>

[![Browser journal with a mountain lake at sunrise, seven selectable days and sample step and water totals](web/docs/dashboard-en.png)](https://liriothteltanion.github.io/NovaFit/app/?demo=1)

Select a date below the lake to see your steps and water or edit that day. Tap **Sunrise** to change the view. The landscapes, miniature icons and journal work offline after the first load. [Weather](web/README.md#optional-weather) is an explicit online action.

Open the [demo](https://liriothteltanion.github.io/NovaFit/app/?demo=1), change a daily entry and return to **Command Center**. A recorded zero counts toward the average. Blank days leave gaps in the chart. Reload to reset the sample.

Choose [**Open my journal**](https://liriothteltanion.github.io/NovaFit/app/) to save records locally. Anyone with access to your browser profile can see them. Export JSON before clearing browser data. Use JSON to move workouts between the web journal and the desktop app. Windows builds before 4.4.0 ignore workouts.

[Mobile](web/docs/dashboard-en-mobile.png) · [Tendencias en español](web/docs/trends-es.png) · [יומן אימונים בעברית](web/docs/training-he.png) · [Storage and offline behavior](web/README.md#storage-and-offline-behavior)

_Captured in Chromium on 27 December 2026 using synthetic records._

## One training log across two clients

[![Seven workouts left the desktop, seven returned through the web journal, and a repeated import added zero duplicates.](docs/training-transfer.svg)](scripts/verify_workout_transfer.py)

The [Training Log](#-training-log) and the browser journal share a file format.
Export JSON from one client, choose the right profile in the other, and import
the file. The transfer is manual. Keep exported files private.

<details>
<summary>Reproduce the transfer check with synthetic records</summary>

Use Node.js 22.22.2+ (or 24.15+) and Python 3.13. Run from the repository root.

~~~bash
npm ci --prefix web --ignore-scripts
python scripts/verify_workout_transfer.py
~~~

The check creates two temporary SQLite databases and uses the web journal’s
TypeScript parser and serializer. It compares one daily entry and seven
workouts field by field, then imports the same file again to catch duplicates.
It opens no personal database and starts no listening server.

</details>

## My week · 4.4.0

Pick any of the last seven days, switch between steps and water and open its entry. Want to revisit last week? Use **Earlier** and **Later**. **Today** returns to the current window. An unfinished entry opens first so a date change cannot silently replace your work.

[![Windows app with six logged days, a missing Tuesday and a Saturday with zero steps](./assets/novafit-week-en.png)](./assets/novafit-week-en.png)

**Try the [interactive browser sample](https://liriothteltanion.github.io/NovaFit/).** Select Saturday, then Tuesday. Zero contributes to the average and a missing entry does not. The landing page has a fixed sample. The separate browser journal supports editing and the desktop source uses SQLite.

[![Desktop browser preview of the seven-day sample and metric switch](./assets/novafit-web-desktop.png)](https://liriothteltanion.github.io/NovaFit/)

[Mobile preview](./assets/novafit-web-mobile.png) · [Spanish desktop](./assets/novafit-week-es.png) · [Hebrew desktop](./assets/novafit-week-he.png) · [Change history](./docs/CHANGELOG.md)

_Captured 21 December 2026 with synthetic data. Get the [Windows build 4.4.0](https://github.com/LiriothTeltanion/NovaFit/releases/tag/v4.4.0), or run the source with the [Windows quickstart](#-windows-quickstart)._

## Explore a day on the desktop

Select a day with the pointer or arrow keys. Home and End jump to the edges of the range. The two charts share one date and use separate scales for steps and water. A gap means the day was left blank. A recorded zero stays visible.

![Daily steps and water for one sample profile](./assets/daily-overview-en.png)

_Screenshot from the 4.3 development branch with generated data. Windows downloads follow the published releases._

## 🌌 Product vision

NovaFit is Kevin “Lirioth” Cusnir's private desktop and terminal application for recording daily steps, water, optional calories, mood and notes. The capabilities introduced through 4.2 remain available in 4.4.

- multiple isolated local user profiles;
- complete English, Spanish and Hebrew interface copy;
- true RTL composition across the shell, panels, forms, cards and tables;
- twelve visual themes;
- four high-density analytical workspaces;
- grounded Motivation and Recovery tools;
- conservative Sport & Data recommendations;
- antialiased theme-aware Pillow icons with active and muted states;
- persistent, reduced-motion-aware Canvas animation that pauses when hidden;
- responsive, overlap-safe analytics for compact and wide windows;
- an expanded automation-friendly CLI;
- SQLite migrations from the historical single-user schema;
- JSON and CSV portability plus verified all-profile ZIP backups;
- offline visual HTML reports;
- optional weather lookup with no API key;
- one-click Windows launch, self-repair and full verification;
- generated project facts and asset metadata for README/profile synchronization;
- tag-driven GitHub Releases with audited Windows/Python archives and SHA-256 checksums;
- a verified, installable GitHub Pages showcase with generated public project facts;
- workspace-safe auditing and clean release staging.

> NovaFit is a descriptive tracking and motivation tool. It does not diagnose, prescribe treatment or replace qualified medical or sports guidance.

---

## 🌐 Live showcase, PWA and desktop boundary

Open the public experience at **[liriothteltanion.github.io/NovaFit](https://liriothteltanion.github.io/NovaFit/)**.

| Experience | What it provides | What it never does |
|---|---|---|
| **Public showcase** | Interactive sample week, desktop screenshots and release links | It does not read the Windows database |
| **Web journal** | Local profiles, daily records, training sessions and offline charts | It does not automatically sync data to other devices or desktop |
| **Windows release executable** | The complete Tkinter application with local data, analytics and backups | It does not send wellness records to the showcase |
| **Source launchers** | `run_novafit.bat`, CLI and complete `VERIFY_ALL.bat` repair/QA | They do not turn Pages into the desktop runtime |

The showcase and web journal have distinct installation scopes. Open the journal before installing it. Its own worker caches the matching HTML, JavaScript, CSS, manifest and icons. The [Windows downloads](https://github.com/LiriothTeltanion/NovaFit/releases/latest) remain separate.

Pages deploys only after a successful same-repository `main` quality run. CI
stages `site/`, shared public `assets/` and generated `project.json`, audits that
exact artifact for private data and broken links, and then deploys with minimal
permissions. See [PAGES_AND_RELEASES.md](docs/PAGES_AND_RELEASES.md).

---

## ✅ What changed after the reported checker failure

**How the audit treats a user database**

The application tests, smoke checks and profile generation had all passed. The final package audit failed only because it found `NovaFit/data/novafit.db` — a legitimate runtime database created by actual use of the program.

The public showcase and the Windows app have different roles.

| Context | Database behavior | Audit behavior |
|---|---|---|
| **User workspace** | `data/novafit.db` is expected and preserved | Verifies code, tests and links without deleting or rejecting personal data |
| **Release staging** | Runtime database, logs and local config are excluded | Runs `--strict-distribution` and rejects unsafe distributable files |

<img src="./assets/distribution-safety-animated.svg" width="100%" alt="Animated diagram showing workspace-safe verification and clean distribution staging" />

This is protected by automated regression tests. The checker no longer asks users to delete their own data to prove that the source package is safe.

---

## 🖥️ Desktop experience

The real Tkinter interface uses a large animated hero, persistent navigation, theme-aware vector-like icons, an active-user selector, a language selector and a twelve-theme selector.

<img src="./assets/novafit-ultimate-gui.png" width="100%" alt="Real NovaFit Ultimate Tkinter Wellness Command Center" />

### Main workspaces

| Workspace | Purpose |
|---|---|
| **Command Center** | Executive metrics, chart selection, calendar range and grounded signal summary |
| **Motivation Center** | Daily spark, purpose board, achievements, next useful action and recovery pacing |
| **Sport & Data Coach** | Explainable movement, hydration, recovery and data-quality suggestions |
| **Add Daily Record** | Validated record entry for the active profile |
| **Record Library** | Search, inspect, edit and delete profile-scoped history |
| **User Profiles** | Create, activate, update and remove isolated local profiles |
| **Tools & Settings** | Backups, imports, weather, theme, language, goals, UI scale and reports |

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/novafit-ultimate-gui.png" />
  <img src="./assets/novafit-ultimate-tour.gif" width="100%" alt="Animated tour of NovaFit Ultimate major desktop workspaces" />
</picture>

### Theme-aware icons

NovaFit draws its navigation icons with Pillow rather than depending on platform-specific emoji rendering or a third-party icon font. Each decorative icon is paired with a readable text label.

<img src="./assets/icon-system.png" width="100%" alt="NovaFit theme-aware Pillow icon system" />

---

## 👥 Multi-user profiles

Each user profile owns a separate view of daily records and preferences:

- display name and avatar;
- interface language;
- visual theme;
- step, water and calorie-reference goals;
- activity level;
- preferred sport focus;
- isolated records using `UNIQUE(user_id, date)`.

<img src="./assets/multi-profile-i18n-animated.svg" width="100%" alt="Animated multi-profile and trilingual data model" />

<img src="./assets/multi-profile-language-center.png" width="100%" alt="Real NovaFit local user profile manager" />

The primary profile is protected from deletion. Other profiles may be removed only after confirmation, and their records are deleted through SQLite foreign-key cascading.

---

## 🌍 Three-language interface

NovaFit supports:

| Language | Code | Direction | Product behavior |
|---|---:|---:|---|
| English | `en` | LTR | Default technical interface |
| Español | `es` | LTR | Spanish navigation, forms, preferences and recommendations |
| עברית | `he` | RTL | Sidebar moves right, key controls mirror and copy uses Hebrew |

<img src="./assets/spanish-sport-data-coach.png" width="100%" alt="Spanish NovaFit Sport and Data Coach" />

<img src="./assets/hebrew-rtl-command-center.png" width="100%" alt="Real NovaFit Hebrew right-to-left command center" />

Language, theme and goals belong to the active profile. Switching profiles also switches that user’s visual and language preferences.

---

## 🎨 Twelve themes

| Theme ID | Display name | Character |
|---|---|---|
| `midnight` | Midnight Neon | Deep cyber-night |
| `aurora` | Aurora Borealis | Teal, cyan and violet |
| `desert` | Negev Sunrise | Warm local desert palette |
| `ocean` | Ocean Depth | Blue and aqua focus |
| `forest` | Forest Focus | Calm greens |
| `rose` | Rose Quartz | Pink and violet |
| `cloud` | Cloud Day | Soft bright interface |
| `solar` | Solar Paper | Editorial cream and gold |
| `contrast` | High Contrast | Strong accessible separation |
| `sapphire` | Royal Sapphire | Deep blue professional mode |
| `lime` | Cyber Lime | High-energy green technology |
| `arcade` | Sunset Arcade | Coral, violet and retro light |

<img src="./assets/theme-spectrum.png" width="100%" alt="Contact sheet showing all twelve NovaFit analytics themes" />

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/theme-spectrum.png" />
  <img src="./assets/theme-spectrum-tour.gif" width="100%" alt="Animated tour of all twelve NovaFit themes" />
</picture>

Decorative motion can be disabled from settings. Continuous Canvas animation stops when **Reduce decorative motion** is enabled.

---

## 📊 Four analytics workspaces

### 1. Wellness Command Center

- movement signal and seven-day average;
- hydration current;
- goal constellation;
- mood distribution;
- weekday rhythm;
- consistency field;
- transparent narrative summary.

<img src="./assets/analytics-command-center.png" width="100%" alt="NovaFit Wellness Command Center analytics" />

### 2. Trend Lab

- long-term movement trajectory;
- rolling averages;
- hydration stability;
- routine-score history;
- missing-date visibility;
- recent-period comparison.

<img src="./assets/analytics-trend-lab.png" width="100%" alt="NovaFit Trend Lab analytics" />

### 3. Consistency Map

- calendar heatmap;
- weekday performance;
- mood frequency;
- combined-goal streaks;
- perfect-goal days;
- coverage gaps.

<img src="./assets/analytics-consistency-map.png" width="100%" alt="NovaFit Consistency Map analytics" />

### 4. Training Atlas

The new Ultimate workspace combines a capability radar with movement, hydration, weekday rhythm and a coach lens.

<img src="./assets/training-atlas-animated.svg" width="100%" alt="Animated overview of the NovaFit Training Atlas" />

<img src="./assets/analytics-training-atlas.png" width="100%" alt="NovaFit Training Atlas exported analytics" />

Available calendar ranges:

```text
7 · 14 · 30 · 60 · 90 · 180 · 365 days
```

---

## 🏋️ Training Log

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/negev/training-material-ii-still.svg">
  <img src="docs/negev/training-material-ii.svg" width="100%" alt="אימון · imun · training. Brushed metal stopwatch and dumbbells at dusk in the Negev.">
</picture>
<br><sub>Material Studio II · 2027-01-02 · original artwork retained below</sub><br>
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/negev/training-still.svg" />
  <img src="docs/negev/training.svg" width="100%" alt="אימון · imun · training. A stopwatch measures an interval over the track at dusk." />
</picture>
<br><sub>Edition I · 2027-01-02 · visible historical artwork</sub>

The Training Log adds what a fitness app was missing: the sessions themselves. Each local profile keeps its own
log of walks, runs, rides, strength, mobility, swimming and sport sessions.

- **Log a session** with its type, minutes, effort on the 1–10 RPE scale, optional distance and a private note.
- **See the week at a glance:** minutes, sessions and active days, a weekly streak, the change against last
  week and an eight-week bar chart.
- **Session load** is minutes × RPE, the descriptive bookkeeping coaches use to compare weeks.
- **WHO reference:** the dashed line marks the general adult reference of 150 minutes a week. It is
  orientation, not a personal prescription.
- **Coach-aware:** the Sport & Data Coach notices a sharp jump in your 7-day session load, a two-week pause
  or four weeks of a single workout type, and suggests a conservative next step.
- **Portable:** JSON exports and imports carry the sessions (no duplicates on re-import), there is a
  sessions CSV, and the complete ZIP backup includes them.
- **Safe upgrade:** schema 5 only adds a `workouts` table, so existing daily records are never rewritten.

<img src="./assets/training-log.png" width="100%" alt="NovaFit Training Log with weekly minutes, streak and recent sessions" />

```powershell
python -m novafit.cli --add-workout 2026-10-19 --kind running --minutes 32 --rpe 6 --distance 5.4
python -m novafit.cli --workouts 10
python -m novafit.cli --training 8 --language es
python -m novafit.cli --export-workouts-csv data\training.csv
```

---

## 🧠 Sport & Data Coach

**Recommendation families and boundaries**

The recommendation engine uses only the active user’s stored records, configured goals and profile preferences.

<img src="./assets/sport-data-engine-animated.svg" width="100%" alt="Animated explainable Sport and Data Coach pipeline" />

<img src="./assets/sport-data-coach-real.png" width="100%" alt="Real NovaFit Sport and Data Coach interface" />

### Recommendation families

- gradual movement progression;
- hydration tracking consistency;
- recovery protection;
- data-quality improvement;
- weekly rhythm adapted to `beginner`, `balanced` or `active` profiles;
- context from walking, mobility, strength, running, cycling or mixed focus.

Every recommendation includes:

1. a priority;
2. one small action;
3. an explanation of why it appears;
4. a confidence level derived from tracking coverage;
5. a scope disclaimer.

The engine does **not** infer disease, injury, nutrition needs, training zones or medical risk.

---

## ✨ Motivation and Recovery Center

**Tools in this workspace**

The Motivation Center uses deterministic local data rather than artificial personality claims.

<img src="./assets/motivation-center-ultimate.png" width="100%" alt="NovaFit Ultimate Motivation Center" />

It includes:

- daily motivation spark;
- current and longest streak;
- transparent routine score;
- milestone progress;
- earned achievements;
- a private purpose board;
- a suggested weekly focus;
- a gentle one-minute visual pacing reset;
- reduced-motion support.

The routine score is documented and descriptive:

```text
30% tracking coverage
25% step-goal consistency
25% water-goal consistency
20% recent seven-day continuity
```

It is not a medical score.

---

## ⌨️ Expanded CLI

**Commands and examples**

The CLI is automation-friendly, colored when supported and readable when ANSI color is disabled.

### Help and version

```bash
python -m novafit.cli --help
python -m novafit.cli --version
```

### Interactive menu

```bash
python -m novafit.cli --menu
```

### Add a record

```bash
python -m novafit.cli \
  --user "Kevin / Lirioth" \
  --add 2026-07-15 \
  --steps 10420 \
  --water 2.4 \
  --calories 2050 \
  --mood Focused \
  --note "Evening walk in Beersheba"
```

### Profiles

```bash
python -m novafit.cli --profiles

python -m novafit.cli \
  --create-user "Lucía" \
  --language es \
  --theme arcade \
  --avatar sun \
  --activity-level beginner \
  --sport-focus walking
```

### Trilingual recommendations

```bash
python -m novafit.cli --user "Lucía" --recommendations --language es
python -m novafit.cli --user 3 --recommendations --language he
```

### Analytics export

```bash
python -m novafit.cli \
  --user 1 \
  --chart data/training-atlas.png \
  --chart-view training_atlas \
  --chart-days 90 \
  --chart-theme sapphire
```

### Portable report

```bash
python -m novafit.cli \
  --report-html data/reports/novafit-report.html \
  --chart-view command_center \
  --chart-days 30 \
  --chart-theme aurora
```

### Other actions

```bash
python -m novafit.cli --sample
python -m novafit.cli --seed 90
python -m novafit.cli --dashboard
python -m novafit.cli --motivation
python -m novafit.cli --list 20
python -m novafit.cli --weather "Be'er Sheva"
python -m novafit.cli --export-json data/backup.json
python -m novafit.cli --export-csv data/backup.csv
```

---

## 🪟 Windows quickstart

### One-click launch

1. Keep the repository in its current OneDrive location or extract it anywhere you control.

2. Double-click:

```text
run_novafit.bat
```

It creates or repairs `.venv` when necessary and then opens NovaFit. To run every release-quality gate before publishing, double-click:

```text
VERIFY_ALL.bat
```

The repair flow:

```text
Detect Python 3.10–3.14
        ↓
Create or repair .venv
        ↓
Install binary dependencies
        ↓
Validate Tkinter + Matplotlib + Pillow + tzdata
        ↓
Run every currently discovered automated test
        ↓
Run isolated CLI/SQLite/PNG/HTML smoke workflow
```

### Useful launchers

| Launcher | Purpose |
|---|---|
| `setup_windows.bat` | Build environment and verify |
| `REPAIR_AND_VERIFY.bat` | Repair an incomplete environment and run checks |
| `run_novafit.bat` | Open the GUI, preparing the environment if needed |
| `VERIFY_ALL.bat` | Run compile, audit, docs sync, tests, smoke, Ruff and Pyright |
| `run_cli.bat` | Open the expanded terminal menu |
| `verify_windows.bat` | Re-run project tests and smoke checks |
| `export_backup.bat` | Export JSON and CSV |
| `export_report.bat` | Generate an offline HTML report |
| `export_analytics_gallery.bat` | Generate analytics images |
| `open_data_folder.bat` | Open the local data directory |

See [docs/WINDOWS_GUIDE.md](docs/WINDOWS_GUIDE.md) and [docs/DISTRIBUTION_SAFETY.md](docs/DISTRIBUTION_SAFETY.md).

---

## 🏗️ Architecture

<img src="./assets/technology-constellation-animated.svg" width="100%" alt="Animated NovaFit Ultimate technology constellation" />

```mermaid
flowchart LR
    GUI[Tkinter / ttk GUI] --> APP[Application services]
    CLI[argparse CLI] --> APP
    APP --> PROFILES[Profile service]
    APP --> ANALYTICS[Analytics engine]
    APP --> COACH[Recommendation engine]
    APP --> MOTIVATION[Motivation engine]
    PROFILES --> DB[(SQLite v4)]
    ANALYTICS --> CHARTS[Matplotlib charts]
    APP --> IO[JSON / CSV]
    APP --> REPORT[Offline HTML report]
    APP -. explicit request only .-> WEATHER[Open-Meteo]
```

### Key modules

| Module | Responsibility |
|---|---|
| `novafit/gui.py` | Desktop shell, navigation, selectors and workflows |
| `novafit/cli.py` | Command-line contract and interactive menu |
| `novafit/database.py` | Schema v4, migrations, profile-scoped CRUD |
| `novafit/models.py` | Validated `HealthEntry` and `UserProfile` models |
| `novafit/analytics.py` | Metrics, streaks, trends and transparent insights |
| `novafit/charts.py` | Four Matplotlib workspaces and PNG export |
| `novafit/recommendations.py` | Conservative explainable recommendation plan |
| `novafit/motivation.py` | Deterministic motivation and milestone logic |
| `novafit/i18n.py` | EN/ES/HE copy, language aliases and direction metadata |
| `novafit/themes.py` | Twelve coordinated GUI/chart themes |
| `novafit/icon_factory.py` | Theme-aware Pillow navigation icons |
| `novafit/io_utils.py` | JSON/CSV import, export and sample data |
| `novafit/reporting.py` | Self-contained offline HTML report |
| `scripts/verify.py` | Compile, test and isolated smoke workflow |

---

## 🗄️ Multi-user data model

**Tables and migration**

```sql
CREATE TABLE profiles (
    id INTEGER PRIMARY KEY,
    display_name TEXT NOT NULL UNIQUE,
    avatar TEXT NOT NULL,
    language TEXT NOT NULL,
    theme TEXT NOT NULL,
    step_goal INTEGER NOT NULL,
    water_goal_l REAL NOT NULL,
    calorie_goal INTEGER NOT NULL,
    activity_level TEXT NOT NULL,
    sport_focus TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE logs (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    steps INTEGER NOT NULL,
    water_l REAL NOT NULL,
    calories INTEGER,
    mood TEXT,
    note TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(user_id, date),
    FOREIGN KEY(user_id) REFERENCES profiles(id) ON DELETE CASCADE
);
```

### Legacy migration

A historical `logs` table without `user_id` is migrated by:

1. renaming the old table;
2. creating schema v4;
3. creating the primary profile;
4. copying historical rows to profile `1`;
5. preserving notes and timestamps when present;
6. dropping the temporary legacy table only after successful copy.

See [docs/DATA_MODEL.md](docs/DATA_MODEL.md) and [docs/MULTI_PROFILE.md](docs/MULTI_PROFILE.md).

---

## 🔒 Privacy and safety boundaries

- wellness records remain in local SQLite;
- profile purpose notes remain local;
- exports happen only after an explicit user action;
- weather requests send only city coordinates, never wellness records;
- HTTPS verification is never globally disabled;
- SQL parameters are bound rather than interpolated;
- HTML notes are escaped in reports;
- sample data is deterministic or anonymized;
- release ZIPs exclude `.db`, logs, config and private exports;
- recommendations remain general and conservative;
- missing data is shown as uncertainty rather than silently invented.

The application is not designed for emergencies, diagnosis, medical monitoring, rehabilitation protocols or high-risk training decisions.

---

## 🧪 Quality and verification

The badge above reports the result for the current remote `main` commit. The exact locally discovered test total, version, theme count and asset size are generated in [PROJECT_FACTS.md](docs/PROJECT_FACTS.md), so documentation cannot silently keep an obsolete hand-written number.

The test suite covers:

- input validation;
- profile-isolated SQLite CRUD;
- legacy single-user migration;
- primary-profile protection;
- English/Spanish/Hebrew normalization;
- Hebrew RTL direction metadata;
- all twelve theme palettes;
- analytics and missing-day handling;
- Training Atlas generation;
- recommendation confidence and scope boundaries;
- Motivation Center behavior;
- JSON/CSV round trips;
- HTML escaping;
- CLI profile and recommendation routes;
- environment repair contract;
- workspace-safe versus distribution-strict audit behavior;
- exact GitHub Pages staging, privacy and local-link behavior;
- weather success and offline recovery.

### Run locally

```bash
python scripts/verify.py
```

or, for the complete local quality gate on Windows:

```text
VERIFY_ALL.bat
```

Passing the implemented suite is not a claim of complete line or branch coverage. It is a reproducible contract backed by Windows and Ubuntu GitHub Actions.

---

## 📦 Distribution safety

**Release staging and audit**

The integrated checker may run inside an active user workspace. It must therefore preserve `data/novafit.db`.

The release builder instead copies public source files to a temporary staging tree while excluding:

```text
.venv/
__pycache__/
*.pyc
*.db
*.sqlite*
.env
config.json
novafit.log
runtime exports
```

The staging tree is then audited with:

```bash
python tools/package_audit.py --strict-distribution
```

This directly fixes the contradiction that produced the previous final audit failure.

---

## 📁 Project structure

**Folder tree**

```text
NovaFit/
├── novafit/
│   ├── gui.py
│   ├── cli.py
│   ├── database.py
│   ├── backup.py
│   ├── models.py
│   ├── analytics.py
│   ├── charts.py
│   ├── recommendations.py
│   ├── recommendations_panel.py
│   ├── motivation.py
│   ├── motivation_panel.py
│   ├── profile_panel.py
│   ├── i18n.py
│   ├── themes.py
│   ├── icon_factory.py
│   ├── ui_components.py
│   ├── io_utils.py
│   ├── reporting.py
│   └── weather.py
├── tests/
├── scripts/
│   └── sync_docs.py
├── docs/
├── site/                         # Showcase and the staged journal at app/
├── web/                          # React source, tests, offline shell and build lock
├── assets/
│   └── manifest.json
├── portfolio/project.json
├── data/.gitkeep
├── pyproject.toml
├── requirements.txt
├── README.md
├── README_ES.md
├── README_HE.md
└── *.bat
```

---

## 📚 Documentation map

**All project documents**

| Document | Purpose |
|---|---|
| [ULTIMATE_GUI.md](docs/ULTIMATE_GUI.md) | Desktop navigation, selectors, responsive behavior and screenshots |
| [MULTI_PROFILE.md](docs/MULTI_PROFILE.md) | Profile lifecycle, data isolation and migration |
| [I18N_RTL.md](docs/I18N_RTL.md) | Language architecture and Hebrew RTL behavior |
| [SPORT_DATA_RECOMMENDATIONS.md](docs/SPORT_DATA_RECOMMENDATIONS.md) | Recommendation rules, confidence and safety scope |
| [DISTRIBUTION_SAFETY.md](docs/DISTRIBUTION_SAFETY.md) | Checker repair, workspace mode and clean staging |
| [ANALYTICS.md](docs/ANALYTICS.md) | Metric formulas and chart semantics |
| [DATA_MODEL.md](docs/DATA_MODEL.md) | SQLite schema and migrations |
| [TESTING.md](docs/TESTING.md) | Automated suite and manual gates |
| [PROJECT_FACTS.md](docs/PROJECT_FACTS.md) | Generated version, tests, themes and public asset facts |
| [PAGES_AND_RELEASES.md](docs/PAGES_AND_RELEASES.md) | Live showcase, PWA/desktop boundary, deployment and tag strategy |
| [WINDOWS_GUIDE.md](docs/WINDOWS_GUIDE.md) | Setup, repair and launchers |
| [SECURITY.md](docs/SECURITY.md) | Privacy and technical boundaries |
| [CHANGELOG.md](docs/CHANGELOG.md) | Release history |
| [RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md) | Local, privacy and automated release gates |

---

## What I learned

- A missing day and a zero are different facts. Averages use recorded days only, and the charts show the gap.
- A release check must not treat a user’s own data as an error. The strict audit runs on a clean copy, and the everyday check leaves the database alone.
- Right-to-left support is layout work. It reaches the panels, forms, cards and tables, not only the text.

---

## 🛣️ Roadmap

### Completed in 4.2

**Completed items**

- [x] Multi-user profile isolation
- [x] EN/ES/HE language selector
- [x] Full Hebrew copy and RTL panels
- [x] Twelve themes
- [x] Antialiased state-aware Pillow icons
- [x] Efficient, pausable and reduced-motion-aware animation
- [x] Responsive chart layouts with freshness-aware analytics
- [x] Verified all-profile backups with SHA-256 integrity
- [x] One-click launch and full local quality gate
- [x] Generated docs/assets/profile synchronization contract
- [x] Sport & Data Coach
- [x] Training Atlas
- [x] Workspace-safe audit
- [x] Strict clean release staging
- [x] Expanded profile-aware CLI
- [x] Dynamic test discovery and cross-platform CI matrix
- [x] Verified GitHub Pages showcase and installable public PWA shell
- [x] Exact Pages privacy/link audit after green `main` quality
- [x] Generated project facts consumed by Pages and the GitHub profile
- [x] One-click standalone Windows release path

### Reasonable future work

- [ ] Optional encrypted backup format
- [ ] Calendar and wearable import adapters with explicit privacy review
- [ ] Accessibility audit on native Windows scaling modes
- [ ] Optional native translation of Matplotlib chart annotations
- [ ] Optional plugin boundary for additional recommendation families
- [ ] Signed Windows installer after native release testing

---

## 👨‍💻 Author

**Kevin “Lirioth” Cusnir**  
Beersheba, Israel · Asia/Jerusalem  
[GitHub](https://github.com/LiriothTeltanion) · [LinkedIn](https://www.linkedin.com/in/kevin-cusnir-883173b4/)

Built with AI-assisted tooling; I reviewed, tested and can explain every change.

---

## 📄 License

MIT License. See [LICENSE](LICENSE).

<div align="center">

**Build steadily. Read the data honestly. Protect recovery. Keep ownership of the system.** 💙

**Earlier desktop design · 4.2**

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/novafit-ultimate-gui.png" />
  <img src="./assets/novafit-ultimate-banner-animated.svg" width="100%" alt="NovaFit Ultimate 4.2 animated wellness intelligence banner" />
</picture>

**NovaFit Ultimate 4.2 · Wellness Intelligence Studio · 2026-07-16**

</div>

---

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/kc-lt-signature-v3b-on-dark.svg">
    <img src="./assets/readme/kc-lt-signature-v3b-on-light.svg" width="160" alt="Kevin Cusnir / Lirioth Teltanion signature">
  </picture>
</div>
