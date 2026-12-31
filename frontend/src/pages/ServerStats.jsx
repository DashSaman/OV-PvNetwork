import { startVisiblePolling } from '../utils/visiblePolling.mjs';
import { nodeRequestError } from '../utils/nodeRequestError.mjs';
import { Suspense, lazy } from 'react';
import { t } from "../i18n";
import { appendSample, rate as formatRate, sampleTime } from '../utils/trafficSeries.mjs';
const LiveAreaChart = lazy(() => import('../components/LiveAreaChart'));
const NodeSparkline = lazy(() => import('../components/NodeSparkline'));
import { useEffect, useMemo, useRef, useState } from 'react';
import apiClient from '../services/api';
import { FiActivity, FiRepeat, FiClock, FiCpu, FiDownload, FiHardDrive, FiMoon, FiServer, FiSun, FiPause, FiPlay, FiUsers } from 'react-icons/fi';
import { BsDeviceSsd } from 'react-icons/bs';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import PresenceReport from '../components/PresenceReport';

// PVNETWORK_DASHBOARD_REAL_OPENVPN_ONLINE_V1
const SAMPLE_INTERVAL = 1000;
const formatBytes = (value, decimals = 2) => {
  const bytes = Number(value || 0);
  if (!Number.isFinite(bytes) || bytes <= 0) {
    return '0 B';
  }
  const units = ['B', 'KB', 'MB', 'GB', 'TB', 'PB'];
  const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
  const number = bytes / Math.pow(1024, index);
  return `${number.toFixed(index === 0 ? 0 : decimals)} ${units[index]}`;
};
const formatUptime = seconds => {
  const value = Math.max(0, Number(seconds || 0));
  const days = Math.floor(value / 86400);
  const hours = Math.floor(value % 86400 / 3600);
  const minutes = Math.floor(value % 3600 / 60);
  if (days > 0) {
    return `${days}d ${hours}h`;
  }
  if (hours > 0) {
    return `${hours}h ${minutes}m`;
  }
  return `${minutes}m`;
};
const clampPercent = value => Math.max(0, Math.min(100, Number(value || 0)));
const MetricBox = ({
  icon,
  label,
  value,
  hint
}) => <div className="ov-metric-box">
    <div className="ov-metric-icon" aria-hidden="true">
      {icon}
    </div>

    <div className="ov-metric-content">
      <span>{label}</span>
      <strong>{value}</strong>
      {hint && <small>{hint}</small>}
    </div>
  </div>;
// The panel collector already computes rolling rates from per-node counters.
function readMetrics(rows, nodes) {
  const next = {};
  const allowed = new Set(nodes.map(n => Number(n.id)));
  for (const info of rows) {
    const id = Number(info.id);
    if (!allowed.has(id)) continue;
    if (!info.available) {
      next[id] = { available: false, ready: false, name: info.name };
      continue;
    }
    const ready = Boolean(info.rate_ready)
      && [info.download_bps, info.upload_bps].every(v => v != null && Number.isFinite(Number(v)) && Number(v) >= 0);
    next[id] = {
      available: true, ready, name: info.name,
      download: ready ? Number(info.download_bps) : 0,
      upload: ready ? Number(info.upload_bps) : 0,
      traffic_bytes: Number(info.traffic_bytes ?? (Number(info.rx_bytes || 0) + Number(info.tx_bytes || 0))),
      cpu_usage: info.cpu_usage, memory_usage: info.memory_usage,
      api_latency_ms: info.api_latency_ms,
      uptime: info.uptime, network_interface: info.network_interface || '',
      online_sessions: Number.isSafeInteger(info.online_sessions) && info.online_sessions >= 0
        ? info.online_sessions : null,
      swap_total: info.swap_total, swap_percent: info.swap_percent,
    };
  }
  return next;
}

const Resource = ({ icon, name, value, detail }) => {
  const known = value != null && Number.isFinite(Number(value));
  const usage = known ? clampPercent(value) : 0;
  return <div className="pv-resource" data-high={known && usage >= 90}>
    <div className="pv-gauge" aria-hidden="true">
      <svg viewBox="0 0 46 46">
        <circle cx="23" cy="23" r="19" />
        {known && <circle cx="23" cy="23" r="19" pathLength="100" strokeDasharray={usage + ' 100'} />}
      </svg>
      {icon}
    </div>
    <div><b dir="ltr">{name}</b>{detail && <small dir="ltr">{detail}</small>}</div>
    <strong dir="ltr">{known ? usage.toFixed(1) + '%' : '—'}</strong>
  </div>;
};

