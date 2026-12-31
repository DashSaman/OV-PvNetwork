import { memo, useId, useMemo, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { closest, rate, series } from '../utils/trafficSeries.mjs';

const ticks = [0, 1, 2, 3, 4];
const clock = new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23' });

function TrafficLines({ plot, id }) {
  return <svg className="pv-lines" viewBox="0 0 1000 200" preserveAspectRatio="none" aria-hidden="true">
    {['down', 'up'].map(key => (
      <g key={key} style={{ color: 'var(--chart-' + key + '-stroke)' }}>
        <defs>
          <linearGradient id={id + key} x2="0" y2="1">
            <stop stopColor="currentColor" stopOpacity=".4" />
            <stop offset="1" stopColor="currentColor" stopOpacity=".025" />
          </linearGradient>
        </defs>
        <path d={plot[key].fill} fill={'url(#' + id + key + ')'} />
        <path d={plot[key].line} stroke="currentColor" fill="none" strokeWidth="2.4"
          strokeDasharray={key === 'up' ? '6 4' : undefined} strokeLinejoin="round" strokeLinecap="round" vectorEffect="non-scaling-stroke" />
      </g>
    ))}
  </svg>;
}
const Lines = memo(TrafficLines);

function LiveAreaChart({ history, seconds }) {
  const { t } = useTranslation();
  const id = useId();
  const plot = useMemo(() => series(history, seconds), [history, seconds]);
  const { points, x, y, top } = plot;
  const [cursor, setCursor] = useState(null);
  const last = points.at(-1);
  const index = cursor === null ? points.length - 1 : closest(points, cursor);
  const point = points[index];
  const percent = point ? x(point) / 10 : 0;
  const inspect = e => {
    const rect = e.currentTarget.getBoundingClientRect();
    const pos = (e.clientX - rect.left) / rect.width;
    const time = last.at - (1 - pos) * seconds * 1000;
    const nearest = points[closest(points, time)];
    setCursor(Math.abs(nearest.at - time) > 1600 ? null : nearest.at);
  };
  const description = point && [clock.format(point.at), t('ui.e2ff93e8b816'), rate(point.down),
    t('ui.92dcf820e9f9'), rate(point.up)].join(' · ');
  return <div className="ov-chart-wrap" dir="ltr">
    <div className="pv-plot">
      {ticks.map(n => <div key={n} className="pv-ruler" style={{ top: n * 25 + '%' }}>
        <span>{rate((4 - n) * top / 4).replace(/\.0+ /, ' ')}</span>
      </div>)}
      {ticks.map(n => <span key={n} className="pv-tick" style={{ left: n * 25 + '%' }}>
        {n === 4 ? (last ? clock.format(last.at) : '—') : '−' + ((4 - n) * seconds / 4) + ' s'}
      </span>)}
      <Lines plot={plot} id={id} />
      {point && <>
        <div className="pv-cursor" data-inspect={cursor !== null} aria-hidden="true" style={{ left: percent + '%' }}>
          <i style={{ top: y(point.down) / 2 + '%' }} />
          <i style={{ top: y(point.up) / 2 + '%' }} />
        </div>
        <div className="pv-scrubber" role="slider" tabIndex={0} aria-label={t('chartInspect')}
          aria-valuemin={1} aria-valuemax={points.length} aria-valuenow={index + 1} aria-valuetext={description}
          onPointerMove={inspect} onPointerDown={inspect}
          onPointerLeave={e => { if (e.pointerType === 'mouse') setCursor(null); }}
          onPointerCancel={() => setCursor(null)} onBlur={() => setCursor(null)}
          onFocus={e => { if (e.currentTarget.matches(':focus-visible')) setCursor(last.at); }}
          onKeyDown={e => {
            if (e.key === 'Escape') { setCursor(null); return; }
            const next = { ArrowRight: index + 1, ArrowUp: index + 1, ArrowLeft: index - 1, ArrowDown: index - 1,
              Home: 0, End: points.length - 1, PageUp: index + 10, PageDown: index - 10 }[e.key];
            if (typeof next !== 'number') return;
            e.preventDefault();
            setCursor(points[Math.min(points.length - 1, Math.max(0, next))].at);
          }} />
        {cursor !== null && <div className="pv-chart-tip" aria-hidden="true"
          style={percent < 50 ? { left: percent + '%', marginLeft: 8 } : { right: 100 - percent + '%', marginRight: 8 }}>
          <b>{clock.format(point.at)}</b>
          <span>↓ {rate(point.down)}</span><span>↑ {rate(point.up)}</span>
        </div>}
      </>}
      {!point && <span className="pv-no-data">{t('dashboardWaiting')}</span>}
    </div>
  </div>;
}

export default memo(LiveAreaChart);
