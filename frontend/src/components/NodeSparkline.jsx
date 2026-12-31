import { memo, useId } from 'react';
import { series } from '../utils/trafficSeries.mjs';

function NodeSparkline({ history }) {
  const id = useId();
  if (!history || history.length < 2) return null;
  const plot = series(history, 60);
  return <svg viewBox="0 0 1000 200" preserveAspectRatio="none" aria-hidden="true">
    <defs>
      <linearGradient id={id} x2="0" y2="1">
        <stop stopColor="var(--chart-down-stroke)" stopOpacity=".36" />
        <stop offset="1" stopColor="var(--chart-down-stroke)" stopOpacity="0" />
      </linearGradient>
    </defs>
    <path d={plot.down.fill} fill={'url(#' + id + ')'} />
    <path d={plot.down.line} stroke="var(--chart-down-stroke)" fill="none" strokeWidth="1.6" vectorEffect="non-scaling-stroke" />
    <path d={plot.up.line} stroke="var(--chart-up-stroke)" fill="none" strokeWidth="1.5" strokeDasharray="3 2" vectorEffect="non-scaling-stroke" />
  </svg>;
}

export default memo(NodeSparkline);
