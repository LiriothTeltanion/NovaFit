import { useState } from 'react';
import { tr, type Language } from '../i18n';
import { moodLabel } from '../domain/entries';
import type { DailyPoint } from '../domain/analytics';
import './coreDetails.css';

export function detailText(language: Language) {
  return {
    en: { recent: 'Last 7 days', prior: 'Previous 7 days', explore: 'Explore a day', notes: 'With notes', all: 'All', logged: 'Recorded days', filter: 'Filter sessions', minutes: 'Total minutes' },
    es: { recent: 'Últimos 7 días', prior: '7 días anteriores', explore: 'Explorar un día', notes: 'Con notas', all: 'Todo', logged: 'Días registrados', filter: 'Filtrar sesiones', minutes: 'Minutos totales' },
    he: { recent: '7 הימים האחרונים', prior: '7 הימים הקודמים', explore: 'עיון לפי יום', notes: 'עם הערות', all: 'הכול', logged: 'ימים שתועדו', filter: 'סינון אימונים', minutes: 'סך הדקות' },
  }[language];
}

type LensProps = { points: DailyPoint[]; language: Language };

export function WeekLens({ points, language }: LensProps) {
  const [prior, setPrior] = useState(false);
  const labels = detailText(language);
  const days = prior ? points.slice(-14, -7) : points.slice(-7);
  const logged = days.filter(day => day.tracked);
  const nf = new Intl.NumberFormat(language, { maximumFractionDigits: 2 });
  const peak = Math.max(1, ...days.map(day => day.steps));
  return (
    <article className="card fit-lens">
      <div className="fit-switch">
        {[false, true].map(old => <button type="button" key={String(old)} aria-pressed={prior === old}
          onClick={() => setPrior(old)}>{old ? labels.prior : labels.recent}</button>)}
      </div>
      <div className="fit-strips" aria-hidden="true">
        {days.map(day => <span key={day.date} className={day.tracked ? 'logged' : ''}>
          <i style={{blockSize: (day.steps / peak * 100) + '%'}}/>
        </span>)}
      </div>
      <div className="fit-readings" aria-live="polite">
        <span><bdi>{days[0].date}</bdi> › <bdi>{days[6].date}</bdi><strong>{labels.logged}: {logged.length}/7</strong></span>
        <span>{tr(language, 'steps')}<strong>{logged.length ? nf.format(logged.reduce((sum, day) => sum + day.steps, 0)) : '—'}</strong></span>
        <span>{tr(language, 'water')}<strong>{logged.length ? nf.format(logged.reduce((sum, day) => sum + day.waterL, 0)) : '—'}</strong></span>
      </div>
    </article>
  );
}

export function DayLens({ points, language }: LensProps) {
  const [selected, setSelected] = useState('');
  const day = points.find(p => p.date === selected) ?? points[points.length - 1];
  const t = (key: string) => tr(language, key);
  return <article className="card fit-lens">
    <label>{detailText(language).explore}{' '}
      <select value={day.date} onChange={event => setSelected(event.target.value)}>
        {[...points].reverse().map(p => <option key={p.date} value={p.date}>{p.date}{p.tracked ? ' •' : ''}</option>)}
      </select>
    </label>
    <div className="fit-readings" aria-live="polite">
      {day.tracked ? <>
        <span>{t('steps')}<strong>{day.steps.toLocaleString(language)}</strong></span>
        <span>{t('water')}<strong>{day.waterL.toLocaleString(language)}</strong></span>
        <span>{t('calories')}<strong>{day.calories?.toLocaleString(language) ?? '—'}</strong></span>
        <span>{t('mood')}<strong>{moodLabel(day.mood, language) || '—'}</strong></span>
      </> : <span>{t('not_recorded')}</span>}
    </div>
  </article>;
}
