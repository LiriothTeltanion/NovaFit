// Offline miniature renderer. Run "node scripts/charms.mjs" from web/ to refresh the sprite.
// Orthographic projection, 2x2 supersampling, analytic depth on rounded surfaces.
// Local coordinates span [-50, 50] on each tile. Positive Z faces the camera.
import { writeFileSync } from 'node:fs';
import { crc32, deflateSync } from 'node:zlib';

const n = 96,
  size = n * 4,
  stride = size * 4 + 1;
const pixels = Buffer.alloc(size * stride);
const gold = 0xffac24,
  peach = 0xff673d,
  pink = 0xff3869,
  mint = 0x22e8c2;
const ink = 0x213357,
  sky = 0x29bbff,
  blue = 0x3178fa,
  lilac = 0xb483ff,
  snow = 0xd5faff;

const { min, max, abs, sqrt, cos, sin, hypot } = Math;
const shapes = [];
let turn = 0;
function piece(color, bevel, distance) {
  const c = cos(turn),
    s = sin(turn);
  shapes.push({
    color,
    height(x, y) {
      const d = -distance(x * c + y * s, y * c - x * s);
      if (d < 0) return -1;
      return sqrt(bevel ** 2 - max(0, bevel - d) ** 2) + 0.15 * d;
    },
  });
}
function box(x, y, w, h, r, color) {
  piece(color, r, (u, v) => {
    const a = abs(u - x) - w / 2 + r,
      b = abs(v - y) - h / 2 + r;
    return min(max(a, b), 0) + hypot(max(0, a), max(0, b)) - r;
  });
}
const disc = (x, y, r, color) => piece(color, r, (u, v) => hypot(u - x, v - y) - r);
function stroke(x, y, x1, y1, r, color) {
  const dx = x1 - x,
    dy = y1 - y;
  piece(color, r, (u, v) => {
    const t = max(0, min(1, ((u - x) * dx + (v - y) * dy) / (dx ** 2 + dy ** 2)));
    return hypot(u - x - t * dx, v - y - t * dy) - r;
  });
}
function heart(color) {
  piece(color, 25, (x, y) => {
    const u = abs(x);
    const v = y + 12;
    // Distance to the two lobes, then to the sides tangent at 45 degrees.
    if (v < u - 17) return hypot(u - 17, v) - 24;
    return max(-hypot(u, v + sqrt(24 * 24 - 17 * 17)), (u + v - 17) * 0.707 - 24);
  });
}
function pulse() {
  const path = [
    [-34, 0],
    [-15, 0],
    [-7, -15],
    [4, 11],
    [13, -4],
    [20, 0],
    [34, 0],
  ];
  path.slice(1).forEach(([x, y], i) => stroke(...path[i], x, y, 3.4, snow));
}
function star(x, y, r, c) {
  piece(c, r * 0.44, (u, v) => {
    const a = abs(u - x),
      b = abs(v - y);
    return max(a - r, b - r, r - hypot(max(r - a, 0), max(r - b, 0))) - r * 0.15;
  });
}
function drop(x, y, r, c) {
  piece(c, r, (u, v) => {
    const a = abs(u - x),
      b = v - y;
    return b > -0.54 * a ? hypot(a, b) - r : (a - 0.54 * b) * 0.88 - r;
  });
}

