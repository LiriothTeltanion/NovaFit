import { Charm } from './Charm';
import './ridge.css';

const palette = {
  motivation: ['#f69972', 36], trends: ['#79e5fd', 11], training: ['#ffae64', 22],
  coach: ['#55f7ca', 34], profiles: ['#99bbff', 15], settings: ['#c7a4ff', 9],
  records: ['#60dee8', 28],
} as const;

// Each route gets its own deterministic skyline. Pure decoration, never journal data.
export function Ridge({ scene }: { scene: keyof typeof palette }) {
  const [ink, seed] = palette[scene];
  return <span className="ridge" aria-hidden="true">
    <svg viewBox="0 0 360 120" preserveAspectRatio="xMaxYMid slice">
      {Array.from({ length: 38 }, (_, i) =>
        <circle key={i} cx={(73*i+seed)%360} cy={(27*i+seed)%68} r={i%5 ? .6 : 1.3} fill="#e5f7ff"/>)}
      <g fill={ink} transform={`translate(${142+seed} ${25+seed})`}>
        <circle r="48" opacity=".08"/><circle r="33" opacity=".16"/><circle r="24"/>
        <ellipse rx="69" ry="11" fill="none" stroke="white" opacity=".55" transform="rotate(-14)"/>
      </g>
      {[0,1,2].map(layer => {
        const points = Array.from({ length: 31 }, (_, i) =>
          [12*i, Math.round(59+layer*20+11*Math.cos(i*.71+layer+seed)+5*Math.sin(i*seed))].join(','));
        return <polygon key={layer} points={`0,130 ${points.join(' ')} 360,130`}
          fill={['#29476e','#142f58','#081b35'][layer]} stroke={ink} strokeWidth=".85"/>;
      })}
      {[0,1,2,3,4].map(i => <path key={i} fill="none" stroke={ink} opacity={1-i*.16}
        d={`M ${56+i*33} 124 Q 272 91 143 87 T 230 68`} />)}
    </svg>
    <Charm name={scene}/>
  </span>;
}
