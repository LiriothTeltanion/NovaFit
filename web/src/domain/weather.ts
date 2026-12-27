// Only a city index can reach this boundary. No text, geolocation, profile or journal input.
export const cities = [
  { en: 'Ashdod', es: 'Asdod', he: 'אשדוד', lat: 31.8, lon: 34.65 },
  { en: 'Beersheba', es: 'Beerseba', he: 'באר שבע', lat: 31.25, lon: 34.79 },
  { en: 'Eilat', es: 'Eilat', he: 'אילת', lat: 29.56, lon: 34.95 },
  { en: 'Haifa', es: 'Haifa', he: 'חיפה', lat: 32.79, lon: 34.99 },
  { en: 'Jerusalem', es: 'Jerusalén', he: 'ירושלים', lat: 31.77, lon: 35.21 },
  { en: 'Netanya', es: 'Netanya', he: 'נתניה', lat: 32.32, lon: 34.85 },
  { en: 'Rishon LeZion', es: 'Rishon LeZion', he: 'ראשון לציון', lat: 31.97, lon: 34.8 },
  { en: 'Tel Aviv', es: 'Tel Aviv', he: 'תל אביב', lat: 32.08, lon: 34.78 },
  { en: 'Buenos Aires', es: 'Buenos Aires', he: 'בואנוס איירס', lat: -34.6, lon: -58.38 },
  { en: 'Caracas', es: 'Caracas', he: 'קראקס', lat: 10.48, lon: -66.9 },
  { en: 'London', es: 'Londres', he: 'לונדון', lat: 51.51, lon: -0.13 },
  { en: 'Madrid', es: 'Madrid', he: 'מדריד', lat: 40.42, lon: -3.7 },
  { en: 'New York', es: 'Nueva York', he: 'ניו יורק', lat: 40.71, lon: -74.01 },
  { en: 'Paris', es: 'París', he: 'פריז', lat: 48.86, lon: 2.35 },
];

export interface Conditions {
  celsius: number;
  wind: number;
  time: number;
}

export async function weather(index: number, signal: AbortSignal): Promise<Conditions> {
  const city = cities[index];
  if (!Number.isInteger(index) || !city) throw new Error('Select a listed city');
  const params = new URLSearchParams({
    latitude: String(city.lat),
    longitude: String(city.lon),
    current: 'temperature_2m,wind_speed_10m',
    timeformat: 'unixtime',
    forecast_days: '1',
  });
  const response = await fetch('https://api.open-meteo.com/v1/forecast?' + params, {
    credentials: 'omit',
    cache: 'no-store',
    referrerPolicy: 'no-referrer',
    redirect: 'error',
    signal,
  });
  if (!response.ok) throw new Error('Weather unavailable');
  const result: unknown = await response.json();
  const current = (result as { current?: Record<string, unknown> } | null)?.current;
  const celsius = current?.temperature_2m,
    wind = current?.wind_speed_10m,
    time = current?.time;
  if (
    typeof celsius !== 'number' ||
    !Number.isFinite(celsius) ||
    Math.abs(celsius) > 100 ||
    typeof wind !== 'number' ||
    !Number.isFinite(wind) ||
    wind < 0 ||
    wind > 600 ||
    typeof time !== 'number' ||
    !Number.isInteger(time) ||
    !Number.isFinite(new Date(time * 1000).valueOf())
  ) {
    throw new Error('Invalid weather response');
  }
  return { celsius, wind, time: time * 1000 };
}
