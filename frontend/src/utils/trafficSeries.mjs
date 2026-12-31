// Dashboard counters are bytes per second. Convert only at the display boundary.
export function rate(bytes) {
  const bits = Math.max(0, Number(bytes) || 0) * 8;
  if (bits >= 1e9) return (bits / 1e9).toFixed(2) + ' Gbps';
  if (bits >= 1e6) return (bits / 1e6).toFixed(1) + ' Mbps';
  if (bits >= 1e3) return (bits / 1e3).toFixed(1) + ' Kbps';
  return Math.round(bits) + ' bps';
}

export function sampleTime(payload) {
  // Older compatible agents may not return a collector timestamp.
  const seconds = Number(payload.sample_time ?? payload.timestamp);
  return Number.isFinite(seconds) && seconds > 0 ? Math.round(seconds * 1000) : Date.now();
}

export function appendSample(history, point) {
  if (history.length && point.at <= history.at(-1).at) return history;
  // Bound memory independently of refresh cadence and suspend time.
  const cutoff = point.at - 90_000;
  let start = Math.max(0, history.length - 99);
  while (start < history.length && history[start].at < cutoff) start++;
  return [...history.slice(start), point];
}

export function series(history, seconds) {
  const end = history.at(-1)?.at ?? 0;
  const start = end - seconds * 1000;
  const points = history.filter(p => p.at >= start);
  const max = points.reduce((v, p) => Math.max(v, p.down, p.up), 0);
  // Four equally spaced, rounded intervals in bits/s. Keep a zero baseline.
  const step = Math.max(1, max * 8 / 4);
  const scale = 10 ** Math.floor(Math.log10(step));
  const top = 4 * Math.ceil(step / scale) * scale / 8;
  const x = p => 1000 * (p.at - start) / (end - start);
  const y = v => 200 * (1 - v / top);
  const paths = key => {
    let line = '', fill = '', last = null, first = '';
    for (const p of points) {
      const px = x(p).toFixed(1);
      const py = y(p[key]).toFixed(1);
      const gap = !last || p.gap || p.at - last.at > 2500;
      if (gap) {
        if (last) fill += 'L' + x(last).toFixed(1) + ',200H' + first + 'Z';
        first = px;
      }
      const cmd = (gap ? 'M' : 'L') + px + ',' + py;
      line += cmd;
      fill += cmd;
      last = p;
    }
    if (last) fill += 'L' + x(last).toFixed(1) + ',200H' + first + 'Z';
    return { line, fill };
  };
  return { points, x, y, top, down: paths('down'), up: paths('up') };
}

export function closest(points, time) {
  let index = 0;
  for (let i = 1; i < points.length; i++) {
    if (Math.abs(points[i].at - time) < Math.abs(points[index].at - time)) index = i;
  }
  return index;
}
