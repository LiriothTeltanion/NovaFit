import { Droplets, Footprints, History, Minus, Plus } from 'lucide-react';
import type { Language } from '../i18n';
import { MAX_STEPS, MAX_WATER_L } from '../domain/entries';
import './quickLog.css';

export const quickCopy = {
  es: { adjust: 'Ajuste rápido del borrador', reuse: 'Copiar parámetros de la última sesión', draft: 'Edita antes de guardar. La fecha y la nota no cambian.', step: 'pasos', water: 'L', decrement: 'Restar', increment: 'Sumar' },
  en: { adjust: 'Quick draft adjustment', reuse: 'Copy the last session parameters', draft: 'Edit before saving. Date and note stay unchanged.', step: 'steps', water: 'L', decrement: 'Subtract', increment: 'Add' },
  he: { adjust: 'התאמה מהירה של הטיוטה', reuse: 'העתקת פרטי האימון האחרון', draft: 'אפשר לערוך לפני השמירה. התאריך וההערה נשארים ללא שינוי.', step: 'צעדים', water: 'ליטר', decrement: 'הפחתה', increment: 'הוספה' },
};

export function adjustDraft(raw: string, delta: number, type: 'steps' | 'water'): string | null {
  const cleaned = raw.trim().replace(',', '.');
  const n = cleaned ? Number(cleaned) : 0;
  const max = type === 'steps' ? MAX_STEPS : MAX_WATER_L;
  if (!Number.isFinite(n) || n < 0 || n > max || (type === 'steps' && cleaned !== '' && !/^\d+$/.test(cleaned))) return null;
  const next = Math.max(0, Math.min(max, Math.round((n + delta) * 100) / 100));
  return String(next);
}

export function QuickAdjust({ language, type, value, onChange }: {
  language: Language; type: 'steps' | 'water'; value: string; onChange: (value: string) => void;
}) {
  const c = quickCopy[language];
  const Icon = type === 'steps' ? Footprints : Droplets;
  const unit = type === 'steps' ? c.step : c.water;
  const amounts = type === 'steps' ? [-500, 500, 1000] : [-0.25, 0.25, 0.5];
  return <div className="quick-log" role="group" aria-label={c.adjust + ': ' + unit}>
    <Icon aria-hidden size={19} />
    {amounts.map(amount => {
      const next = adjustDraft(value, amount, type);
      const label = (amount < 0 ? c.decrement : c.increment) + ' ' + Math.abs(amount).toLocaleString(language) + ' ' + unit;
      const Sign = amount < 0 ? Minus : Plus;
      return <button key={amount} type="button" disabled={next === null} aria-label={label}
        onClick={() => { if (next !== null) onChange(next); }}><Sign size={13} aria-hidden /><bdi>{Math.abs(amount).toLocaleString(language)} {unit}</bdi></button>;
    })}
  </div>;
}

export function ReuseSession({ language, summary, onCopy }: { language: Language; summary: string; onCopy: () => void }) {
  const c = quickCopy[language];
  return <div className="quick-log quick-log--reuse">
    <button type="button" onClick={onCopy}><History aria-hidden size={18} /> {c.reuse}</button>
    <p className="quick-log__summary"><bdi>{summary}</bdi></p>
    <p className="card__detail">{c.draft}</p>
  </div>;
}
