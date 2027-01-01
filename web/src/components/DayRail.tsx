import { useState } from 'react';
import type { HealthEntry } from '../domain/entries';
import { parseIsoDate, toIso, type WorkoutSession } from '../domain/workouts';
import { tr, type Language } from '../i18n';

type Props = {
  entries: HealthEntry[];
  sessions: WorkoutSession[];
  today: string;
  language: Language;
};

export function DayRail({ entries, sessions, today, language }: Props) {
  const [index, select] = useState(6);
  const day = new Intl.DateTimeFormat(language, { day: 'numeric', month: 'short', timeZone: 'UTC' });
  const count = new Intl.NumberFormat(language);
  const dates = Array.from({ length: 7 }, (_, i) => {
    const d = parseIsoDate(today);
    d.setUTCDate(d.getUTCDate() + i - 6);
    return toIso(d);
  });
  const minutes = new Map<string, number>();
  for (const session of sessions) {
    if (session.date >= dates[0] && session.date <= today)
      minutes.set(session.date, (minutes.get(session.date) ?? 0) + session.durationMin);
  }
  const logs = new Map(entries.map(entry => [entry.date, entry]));
  const date = dates[index];
  const entry = logs.get(date);
  const title = { es: 'Mi ritmo', en: 'My rhythm', he: 'הקצב שלי' }[language];
  const unit = { es: 'min', en: 'min', he: 'דק׳' }[language];
  const text = (d: string) => day.format(parseIsoDate(d));
  return <section className="dayrail" aria-label={title}>
    <div className="dayrail-head"><strong>{title}</strong><time dateTime={date}>{text(date)}</time></div>
    <div className="dayrail-strip">
      {dates.map((d,i) => <button key={d} type="button" aria-label={text(d)}
        aria-pressed={i === index} onClick={() => select(i)}>
        <span>{Number(d.slice(-2))}</span>
        <i data-on={logs.has(d)} /><i data-on={minutes.has(d)} />
      </button>)}
    </div>
    <div aria-live="polite" aria-atomic="true">
      <div><span>{tr(language,'steps')}</span><bdi>{entry ? count.format(entry.steps) : '—'}</bdi></div>
      <div><span>{tr(language,'web_nav_training')} ({unit})</span><bdi>{minutes.has(date) ? count.format(minutes.get(date) ?? 0) : '—'}</bdi></div>
    </div>
  </section>;
}
