import { DayRail } from './components/DayRail';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Lock } from 'lucide-react';
import { Charm } from './components/Charm';
import { Weather } from './components/Weather';
import { CoachPage } from './components/CoachPage';
import { DashboardPage } from './components/DashboardPage';
import { MotivationPage } from './components/MotivationPage';
import { ProfilesPage } from './components/ProfilesPage';
import { deleteProfileData, readProfiles, saveProfiles, storeFor, validateName, type Profile } from './profiles';
import { RecordsPage } from './components/RecordsPage';
import { TrendsPage } from './components/TrendsPage';
import { SettingsPage } from './components/SettingsPage';
import { TrainingPage } from './components/TrainingPage';
import { db, listEntries, listSessions, type NovaFitWebDb } from './db';
import { exportPayload, parseImport } from './domain/bridge';
import { importPreservingRecords } from './importPreservingRecords';
import { csvToEntries, entriesToCsv } from './domain/csv';
import { demoEntries, demoSessions } from './domain/demo';
import type { HealthEntry } from './domain/entries';
import { localIsoToday, type WorkoutSession } from './domain/workouts';
import { buildHtmlReport } from './domain/report';
import { LANGUAGES, directionFor, tr, type Language } from './i18n';
import { forgetProfilePrefs, readPrefs, readProfilePrefs, savePrefs, type Prefs } from './settings';
import { THEMES, applyTheme } from './theme';

const EMPTY_ENTRIES: HealthEntry[] = [];
const EMPTY_SESSIONS: WorkoutSession[] = [];

const PAGES = [
  { id: 'dashboard', key: 'nav_dashboard' },
  { id: 'motivation', key: 'nav_motivation' },
  { id: 'trends', key: 'chart_view_trend_lab' },
  { id: 'records', key: 'nav_records' },
  { id: 'training', key: 'nav_training' },
  { id: 'coach', key: 'nav_recommendations' },
  { id: 'profiles', key: 'nav_profiles' },
  { id: 'settings', key: 'nav_tools' },
] as const;
type PageId = (typeof PAGES)[number]['id'];

// The language can arrive from an imported journal or an HTML select.
// Only the six local destinations below are valid, even with damaged preferences.
const journalDestination = (demo: boolean, language: Language): string => {
  if (language === 'he') return demo ? './?lang=he' : './?demo=1&lang=he';
  if (language === 'es') return demo ? './?lang=es' : './?demo=1&lang=es';
  return demo ? './?lang=en' : './?demo=1&lang=en';
};