function Resources({ stats, serverError, paused, t }) {
  const detail = key => stats?.[key + '_total'] ? formatBytes(stats[key + '_used'], 1) + ' / ' + formatBytes(stats[key + '_total'], 1) : '';
  return <section className="pv-resources">
    <div className="pv-resource-head">
      <h3><FiCpu aria-hidden="true" />{t('ui.88a55778015f')}</h3>
      <small>{paused ? t('chartPaused') : serverError ? t('dashboardLastSample') : !stats ? '—' : '15 s'}</small>
    </div>
    <Resource name="CPU" value={stats?.cpu} icon={<FiCpu />} />
    <Resource name="RAM" value={stats?.memory_percent} detail={detail('memory')} icon={<BsDeviceSsd />} />
    <Resource name="SWAP" value={stats?.swap_total > 0 ? stats.swap_percent : null}
      detail={stats?.swap_total === 0 ? t('disabled') : detail('swap')} icon={<FiRepeat />} />
    <Resource name={t('chartDisk')} value={stats?.disk_percent} detail={detail('disk')} icon={<FiHardDrive />} />
    <div className="pv-up-since"><FiClock aria-hidden="true" />{t('dashboardUptime')}
      <strong dir="ltr">{stats?.uptime != null ? formatUptime(stats.uptime) : '—'}</strong></div>
  </section>;
}
const ProgressLine = ({ label, value }) => {
  const valid = value != null && Number.isFinite(Number(value));
  const percent = valid ? clampPercent(value) : 0;
  return <div className="ov-progress-line" data-high={valid && percent >= 90}>
    <div className="ov-progress-title"><span>{label}</span>
      <strong dir="ltr">{valid ? percent.toFixed(1) + '%' : '—'}</strong>
    </div>
    <div className="ov-progress-track"><div className="ov-progress-fill" style={{ width: percent + '%' }} /></div>
  </div>;
};

