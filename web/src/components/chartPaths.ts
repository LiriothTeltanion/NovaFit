/** Contiguous runs of recorded days, so lines and fills stop at gaps instead of bridging them. */
const runs = (values: Array<number | null>): Array<Array<{ i: number; v: number }>> => {
  const out: Array<Array<{ i: number; v: number }>> = [];
  values.forEach((v, i) => {
    if (v == null) return;
    const last = out[out.length - 1];
    if (last && last[last.length - 1].i === i - 1) last.push({ i, v });
    else out.push([{ i, v }]);
  });
  return out;
};

export const path = (values: Array<number | null>, x: (i: number) => number, y: (v: number) => number) =>
  runs(values).map((run) => run.map(({ i, v }, k) => `${k ? 'L' : 'M'}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join('')).join('');

export const fill = (values: Array<number | null>, x: (i: number) => number, y: (v: number) => number, base: number) =>
  runs(values)
    .filter((run) => run.length > 1)
    .map((run) => `${run.map(({ i, v }, k) => `${k ? 'L' : 'M'}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join('')}L${x(run[run.length - 1].i).toFixed(1)} ${base}L${x(run[0].i).toFixed(1)} ${base}Z`)
    .join('');
