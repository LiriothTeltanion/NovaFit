import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import axe from 'axe-core';
import { describe, expect, it, vi } from 'vitest';
import type { HealthEntry } from '../domain/entries';
import { RecordsPage } from './RecordsPage';

const entries: HealthEntry[] = [
  { date: '2027-01-01', steps: 8500, waterL: 2.25, calories: null, mood: 'focused', note: 'synthetic walk' },
  { date: '2026-12-31', steps: 0, waterL: 0, calories: 1800, mood: null, note: null },
];

describe('records add form and table', () => {
  it('saves through the Add form and resets the draft', async () => {
    const onSave = vi.fn(async (_entry: HealthEntry) => undefined);
    const user = userEvent.setup();
    render(
      <RecordsPage language="en" entries={entries} today="2027-01-02" onSave={onSave} onDelete={vi.fn()} />,
    );
    const form = screen.getByRole('form', { name: /add/i });
    await user.clear(within(form).getByLabelText('Date'));
    await user.type(within(form).getByLabelText('Date'), '2027-01-02');
    await user.type(within(form).getByLabelText('Steps'), '9000');
    await user.type(within(form).getByLabelText('Water (L)'), '2.5');
    await user.click(within(form).getByRole('button', { name: /save/i }));
    expect(onSave).toHaveBeenCalledTimes(1);
    expect(onSave.mock.calls[0][0]).toMatchObject({ date: '2027-01-02', steps: 9000, waterL: 2.5 });
    expect(await screen.findByRole('status')).toHaveTextContent('2027-01-02');
  });

  it('lists records, filters by note and loads a row back into the form', async () => {
    const user = userEvent.setup();
    render(
      <RecordsPage language="en" entries={entries} today="2027-01-02" onSave={vi.fn()} onDelete={vi.fn()} />,
    );
    const table = screen.getByRole('table');
    expect(within(table).getByText('2027-01-01')).toBeInTheDocument();
    expect(within(table).getByText('synthetic walk')).toBeInTheDocument();
    await user.type(screen.getByPlaceholderText(/search/i), 'synthetic');
    expect(within(table).queryByText('2026-12-31')).not.toBeInTheDocument();
    await user.click(within(table).getByRole('button', { name: /^Edit 2027-01-01/ }));
    const form = screen.getByRole('form', { name: /add/i });
    expect(within(form).getByLabelText('Steps')).toHaveValue('8500');
    expect(within(form).getByLabelText('Private note')).toHaveValue('synthetic walk');
  });

  it('has no axe violations besides jsdom-unmeasurable contrast', async () => {
    const { container } = render(
      <RecordsPage language="en" entries={entries} today="2027-01-02" onSave={vi.fn()} onDelete={vi.fn()} />,
    );
    const results = await axe.run(container, { rules: { 'color-contrast': { enabled: false } } });
    expect(results.violations).toEqual([]);
  });
});