const models = [
  () => {
    turn = -0.12;
    heart(mint);
    pulse();
  },
  () => {
    turn = 0.54;
    disc(0, 0, 41, gold);
    disc(0, 0, 35, ink);
    disc(0, 0, 29, blue);
    piece(snow, 6, (u, v) => abs(u) + abs(v) * 0.33 - 10);
    piece(peach, 6, (u, v) => max(v, abs(u) + abs(v) * 0.33 - 10));
    disc(0, 0, 6, snow);
  },
  () => {
    turn = 0.13;
    star(-9, 3, 29, gold);
    star(21, -26, 11, snow);
    star(27, 24, 10, lilac);
  },
  () => {
    turn = -0.12;
    [mint, sky, lilac].forEach((c, i) => box(24 * (i - 1), 19 - i * 10, 21, 31 + i * 20, 9, c));
  },
  () => {
    turn = 0.2;
    box(0, 1, 65, 76, 11, ink);
    box(2, 0, 61, 70, 9, snow);
    box(0, -4, 65, 67, 9, blue);
    box(-20, -4, 6, 66, 3, sky);
    box(6, -15, 28, 6, 3, snow);
    box(3, -2, 22, 6, 3, snow);
    box(14, 26, 11, 28, 3, gold);
  },
  () => {
    turn = -0.64;
    box(0, 0, 95, 14, 6, snow);
    for (const s of [-1, 1]) {
      box(s * 36, 0, 14, 40, 7, blue);
      box(s * 23, 0, 17, 57, 8, sky);
    }
  },
  () => {
    turn = -0.12;
    heart(pink);
    pulse();
  },
  () => {
    disc(0, -19, 21, gold);
    box(0, 21, 64, 37, 17, lilac);
  },
  () => {
    turn = -0.14;
    for (const i of [-1, 0, 1]) {
      box(0, 25 * i, 65, 11, 5, snow);
      disc(i === 0 ? 17 : -14, 25 * i, 13, [sky, lilac, mint][i + 1]);
    }
  },
  () => {
    turn = 0.27;
    for (const i of [-1, 1]) {
      const x = i * 17,
        y = i * -10;
      box(x, y - 11, 26, 39, 13, i === 1 ? mint : sky);
      box(x, y + 21, 21, 17, 8, i === 1 ? mint : sky);
    }
  },
  () => {
    turn = 0.09;
    drop(0, 12, 27, sky);
    stroke(-15, 14, -12, 20, 3, snow);
  },
  () => {
    turn = -0.22;
    drop(0, 10, 29, peach);
    turn = 0.5;
    drop(11, 11, 17, gold);
    turn = 0.05;
    drop(0, 27, 11, 0xffe580);
  },
  () => {
    disc(0, 3, 38, pink);
    disc(0, 3, 29, snow);
    disc(0, 3, 21, pink);
    disc(0, 3, 12, snow);
    disc(0, 3, 6, pink);
    stroke(2, 2, 38, -36, 4, ink);
    stroke(23, -20, 24, -36, 5, mint);
    stroke(23, -20, 39, -21, 5, mint);
  },
  () => {
    turn = 0.12;
    box(0, 2, 69, 66, 11, snow);
    box(0, -22, 69, 21, 8, peach);
    for (const i of [-1, 1]) box(19 * i, -32, 9, 18, 4, ink);
    stroke(-15, 8, -5, 17, 5, blue);
    stroke(-5, 17, 14, -3, 5, blue);
  },
  () => {
    turn = 0.16;
    for (const i of [-1, 1]) {
      piece(gold, 4, (u, v) => abs(hypot(u - i * 23, v + 16) - 14) - 4);
    }
    box(0, 20, 14, 25, 6, gold);
    box(0, 34, 50, 13, 6, gold);
    disc(0, -13, 26, gold);
    box(0, -24, 53, 23, 7, gold);
    star(0, -14, 12, snow);
  },
  () => {
    disc(15, -16, 24, gold);
    disc(-22, 15, 16, snow);
    disc(23, 13, 18, snow);
    box(-1, 19, 70, 26, 13, snow);
    disc(-4, 4, 26, snow);
  },
];

