import { Station, MetricEtching } from './DashboardStudio';
import { WeekLens } from './coreDetails';
import { useMemo, useState } from 'react';
import { ArrowUpRight, Image, Plus, Sparkles } from 'lucide-react';
import { Charm } from './Charm';
import { Landscape, skies, type Sky } from './Landscape';
import { Week } from './Week';
import { calculateDashboard, dailySeries, type Goals } from '../domain/analytics';
import { moodLabel, type HealthEntry } from '../domain/entries';
import { sparkKey } from '../domain/motivation';
import { tr, type Language } from '../i18n';
import { ConsistencyMap, DailyBars, WaterArea } from './Charts';

const WEEKDAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];

interface Props {
  demo: boolean;
  language: Language;
  entries: HealthEntry[];
  goals: Goals;
  today: string;
  why: string;
  onAddRecord: (date?: string) => void;
  onNavigate: (page: 'training' | 'settings' | 'trends') => void;
}

export function DashboardPage({ demo, language, entries, goals, today, why, onAddRecord, onNavigate }: Props) {
  const [sky,setSky]=useState<Sky>('sunrise');
  const nextSky=skies[(skies.indexOf(sky)+1)%skies.length];
  const t = (key: string, values?: Record<string, string | number>) => tr(language, key, values);
  const stats = useMemo(() => calculateDashboard(entries, goals, today), [entries, goals, today]);
  const last14 = useMemo(() => dailySeries(entries, 14, today), [entries, today]);
  const last49 = useMemo(() => dailySeries(entries, 49, today), [entries, today]);
  const nf = new Intl.NumberFormat(language === 'he' ? 'he-IL' : language);
  const spark = t(sparkKey(today, stats.entryCount)); // same rotation as the desktop Motivation Center
  const weekdayLabels = WEEKDAYS.map((d) => t(`weekday_${d}`));

  const cards = [
    { icon: 'steps' as const, title: t('metric_average_steps'), value: nf.format(stats.averageSteps), detail: `${t('step_goal')}: ${nf.format(goals.stepGoal)}` },
    { icon: 'water' as const, title: t('metric_average_water'), value: `${stats.averageWaterL} L`, detail: `${t('water_goal')}: ${goals.waterGoalL} L` },
    { icon: 'streak' as const, title: t('metric_current_longest'), value: `${stats.currentStreakDays} / ${stats.longestTrackingStreakDays}`, detail: t('motivation_current_streak') },
    { icon: 'goals' as const, title: t('metric_both_goals'), value: nf.format(stats.perfectGoalDays), detail: `${t('metric_tracked_days')}: ${stats.entryCount}` },
    { icon: 'consistency' as const, title: t('metric_consistency'), value: `${stats.consistencyScore}/100`, detail: `${t('web_coverage')}: ${stats.trackingCoveragePct}%`, meter: stats.consistencyScore },
    { icon: 'trends' as const, title: t('metric_recent_trend'), value: stats.recentStepChangePct == null ? '—' : `${stats.recentStepChangePct > 0 ? '+' : ''}${stats.recentStepChangePct}%`, detail: stats.recentStepChangePct == null ? t('need_14_records') : t('web_recent') },
    { icon: 'best' as const, title: t('metric_best_day'), value: stats.bestDate ? nf.format(stats.bestSteps) : '—', detail: stats.bestDate ?? t('no_records') },
  ];

  return (
    <section className="page nf-dashboard" aria-labelledby="dashboard-title">
      <header className="hero card vista">
        <Landscape day={today} sky={sky} />
        <div className="vista__copy">
          <p className="card__title"><Sparkles aria-hidden size={16} /> {t(demo ? 'web_start' : 'daily_spark')}</p>
          <h1 id="dashboard-title" className="hero__title">{demo ? t('web_demo_title') : spark}</h1>
          <p className="hero__why">
            {why || t('web_why_placeholder')}
          </p>
          <button className="button button--accent" type="button" onClick={() => onAddRecord(today)}>
            <Plus size={18} aria-hidden /> {t('nav_add')}
          </button>
        </div>
        <Station point={last14[last14.length - 1]} goals={goals} language={language} />
        <button className="vista__scene" type="button" onClick={()=>setSky(nextSky)}
          aria-label={t('web_scene') + ' · ' + t('web_' + sky)} title={t('web_scene')}>
          <Image size={16} aria-hidden /> <span aria-live="polite">{t('web_'+sky)}</span>
        </button>
      </header>
      <Week language={language} points={last14.slice(-7)} onOpen={onAddRecord} />

      {stats.entryCount > 0 && <WeekLens points={last14} language={language} />}
      {stats.entryCount === 0 ? (
        <section className="quick">
          <h2>{t('no_records')}</h2>
          <div className="quick__actions">
            <button type="button" className="card" onClick={()=>onNavigate('training')}>
              <Charm name="training" /> {t('web_quick_session')} <ArrowUpRight aria-hidden size={18}/>
            </button>
            <button type="button" className="card" onClick={()=>onNavigate(demo?'trends':'settings')}>
              <Charm name={demo?'trends':'goals'} /> {t(demo?'web_quick_trend':'web_quick_goal')} <ArrowUpRight aria-hidden size={18}/>
            </button>
          </div>
        </section>
      ) : (
        <>
          <div className="metrics">
            {cards.map(({ icon, title, value, detail, meter }) => (
              <article className="card stat" key={title}>
                <MetricEtching name={icon} />
                <h2 className="card__title"><Charm name={icon} /> {title}</h2>
                <p className="card__value"><bdi dir="ltr">{value}</bdi></p>
                <p className="card__detail"><bdi>{detail}</bdi></p>
                {meter != null && (
                  <div className="meter" role="meter" aria-valuemin={0} aria-valuemax={100} aria-valuenow={meter} aria-label={title}>
                    <span style={{ inlineSize: `${meter}%` }} />
                  </div>
                )}
              </article>
            ))}
          </div>

          <div className="chart-grid">
            <article className="card">
              <h2 className="card__title">{t('web_chart_steps')}</h2>
              <DailyBars points={last14} value={(p) => p.steps} goal={goals.stepGoal} label={t('web_chart_steps')} format={(v) => nf.format(v)} />
            </article>
            <article className="card">
              <h2 className="card__title">{t('web_chart_water')}</h2>
              <WaterArea points={last14} goal={goals.waterGoalL} label={t('web_chart_water')} />
            </article>
          </div>

          <article className="card">
            <h2 className="card__title">{t('web_chart_map')}</h2>
            <ConsistencyMap points={last49} stepGoal={goals.stepGoal} waterGoal={goals.waterGoalL} label={t('web_chart_map')} weekdays={weekdayLabels} />
            <p className="legend">
              <span className="legend__swatch map__cell--both" /> <span className="legend__swatch map__cell--one" /> <span className="legend__swatch map__cell--tracked" />{' '}
              <span className="legend__swatch map__cell--none" /> {t('web_map_legend')}
            </p>
          </article>

          <article className="card insights">
            {stats.bestWeekday != null && <p>💡 {t('insight_best_weekday', { weekday: weekdayLabels[stats.bestWeekday] })}</p>}
            {stats.dominantMood && <p>🙂 {t('dominant_mood', { value: moodLabel(stats.dominantMood, language) })}</p>}
            {stats.latestDate && (
              <p>🗓️ {t('latest_record', { date: stats.latestDate, steps: nf.format(entries.find((e) => e.date === stats.latestDate)?.steps ?? 0), water: entries.find((e) => e.date === stats.latestDate)?.waterL ?? 0 })}</p>
            )}
          </article>
        </>
      )}
    </section>
  );
}
