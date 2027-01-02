import { useId } from 'react';
import { MAX_DURATION_MIN } from '../domain/workouts';
import type { Language } from '../i18n';
import './fieldInstruments.css';

/** Data-backed decoration. Missing data stays missing; adjacent text is authoritative. */
export function FieldDial({ kind, tracked, percentage }: { kind: 'steps' | 'water'; tracked: boolean; percentage: number }) {
  const id = useId();
  const ref = (name: string) => `url(#${id}-${name})`;
  const amount = tracked && Number.isFinite(percentage) ? Math.min(100, Math.max(0, percentage)) : 0;
  const wet = kind === 'water';
  return <svg className={`field-instrument field-instrument--${kind}${tracked&&amount>0?' field-instrument--recorded':''}`} viewBox="0 0 96 96" aria-hidden="true" focusable="false">
    <defs>
      <linearGradient id={id+'-steel'} x2="80%" y2="100%">
        <stop stopColor="#294660"/><stop offset=".2" stopColor="#e0f2f6"/><stop offset=".35" stopColor="#526e7d"/><stop offset=".57" stopColor="#132739"/><stop offset=".76" stopColor="#8baaba"/><stop offset="1" stopColor="#233949"/>
      </linearGradient>
      <radialGradient id={id+'-face'} cx="38%" cy="22%" r="85%"><stop stopColor="#2a4e63"/><stop offset=".55" stopColor="#102638"/><stop offset="1" stopColor="#030c18"/></radialGradient>
      <linearGradient id={id+'-arc'} x1="0" y1="100%" x2="80%" y2="0"><stop stopColor={wet?'#1373c2':'#e3a963'}/><stop offset=".45" stopColor={wet?'#2ed8eb':'#ffe9a8'}/><stop offset="1" stopColor="#e6fffa"/></linearGradient>
      <linearGradient id={id+'-glass'} x1="0" y1="0" x2="100%" y2="100%"><stop stopColor="#e7ffff" stopOpacity=".44"/><stop offset=".35" stopColor="#b5e6ff" stopOpacity=".08"/><stop offset=".6" stopColor="#dff8ff" stopOpacity=".02"/><stop offset="1" stopColor="#92dfff" stopOpacity=".2"/></linearGradient>
      <linearGradient id={id+'-water'} x2="30%" y2="100%"><stop stopColor="#7df9ff"/><stop offset=".3" stopColor="#16bfe5"/><stop offset="1" stopColor="#1761bc"/></linearGradient>
      <linearGradient id={id+'-track'} x2="100%" y2="100%"><stop stopColor="#80483e"/><stop offset=".55" stopColor="#a76549"/><stop offset="1" stopColor="#4a302c"/></linearGradient>
      <clipPath id={id+'-tank'}><rect x="38" y="27" width="20" height="43" rx="7"/></clipPath>
    </defs>
    <circle cx="48" cy="48" r="46" fill="#030b13" stroke="#142d43"/>
    <circle cx="48" cy="48" r="43.5" fill={ref('steel')}/>
    <circle cx="48" cy="48" r="40.5" fill={ref('face')} stroke="#122c3f" strokeWidth="1.3"/>
    <circle cx="48" cy="48" r="35.5" fill="none" stroke="#203d51" strokeWidth="5"/>
    {Array.from({length:32},(_,i)=><path key={i} d={i%8===0?'M48 8.8v5':'M48 10.5v2.4'} transform={`rotate(${i*11.25} 48 48)`} stroke={i%8===0?'#d8eceb':'#829ca8'} strokeWidth={i%8===0?1.35:.7}/>)}
    {tracked&&amount>0&&<circle className="field-instrument__arc" cx="48" cy="48" r="35.5" pathLength="100" fill="none" stroke={ref('arc')} strokeWidth="4" strokeDasharray={amount+' 100'} transform="rotate(-90 48 48)" strokeLinecap="round"/>}
    <circle cx="48" cy="48" r="31.7" stroke="#071420" strokeWidth="1.25" fill="none"/>
    {wet?<g>
      <ellipse cx="48" cy="74" rx="16" ry="3.8" fill="#000914" opacity=".55"/>
      <rect x="40" y="19" width="16" height="10" rx="3" fill={ref('steel')} stroke="#092133"/>
      {[42,45,48,51,54].map(x=><path key={x} d={`M${x} 21v6`} stroke="#476674" strokeWidth=".9"/>)}
      <path d="M40 27h16l4 7v31q0 8-8 8h-8q-8 0-8-8V34Z" stroke="#457b9d" strokeWidth="1.2" fill="#061721"/>
      <g clipPath={ref('tank')}>
        {tracked&&amount>0&&<g transform={`translate(0 ${43*(1-amount/100)})`}>
          <rect x="37" y="27" width="23" height="44" fill={ref('water')}/>
          <path className="field-instrument__surface" d="M25 28Q30 25 36 28T47 28T58 28T69 28V32H25Z" fill="#b9fcff" opacity=".85"/>
          <g className="field-instrument__bubbles" fill="#d4fbff" opacity=".58"><circle cx="43" cy="55" r="1.7"/><circle cx="53" cy="60" r=".9"/><circle cx="49" cy="45" r="1.2"/></g>
        </g>}
      </g>
      <path d="M40 35v28q0 5 3 6M56 35v25" stroke="#b8eaff" strokeOpacity=".65" strokeWidth="1.5" fill="none" strokeLinecap="round"/>
      {[36,43,50,57,64].map((y,i)=><path key={y} d={`M${i%2?52:50} ${y}h6`} stroke="#e0f7ff" strokeWidth=".9" opacity=".68"/>)}
      <path d="M40 71q8 2 16-1" stroke="#8be2ff" strokeWidth="1" fill="none" opacity=".65"/>
    </g>:<g transform="rotate(-32 48 48)">
      <rect x="23" y="33" width="50" height="30" rx="15" fill={ref('track')} stroke="#c59576" strokeWidth=".8"/>
      {[0,1,2].map(i=><rect key={i} x={26+i*3.5} y={36+i*3.5} width={44-i*7} height={24-i*7} rx={12-i*3.5} fill="none" stroke="#f1cfa7" strokeWidth=".65" opacity=".7"/>)}
      <path d="M62 37v22" stroke="#fff1d2" strokeDasharray="2 2" strokeWidth="1.6"/>
      <g className="field-instrument__runner">
        <path d="M30 52q6-2 8-8l4-10 7 1 4 11 8 2q4 3 1 7l-27 3q-5 0-5-6Z" fill="#15252d" stroke="#d6c5a2" strokeWidth="1.1"/>
        <path d="M30 53q3 3 9 1l23-3 1 3q0 2-3 3l-25 3q-5 0-5-7Z" fill="#ebdfba" stroke="#6e756e" strokeWidth=".8"/>
        <path d="m36 50 5-11 7 1 4 9-9 3Z" fill="#559b94" stroke="#274e54" strokeWidth=".65"/>
        <path d="m41 43 7-1m-8 4 10-2m-11 5 12-2M32 56l4 2m3-3 4 2m3-3 4 2m5-3 3 2" stroke="#deebcf" strokeWidth=".8" strokeLinecap="round"/>
      </g>
    </g>}
    <path d="M22 25A35 35 0 0 1 68 18L29 45Z" fill={ref('glass')} opacity=".7"/>
    <path d="M15 33a36 36 0 0 1 14-15m36 59a36 36 0 0 0 15-20" fill="none" stroke="#d8f7ff" strokeOpacity=".42" strokeWidth="1.1" strokeLinecap="round"/>
  </svg>;
}

