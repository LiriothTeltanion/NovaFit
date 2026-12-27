import { useState } from 'react';
import { Check, Pencil, Plus } from 'lucide-react';
import { tr, type Language } from '../i18n';
import type { DailyPoint } from '../domain/analytics';
import { parseIsoDate } from '../domain/workouts';
import { Charm } from './Charm';

interface Props {
  language: Language;
  points: DailyPoint[];
  onOpen: (day: string) => void;
}

// Use UTC for display, just as dailySeries does for calendar arithmetic.
// A missing date and an intentional zero are different states throughout the week.
export function Week({ language, points, onOpen }: Props) {
  const [selection, setSelection] = useState<string>();
  const selected = points.find((p) => p.date === selection) ?? points[points.length - 1];
  const t = (key: string) => tr(language, key);
  const nf = new Intl.NumberFormat(language);
  const label = new Intl.DateTimeFormat(language, { weekday: 'short', timeZone: 'UTC' });
  const full = new Intl.DateTimeFormat(language, { dateStyle: 'full', timeZone: 'UTC' });
  const Action = selected.tracked ? Pencil : Plus;
  return (
    <section className="card week" aria-label={t('web_week')}>
      <div className="week__days">
        {points.map((p) => {
          const day = parseIsoDate(p.date);
          return (
            <button
              type="button"
              key={p.date}
              onClick={() => setSelection(p.date)}
              className="week__day"
              aria-pressed={p === selected}
              title={full.format(day)}
            >
              <span>{label.format(day).replace(/\.$/, '')}</span>
              <strong>{day.getUTCDate()}</strong>
              <span className="visually-hidden">
                {' '}
                · {full.format(day)} · {p.tracked ? t('web_edit_day') : t('web_not_logged')}
              </span>
              {p.tracked ? <Check size={14} strokeWidth={3} aria-hidden /> : <i aria-hidden />}
            </button>
          );
        })}
      </div>
      <div className="week__detail" aria-live="polite" aria-atomic="true">
        <span>{full.format(parseIsoDate(selected.date))}</span>
        {selected.tracked ? (
          <div className="week__amounts">
            <span>
              <Charm name="steps" />
              <span className="visually-hidden">{t('steps')} </span>
              <bdi>{nf.format(selected.steps)}</bdi>
            </span>
            <span>
              <Charm name="water" />
              <span className="visually-hidden">{t('water')} </span>
              <bdi dir="ltr">{nf.format(selected.waterL)} L</bdi>
            </span>
          </div>
        ) : (
          <strong>{t('web_not_logged')}</strong>
        )}
      </div>
      <button className="button button--quiet" type="button" onClick={() => onOpen(selected.date)}>
        <Action size={16} aria-hidden /> {t(selected.tracked ? 'web_edit_day' : 'web_add_day')}
      </button>
    </section>
  );
}
