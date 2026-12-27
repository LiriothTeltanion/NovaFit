import { useEffect, useRef, useState } from 'react';
import { WifiOff, X } from 'lucide-react';
import { cities, weather, type Conditions } from '../domain/weather';
import { tr, type Language } from '../i18n';
import { Charm } from './Charm';

export function Weather({ language }: { language: Language }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const active = useRef<AbortController | null>(null);
  const [index, setIndex] = useState(-1);
  const [result, setResult] = useState<Conditions | null>(null);
  const [pending, setPending] = useState(false);
  const [failed, setFailed] = useState(false);
  const [online, setOnline] = useState(navigator.onLine);
  const t = (key: string) => tr(language, 'sky_' + key);
  const nf = new Intl.NumberFormat(language, { maximumFractionDigits: 1 });

  useEffect(() => {
    const connection = () => {
      setOnline(navigator.onLine);
      if (!navigator.onLine) active.current?.abort();
    };
    window.addEventListener('online', connection);
    window.addEventListener('offline', connection);
    return () => {
      window.removeEventListener('online', connection);
      window.removeEventListener('offline', connection);
      active.current?.abort();
      active.current = null;
    };
  }, []);

  function reset() {
    active.current?.abort();
    active.current = null;
    setPending(false);
    setFailed(false);
    setResult(null);
    setIndex(-1);
  }
  async function check() {
    if (active.current || !online || !cities[index]) return;
    const controller = new AbortController();
    active.current = controller;
    setPending(true);
    setFailed(false);
    setResult(null);
    const timeout = window.setTimeout(() => controller.abort(), 8000);
    try {
      const current = await weather(index, controller.signal);
      if (active.current === controller) setResult(current);
    } catch {
      if (active.current === controller) setFailed(true);
    } finally {
      window.clearTimeout(timeout);
      if (active.current === controller) {
        active.current = null;
        setPending(false);
      }
    }
  }

  return (
    <div className="weather">
      <button
        className="weather__open"
        type="button"
        aria-haspopup="dialog"
        aria-label={online ? t('title') : t('offline') + ' · ' + t('title')}
        onClick={() => dialog.current?.showModal()}
      >
        {online ? <Charm name="weather" /> : <WifiOff size={20} aria-hidden />}
        {t(online ? 'title' : 'offline')}
      </button>
      <dialog
        className="forecast"
        ref={dialog}
        aria-labelledby="forecast-title"
        aria-describedby="forecast-about"
        onClose={reset}
      >
        <div className="forecast__head">
          <h2 id="forecast-title">
            <Charm name="weather" /> {t('title')}
          </h2>
          <button
            type="button"
            className="icon-button"
            aria-label={t('close')}
            onClick={() => dialog.current?.close()}
          >
            <X aria-hidden />
          </button>
        </div>
        <p id="forecast-about">{t('about')}</p>
        <label>
          {t('city')}
          <select
            disabled={pending}
            value={index}
            onChange={(e) => {
              setIndex(Number(e.target.value));
              setResult(null);
              setFailed(false);
            }}
          >
            <option value={-1}>{t('choose')}</option>
            {cities.map((city, i) => (
              <option value={i} key={city.en}>
                {city[language]}
              </option>
            ))}
          </select>
        </label>
        <button
          className="button button--accent"
          type="button"
          onClick={() => void check()}
          disabled={!online || pending || index < 0}
        >
          {t('check')}
        </button>
        <div role="status" aria-live="polite" aria-atomic="true">
          {!online ? (
            <p>{t('local')}</p>
          ) : pending ? (
            <p>{t('loading')}</p>
          ) : failed ? (
            <p>{t('failed')}</p>
          ) : result && cities[index] ? (
            <div className="forecast__reading">
              <strong>
                {cities[index][language]} · <bdi dir="ltr">{nf.format(result.celsius)} °C</bdi>
              </strong>
              <span>
                {t('wind')} <bdi dir="ltr">{nf.format(result.wind)} km/h</bdi>
              </span>
              <small>
                {t('device')}{' '}
                <bdi>
                  {new Date(result.time).toLocaleString(language, {
                    dateStyle: 'medium',
                    timeStyle: 'short',
                  })}
                </bdi>
              </small>
            </div>
          ) : null}
        </div>
        <small>
          <a href="https://open-meteo.com/" target="_blank" rel="noopener noreferrer">
            Open-Meteo
          </a>{' '}
          · CC BY 4.0
        </small>
      </dialog>
    </div>
  );
}
