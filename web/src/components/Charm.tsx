import { useId } from 'react';

// One transparent 4×4 texture. Labels come from the controls that own each miniature.
const charms = [
  'brand',
  'dashboard',
  'motivation',
  'trends',
  'records',
  'training',
  'coach',
  'profiles',
  'settings',
  'steps',
  'water',
  'streak',
  'goals',
  'consistency',
  'best',
  'weather',
] as const;

export function Charm({ name }: { name: (typeof charms)[number] }) {
  const id = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  const index = charms.indexOf(name);
  const metal = `url(#${id}-metal)`;
  const glass = `url(#${id}-glass)`;
  const cyan = '#5ce4fc', mint = '#92ffd7', coral = '#ff9b85', blue = '#779dfb';
  const objects = {
    brand: <><path d="M12 38V15l12 14 11-14v23" fill="none" stroke={metal} strokeWidth="4" strokeLinejoin="round"/><path d="M12 38V15l12 14 11-14v23" fill="none" stroke={cyan} strokeWidth="1.2"/><path d="M17 35h9l5-6h8" stroke={mint} strokeWidth="2" fill="none"/></>,
    dashboard: <><path d="M9 30a15 15 0 0 1 30 0v6H9z" fill={metal}/><path d="M12 29a12 12 0 0 1 24 0" stroke="#081727" strokeWidth="4" fill="none"/><path d="M13 25l4 1m1-8l2 4m8-4l-2 4m7 3l-4 2" stroke={mint} strokeWidth="1.5"/><path d="M24 30l8-10" stroke={coral} strokeWidth="2"/><circle cx="24" cy="30" r="3" fill={glass}/><rect x="16" y="32" width="16" height="3" rx="1" fill="#0c2237"/></>,
    motivation: <><path d="M12 33l6-22 6 11 12-12-3 23-11 5z" fill={metal} stroke={cyan}/><path d="M18 11l6 11 12-12-14 28" fill={glass} opacity=".8"/><path d="M24 7V2m13 11l5-2M9 12l4 3" stroke={mint} strokeWidth="2" strokeLinecap="round"/></>,
    trends: <><path d="M9 10v28h30" stroke={metal} strokeWidth="3" fill="none"/><rect x="13" y="28" width="5" height="9" rx="1" fill={blue}/><rect x="21" y="22" width="5" height="15" rx="1" fill={cyan}/><rect x="29" y="13" width="6" height="24" rx="1" fill={mint}/><path d="M12 24l11-8 7 2 7-9" stroke={coral} strokeWidth="1.8" fill="none"/><circle cx="37" cy="9" r="2" fill={coral}/></>,
    records: <><rect x="12" y="10" width="25" height="31" rx="3" fill={metal} stroke={cyan}/><path d="M15 13h18v25H15z" fill="#102638"/><rect x="19" y="7" width="10" height="7" rx="2" fill={metal}/><path d="M18 20h12m-12 6h10m-10 6h7" stroke={mint} strokeWidth="1.5"/><path d="M35 18l4 3-9 16-4 1 1-5z" fill={coral}/></>,
    training: <><path d="M15 24h18" stroke={metal} strokeWidth="6"/><rect x="8" y="14" width="8" height="20" rx="2" fill={metal} stroke={cyan}/><rect x="32" y="14" width="8" height="20" rx="2" fill={metal} stroke={cyan}/><rect x="4" y="19" width="5" height="10" rx="1" fill="#172e44"/><rect x="40" y="19" width="5" height="10" rx="1" fill="#172e44"/><path d="M10 17v14m24-14v14" stroke={mint}/></>,
    coach: <><path d="M9 13h30v20H28l-6 7v-7H9z" fill={metal} stroke={cyan}/><rect x="12" y="16" width="24" height="14" rx="2" fill="#0b1e30"/><path d="M14 24h5l3-5 5 9 3-4h5" stroke={mint} strokeWidth="2" fill="none"/></>,
    profiles: <><circle cx="24" cy="17" r="9" fill={metal} stroke={cyan}/><path d="M7 38c0-9 8-13 17-13s17 4 17 13z" fill={glass} stroke={blue}/><path d="M17 16c1-5 5-7 9-6" stroke="#d6f3ff" fill="none"/><path d="M14 34c4-5 17-6 21 0" stroke={mint} opacity=".6" fill="none"/></>,
    settings: <><path d="M8 12h32M8 24h32M8 36h32" stroke={metal} strokeWidth="3"/><rect x="14" y="7" width="8" height="10" rx="2" fill={glass} stroke={cyan}/><rect x="28" y="19" width="8" height="10" rx="2" fill={glass} stroke={mint}/><rect x="20" y="31" width="8" height="10" rx="2" fill={glass} stroke={coral}/></>,
    steps: <><path d="M8 31l4-15 9 1 4 10 10 3 5 5-1 4H8z" fill={glass} stroke={cyan}/><path d="M9 35h30v5H9z" fill={metal}/><path d="M13 21l9 2m-10 2l12 2m-12 2l14 2" stroke={mint} strokeWidth="1.4"/><path d="M7 38h6m6 0h6m6 0h7" stroke="#102334" strokeWidth="1.5"/></>,
    water: <><path d="M18 7h12v7l5 5v20H13V19l5-5z" fill={glass} stroke={cyan}/><path d="M16 25q8-4 16 0v11H16z" fill="#3ad9f4" opacity=".68"/><rect x="17" y="5" width="14" height="8" rx="2" fill={metal}/><path d="M17 18v18" stroke="#e4ffff" strokeWidth="2"/><path d="M29 20h4m-4 5h4m-4 5h4" stroke={mint} /></>,
    streak: <><path d="M26 5q2 10 9 15c14 20-15 31-25 10q-5-10 7-18-3 10 4 9z" fill={glass} stroke={coral} strokeWidth="1.6"/><path d="M23 22q13 12 1 17-11-2-5-10z" fill={mint}/><path d="M13 31q-4-8 1-12" stroke="#fff2c9" strokeWidth="1.4" fill="none"/></>,
    goals: <><circle cx="24" cy="25" r="17" fill={metal}/><circle cx="24" cy="25" r="14" fill="#081d2b" stroke={cyan}/><circle cx="24" cy="25" r="10" fill={glass} stroke={mint}/><circle cx="24" cy="25" r="5" fill={coral}/><path d="M24 25L41 8m-9 2l9-2-2 8" stroke="#f1faff" strokeWidth="2" fill="none"/></>,
    consistency: <><rect x="8" y="11" width="32" height="27" rx="3" fill={metal} stroke={cyan}/><rect x="11" y="15" width="26" height="20" rx="1" fill="#091c2b"/>{Array.from({length:12},(_,i)=><rect key={i} x={13+i%4*6} y={18+Math.floor(i/4)*5.4} width="4" height="4" rx=".7" fill={i===6?coral:i%3?mint:blue}/>)}</>,
    best: <><path d="M15 9h18v8q0 10-9 13-9-3-9-13z" fill={metal} stroke={mint}/><path d="M15 12H8q0 11 10 11m15-11h7q0 11-10 11" fill="none" stroke={coral} strokeWidth="2"/><path d="M24 30v8m-9 1h18" stroke={metal} strokeWidth="5" strokeLinecap="round"/><path d="M24 12l2 4 5 1-4 3 1 5-4-3-4 3 1-5-4-3 5-1z" fill={mint}/></>,
    weather: <><circle cx="30" cy="17" r="10" fill={coral} stroke="#ffe3b0"/><path d="M30 3v4m12 9h4m-7-13l-3 5" stroke={mint} strokeWidth="2"/><path d="M6 33q-1-7 7-9 1-10 10-9 10-1 12 9 9 0 8 9-1 6-11 6H14q-9 0-8-6z" fill={metal} stroke={cyan}/><path d="M12 28q4-5 8-3" stroke="#f7feff" strokeWidth="1.4" fill="none"/></>,
  } as const;
  const position = (slot: number) => String((slot * 100) / 3) + '%';
  return (
    <span
      className="charm"
      aria-hidden="true"
      style={{ backgroundPosition: position(index % 4) + ' ' + position(Math.floor(index / 4)) }}
      data-charm={name}
    >
      <svg aria-hidden="true" focusable="false" viewBox="0 0 48 48">
        <defs>
          <linearGradient id={id + '-metal'} x1="0" y1="0" x2="1" y2="1"><stop stopColor="#effcff"/><stop offset=".32" stopColor="#7e9db5"/><stop offset=".52" stopColor="#284c6d"/><stop offset=".73" stopColor="#8ebdd5"/><stop offset="1" stopColor="#203650"/></linearGradient>
          <linearGradient id={id + '-glass'} x1="0" y1="0" x2=".7" y2="1"><stop stopColor="#80dff3"/><stop offset=".28" stopColor="#365a91"/><stop offset=".7" stopColor="#112845"/><stop offset="1" stopColor="#4163aa"/></linearGradient>
        </defs>
        <rect x="2" y="2" width="44" height="44" rx="11" fill="#0a1a31" stroke="#6d94b7" strokeOpacity=".75"/>
        <rect x="4" y="4" width="40" height="40" rx="9" fill="none" stroke="#b6eaff" strokeOpacity=".16"/>
        {objects[name]}
        <path d="M7 11V8h6M35 41h6v-6" fill="none" stroke={cyan} strokeOpacity=".6" strokeWidth="1"/>
        <circle cx="41" cy="7" r="1.5" fill={mint}/>
      </svg>
    </span>
  );
}
