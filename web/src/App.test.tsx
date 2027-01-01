import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { App } from './App';
import { NovaFitWebDb } from './db';
import { languageKeys, tr } from './i18n';

let counter = 0;
const freshStore = () => new NovaFitWebDb(`novafit-test-${++counter}`);
const open = (path: string) => window.history.replaceState(null, '', path);

beforeEach(() => {
  localStorage.clear();
  open('/');
});

describe('catalogue exported from the desktop app', () => {
  it('has the same keys in English, Spanish and Hebrew', () => {
    const en = languageKeys('en').sort();
    expect(languageKeys('es').sort()).toEqual(en);
    expect(languageKeys('he').sort()).toEqual(en);
    expect(tr('es', 'training_vs_last_week', { change: 12 })).toBe('+12 min frente a la semana pasada');
  });
});

describe('training page', () => {
  it('keeps a duration preset editable and never submits it on selection', async () => {
    open('/#/training');
    const user = userEvent.setup();
    render(<App store={freshStore()} today="2026-10-19" />);
    const minutes = await screen.findByLabelText('Minutes');
    const preset = screen.getByRole('button', { name: 'Minutes: 30' });
    await user.click(preset);
    expect(minutes).toHaveValue('30');
    expect(preset).toHaveAttribute('aria-pressed', 'true');
    await user.clear(minutes);
    await user.type(minutes, '28');
    expect(preset).toHaveAttribute('aria-pressed', 'false');
    expect(screen.getAllByText(/No sessions yet/)).toHaveLength(2);
  });

  it('saves a session and shows it in the table and the weekly card', async () => {
    open('/#/training');
    const user = userEvent.setup();
    render(<App store={freshStore()} today="2026-10-19" />);
    expect(await screen.findAllByText(/No sessions yet/)).toHaveLength(2); // chart and table empty states
    await user.type(screen.getByLabelText('Minutes'), '32');
    await user.click(screen.getByRole('button', { name: /Save session/ }));
    const table = await screen.findByRole('table');
    expect(within(table).getByText('Walking')).toBeInTheDocument();
    expect(within(table).getByText('160')).toBeInTheDocument(); // 32 min × RPE 5
    expect(screen.getByText('32 min')).toBeInTheDocument();
  });

  it('rejects an invalid duration with an alert', async () => {
    open('/#/training');
    const user = userEvent.setup();
    render(<App store={freshStore()} today="2026-10-19" />);
    await user.type(await screen.findByLabelText('Minutes'), '900');
    await user.click(screen.getByRole('button', { name: /Save session/ }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Duration must be between 1 and 600');
  });
});

describe('records, dashboard and coach', () => {
  it('saves a daily record, then the dashboard and coach read it', async () => {
    open('/#/records');
    const user = userEvent.setup();
    const store = freshStore();
    render(<App store={store} today="2026-10-19" />);
    await user.type(await screen.findByLabelText('Steps'), '11000');
    await user.type(screen.getByLabelText('Water (L)'), '2.4');
    await user.click(screen.getByLabelText('Happy'));
    await user.click(screen.getByRole('button', { name: /Save record/ }));
    expect(await screen.findByRole('status')).toHaveTextContent('2026-10-19');
    expect(await store.entries.get('2026-10-19')).toMatchObject({ steps: 11000, waterL: 2.4, mood: 'Happy' });

    await user.click(screen.getByRole('link', { name: tr('en', 'nav_dashboard') }));
    expect((await screen.findAllByText('11,000')).length).toBeGreaterThanOrEqual(2); // average and best day

    await user.click(screen.getByRole('link', { name: tr('en', 'nav_recommendations') }));
    expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(tr('en', 'recommendation_title'));
    expect(screen.getByText(tr('en', 'data_confidence'))).toBeInTheDocument();
  });

  it('keeps profiles isolated and deletes only the removed profile', async () => {
    open('/#/records');
    const user = userEvent.setup();
    const store = freshStore();
    render(<App store={store} today="2026-10-19" />);
    await user.type(await screen.findByLabelText('Steps'), '7000');
    await user.type(screen.getByLabelText('Water (L)'), '2');
    await user.click(screen.getByRole('button', { name: /Save record/ }));
    await screen.findByRole('status');

    await user.click(screen.getByRole('link', { name: tr('en', 'nav_profiles') }));
    await user.type(await screen.findByLabelText(tr('en', 'display_name')), 'Robin');
    await user.click(screen.getByRole('button', { name: tr('en', 'create') }));
    expect(await screen.findByRole('status')).toHaveTextContent('Robin');
    await user.click(screen.getAllByRole('button', { name: tr('en', 'activate') })[0]);

    await user.click(screen.getByRole('link', { name: tr('en', 'nav_records') }));
    expect(await screen.findByText(tr('en', 'no_records'))).toBeInTheDocument();
    expect(await store.entries.count()).toBe(1); // the primary profile still has its record

    vi.spyOn(window, 'confirm').mockReturnValue(true);
    await user.click(screen.getByRole('link', { name: tr('en', 'nav_profiles') }));
    await user.click(await screen.findByRole('button', { name: `${tr('en', 'delete_profile')} Robin` }));
    expect(await screen.findByRole('status')).toHaveTextContent(tr('en', 'profile_deleted', { name: 'Robin' }));
    expect(await store.entries.count()).toBe(1);
  });

  it('drops an unsaved draft when the active profile changes', async () => {
    localStorage.setItem('novafit-web:profiles', JSON.stringify([{ id: 1, name: 'Alex' }, { id: 2, name: 'Robin' }]));
    open('/#/records');
    const user = userEvent.setup();
    const store = freshStore();
    render(<App store={store} today="2026-10-19" />);
    await user.type(await screen.findByLabelText('Steps'), '7000');
    await user.selectOptions(screen.getByLabelText(tr('en', 'user')), 'Robin');
    expect(await screen.findByLabelText('Steps')).toHaveDisplayValue('');
    expect(await store.entries.count()).toBe(0);
  });

  it('skips to the content without leaving the current page', async () => {
    open('/#/training');
    const user = userEvent.setup();
    render(<App store={freshStore()} today="2026-10-19" />);
    await user.type(await screen.findByLabelText('Minutes'), '25');
    await user.click(screen.getByRole('link', { name: new RegExp(tr('en', 'web_skip') + ' ↓') }));
    expect(window.location.hash).toBe('#/training');
    expect(document.activeElement).toBe(document.getElementById('main'));
    expect(screen.getByLabelText('Minutes')).toHaveDisplayValue('25');
  });

  it('exports a self-contained HTML report of the active profile', async () => {
    const blobs: Blob[] = [];
    const createObjectURL = vi.fn((blob: Blob) => { blobs.push(blob); return 'blob:report'; });
    Object.assign(URL, { createObjectURL, revokeObjectURL: vi.fn() });
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => undefined);
    open('/#/settings');
    const user = userEvent.setup();
    const store = freshStore();
    await store.entries.put({ date: '2026-10-19', steps: 9000, waterL: 2, calories: null, mood: null, note: null });
    render(<App store={store} today="2026-10-19" />);
    await user.click(await screen.findByRole('button', { name: tr('en', 'export_report') }));
    expect(click).toHaveBeenCalled();
    const html = await blobs[0].text();
    expect(html).toContain('<html lang="en" dir="ltr">');
    expect(html).toContain('NovaFit · Primary User');
    expect(html).toContain('9,000');
    click.mockRestore();
  });

  it('shows the trend lab with weekday rhythm and mood distribution', async () => {
    open('/#/trends');
    const user = userEvent.setup();
    const store = freshStore();
    await store.entries.bulkPut([
      { date: '2026-10-12', steps: 12000, waterL: 2.5, calories: null, mood: 'Happy', note: null },
      { date: '2026-10-19', steps: 10000, waterL: 2, calories: null, mood: 'Happy', note: null },
      { date: '2026-10-18', steps: 3000, waterL: 1, calories: null, mood: null, note: null },
    ]);
    render(<App store={store} today="2026-10-19" />);
    expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(tr('en', 'chart_view_trend_lab'));
    const weekdays = await screen.findByRole('list', { name: tr('en', 'web_trend_weekday') });
    expect(within(weekdays).getByText('11,000')).toBeInTheDocument(); // two Mondays averaged
    const moods = screen.getByRole('list', { name: tr('en', 'web_trend_moods') });
    expect(within(moods).getAllByRole('listitem')).toHaveLength(2);
    expect(screen.getByText(tr('en', 'insight_best_weekday', { weekday: tr('en', 'weekday_monday') }), { exact: false })).toBeInTheDocument();
    await user.selectOptions(screen.getByLabelText(tr('en', 'web_trend_range')), '90');
    expect(screen.getByText(tr('en', 'web_trend_subtitle', { days: 90 }))).toBeInTheDocument();
  });

  it('switches the document to Hebrew right-to-left', async () => {
    open('/?lang=he#/training');
    render(<App store={freshStore()} today="2026-10-19" />);
    await waitFor(() => expect(document.documentElement.dir).toBe('rtl'));
    expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent('יומן אימונים');
  });
});

describe('profile load race safety', () => {
  it('hides old data and exports while the next profile loads, and ignores a late previous-profile read', async () => {
    const { storeFor } = await import('./profiles');
    localStorage.setItem('novafit-web:profiles', JSON.stringify([{ id: 1, name: 'Alex' }, { id: 2, name: 'Robin' }]));
    open('/#/settings');
    const user = userEvent.setup();
    const store = freshStore();
    const other = storeFor(store, 2);
    await store.entries.put({ date: '2026-10-19', steps: 9000, waterL: 2, calories: null, mood: null, note: 'private primary' });
    let finish!: (rows: never[]) => void;
    const delay = vi.spyOn(other.entries, 'toArray').mockImplementationOnce(() => new Promise<never[]>((resolve) => { finish = resolve; }) as ReturnType<typeof other.entries.toArray>);
    render(<App store={store} today="2026-10-19" />);
    await screen.findByRole('button', { name: tr('en', 'export_report') });
    await user.selectOptions(screen.getByLabelText(tr('en', 'user')), 'Robin');
    await waitFor(() => expect(delay).toHaveBeenCalled());
    expect(screen.queryByRole('button', { name: tr('en', 'export_report') })).not.toBeInTheDocument();
    expect(screen.getByRole('status')).toHaveTextContent('Loading profile');
    await user.selectOptions(screen.getByLabelText(tr('en', 'user')), 'Alex');
    await screen.findByRole('button', { name: tr('en', 'export_report') });
    finish([]); // The slow Robin result must not overwrite Alex's later snapshot.
    await waitFor(() => expect(screen.queryByText('Loading profile…')).not.toBeInTheDocument());
    await user.click(screen.getByRole('link', { name: tr('en', 'nav_records') }));
    expect(await screen.findByText('private primary')).toBeInTheDocument();
    delay.mockRestore();
  });
});

describe('non-destructive import UI', () => {
  it.each(['json', 'csv'])('keeps an existing daily record when importing %s', async (format) => {
    open('/#/settings');
    const user = userEvent.setup();
    const store = freshStore();
    const original = { date: '2026-10-19', steps: 9000, waterL: 2, calories: null, mood: null, note: 'preserve original' };
    await store.entries.put(original);
    render(<App store={store} today="2026-10-19" />);
    const content = format === 'json'
      ? JSON.stringify({ health_data: [{ ...original, steps: 1, water_l: 1, note: 'replacement' }] })
      : 'Date,Steps,Water (L),Calories,Mood,Note\n2026-10-19,1,1,,,replacement\n';
    const input = await screen.findByLabelText(tr('en', format === 'json' ? 'import_json' : 'import_csv'));
    await user.upload(input, new File([content], `data.${format}`, { type: format === 'json' ? 'application/json' : 'text/csv' }));
    expect(await screen.findByRole('status')).toHaveTextContent('Existing or duplicate records kept: 1');
    expect(await store.entries.get(original.date)).toEqual(original);
  });
});

describe('private journal and temporary demo', () => {
  it('keeps sample edits in memory, without exposing stored names, notes or preferences', async () => {
    const store = freshStore();
    await store.entries.put({ date: '2026-10-19', steps: 5, waterL: 1, calories: null, mood: null, note: 'hidden note' });
    localStorage.setItem('novafit-web:profiles', JSON.stringify([{ id: 1, name: 'hidden name' }]));
    const prefs = JSON.stringify({ why: 'hidden reason', language: 'he' });
    localStorage.setItem('novafit-web:prefs', prefs);
    open('/?demo=1#/records');
    const user = userEvent.setup();
    const first = render(<App store={store} today="2026-10-19" />);
    await screen.findByRole('table');
    expect(screen.queryByText(/hidden (name|note|reason)/)).toBeNull();
    expect(screen.queryByLabelText(tr('en', 'user'))).toBeNull();
    await user.type(screen.getByLabelText('Steps'), '20');
    await user.type(screen.getByLabelText('Water (L)'), '1');
    await user.type(screen.getByLabelText(tr('en', 'note')), 'temporary');
    await user.click(screen.getByRole('button', { name: /Save record/ }));
    expect(await screen.findByText('temporary')).toBeInTheDocument();
    await user.selectOptions(screen.getByLabelText(tr('en', 'language')), 'es');
    expect(localStorage.getItem('novafit-web:prefs')).toBe(prefs);
    expect(await store.entries.count()).toBe(1);
    expect((await store.entries.get('2026-10-19'))?.note).toBe('hidden note');
    expect(await store.workouts.count()).toBe(0);
    first.unmount();
    render(<App store={store} today="2026-10-19" />);
    await screen.findByRole('table');
    expect(screen.queryByText('temporary')).toBeNull();
  });

  it.each(['profiles', 'settings'])('keeps private %s routes out of the demo', async (route) => {
    const store = freshStore();
    open('/?demo=1&lang=he#/' + route);
    render(<App store={store} today="2026-10-19" />);
    expect(await screen.findByRole('heading', { level: 1 })).toHaveAttribute('id', 'dashboard-title');
    expect(document.documentElement.dir).toBe('rtl');
    expect(store.isOpen()).toBe(false);
  });
});

it('draws gaps in the water chart and labels coverage across the recorded period', async () => {
  const store = freshStore();
  await store.entries.bulkAdd(['2026-10-17', '2026-10-19'].map((date) =>
    ({ date, waterL: 2, steps: 0, mood: null, calories: null, note: null })));
  const { container } = render(<App store={store} today="2026-10-19" />);
  expect(await screen.findByText('Historical coverage: 66.7%')).toBeVisible();
  expect(container.querySelector('path.chart__line')?.getAttribute('d')).toMatch(/^M[^L]+M[^L]+$/);
});