const durationCopy: Record<Language, { draft: string; min: string }> = {
  en: { draft: 'Selected duration', min: 'MIN' },
  es: { draft: 'Duración elegida', min: 'MIN' },
  he: { draft: 'משך שנבחר', min: 'דק׳' },
};

/** Mechanical-styled drafting instrument, not a running timer. The form owns the input. */
export function DurationInstrument({ value, language }: { value: string; language: Language }) {
  const id = useId();
  const normalized = value.trim();
  const minutes = /^\d+$/.test(normalized)&&Number(normalized)>=1&&Number(normalized)<=MAX_DURATION_MIN?Number(normalized):null;
  const ref = (name:string) => `url(#${id}-${name})`;
  const labels = durationCopy[language];
  return <div className="duration-instrument" aria-hidden="true">
    <svg viewBox="0 0 112 100" focusable="false">
      <defs>
        <linearGradient id={id+'-case'} x2="90%" y2="100%"><stop stopColor="#385a68"/><stop offset=".25" stopColor="#e7f5df"/><stop offset=".4" stopColor="#6f989d"/><stop offset=".63" stopColor="#182b3b"/><stop offset=".82" stopColor="#a8bdba"/><stop offset="1" stopColor="#3e5867"/></linearGradient>
        <radialGradient id={id+'-bezel'}><stop stopColor="#2e594c"/><stop offset=".8" stopColor="#101f2a"/><stop offset="1" stopColor="#07141f"/></radialGradient>
        <linearGradient id={id+'-lens'} x2="80%" y2="100%"><stop stopColor="#efffee" stopOpacity=".3"/><stop offset=".48" stopColor="#efffee" stopOpacity=".01"/><stop offset="1" stopColor="#8ef8f6" stopOpacity=".12"/></linearGradient>
      </defs>
      <ellipse cx="56" cy="92" rx="39" ry="6" fill="#020b14" opacity=".42"/>
      <path d="M49 13V5h14v8M30 20l-6-5 5-6 7 6M81 20l6-5-5-6-7 6" fill={ref('case')} stroke="#1b384c" strokeLinejoin="round"/>
      <rect x="46" y="2" width="20" height="7" rx="2" fill={ref('case')} stroke="#2a4755"/>
      {[49,53,57,61,65].map(x=><path key={x} d={`M${x} 3v5`} stroke="#274450" strokeWidth=".7"/>)}
      <circle cx="56" cy="53" r="41" fill="#04111c" stroke="#446679"/>
      <circle cx="56" cy="53" r="38.5" fill={ref('case')}/>
      <circle cx="56" cy="53" r="35.5" fill={ref('bezel')} stroke="#192332" strokeWidth="1.2"/>
      {Array.from({length:60},(_,i)=><path key={i} d={i%5===0?'M56 20v5':'M56 21v2.4'} transform={`rotate(${i*6} 56 53)`} stroke={i%5===0?'#cce7dd':'#648a8a'} strokeWidth={i%5===0?1.4:.6}/>)}
      <circle cx="56" cy="53" r="27" fill="none" stroke="#254740" strokeWidth="4"/>
      {minutes!==null&&<circle className="duration-instrument__arc" cx="56" cy="53" r="27" pathLength={MAX_DURATION_MIN} fill="none" stroke="#78ffe4" strokeWidth="4" strokeLinecap="round" strokeDasharray={minutes+' '+MAX_DURATION_MIN} transform="rotate(-90 56 53)"/>}
      <rect x="33" y="39" width="46" height="21" rx="4" fill="#03141a" stroke="#496f64"/>
      <path d="M35 42h42" stroke="#8cbe9f" strokeOpacity=".42"/>
      <text x="56" y="54" textAnchor="middle" fill="#b2ffd8" fontFamily="monospace" fontWeight="bold" fontSize="15">{minutes===null?'––':String(minutes).padStart(2,'0')}</text>
      <text x="56" y="68" textAnchor="middle" fill="#b0c8c0" fontFamily="monospace" fontSize="6.5" fontWeight="bold">0–600</text>
      <path d="M31 30A34 34 0 0 1 75 24L42 46Z" fill={ref('lens')}/>
      <path d="M25 45a34 34 0 0 1 14-21m37 56a35 35 0 0 0 10-13" fill="none" stroke="#d3f6ee" strokeOpacity=".5" strokeWidth="1.2"/>
    </svg>
    <div className="duration-instrument__readout">
      <span>{labels.draft}</span>
      <strong><bdi dir="ltr">{minutes===null?'—':minutes}</bdi> <small>{labels.min}</small></strong>
      <div className="duration-instrument__ruler"><i style={{inlineSize:`${minutes===null?0:minutes/MAX_DURATION_MIN*100}%`}}/></div>
    </div>
  </div>;
}