const pageFromHash = (): PageId => {
  const id = window.location.hash.replace(/^#\/?/, '');
  return (PAGES.some((p) => p.id === id) ? id : 'dashboard') as PageId;
};

export function App({ store: base = db, today = localIsoToday() }: { store?: NovaFitWebDb; today?: string }) {
  const [demo] = useState(() => new URLSearchParams(window.location.search).get('demo') === '1');
  const [prefs, setPrefs] = useState<Prefs>(() => readPrefs(demo));
  const [profiles, setProfiles] = useState<Profile[]>(() => demo ? [] : readProfiles());
  const [sampleEntries, setSampleEntries] = useState(() => demo ? demoEntries(today).reverse() : []);
  const [sampleSessions, setSampleSessions] = useState<WorkoutSession[]>(() =>
    demo ? demoSessions(today).map((session, id) => ({ ...session, id: id + 1 })).reverse() : []);
  const sampleId = useRef(sampleSessions.length);
  const pages = demo ? PAGES.filter((p) => p.id !== 'profiles' && p.id !== 'settings') : PAGES;
  // Use one visible, accessible name on each surface, including the narrow bottom navigation.
  const [narrow] = useState(() => window.matchMedia?.('(max-width: 760px)'));
  const [compact, setCompact] = useState(narrow?.matches ?? false);
  useEffect(() => {
    const resize = () => setCompact(narrow?.matches ?? false);
    narrow?.addEventListener('change', resize);
    return () => narrow?.removeEventListener('change', resize);
  }, [narrow]);
  const [requestedDate, setRequestedDate] = useState<string>();
  const [counts, setCounts] = useState<Record<number, number>>({});
  const profileId = profiles.some((p) => p.id === prefs.profileId) ? prefs.profileId : 1;
  const store = useMemo(() => storeFor(base, profileId), [base, profileId]);
  const [requestedPage, setPage] = useState<PageId>(pageFromHash);
  const page = pages.some((p) => p.id === requestedPage) ? requestedPage : 'dashboard';
  const [snapshot, setSnapshot] = useState<{ store: NovaFitWebDb; entries: HealthEntry[]; sessions: WorkoutSession[] } | null>(null);
  // A snapshot belongs to one store. Never render or export it under another profile.
  const activeStore = useRef(store);
  activeStore.current = store;
  const requestId = useRef(0);
  const ready = snapshot?.store === store;
  const entries = demo ? sampleEntries : ready ? snapshot.entries : EMPTY_ENTRIES;
  const sessions = demo ? sampleSessions : ready ? snapshot.sessions : EMPTY_SESSIONS;
  const [loadError, setLoadError] = useState(false);
  const { language, theme } = prefs;
  const t = (key: string, values?: Record<string, string | number>) => tr(language, key, values);
  const updatePrefs = (next: Prefs) => {
    setPrefs(next);
    if (!demo) savePrefs(next);
    // A URL override applies on entry. Later changes must survive a reload.
    const url = new URL(window.location.href);
    url.searchParams.delete('lang');
    url.searchParams.delete('theme');
    if (demo) {
      url.searchParams.set('lang', next.language);
      url.searchParams.set('theme', next.theme);
    }
    window.history.replaceState(null, '', url);
  };
  // Each profile keeps its own goals, language, theme, level, sport focus and personal why.
  const switchProfile = (id: number) => {
    setRequestedDate(undefined);
    updatePrefs(readProfilePrefs(id, prefs));
  };

  useEffect(() => {
    if (page !== 'records') setRequestedDate(undefined);
    document.documentElement.scrollTop = 0;
  }, [page]);

  useEffect(() => {
    applyTheme(theme);
    document.documentElement.lang = language;
    document.documentElement.dir = directionFor(language);
  }, [language, theme]);

  useEffect(() => {
    const label = tr(language, PAGES.find((p) => p.id === page)?.key ?? 'nav_dashboard');
    const link = document.querySelector<HTMLElement>('.sidebar [aria-current="page"]');
    if (link && typeof link.scrollIntoView === 'function') {
      link.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    }
    document.title = `NovaFit · ${label}`;
  }, [page, language]);

  useEffect(() => {
    const onHash = () => setPage(pageFromHash());
    window.addEventListener('hashchange', onHash);
    return () => window.removeEventListener('hashchange', onHash);
  }, []);

  const reload = useCallback(async () => {
    if (activeStore.current !== store) return;
    const id = ++requestId.current;
    const [nextEntries, nextSessions] = await Promise.all([listEntries(store), listSessions(store)]);
    if (activeStore.current === store && id === requestId.current) {
      setSnapshot({ store, entries: nextEntries, sessions: nextSessions });
      setLoadError(false);
    }
  }, [store]);

  useEffect(() => {
    // A demo never opens IndexedDB. It also never reads the user's profile list or preferences.
    if (demo) return;
    void reload().catch(() => { if (activeStore.current === store) setLoadError(true); });
    return () => { requestId.current += 1; };
  }, [reload, store, demo]);

  async function saveEntry(entry: HealthEntry) {
    if (demo) {
      setSampleEntries((rows) => [entry, ...rows.filter((e) => e.date !== entry.date)]
        .sort((a, b) => b.date.localeCompare(a.date)));
      return;
    }
    await store.entries.put(entry);
    await reload();
  }

  async function deleteEntry(date: string) {
    if (demo) return setSampleEntries((rows) => rows.filter((e) => e.date !== date));
    await store.entries.delete(date);
    await reload();
  }

  async function addWorkout(session: WorkoutSession) {
    if (demo) {
      const id = ++sampleId.current;
      setSampleSessions((rows) => [{ ...session, id }, ...rows].sort((a, b) => b.date.localeCompare(a.date)));
      return;
    }
    await store.workouts.add(session);
    await reload();
  }

  async function deleteWorkout(id: number) {
    if (demo) return setSampleSessions((rows) => rows.filter((s) => s.id !== id));
    await store.workouts.delete(id);
    await reload();
  }

  const go = (id: PageId) => {
    window.location.hash = `/${id}`;
    setPage(id);
  };

  function download(content: string, type: string, name: string) {
    const url = URL.createObjectURL(new Blob([content], { type }));
    const link = Object.assign(document.createElement('a'), { href: url, download: name });
    link.click();
    URL.revokeObjectURL(url);
  }

  function requireActiveProfile() {
    if (!ready || activeStore.current !== store) throw new Error('Profile changed or is still loading. Please try again.');
  }

  async function exportJson() {
    requireActiveProfile();
    download(JSON.stringify(exportPayload([...entries].reverse(), [...sessions].reverse()), null, 2) + '\n', 'application/json', `novafit-web-export-${today}.json`);
  }

  async function exportReport() {
    requireActiveProfile();
    const profileName = profiles.find((p) => p.id === profileId)?.name ?? '';
    const html = buildHtmlReport({ entries, sessions, goals: prefs.goals, language, today, profileName });
    download(html, 'text/html', `novafit-web-report-${today}.html`);
  }

  async function exportCsv() {
    requireActiveProfile();
    download(entriesToCsv([...entries].reverse()), 'text/csv', `novafit-web-records-${today}.csv`);
  }

  async function importCsv(text: string): Promise<string> {
    requireActiveProfile();
    const outcome = csvToEntries(text);
    const result = await importPreservingRecords(store, outcome.entries, []);
    await reload();
    return t('imported_records', { imported: result.entries, invalid: outcome.invalid }) + retainedMessage(result.retained);
  }

  useEffect(() => {
    if (demo || page !== 'profiles') return;
    void Promise.all(profiles.map(async (p) => [p.id, await storeFor(base, p.id).entries.count()] as const)).then((rows) => setCounts(Object.fromEntries(rows)));
  }, [page, profiles, base, entries, demo]);

  async function createProfile(name: string): Promise<string> {
    const clean = validateName(name, profiles);
    const next = [...profiles, { id: Math.max(...profiles.map((p) => p.id)) + 1, name: clean }];
    setProfiles(next);
    saveProfiles(next);
    return t('profile_created', { name: clean });
  }

  async function removeProfile(profile: Profile): Promise<string> {
    await deleteProfileData(base, profile.id);
    const next = profiles.filter((p) => p.id !== profile.id);
    setProfiles(next);
    saveProfiles(next);
    forgetProfilePrefs(profile.id);
    if (profileId === profile.id) switchProfile(1);
    return t('profile_deleted', { name: profile.name });
  }

  function retainedMessage(count: number) {
    const labels = { en: 'Existing or duplicate records kept', es: 'Registros existentes o duplicados conservados', he: 'רשומות קיימות או כפולות נשמרו' };
    return ` · ${labels[language]}: ${count}`;
  }

  async function importJson(text: string): Promise<string> {
    requireActiveProfile();
    const outcome = parseImport(text);
    const result = await importPreservingRecords(store, outcome.entries, outcome.sessions);
    await reload();
    return t('web_import_done', { entries: result.entries, sessions: result.sessions, invalid: outcome.invalid }) + retainedMessage(result.retained);
  }

  return (
    <div className="shell">
      <a
        className="skip-link"
        href="#main"
        onClick={(event) => {
          // The hash router would read #main as a page; focus the content without changing the route.
          event.preventDefault();
          document.getElementById('main')?.focus();
        }}
      >{t('web_skip')} ↓</a>
      <header className="topbar">
        <div className="brand">
          <img className="app-mark" alt="" src="./novafit-icon-192.png" width="46" height="46" />
          <div>
            <p className="brand__name">
              NovaFit <span className="badge" dir="ltr">{t('web_badge')}</span>
            </p>
            <p className="brand__tagline">{t('web_tagline')}</p>
          </div>
        </div>
        <Weather language={language} key={profileId} />
        <div className="selectors">
          {!demo && <label>
            {t('user')}
            <select value={profileId} onChange={(e) => switchProfile(Number(e.target.value))}>
              {profiles.map((p) => (
                <option key={p.id} value={p.id}>{p.id === 1 && p.name === 'Primary User' && language !== 'en' ? t('web_default_profile') : p.name}</option>
              ))}
            </select>
          </label>}
          <label>
            {t('language')}
            <select value={language} onChange={(e) => updatePrefs({ ...prefs, language: e.target.value as Language })}>
              {Object.entries(LANGUAGES).map(([code, item]) => (
                <option key={code} value={code}>{item.label}</option>
              ))}
            </select>
          </label>
          <label>
            {t('theme')}
            <select value={theme} onChange={(e) => updatePrefs({ ...prefs, theme: e.target.value })}>
              {Object.entries(THEMES).map(([id, item]) => (
                <option key={id} value={id}>{item.label}</option>
              ))}
            </select>
          </label>
        </div>
      </header>

      <div className="journal-switch">
        {demo ? <span>{t('web_demo_note')}</span> : (
          <details><summary>{t('web_local')}</summary><p>{t('web_storage_note')}</p></details>
        )}
        <a href={journalDestination(demo, language)}>{t(demo ? 'web_open' : 'web_demo')} {language === 'he' ? '←' : '→'}</a>
      </div>
      <div className="workspace">
        <nav className="sidebar" aria-label="NovaFit">
          {!compact && (ready || demo) && <DayRail key={profileId} entries={entries} sessions={sessions} today={today} language={language} />}
          <ul>
            {pages.map(({ id, key }) => (
              <li key={id}>
                <a href={`#/${id}`} className={page === id ? 'nav nav--active' : 'nav'} aria-current={page === id ? 'page' : undefined} onClick={(e) => { e.preventDefault(); go(id); }}>
                  <Charm name={id} />
                  <span>{t(compact ? 'web_nav_' + id : key)}</span>
                </a>
              </li>
            ))}
          </ul>
          <div className="card privacy">
            <p className="card__title"><Lock aria-hidden size={14} /> {t('privacy_title')}</p>
            <p>{t('recommendation_disclaimer')}</p>
          </div>
        </nav>

        <main className="content" id="main" tabIndex={-1}>
          {!demo && !ready && page !== 'profiles' ? <p role={loadError ? 'alert' : 'status'}>{loadError
            ? ({ en: 'Unable to load this profile. Reload to retry.', es: 'No se pudo cargar este perfil. Recarga para reintentar.', he: 'לא ניתן לטעון את הפרופיל. יש לטעון מחדש כדי לנסות שוב.' })[language]
            : ({ en: 'Loading profile…', es: 'Cargando perfil…', he: 'טוען פרופיל…' })[language]}</p> : <>
          {page === 'dashboard' && <DashboardPage demo={demo} language={language} entries={entries} goals={prefs.goals} today={today} why={demo ? t('web_demo_why') : prefs.why} onAddRecord={(date) => { setRequestedDate(date); go('records'); }} onNavigate={go} />}
          {page === 'records' && (
            <RecordsPage
              key={prefs.profileId}
              language={language}
              entries={entries}
              today={today}
              demo={demo}
              initialDate={requestedDate}
              onSave={saveEntry}
              onDelete={deleteEntry}
            />
          )}
          {page === 'training' && (
            <TrainingPage
              key={prefs.profileId}
              language={language}
              sessions={sessions}
              today={today}
              onAdd={addWorkout}
              onDelete={deleteWorkout}
            />
          )}
          {page === 'trends' && <TrendsPage language={language} entries={entries} goals={prefs.goals} today={today} />}
          {page === 'motivation' && <MotivationPage language={language} entries={entries} goals={prefs.goals} today={today} why={demo ? t('web_demo_why') : prefs.why} />}
          {page === 'coach' && <CoachPage language={language} entries={entries} sessions={sessions} goals={prefs.goals} level={prefs.activityLevel} focus={prefs.sportFocus} today={today} />}
          {page === 'profiles' && (
            <ProfilesPage language={language} profiles={profiles} activeId={profileId} counts={counts} onCreate={createProfile} onActivate={switchProfile} onDelete={removeProfile} />
          )}
          {page === 'settings' && <SettingsPage key={prefs.profileId} language={language} prefs={prefs} onSave={updatePrefs} onExport={exportJson} onImport={importJson} onExportCsv={exportCsv} onExportReport={exportReport} onImportCsv={importCsv} />}
          </>}
          {compact && (ready || demo) && <DayRail key={profileId} entries={entries} sessions={sessions} today={today} language={language} />}
        </main>
      </div>
    </div>
  );
}