function NodeCard({ node, metric, online, history, stale }) {
  const available = Boolean(metric?.available);
  const sampled = Boolean(metric?.ready);
  const status = !metric ? 'dashboardWaiting' : stale ? 'dashboardLastSample'
    : available ? 'ui.c3e839df6084' : 'ui.e01fa717bacc';
  return <div className="ov-node-card" data-node-id={node.id}>
    <div className="ov-node-header">
      <div className="ov-node-name">
        <span className="pv-stack" aria-hidden="true"><i /><i /><i /></span>
        <div><strong dir="auto">{metric?.name || node.name}</strong>
          <small>{metric?.network_interface || node.protocol?.toUpperCase() || '—'}</small>
        </div>
      </div>
      {available && Number.isFinite(metric.api_latency_ms) && !stale &&
        <span className="pv-node-latency">{t('chartApi')} <bdi dir="ltr">{metric.api_latency_ms.toFixed(1)} ms</bdi></span>}
      <div className={'ov-status-pill ' + (!metric || stale ? 'waiting' : available ? 'online' : 'offline')}>
        <span />{t(status)}
      </div>
    </div>
    <div className="ov-node-speed-grid">
      <div><span className="download">{t('ui.a8acf221de4c')}</span>
        <strong dir="ltr">{sampled ? formatRate(metric.download) : '—'}</strong>
      </div>
      <div className="pv-sparkline">
        <Suspense fallback={null}><NodeSparkline history={history} /></Suspense>
      </div>
      <div><span className="upload">{t('ui.71887a34a9be')}</span>
        <strong dir="ltr">{sampled ? formatRate(metric.upload) : '—'}</strong>
      </div>
    </div>
    <div className="ov-node-facts">
      <div><span>{t('onlineUsers')}</span><strong>{available ? online : '—'}</strong></div>
      <div><span>{t('ui.3d139ce07b92')}</span><strong dir="ltr">{available ? formatBytes(metric.traffic_bytes) : '—'}</strong></div>
      <div><span>{t('ui.6aafa80cab6f')}</span><strong dir="ltr">{metric?.uptime != null ? formatUptime(metric.uptime) : '—'}</strong></div>
    </div>
    <div className="ov-node-progress" data-swap={metric?.swap_total > 0}>
      <ProgressLine label="CPU" value={metric?.cpu_usage} />
      <ProgressLine label="RAM" value={metric?.memory_usage} />
      {metric?.swap_total > 0 && <ProgressLine label="SWAP" value={metric.swap_percent} />}
    </div>
  </div>;
}
const ServerStats = () => {
  const {
    t
  } = useTranslation();
  const [stats, setStats] = useState(null);
  const [catalog, setCatalog] = useState(null);
  const [inventory, setInventory] = useState(null);
  const nodes = useMemo(() => inventory ?? catalog ?? [], [inventory, catalog]);
  const [dashboardError, setDashboardError] = useState('');
  const [serverError, setServerError] = useState('');
  const [nodeMetrics, setNodeMetrics] = useState({});
  const [presence, setPresence] = useState({ online_users: null });
  const [history, setHistory] = useState([]);
  const [sampleFailed, setSampleFailed] = useState(false);
  const [panelVersion, setPanelVersion] = useState('');
  const [themeMode, setThemeMode] = useState(() => {
    if (typeof window === 'undefined') {
      return 'dark';
    }
    const saved = window.localStorage.getItem('ov-dashboard-theme');
    if (saved === 'dark' || saved === 'light') {
      return saved;
    }
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  });
  // PVN-1017: rolling per-node down/up history for the sparklines.
  const nodeHistoryRef = useRef({});
  const [seconds, setSeconds] = useState(60);
  const [paused, setPaused] = useState(false);
  const lastRead = useRef(null);
  const gap = useRef(false);
  useEffect(() => {
    if (typeof window !== 'undefined') {
      window.localStorage.setItem('ov-dashboard-theme', themeMode);

      // PVNETWORK_GLOBAL_THEME_SYNC_V2
      document.documentElement.setAttribute('data-ov-theme', themeMode);
      document.body.setAttribute('data-ov-theme', themeMode);
    }
  }, [themeMode]);
  useEffect(() => {
    let active = true;
    // PVNETWORK_PANEL_VERSION_BADGE_V1
    fetch('/healthz', { cache: 'no-store' })
      .then(response => (response.ok ? response.json() : null))
      .then(data => {
        if (active && data && typeof data.version === 'string' && data.version) {
          setPanelVersion(data.version);
        }
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, []);
  useEffect(() => {
    let active = true;
    if (paused) return;
    const fetchServer = async signal => {
      try {
        const response = await apiClient.get('/server/info', {
          signal,
          timeout: 10000
        });
        if (active && response.data?.success) {
          setStats(response.data.data);
          setServerError('');
        } else if (active && !signal.aborted) setServerError(t('feature.loadFailed'));
      } catch (error) {
        if (active && !signal.aborted) setServerError(nodeRequestError(error, {}, 'Unable to load server information.'));
      }
    };
    const stopServer = startVisiblePolling(fetchServer, 15000);
    return () => { active = false; stopServer(); };
  }, [paused, t]);
  useEffect(() => {
    let active = true;
    const fetchNodes = async () => {
      try {
        const response = await apiClient.get('/nodes/', {
          timeout: 10000
        });
        if (active) setCatalog(Array.isArray(response.data?.data) ? response.data.data : []);
      } catch (error) {
        if (active) {
          setCatalog([]);
          setDashboardError(nodeRequestError(error, {}, 'Unable to load nodes.'));
        }
      }
    };
    fetchNodes();
    return () => { active = false; };
  }, []);
  useEffect(() => {
    if (paused || !catalog) return undefined;
    const pollNodes = async signal => {
      try {
        const response = await apiClient.get('/server/dashboard-live', { signal, timeout: 10000 });
        if (signal.aborted) return;
        const payload = response.data?.data;
        if (!Array.isArray(payload?.nodes) || response.data?.success === false) {
          gap.current = true;
          setSampleFailed(true);
          return;
        }
        const at = sampleTime(payload);
        // A shared cached snapshot is not another sample. Never compare the
        // collector's clock with the operator machine's wall clock.
        const last = lastRead.current;
        if (last && at <= last.at) {
          if (performance.now() - last.received > 2500) {
            gap.current = true;
            setSampleFailed(true);
          }
          return;
        }
        lastRead.current = { at, received: performance.now() };
        // A full controller inventory keeps additions, deletions and renames current.
        // Old collectors omit names. In that case retain the scoped catalog.
        const current = payload.nodes.every(n => Number.isSafeInteger(n.id) &&
          typeof n.name === 'string' && typeof n.enabled === 'boolean')
          ? payload.nodes.map(n => ({ id: n.id, name: n.name, status: n.enabled })) : null;
        setInventory(current);
        if (current) setDashboardError('');
        const next = readMetrics(payload.nodes, current ?? catalog);
        const histories = {};
        let down = 0, up = 0, count = 0;
        for (const [id, metric] of Object.entries(next)) {
          if (!metric.ready) continue;
          count++;
          down += metric.download;
          up += metric.upload;
          histories[id] = appendSample(nodeHistoryRef.current[id] || [], {
            down: metric.download, up: metric.upload, at, gap: gap.current,
          });
        }
        nodeHistoryRef.current = histories;
        const point = { at, down, up, gap: gap.current };
        if (count) setHistory(old => appendSample(old, point));
        gap.current = !count;
        setSampleFailed(false);
        setPresence(payload.presence ?? { online_users: null });
        setNodeMetrics(next);
      } catch {
        if (!signal.aborted) {
          gap.current = true;
          setSampleFailed(true);
        }
      }
    };
    return startVisiblePolling(pollNodes, SAMPLE_INTERVAL);
  }, [catalog, paused]);
  const totals = useMemo(() => {
    let download = 0;
    let upload = 0;
    let traffic = 0;
    let activeNodes = 0;
    let sampledNodes = 0;
    let sessionReports = 0;
    let onlineSessions = 0;
    nodes.forEach(node => {
      const metric = nodeMetrics[node.id];
      if (!metric || !metric.available) {
        return;
      }
      if (node.status !== false) activeNodes += 1;
      if (metric.online_sessions !== null) {
        sessionReports += 1;
        onlineSessions += metric.online_sessions;
      }
      traffic += Number(metric.traffic_bytes || 0);
      if (metric.ready) {
        sampledNodes += 1;
        download += Number(metric.download || 0);
        upload += Number(metric.upload || 0);
      }
    });
    return {
      download,
      upload,
      live: download + upload,
      traffic,
      activeNodes,
      sampledNodes,
      online: Number.isSafeInteger(presence.online_users) && presence.online_users >= 0
        ? presence.online_users : null,
      sessionReports,
      onlineSessions
    };
  }, [nodes, nodeMetrics, presence]);
  const liveReady = totals.sampledNodes > 0;
  const live = liveReady && !sampleFailed && !paused;
  const sampleLabel = paused ? 'chartPaused' : live ? 'ui.2efef14fa30b'
    : sampleFailed && liveReady ? 'dashboardLastSample' : 'dashboardNoLive';
  const received = lastRead.current != null;
  const partial = Boolean(presence.partial_node_ids?.length);
  const knownOnline = received && totals.online !== null && (!partial || totals.online > 0 || presence.checked_nodes > 0);
  const sessionPartial = totals.sessionReports < nodes.filter(node => node.status !== false).length;
  const pauseLabel = t(paused ? 'chartResume' : 'chartPause');
  return <div id="dashboard-view" className="view ovdash" data-theme={themeMode}>
    {(dashboardError || serverError) && <div className="monitor-form">
      <p className="error-message" role="alert">{dashboardError || serverError}</p>
      <button className="btn" onClick={() => window.location.reload()}>{t('retry', 'Retry')}</button>
    </div>}
    <div className="ov-dashboard-header">
      <h2>{t('dashboard')}</h2>
      <div className="ov-dashboard-header-tools">
        <div className="ov-live-badge" data-live={live} role="status">
          <i aria-hidden="true" />{t(sampleLabel)}
        </div>
        {panelVersion && <div className="ov-version-badge">v{panelVersion}</div>}
        <button type="button" className="ov-theme-toggle" aria-label={themeMode === 'dark' ? t('ui.fc4509124987') : t('ui.c29220f9585c')} onClick={() => setThemeMode(prev => prev === 'dark' ? 'light' : 'dark')}
          title={themeMode === 'dark' ? t('ui.fc4509124987') : t('ui.c29220f9585c')}>
          {themeMode === 'dark' ? <FiSun /> : <FiMoon />}
          <span>{t(themeMode === 'dark' ? 'ui.a36ef8aba229' : 'ui.ae1ef0143294')}</span>
        </button>
      </div>
    </div>
    <div className="ov-summary-grid">
      <MetricBox icon={<FiUsers />} label={t('onlineUsers')} value={knownOnline ? totals.online.toLocaleString() : '—'}
        hint={partial ? t('presencePartial') : knownOnline ? t('chartUnique') : t('dashboardWaiting')} />
      <MetricBox icon={<FiServer />} label={t('nodesActive')} value={received ? totals.activeNodes + ' / ' + nodes.length : '—'}
        hint={received ? t('chartReporting', { count: totals.sampledNodes }) : t('dashboardWaiting')} />
      <MetricBox icon={<FiDownload />} label={t('dashboardTraffic')} value={totals.activeNodes ? formatBytes(totals.traffic) : '—'} hint={t('dashboardCombined')} />
      <MetricBox icon={<FiActivity />} label={t('dashboardSessions')} value={totals.sessionReports ? totals.onlineSessions : '—'}
        hint={received && sessionPartial ? t('presencePartial') : live ? <>{t('dashboardRefresh')} · <bdi dir="ltr">1 s</bdi></> : t(sampleLabel)} />
    </div>
    <PresenceReport presence={presence} partial={partial} stale={sampleFailed || paused} sessionsPartial={received && sessionPartial}>
      <Link to="/users?online=1"><FiUsers aria-hidden="true" />{t('seeOnline')}</Link>
    </PresenceReport>
    <div className="pv-monitor">
      <section className="ov-hero" aria-label={t('ui.3c303fbd4264')}>
        <div className="pv-traffic-head">
          <h3 className="ov-hero-label"><FiActivity aria-hidden="true" />{t('ui.3c303fbd4264')}</h3>
          <div className="pv-traffic-tools">
            <div className="pv-time-range" role="group" aria-label={t('chartWindow')} dir="ltr">
              {[30, 60, 90].map(s => <button key={s} type="button" aria-pressed={seconds === s}
                onClick={() => setSeconds(s)}>{s} s</button>)}
            </div>
            <button type="button" className="pv-pause" title={pauseLabel} aria-label={pauseLabel} onClick={() => {
              gap.current = true;
              if (paused) setSampleFailed(true);
              setPaused(v => !v);
            }}>{paused ? <FiPlay /> : <FiPause />}</button>
          </div>
        </div>
        <div className="ov-hero-rates">
          <div className="ov-hero-value" dir="auto">{liveReady ? formatRate(totals.live) : t('ui.f536b5eaf524')}</div>
          <div className="ov-hero-rate download">
            <span>{t('ui.e2ff93e8b816')}</span>
            <strong dir="ltr">{liveReady ? formatRate(totals.download) : '—'}</strong>
          </div>
          <div className="ov-hero-rate upload">
            <span>{t('ui.92dcf820e9f9')}</span>
            <strong dir="ltr">{liveReady ? formatRate(totals.upload) : '—'}</strong>
          </div>
        </div>
        <Suspense fallback={<div className="ov-chart-wrap" />}>
          <LiveAreaChart history={history} seconds={seconds} />
        </Suspense>
      </section>
      <Resources stats={stats} serverError={serverError} paused={paused} t={t} />
    </div>
    <h3 className="ov-section-title"><FiServer aria-hidden="true" />{t('ui.092505a4182e')}</h3>
    <div className="ov-node-grid">
      {nodes.map(node => <NodeCard
        key={node.id} node={node} metric={nodeMetrics[node.id]} stale={!live && (paused || sampleFailed)}
        history={nodeHistoryRef.current[node.id]}
        online={presence.failed_node_ids?.includes(Number(node.id)) ? '—' :
          presence.partial_node_ids?.includes(Number(node.id)) ? t('presenceUnknown') :
          presence.managed_online_by_node?.[node.id] ?? '—'}
      />)}
    </div>
    <div className="ov-footnote">{t('ui.47ada210814e')}</div>
  </div>;
};
export default ServerStats;
