import { useEffect, useState } from 'react';
import { t } from '../i18n';
import apiClient from '../services/api';
import './OpenVpnTunnelControls.css';

const path = '/tunnel-controls';
const tunnelText = (key, fallback) => t(`tunnelControls.${key}`, fallback);

function TunnelRoute({ route }) {
  const [state, setState] = useState(null);
  const [choice, setChoice] = useState('');
  const [busy, setBusy] = useState('');
  const [message, setMessage] = useState('');
  const [failed, setFailed] = useState(false);
  const endpoint = `${path}/${route.id}`;

  function adopt(next) {
    setState(next);
    setChoice(next.override || '');
  }

  async function run(operation, perform) {
    setBusy(operation);
    setFailed(false);
    setMessage('');
    try {
      await perform();
    } catch (error) {
      setFailed(true);
      if (operation !== 'probe') setState(null);
      const detail = error.response?.data?.detail;
      if (detail === 'Node has active OpenVPN sessions') {
        setMessage(tunnelText('active', 'The node has active OpenVPN sessions. Try again when it is idle.'));
      } else if (error.response?.status === 409) {
        setMessage(tunnelText('stale', 'The route changed. Read its status and try again.'));
      } else {
        setMessage(tunnelText('unavailable', 'The tunnel controller could not complete the request.'));
      }
    } finally {
      setBusy('');
    }
  }

  function read() {
    return run('read', async () => adopt((await apiClient.get(endpoint)).data));
  }

  function apply(event) {
    event.preventDefault();
    return run('switch', async () => {
      const response = await apiClient.post(`${endpoint}/selection`, {
        choice: choice || null,
        expected: state.override,
      }, { timeout: 20000 });
      adopt(response.data);
      setMessage(tunnelText('applied', 'Selection verified. Test the public connection.'));
    });
  }

  function probe() {
    return run('probe', async () => {
      const { data } = await apiClient.post(`${endpoint}/probe`, null, { timeout: 50000 });
      if (data.connected) {
        setMessage(`${tunnelText('connected', 'OpenVPN connected')}. ${data.elapsed_ms} ms`);
      } else {
        setFailed(true);
        const messages = {
          authentication: tunnelText('authError', 'OpenVPN rejected the monitoring profile.'),
          tls: tunnelText('tlsError', 'OpenVPN could not complete TLS.'),
          timeout: tunnelText('timeout', 'OpenVPN connection timed out.'),
        };
        setMessage(messages[data.result] || tunnelText('probeError', 'OpenVPN could not connect.'));
      }
    });
  }

  const effective = state?.override ? [state.override] : state?.defaults || [];
  const choices = Object.entries(route.choices);
  const changed = state && choice !== (state.override || '');
  return <article className="pvn-tunnel-route" aria-label={route.label}>
    <h4>{route.label}</h4>
    <p>{tunnelText('current', 'Current tunnel')} <strong>
      {effective.length ? effective.map(value => route.choices[value] || value).join(', ') : '—'}
    </strong></p>
    <div className="pvn-tunnel-actions">
      <button type="button" className="btn" onClick={read} disabled={Boolean(busy)}>
        {tunnelText('read', 'Read status')}
      </button>
      <button type="button" className="btn" onClick={probe} disabled={Boolean(busy)}>
        {tunnelText('probe', 'Test OpenVPN')}
      </button>
    </div>
    <form onSubmit={apply} className="pvn-tunnel-switch">
      <label htmlFor={`pvn-tunnel-${route.id}`}>{tunnelText('select', 'Tunnel selection')}</label>
      <select id={`pvn-tunnel-${route.id}`} value={choice} onChange={event => setChoice(event.target.value)} disabled={!state || Boolean(busy)}>
        <option value="">{tunnelText('default', 'Use gateway default')}</option>
        {choices.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select>
      <button type="submit" className="btn" disabled={!changed || Boolean(busy)}>{tunnelText('apply', 'Apply selection')}</button>
    </form>
    {(busy || message) && <p className={failed ? 'error-message' : ''} role={failed ? 'alert' : 'status'}>
      {busy ? tunnelText('working', 'Waiting for the tunnel controller…') : message}
    </p>}
  </article>;
}

export default function OpenVpnTunnelControls() {
  const [routes, setRoutes] = useState(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    const controller = new AbortController();
    apiClient.get(path, { signal: controller.signal }).then(
      response => setRoutes(response.data),
      () => { if (!controller.signal.aborted) setFailed(true); },
    );
    return () => controller.abort();
  }, []);

  if (routes && !routes.length) return null;
  return <section className="monitor-form pvn-tunnel-control" aria-labelledby="pvn-tunnel-title">
    <h3 id="pvn-tunnel-title">{tunnelText('title', 'OpenVPN tunnels')}</h3>
    {failed && <p role="alert">{tunnelText('unavailable', 'The tunnel controller could not complete the request.')}</p>}
    {!failed && !routes && <p role="status">{tunnelText('working', 'Waiting for the tunnel controller…')}</p>}
    {routes?.length > 0 && <>
      <p>{tunnelText('about', 'A selection applies to new connections and resets when the gateway restarts.')}</p>
      <div className="pvn-tunnel-grid">{routes.map(route => <TunnelRoute key={route.id} route={route} />)}</div>
    </>}
  </section>;
}
