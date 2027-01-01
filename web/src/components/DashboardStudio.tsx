import { Charm } from './Charm';
import type { DailyPoint, Goals } from '../domain/analytics';
import { tr, type Language } from '../i18n';
import './dashboardStudio.css';

const copy = {
  en: { station: 'TODAY / FIELD STATION', missing: 'No record for today', route: 'NEGEV · STUDIO', recorded: 'Today recorded' },
  es: { station: 'HOY / ESTACIÓN DE CAMPO', missing: 'Sin registro de hoy', route: 'NÉGUEV · STUDIO', recorded: 'Hoy registrado' },
  he: { station: 'היום / תחנת שטח', missing: 'אין רישום להיום', route: 'נגב · סטודיו', recorded: 'היום תועד' },
};

export function Station({ point, goals, language }: { point: DailyPoint; goals: Goals; language: Language }) {
  const labels = copy[language];
  const nf = new Intl.NumberFormat(language, {maximumFractionDigits: 2});
  const t = (key: string) => tr(language, key);
  const readings = [
    { icon:'steps' as const, title: t('steps'), amount: point.steps, goal: goals.stepGoal, goalLabel: t('step_goal') },
    { icon:'water' as const, title: t('water'), amount: point.waterL, goal: goals.waterGoalL, goalLabel: t('water_goal') },
  ];
  return <aside className="field-station">
    <p className="field-station__caption">{labels.station}</p>
    <p className="field-station__date"><bdi>{point.date}</bdi> <span>{point.tracked ? labels.recorded : labels.missing}</span></p>
    <div className="field-station__readings">
      {readings.map(r => {
        const percentage = r.goal > 0 ? Math.max(0,Math.min(100,Math.round(100*r.amount/r.goal))) : 0;
        return <div className="field-station__dial" key={r.icon}>
          <svg viewBox="0 0 80 80" aria-hidden="true">
            <circle cx="40" cy="40" r="36" className="field-station__ticks" />
            <circle cx="40" cy="40" r="31" className="field-station__track" />
            {point.tracked && <circle cx="40" cy="40" r="31" pathLength="100" className="field-station__arc"
                strokeDasharray={percentage+' 100'} transform="rotate(-90 40 40)" />}
          </svg>
          <span className="field-station__symbol"><Charm name={r.icon} /></span>
          <span className="field-station__name">{r.title}</span>
          <strong><bdi>{point.tracked ? nf.format(r.amount) : '—'}</bdi></strong>
          <small>{r.goalLabel}: <bdi>{nf.format(r.goal)}</bdi></small>
        </div>;
      })}
    </div>
    <p className="field-station__signature">{labels.route} <span lang="en">KC ✦ LT</span></p>
  </aside>;
}

/** Decorative engraving, one drawing per instrument; the numeric card remains the data source. */
export function MetricEtching({name}: { name: string }) {
  const outline = {
    steps: <path d="M3 23h7l3-10 4 15 5-19 4 17 5-6h8"/>,
    water: <><path d="M20 4C16 11 8 18 8 24a12 12 0 0 0 24 0C32 18 24 11 20 4Z"/><path d="M12 25c0 4 3 7 7 7"/></>,
    streak: <><path d="M20 2c6 12 15 14 15 25A15 15 0 0 1 5 27c0-7 5-11 10-16 0 6 2 8 3 9 4-4 4-9 2-18Z"/><path d="M20 25c3 4 7 7 7 10H13c0-4 3-7 7-10Z"/></>,
    goals: <><circle cx="20" cy="20" r="16"/><circle cx="20" cy="20" r="10"/><path d="m14 20 4 4 17-19"/></>,
    consistency: <><path d="M5 8h30M5 20h30M5 32h30M8 5v30M20 5v30M32 5v30"/><circle cx="20" cy="20" r="6"/></>,
    trends: <><path d="M4 7v29h33M5 29 14 20l7 4 5-11 11-7"/><path d="M30 6h7v7"/></>,
    best: <><path d="M10 34h20M20 23v11M12 6h16v8a8 8 0 0 1-16 0ZM12 9H4v4a9 9 0 0 0 10 8M28 9h8v4a9 9 0 0 1-10 8"/></>,
  }[name];
  return <svg className="metric-etching" aria-hidden="true" viewBox="0 0 40 40" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">{outline}</svg>;
}
