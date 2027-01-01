import { useState } from 'react';
import type { DailyPoint } from '../domain/analytics';
import type { Language } from '../i18n';
import { tr } from '../i18n';
import { Charm } from './Charm';
import './trendCompare.css';

const copy = {
  en:{title:'Two trails · one pace', earlier:'Previous period', recent:'Recent period', count:'Recorded', avg:'Average per recorded day', explanation:'Equal calendar intervals ending today. Missing days are excluded from averages.', noData:'No records'},
  es:{title:'Dos rutas · un ritmo', earlier:'Período anterior', recent:'Período reciente', count:'Registrados', avg:'Promedio por día registrado', explanation:'Intervalos iguales de calendario hasta hoy. Los días sin registro no entran en los promedios.', noData:'Sin registros'},
  he:{title:'שני מסלולים · קצב אחד', earlier:'התקופה הקודמת', recent:'התקופה האחרונה', count:'ימים שתועדו', avg:'ממוצע ליום מתועד', explanation:'תקופות שוות בלוח השנה עד היום. ימים ללא רישום אינם נכללים בממוצעים.', noData:'אין רישומים'},
};

export function TrendComparison({points, language}: {points: DailyPoint[]; language: Language}) {
  const [span, setSpan] = useState(7);
  const labels=copy[language];
  const size=Math.min(span,Math.floor(points.length/2));
  const nf=new Intl.NumberFormat(language,{maximumFractionDigits:2});
  const ranges=[
    {key:'before',title:labels.earlier,days:points.slice(-size*2,-size)},
    {key:'after',title:labels.recent,days:points.slice(-size)},
  ].map(r=>{
    const recorded=r.days.filter(d=>d.tracked);
    return {...r,count:recorded.length,
      steps:recorded.length?recorded.reduce((sum,d)=>sum+d.steps,0)/recorded.length:null,
      water:recorded.length?recorded.reduce((sum,d)=>sum+d.waterL,0)/recorded.length:null,
    };
  });
  const metrics = [
    {key:'steps' as const, title:tr(language,'steps'), suffix:''},
    {key:'water' as const, title:tr(language,'water'), suffix:' L'},
  ];
  return <article className="card trail-compare">
    <div className="trail-compare__heading">
      <div><h2 className="card__title"><Charm name="trends" />{labels.title}</h2>
        <p className="card__detail">{labels.explanation}</p></div>
      <div className="trail-compare__switch" dir={language === "he" ? "rtl" : "ltr"}>
        {[7,14].map(n=><button type="button" key={n} aria-pressed={span===n} onClick={()=>setSpan(n)}
          >{n} {{ en: 'days', es: 'días', he: 'ימים' }[language]}</button>)}
      </div>
    </div>
    <div className="trail-compare__periods">
      {ranges.map(r=><div key={r.key} className={'trail-compare__range trail-compare__range--'+r.key}>
        <h3>{r.title}</h3><small><bdi>{r.days[0].date}</bdi> – <bdi>{r.days[r.days.length-1].date}</bdi></small>
        <div className="trail-compare__marks" aria-hidden="true">
          {r.days.map(d=><i key={d.date} className={d.tracked?'trail-compare__recorded':''}/>)}
        </div>
        <strong>{labels.count}: {r.count}/{size}</strong>
      </div>)}
    </div>
    <p className="card__detail">{labels.avg}</p>
    <div className="trail-compare__metrics">
      {metrics.map(m=>{
        const peak=Math.max(1,...ranges.map(r=>r[m.key]??0));
        return <section key={m.key} className="trail-compare__metric">
          <h3><Charm name={m.key}/>{m.title}</h3>
          {ranges.map(r=><div key={r.key} className={'trail-compare__row trail-compare__range--'+r.key}>
            <div><span>{r.title}</span><strong>{r[m.key]===null?labels.noData:<bdi>{nf.format(r[m.key]!)}{m.suffix}</bdi>}</strong></div>
            <div className="trail-compare__track" aria-hidden="true"><i style={{inlineSize:((r[m.key]??0)/peak*100)+'%'}}/></div>
          </div>)}
        </section>;
      })}
    </div>
  </article>;
}
