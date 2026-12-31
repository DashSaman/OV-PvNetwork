import test from 'node:test';
import assert from 'node:assert/strict';
import { appendSample, closest, rate, sampleTime, series } from '../src/utils/trafficSeries.mjs';

const sample = (at, down = 125000, up = 0) => ({ at, down, up });

test('collector time and bits/s preserve the node API units including zero', () => {
  assert.equal(sampleTime({ sample_time: 12.345, timestamp: 12 }), 12345);
  assert.equal(sampleTime({ timestamp: 42 }), 42000);
  assert.equal(rate(0), '0 bps');
  assert.equal(rate(125), '1.0 Kbps');
  assert.equal(rate(125000), '1.0 Mbps');
  assert.equal(rate(125000000), '1.00 Gbps');
  // The axis rounds the 250 Kbps step up to 300 Kbps, four steps in all.
  assert.equal(rate(series([sample(0)], 30).top), '1.2 Mbps');
  assert.equal(rate(series([sample(0, 0, 125000)], 30).top), '1.2 Mbps');
});

test('duplicate responses, clock reversal and invalid gaps do not mint new measurements', () => {
  const history = [sample(5000), sample(6000)];
  assert.equal(appendSample(history, sample(6000, 0)), history);
  assert.equal(appendSample(history, sample(3000, 0)), history);
  const data = [...history, { ...sample(7000), gap: true }, sample(14000)];
  const plot = series(data, 30);
  for (const key of ['down', 'up']) {
    assert.equal(plot[key].line.match(/M/g).length, 3);
    assert.equal(plot[key].fill.match(/Z/g).length, 3);
    assert.doesNotMatch(plot[key].line, /NaN|Infinity/);
  }
  assert.equal(closest(data, 6190), 1);
  assert.equal(closest(data, 6790), 2);
});

test('history stays bounded, left edge is a real time window and zero remains visible', () => {
  let data = [];
  for (let i = 0; i <= 130; i++) data = appendSample(data, sample(i * 1000, 0, 0));
  assert.equal(data.length, 91);
  for (const seconds of [30, 60, 90]) {
    const plot = series(data, seconds);
    assert.equal(plot.points.length, seconds + 1);
    assert.equal(plot.x(plot.points[0]), 0);
    assert.equal(plot.x(plot.points.at(-1)), 1000);
    assert.equal(plot.y(0), 200);
  }
  assert.equal(appendSample(data, sample(800000)).length, 1);
  for (let i = 1; i < 250; i++) data = appendSample(data, sample(130000 + i));
  assert.equal(data.length, 100);
  assert.deepEqual(series([], 60).points, []);
});
