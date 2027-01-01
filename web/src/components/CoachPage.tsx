import { Ridge } from './Ridge';
import { detailLabels } from './moreDetails';
import { useMemo, useState } from 'react';
import { ClipboardCheck, Footprints, Droplets, MoonStar, NotebookPen, Dumbbell, Compass, HeartPulse } from 'lucide-react';
import type { Goals } from '../domain/analytics';
import { buildPlan, type ActivityLevel } from '../domain/coach';
import type { HealthEntry } from '../domain/entries';
import type { WorkoutSession } from '../domain/workouts';
import { tr, type Language } from '../i18n';
import type { SportFocus } from '../settings';

import './coachMedals.css';

const icons = { data: ClipboardCheck, movement: Footprints, hydration: Droplets, recovery: MoonStar, context: NotebookPen, training: Dumbbell };

interface Props {
  language: Language;
  entries: HealthEntry[];
  sessions: WorkoutSession[];
  goals: Goals;
  level: ActivityLevel;
  focus: SportFocus;
  today: string;
}

export function CoachPage({ language, entries, sessions, goals, level, focus, today }: Props) {
  const copy = detailLabels[language];
  const t = (key: string) => tr(language, key);
  const [priority, setPriority] = useState<string>("all");
  const plan = useMemo(
    () => buildPlan(entries, goals, level, language, today, sessions, (k) => tr(language, `workout_kind_${k}`), tr(language, `sport_${focus}`)),
    [entries, goals, level, language, today, sessions, focus],
  );
  const selected = plan.items.some(item => item.priority === priority) ? priority : 'all';
  return (
    <section className="page" aria-labelledby="coach-title">
      <header className="page__header">
        <Ridge scene="coach" />
        <h1 id="coach-title">{t('recommendation_title')}</h1>
        <p>{plan.summary}</p>
      </header>
      <div className="stats">
        <article className="card stat">
          <h2 className="card__title"><HeartPulse aria-hidden size={16} /> {t('data_confidence')}</h2>
          <p className="card__value">{plan.confidencePct}%</p>
          <div className="meter" role="meter" aria-valuemin={0} aria-valuemax={100} aria-valuenow={plan.confidencePct} aria-label={t('data_confidence')}>
            <span style={{ inlineSize: `${plan.confidencePct}%` }} />
          </div>
        </article>
        <article className="card stat stat--wide">
          <h2 className="card__title">{t('suggested_weekly_rhythm')}</h2>
          <ul className="rhythm">
            {plan.weekly.map((line) => <li key={line}>{line}</li>)}
          </ul>
        </article>
      </div>
      <div className="nf-lens" role="group" aria-label={copy.filter}>
        <strong>{copy.filter}</strong>
        {['all', 'high', 'medium', 'low'].map((key) => {
          const count = plan.items.filter(item => key === 'all' || item.priority === key).length;
          return count > 0 && <button key={key} type="button" aria-pressed={key === selected}
            onClick={() => setPriority(key)}>{key === 'all' ? copy.all : t(`priority_${key}`)} · {count}</button>;
        })}
      </div>
      <ol className="recommendations studio-recommendations" aria-label={t('recommendations_heading')}>
        {plan.items.map((item, index) => {
          const Icon = icons[item.category as keyof typeof icons] ?? Compass;
          return (
          (selected === 'all' || item.priority === selected) && <li key={item.title} className={`card recommendation recommendation--${item.priority}`}>
            <div className="recommendation__head">
              <span className="coach-medal" aria-hidden><Icon size={28} strokeWidth={1.6} /></span>
              <h2>
                <span className="recommendation__index">{String(index + 1).padStart(2, '0')}</span> {item.title}
              </h2>
              <span className={`pill pill--${item.priority}`}>{t(`priority_${item.priority}`)}</span>
            </div>
            <p className="coach-action"><strong>{t('action')}:</strong> {item.action}</p>
            <p className="card__detail"><strong>{t('why')}:</strong> {item.reason}</p>
          </li>
          );
        })}
      </ol>
      <p className="scope">{plan.disclaimer}</p>
    </section>
  );
}
