import { useEffect, useRef } from 'react';

// A shared horizon makes the lake and sky meet at the same point in all three palettes.
// Render once per day or palette change. The canvas is decorative and has no frame loop.
export const skies = ['sunrise', 'lagoon', 'starlight'] as const;
export type Sky = (typeof skies)[number];
const colors = {
  sunrise: [
    '#254577',
    '#df7b93',
    '#ffd48d',
    '#fffccd',
    '#9c5c91',
    '#613f7e',
    '#254477',
    '#143257',
    '#08283c',
    '#071930',
    '#ff9a6a',
  ],
  lagoon: [
    '#1369a1',
    '#57c8c4',
    '#ffedb2',
    '#ffffed',
    '#5ab7b4',
    '#3886a3',
    '#006681',
    '#005364',
    '#074255',
    '#062841',
    '#8bf5d8',
  ],
  starlight: [
    '#0a123e',
    '#27518c',
    '#fa9ac8',
    '#dcfffd',
    '#5954ac',
    '#35429c',
    '#25377d',
    '#152355',
    '#081335',
    '#060e26',
    '#47f7da',
  ],
};

function illustrate(ctx: CanvasRenderingContext2D, sky: Sky, day: string) {
  let seed = Number(day.replaceAll('-', ''));
  function random() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  const [zenith, middle, haze, sun, distant, violet, blue, shore, forest, ink, reflection] = colors[sky];
  const width = 1500,
    height = 500,
    water = 315;
  const sx = 1083 + random() * 60,
    sy = 138 + random() * 22;
  const night = sky === 'starlight';
  const wash = (top: number, bottom: number, stops: string[]) => {
    const grad = ctx.createLinearGradient(0, top, 0, bottom);
    stops.forEach((color, i) => grad.addColorStop(i / (stops.length - 1), color));
    return grad;
  };
  const circle = (x: number, y: number, r: number, color: string) => {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, 2 * Math.PI);
    ctx.fill();
  };
  ctx.fillStyle = wash(0, water, [zenith, middle, haze]);
  ctx.fillRect(0, 0, width, water);
  for (let i = 0; i < 300; i++) {
    const x = random() * width,
      y = random() * 160;
    circle(x, y, random() ** 3 * 2 + 0.4, night ? '#eaffffee' : '#ffffeb4a');
  }
  if (night) {
    // Slender translucent light curtains. Each stroke follows the same wave.
    for (let x = 0; x < width; x += 2) {
      const y = 140 + 36 * Math.sin(x / 108) + 27 * Math.cos(x / 45);
      ctx.fillStyle = wash(0, y, ['#2386fc00', '#00ffc845', '#01ffbc80', '#22ffcc00']);
      ctx.fillRect(x, 0, 2, y);
    }
  }
  const halo = ctx.createRadialGradient(sx, sy, 40, sx, sy, 310);
  halo.addColorStop(0, sun + 'da');
  halo.addColorStop(0.4, haze + '67');
  halo.addColorStop(1, haze + '00');
  ctx.fillStyle = halo;
  ctx.fillRect(0, 0, width, water);
  circle(sx, sy, night ? 48 : 72, sun);
  // Long, flat cloud streaks make the far peaks feel distant.
  for (let i = 0; i < 47; i++) {
    const x = random() * width,
      y = 65 + random() * 185;
    ctx.beginPath();
    ctx.ellipse(x, y, 15 + random() * 140, 1 + random() * 4, 0, 0, Math.PI * 2);
    ctx.fillStyle = sun + '33';
    ctx.fill();
  }

  // A multiscale ridge with a valley around the sun. Mirror the distant ranges into the lake.
  function ridge(layer: number, color: string, base: number, amplitude: number) {
    const phase = random() * 5;
    const profile: number[] = [];
    for (let x = 0; x <= width; x += 3) {
      const range = Math.min(1, Math.abs(x - sx) / 390);
      const v =
        Math.sin(x / 51 + phase) * 29 + Math.cos(x / 17 + 2 * phase) * 7 + Math.sin(x / 8 + phase) * 3;
      profile.push(base - amplitude * range + v * (0.25 + range) + 8 * (random() - 0.5));
    }
    ctx.beginPath();
    ctx.moveTo(0, water);
    profile.forEach((v, i) => ctx.lineTo(i * 3, v));
    ctx.lineTo(width, water);
    ctx.closePath();
    ctx.fillStyle = wash(60, water, [color, color, haze + '7a']);
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(0, water);
    profile.forEach((v, i) => ctx.lineTo(i * 3, water + (water - v) * 0.65));
    ctx.lineTo(width, water);
    ctx.closePath();
    ctx.fillStyle = color + (layer === 0 ? '63' : '88');
    ctx.fill();
  }
  ctx.fillStyle = wash(water, height, [haze, reflection, blue]);
  ctx.fillRect(0, water, width, height - water);
  ridge(0, distant, 220, 150);
  ridge(1, violet, 255, 145);
  ridge(2, blue, 282, 114);
  ridge(3, shore, 300, 95);

  // Broken horizontal highlights soften the reflection without a filter or GPU.
  for (let i = 0; i < 1700; i++) {
    const distance = random();
    const w = 4 + random() * 64;
    const x = i % 3 === 0 ? sx + (random() - 0.5) * (90 + distance * 240) : random() * width;
    ctx.fillStyle = i % 3 === 0 ? sun + 'a8' : i % 2 === 0 ? haze + '55' : blue + '46';
    ctx.fillRect(x - w / 2, water + distance * 180, w, random() * 2 + 0.4);
  }
  function pine(x: number, y: number, h: number, color: string) {
    ctx.fillStyle = color;
    ctx.fillRect(x - 0.014 * h, y - h, 0.028 * h, h);
    for (let n = 0; n < 4; n++) {
      const span = h * (0.06 + 0.03 * n),
        top = y - h + n * h * 0.156;
      ctx.beginPath();
      ctx.moveTo(x, top);
      ctx.lineTo(x + span, top + 0.4 * h);
      ctx.lineTo(x - span, top + 0.4 * h);
      ctx.closePath();
      ctx.fill();
    }
  }
  function bank(side: number, end: number, base: number, slant: number, color: string, trees: number) {
    const y = (x: number) => base - Math.abs(x - end) * slant + 5 * Math.sin(x / 61) + 2 * Math.cos(x / 19);
    ctx.beginPath();
    ctx.moveTo(side, height);
    for (let i = 0; i <= 200; i++) {
      const x = side + ((end - side) * i) / 200;
      ctx.lineTo(x, y(x) + 3 * random());
    }
    ctx.lineTo(side, base + Math.abs(side - end) * 0.06);
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
    for (let i = 0; i < trees; i++) {
      const t = random(),
        x = end + (side - end) * t;
      pine(x, y(x) + 4, (0.28 + random()) * t * (trees > 100 ? 50 : 145) + 5, color);
    }
  }
  bank(0, 935, 344, 0.19, forest, 205);
  bank(width, 1210, 366, 0.24, forest, 113);
  bank(0, 810, 435, 0.13, ink, 95);
  bank(width, 1250, 453, 0.28, ink, 75);
  // A tiny sail sets the scale of the water.
  const x = sx + 75,
    y = 352;
  ctx.fillStyle = ink;
  ctx.beginPath();
  ctx.moveTo(x - 22, y);
  ctx.lineTo(x + 19, y);
  ctx.lineTo(x + 13, y + 7);
  ctx.lineTo(x - 17, y + 7);
  ctx.fill();
  ctx.fillRect(x, y - 41, 2, 41);
  ctx.fillStyle = sun;
  ctx.beginPath();
  ctx.moveTo(x - 2, y - 40);
  ctx.lineTo(x - 19, y - 3);
  ctx.lineTo(x - 2, y - 3);
  ctx.fill();
  ctx.beginPath();
  ctx.moveTo(x + 4, y - 28);
  ctx.lineTo(x + 15, y - 3);
  ctx.lineTo(x + 4, y - 3);
  ctx.fill();
  for (let i = 0; i < 5; i++) {
    const a = sx - 170 + random() * 90,
      b = 70 + random() * 57;
    ctx.beginPath();
    ctx.moveTo(a - 10, b - 3);
    ctx.quadraticCurveTo(a - 4, b - 5, a, b + 2);
    ctx.quadraticCurveTo(a + 4, b - 5, a + 10, b - 5);
    ctx.strokeStyle = ink;
    ctx.lineWidth = 2;
    ctx.stroke();
  }
  // Stylized Negev-inspired trail, not a navigational map. Dimensional contours
  // are seeded by the same day; no external terrain or location data is used.
  ctx.save();
  const reliefY = 353;
  const trace = (offset: number) => {
    ctx.beginPath();
    ctx.moveTo(710, 500 + offset);
    ctx.bezierCurveTo(870, 455 + offset, 1110, 480 + offset, 1100, 415 + offset);
    ctx.bezierCurveTo(1094, 385 + offset, 1335, 390 + offset, 1340, reliefY + offset);
    ctx.bezierCurveTo(1345, 330 + offset, 1255, 332 + offset, 1198, 326 + offset);
    ctx.bezierCurveTo(1110, 318 + offset, 1160, 304 + offset, 1242, 289 + offset);
  };
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  const sand = sky === 'sunrise' ? '#ad6b65' : '#344b70';
  // Terraced, wind-cut strata. The trail lies on top of the terrain, not in the sky.
  for (let layer = 8; layer >= 0; layer--) {
    ctx.beginPath();
    ctx.moveTo(620 + layer * 12, 500);
    ctx.bezierCurveTo(739, 450 - layer*5, 956, 450-layer*8, 1098, 385-layer*5);
    ctx.bezierCurveTo(1262, 355-layer*7, 1404, 327-layer*3, 1500, 300-layer*2);
    ctx.lineTo(1500, 500); ctx.closePath();
    ctx.fillStyle = layer%2 ? wash(286,500,[sand, '#16263f']) : wash(286,500,['#657393','#172b43']);
    ctx.globalAlpha = .62;
    ctx.fill();
    ctx.globalAlpha = .48;
    ctx.strokeStyle = '#b1b8c970'; ctx.lineWidth = 1.2;ctx.stroke();
  }
  ctx.globalAlpha = 1;
  trace(5); ctx.lineWidth = 30;ctx.strokeStyle = '#07182f';ctx.stroke();
  trace(0); ctx.lineWidth = 27;ctx.strokeStyle = '#63829b';ctx.stroke();
  trace(0); ctx.lineWidth = 22;ctx.strokeStyle = '#192c48';ctx.stroke();
  trace(0); ctx.lineWidth = 14;ctx.strokeStyle = sky==='sunrise' ? '#934d53' : '#36617f';ctx.stroke();
  trace(0); ctx.setLineDash([9,12]);ctx.lineWidth=1.8;ctx.strokeStyle='#d8fbffb3';ctx.stroke();ctx.setLineDash([]);
  const posts = [[894,470],[1077,438],[1178,394],[1339,356],[1242,326],[1183,314]];
  posts.forEach(([x,y],i)=>{
    ctx.fillStyle='#071528';ctx.fillRect(x-2,y-15,4,15);
    ctx.fillStyle=i%2?'#ff9b85':'#92ffd7';ctx.fillRect(x-3,y-17,6,7);
    ctx.strokeStyle='#c6f4ff55';ctx.lineWidth=1;ctx.strokeRect(x-3,y-17,6,7);
  });
  // Near-field sandstone slabs add scale and material to the illustrated route.
  for(let i=0;i<55;i++){
    const x=1000+random()*490, y=405+random()*90, w=4+random()*14,h=2+random()*4;
    ctx.beginPath();ctx.moveTo(x-w,y);ctx.lineTo(x-.2*w,y-h);ctx.lineTo(x+w*.8,y-h*.5);ctx.lineTo(x+w,y+2);ctx.closePath();
    ctx.fillStyle=i%2?'#09192f':'#7da1b459';ctx.fill();
  }
  ctx.restore();
}

export function Landscape({ day, sky }: { day: string; sky: Sky }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    if (typeof CanvasRenderingContext2D === 'undefined') return;
    const ctx = canvas.current?.getContext('2d');
    if (ctx) illustrate(ctx, sky, day);
  }, [day, sky]);
  return <canvas key={sky} ref={canvas} width={1500} height={500} aria-hidden="true" className="landscape" />;
}