function shade(x, y) {
  for (let i = shapes.length - 1; i >= 0; i--) {
    const { color, height } = shapes[i];
    const z = height(x, y);
    if (z < 0) continue;
    if (color === 0xffffff) return [255, 255, 255];
    if (color === 0x115b78) return [10, 78, 95];
    // The depth gradient gives the normal. Two softboxes pick out opposite edges.
    const a = height(x - 0.5, y) - height(x + 0.5, y),
      b = height(x, y - 0.5) - height(x, y + 0.5);
    const length = hypot(a, b, 1);
    const key = max(0, (-0.48 * a - 0.68 * b + 0.55) / length);
    const spec = max(0, (-0.305 * a - 0.425 * b + 0.852) / length) ** 18;
    const rim = max(0, (0.67 * a + 0.2 * b + 0.71) / length) ** 14;
    const scale = 0.6 + 0.54 * key - 0.002 * y;
    return [16, 8, 0].map((shift, j) =>
      min(255, ((color >> shift) & 255) * scale + 134 * spec + (26 + j * 26) * rim + j * 6),
    );
  }
}
models.forEach((model, i) => {
  shapes.length = 0;
  turn = 0;
  model();
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const offset = 1 + (y + Math.floor(i / 4) * n) * stride + (x + (i % 4) * n) * 4;
      const rgb = [0, 0, 0];
      let count = 0;
      for (const dx of [0.25, 0.75])
        for (const dy of [0.25, 0.75]) {
          const sample = shade(((x + dx) * 100) / n - 50, ((y + dy) * 100) / n - 50);
          if (sample) {
            count++;
            sample.forEach((v, k) => (rgb[k] += v));
          }
        }
      if (count) {
        rgb.forEach((v, k) => (pixels[offset + k] = Math.round(v / count)));
        pixels[offset + 3] = Math.round((255 * count) / 4);
      }
    }
});

function word(v) {
  const b = Buffer.alloc(4);
  b.writeUInt32BE(v);
  return b;
}
function chunk(name, bytes) {
  const data = Buffer.concat([Buffer.from(name), bytes]);
  return Buffer.concat([word(bytes.length), data, word(crc32(data))]);
}
function save(path, size, pixels) {
  writeFileSync(
    new URL(path, import.meta.url),
    Buffer.concat([
      Buffer.from('89504e470d0a1a0a', 'hex'),
      chunk('IHDR', Buffer.concat([word(size), word(size), Buffer.from([8, 6, 0, 0, 0])])),
      chunk('IDAT', deflateSync(pixels, { level: 9 })),
      chunk('IEND', Buffer.alloc(0)),
    ]),
  );
}

save('../src/charms.png', size, pixels);

// Standalone launcher artwork. The pulse stays inside the central maskable safe zone.
// The lower two ridges recall the generated landscape even when the OS crops the corners.
shapes.length = 0;
turn = -0.12;
heart(0x09cdb8);
const path = [
  [-31, 2],
  [-17, 2],
  [-8, -15],
  [3, 12],
  [12, -4],
  [18, 2],
  [31, 2],
];
path.slice(1).forEach(([x, y], i) => stroke(...path[i], x, y, 4.6, 0x115b78));
path.slice(1).forEach(([x, y], i) => stroke(...path[i], x, y, 3.2, 0xffffff));
function launcher(x, y) {
  const surface = shade(x / 0.84, (y + 1) / 0.84);
  const halo = Math.exp(-((x - 12) ** 2 + (y + 20) ** 2) / 700);
  const warm = Math.exp(-((x - 32) ** 2 + (y - 11) ** 2) / 710);
  let rgb = [19 + halo * 29 + warm * 219, 39 + halo * 89 + warm * 94, 77 + halo * 86 + warm * 79];
  if (y > 11 + sin(x / 7) * 5 + cos(x / 3) * 1.4 - abs(x) * 0.25) rgb = [26, 53, 99];
  if (y > 23 + cos(x / 9) * 6 - abs(x) * 0.38 + sin(x / 5) * 2) rgb = [14, 33, 68];
  if (y > 35 + sin(x / 10) * 5 - abs(x) * 0.33) rgb = [6, 20, 48];
  if (!surface) return rgb;
  // White enamel catches the light, preserving a clear pulse at 40px.
  return surface;
}
for (const size of [192, 512]) {
  const stride = size * 4 + 1;
  const raw = Buffer.alloc(size * stride);
  for (let y = 0; y < size; y++)
    for (let x = 0; x < size; x++) {
      const offset = 1 + y * stride + x * 4;
      const rgb = [0, 0, 0];
      for (const i of [0.25, 0.75])
        for (const j of [0.25, 0.75]) {
          launcher(((x + i) * 100) / size - 50, ((y + j) * 100) / size - 50).forEach(
            (v, k) => (rgb[k] += v * 0.25),
          );
        }
      rgb.forEach((v, k) => (raw[offset + k] = Math.round(v)));
      raw[offset + 3] = 255;
    }
  save('../public/novafit-icon-' + size + '.png', size, raw);
}
