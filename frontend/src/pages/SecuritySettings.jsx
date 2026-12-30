import { normalizeAuthCode } from '../utils/authCode.mjs';
import { nodeRequestError } from '../utils/nodeRequestError.mjs';
import ModalOverlay from '../components/ModalOverlay';
import { useCallback, useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { useTranslation } from 'react-i18next';
import apiClient from '../services/api';
import { useAuth } from '../context/AuthContext';

const scopes = ['users:read', 'users:write', 'nodes:read', 'nodes:write', 'settings:read', 'settings:write', 'audit:read'];
const messageFrom = (error, fallback) => nodeRequestError(error, {}, fallback);

const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

const readChangeEnvelope = () => {
  try {
    const raw = sessionStorage.getItem('pvnPanelSettingsChange');
    if (!raw) return null;
    const value = JSON.parse(raw);
    if (!value?.change_id || !value?.status_token || Number(value.expires_at || 0) <= Date.now()) {
      sessionStorage.removeItem('pvnPanelSettingsChange');
      sessionStorage.removeItem('pvnPendingAuthToken');
      return null;
    }
    return value;
  } catch {
    sessionStorage.removeItem('pvnPanelSettingsChange');
    sessionStorage.removeItem('pvnPendingAuthToken');
    return null;
  }
};

function SettingsConfirmation({ children, onCancel }) {
  const dialog = useRef(null);
  useEffect(() => {
    const previous = document.activeElement;
    dialog.current?.focus();
    const keyboard = event => {
      if (event.key === 'Escape') { event.preventDefault(); onCancel(); }
      if (event.key !== 'Tab') return;
      const buttons = [...dialog.current.querySelectorAll('button:not(:disabled)')];
      const first = buttons[0]; const last = buttons.at(-1);
      if (event.shiftKey && (document.activeElement === first || document.activeElement === dialog.current)) { event.preventDefault(); last?.focus(); }
      else if (!event.shiftKey && (document.activeElement === last || document.activeElement === dialog.current)) { event.preventDefault(); first?.focus(); }
    };
    document.addEventListener('keydown', keyboard);
    return () => { document.removeEventListener('keydown', keyboard); previous?.focus(); };
  }, [onCancel]);
  return createPortal(<ModalOverlay onClose={onCancel} className="modal-overlay"><div ref={dialog} tabIndex={-1} className="modal" role="dialog" aria-modal="true" aria-labelledby="panel-confirm-title">{children}</div></ModalOverlay>, document.body);
}

function PanelRuntimeCard() {
  const { t } = useTranslation();
  const { stageReplacementToken, promoteReplacementToken, discardReplacementToken } = useAuth();
  const [info, setInfo] = useState(null);
  const [form, setForm] = useState({ currentPassword: '', newUsername: '', newPassword: '', confirmPassword: '', newPath: '', newPort: '' });
  const [confirming, setConfirming] = useState(false);
  const [applying, setApplying] = useState(false);
  const [progress, setProgress] = useState('');
  const [panelError, setPanelError] = useState('');
  const [panelMessage, setPanelMessage] = useState('');

  const loadPanel = useCallback(async () => {
    try {
      const response = await apiClient.get('/security/panel-settings', { timeout: 12000 });
      setInfo(response.data.data);
    } catch (error) {
      setPanelError(messageFrom(error, t('panelSettings.loadFailed')));
    }
  }, [t]);

  const pollChange = useCallback(async envelope => {
    setApplying(true);
    const deadline = Date.now() + 45000;
    while (Date.now() < deadline) {
      try {
        const response = await apiClient.get(`/security/panel-settings/jobs/${envelope.change_id}`, {
          headers: { 'X-PVNetwork-Change-Token': envelope.status_token },
          skipAuth: true,
          skipUnauthorizedReload: true,
          timeout: 4000,
        });
        const state = response.data.data || {};
        setProgress(state.status || 'verifying');
        if (state.status === 'complete') {
          promoteReplacementToken();
          sessionStorage.removeItem('pvnPanelSettingsChange');
          setApplying(false);
          setPanelMessage(t('panelSettings.complete'));
          if (envelope.requires_login) {
            localStorage.removeItem('pvnBrowserExpiry');
            localStorage.removeItem('userRole');
            window.location.replace(`/${encodeURIComponent(envelope.target_path)}/login`);
          } else if (envelope.target_path && envelope.target_path !== envelope.previous_path) {
            window.location.assign(`/${envelope.target_path}/security`);
          } else {
            await loadPanel();
          }
          return;
        }
        if (state.status === 'rolled_back') {
          discardReplacementToken();
          sessionStorage.removeItem('pvnPanelSettingsChange');
          setApplying(false);
          setPanelError(state.failure_reason || t('panelSettings.rollback'));
          return;
        }
      } catch {
        // The canonical panel may be briefly unavailable during its controlled restart.
      }
      await sleep(750);
    }
    setApplying(false);
    setPanelError(t('panelSettings.pollTimeout'));
  }, [discardReplacementToken, loadPanel, promoteReplacementToken, t]);

  useEffect(() => { loadPanel(); }, [loadPanel]);
  useEffect(() => {
    const envelope = readChangeEnvelope();
    if (envelope) pollChange(envelope);
  }, [pollChange]);

  const openConfirmation = () => {
    setPanelError(''); setPanelMessage('');
    if (!form.currentPassword) return setPanelError(t('panelSettings.currentRequired'));
    if (form.newPassword && form.newPassword !== form.confirmPassword) return setPanelError(t('panelSettings.passwordMismatch'));
    if (!form.newUsername.trim() && !form.newPassword && !form.newPath.trim() && !form.newPort) return setPanelError(t('panelSettings.noChanges'));
    if (form.newPort && (!Number.isInteger(Number(form.newPort)) || Number(form.newPort) < 1024 || Number(form.newPort) > 65535 || Number(form.newPort) === 19002)) return setPanelError(t('panelSettings.portHelp'));
    setConfirming(true);
  };

  const applyChanges = async () => {
    setConfirming(false); setApplying(true); setProgress('validating'); setPanelError('');
    try {
      const payload = { current_password: form.currentPassword };
      if (form.newUsername.trim()) payload.new_username = form.newUsername.trim();
      if (form.newPassword) payload.new_password = form.newPassword;
      if (form.newPath.trim()) payload.new_path = form.newPath.trim();
      if (form.newPort) payload.new_port = Number(form.newPort);
      const response = await apiClient.post('/security/panel-settings/apply', payload, { timeout: 15000 });
      const data = response.data.data;
      stageReplacementToken(data.pending_access_token || null);
      const envelope = {
        change_id: data.change_id,
        requires_login: Boolean(data.requires_login),
        status_token: data.status_token,
        target_path: data.target_path,
        previous_path: info?.panel_path || '',
        started_at: Date.now(),
        expires_at: Date.now() + 5 * 60 * 1000,
      };
      sessionStorage.setItem('pvnPanelSettingsChange', JSON.stringify(envelope));
      setForm(current => ({ ...current, currentPassword: '', newPassword: '', confirmPassword: '' }));
      await pollChange(envelope);
    } catch (error) {
      discardReplacementToken();
      sessionStorage.removeItem('pvnPanelSettingsChange');
      setApplying(false);
      setPanelError(messageFrom(error, t('feature.loadFailed')));
    }
  };

  return <section className="monitor-form" aria-labelledby="panel-runtime-title">
    <h3 id="panel-runtime-title">{t('panelSettings.title')}</h3>
    {panelError && <div className="error-message" role="alert">{panelError}</div>}
    {panelMessage && <div className="success-message" role="status">{panelMessage}</div>}
    {progress && <p role="status">{t('panelSettings.progress')}: <strong>{progress}</strong></p>}
    {!info ? <p>{t('feature.loading')}</p> : <>
      <p>{t('panelSettings.currentUsername')}: <span className="ltr-number">{info.username}</span></p>
      <p>{t('panelSettings.currentPath')}: <span className="ltr-number">/{info.panel_path}</span></p>
      <p>{t('panelSettings.currentPort')}: <span className="ltr-number">{info.panel_port}</span></p>
      <div className="monitor-grid">
        <label htmlFor="pvn-new-username">{t('panelSettings.newUsername')}<input id="pvn-new-username" value={form.newUsername} onChange={e => setForm({...form, newUsername:e.target.value})}/></label>
        <label htmlFor="pvn-new-path">{t('panelSettings.panelPath')}<input id="pvn-new-path" value={form.newPath} onChange={e => setForm({...form, newPath:e.target.value})}/></label>
        <label htmlFor="pvn-new-port">{t('panelSettings.newPort')}<input id="pvn-new-port" type="number" min="1024" max="65535" value={form.newPort} onChange={e => setForm({...form, newPort:e.target.value})} aria-describedby="pvn-port-help"/><small id="pvn-port-help">{t('panelSettings.portHelp')}</small></label>
        <label htmlFor="pvn-new-password">{t('panelSettings.newPassword')}<input id="pvn-new-password" type="password" value={form.newPassword} onChange={e => setForm({...form, newPassword:e.target.value})}/></label>
        <label htmlFor="pvn-confirm-password">{t('panelSettings.confirmPassword')}<input id="pvn-confirm-password" type="password" value={form.confirmPassword} onChange={e => setForm({...form, confirmPassword:e.target.value})}/></label>
        <label htmlFor="pvn-current-password">{t('panelSettings.currentPassword')}<input id="pvn-current-password" type="password" autoComplete="current-password" value={form.currentPassword} onChange={e => setForm({...form, currentPassword:e.target.value})}/></label>
      </div>
      <div className="monitor-actions"><button type="button" className="btn" disabled={applying} onClick={openConfirmation}>{t('panelSettings.apply')}</button></div>
    </>}
    {confirming && <SettingsConfirmation onCancel={() => setConfirming(false)}>
      <div className="modal-header"><h3 id="panel-confirm-title">{t('panelSettings.confirmTitle')}</h3></div>
      <p>{t('panelSettings.summaryUser', { old: info?.username, next: form.newUsername || info?.username })}</p>
      <p>{t('panelSettings.summaryPath', { old: info?.panel_path, next: form.newPath || info?.panel_path })}</p>
      <p>{t('panelSettings.summaryPort', { old: info?.panel_port, next: form.newPort || info?.panel_port })}</p>
      <div className="modal-footer"><button type="button" className="btn-secondary" onClick={() => setConfirming(false)}>{t('panelSettings.cancel')}</button><button type="button" className="btn" onClick={applyChanges}>{t('panelSettings.confirm')}</button></div>
    </SettingsConfirmation>}
  </section>;
}

export default function SecuritySettings() {
  const { t } = useTranslation();
  const [data, setData] = useState(null);
  const [cidr, setCidr] = useState('');
  const [code, setCode] = useState('');
  const [setup, setSetup] = useState(null);
  const [recoveryCodes, setRecoveryCodes] = useState(null);
  const [name, setName] = useState('');
  const [sessions, setSessions] = useState(null);
  const [validDays, setValidDays] = useState(30);
  const [selectedScopes, setSelectedScopes] = useState([]);
  const [issuedKey, setIssuedKey] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const response = await apiClient.get('/security/', { timeout: 12000 });
      const next = response.data.data;
      setData(next);
      setCidr((next.allowed_cidrs || []).join('\n'));
    } catch (requestError) {
      setError(messageFrom(requestError, t('feature.loadFailed')));
    } finally {
      setLoading(false);
    }
  }, [t]);

  useEffect(() => { load(); }, [load]);

  const run = async (name, action, successMessage = '') => {
    setBusy(name);
    setError('');
    setMessage('');
    try {
      await action();
      if (successMessage) setMessage(successMessage);
      return true;
    } catch (requestError) {
      setError(messageFrom(requestError, t('feature.loadFailed')));
      return false;
    } finally {
      setBusy('');
    }
  };

  if (loading) return <div className="view"><div className="ov-page-loader">{t('feature.loading')}</div></div>;
  if (!data) return <div className="view"><div className="error-message" role="alert">{error}</div><button className="btn" onClick={load}>{t('feature.retry')}</button></div>;

  const save = () => run('save', async () => {
    await apiClient.put('/security/', {
      rate_limit_enabled: data.rate_limit_enabled,
      rate_limit_per_minute: data.rate_limit_per_minute,
      ip_allowlist_enabled: data.ip_allowlist_enabled,
      allowed_cidrs: cidr.split(/[,\n]/).map(value => value.trim()).filter(Boolean),
    }, { timeout: 12000 });
    await load();
  }, t('feature.saved'));

  const beginTotp = () => run('totp-setup', async () => {
    const response = await apiClient.post('/security/totp/setup', {}, { timeout: 12000 });
    setSetup(response.data.data);
  });

  const confirmTotp = () => run('totp-confirm', async () => {
    const response = await apiClient.post('/security/totp/confirm', { code }, { timeout: 12000 });
    // PVN-540: recovery codes are shown exactly once, right after enabling.
    if (Array.isArray(response.data?.data?.recovery_codes) && response.data.data.recovery_codes.length) {
      setRecoveryCodes(response.data.data.recovery_codes);
    }
    setSetup(null); setCode(''); await load();
  }, t('feature.saved'));

  const disableTotp = () => run('totp-disable', async () => {
    await apiClient.delete('/security/totp', { data: { code }, timeout: 12000 });
    setRecoveryCodes(null); setCode(''); await load();
  }, t('feature.saved'));

  const listSessions = async () => {
    const response = await apiClient.get('/security/sessions');
    if (!Array.isArray(response.data?.data)) throw new Error(t('feature.loadFailed'));
    setSessions(response.data.data);
  };
  const createToken = () => run('token-create', async () => {
    const response = await apiClient.post('/security/tokens', {
      name, scopes: selectedScopes, expires_at: validDays ? Math.floor(Date.now() / 1000) + validDays * 86400 : null,
    }, { timeout: 12000 });
    setIssuedKey({ id: response.data.data.id, token: response.data.data.token });
    setName(''); await load();
  });

  const revokeToken = item => {
    if (!window.confirm(t('api.confirmRevoke', { prefix: item.prefix }))) return;
    return run(`revoke-${item.id}`, async () => {
      await apiClient.delete(`/security/tokens/${item.id}`, { timeout: 12000 });
      setIssuedKey(current => current?.id === item.id ? null : current);
      await load();
    }, t('api.revokedNotice'));
  };

  return <div className="view">
    <div className="view-header"><h2>{t('ui.dbb6d4f17351')}</h2></div>
    {error && <div className="error-message" role="alert">{error}</div>}
    {message && <div className="success-message" role="status">{message}</div>}

    <PanelRuntimeCard />
    <section className="monitor-form">
      <h3>{t('session.title')}</h3>
      <p>{t('session.help')}</p>
      <button type="button" className="btn" disabled={Boolean(busy)}
        onClick={() => run('sessions', listSessions, '')}>{t('session.load')}</button>
      {sessions?.length === 0 && <p role="status">{t('session.empty')}</p>}
      {sessions?.map(item => <p key={item.ref}>
        <bdi>{item.device}</bdi> · {t('api.last')} <bdi>{new Date(item.last_used * 1000).toLocaleString()}</bdi>
        {' · '}{t('api.until')} <bdi>{new Date(item.expires * 1000).toLocaleString()}</bdi>{' '}
        {item.current ? t('session.current') : <button type="button" className="btn" disabled={Boolean(busy)}
          onClick={() => run('session-revoke', async () => {
            await apiClient.delete(`/security/sessions/${item.ref}`);
            await listSessions();
          }, t('feature.saved'))}>{t('session.revoke')}</button>}
      </p>)}
    </section>

    <section className="monitor-form">
      <label><input type="checkbox" checked={data.rate_limit_enabled} onChange={event => setData({...data, rate_limit_enabled: event.target.checked})}/>{t('ui.3ddc17b9f318')}</label>
      <input aria-label={t('a11y.rateLimit')} type="number" min="10" max="10000" value={data.rate_limit_per_minute} onChange={event => setData({...data, rate_limit_per_minute: Number(event.target.value)})}/>
      <label><input type="checkbox" checked={data.ip_allowlist_enabled} onChange={event => setData({...data, ip_allowlist_enabled: event.target.checked})}/>{t('ui.5922e4963c74')}</label>
      <textarea placeholder={t('ui.525163179b91')} value={cidr} onChange={event => setCidr(event.target.value)}/>
      <button type="button" className="btn" disabled={Boolean(busy)} onClick={save}>{busy === 'save' ? t('feature.saving') : t('ui.bc1ac6f5f5fd')}</button>
    </section>

    <section className="monitor-form">
      <h3>{t('ui.85ea9bd8fe04')} {data.totp_enabled ? t('ui.a733b809d2f1') : t('ui.09af574c7f20')}</h3>
      {!data.totp_enabled && <button type="button" className="btn" disabled={Boolean(busy)} onClick={beginTotp}>{t('ui.f0eed8dce439')}</button>}
      {setup && <><p className="ltr-number">{setup.secret}</p><input value={code} aria-label={t('ui.83e8f0bb6ae9')} placeholder={t('ui.83e8f0bb6ae9')} dir="ltr" inputMode="numeric" autoComplete="one-time-code" onChange={event => setCode(normalizeAuthCode(event.target.value))}/><button type="button" className="btn" disabled={Boolean(busy) || code.length !== 6} onClick={confirmTotp}>{t('ui.a7b4c2d4a7f8')}</button></>}
      {data.totp_enabled && <><input value={code} aria-label={t('ui.83e8f0bb6ae9')} placeholder={t('ui.83e8f0bb6ae9')} dir="ltr" inputMode="numeric" autoComplete="one-time-code" onChange={event => setCode(normalizeAuthCode(event.target.value))}/><button type="button" className="btn danger" disabled={Boolean(busy) || code.length !== 6} onClick={disableTotp}>{t('ui.e409bf474a5d')} 2FA</button></>}
      {data.totp_enabled && Number.isInteger(data.recovery_codes_remaining) && (
        <p style={{ fontSize: 12 }}>{t('recoveryCodesRemaining', 'باقی‌مانده کدهای بازیابی:')} {data.recovery_codes_remaining}</p>
      )}
      {recoveryCodes && (
        <div className="recovery-codes" style={{ border: '1px solid rgba(148,163,184,.3)', borderRadius: 10, padding: 12, marginTop: 8 }}>
          <p style={{ fontWeight: 700, color: '#ff9f1c' }}>{t('recoveryCodesTitle', 'کدهای بازیابی 2FA — فقط همین یک بار نمایش داده می‌شوند!')}</p>
          <p style={{ fontSize: 12 }}>{t('recoveryCodesHelp', 'اگر به برنامه احراز دوعاملی دسترسی نداشتی، یکی از این کدها را جای کد ۶ رقمی در صفحه ورود وارد کن. هر کد فقط یک بار قابل استفاده است.')}</p>
          <textarea readOnly aria-label={t('recoveryCodesTitle')} dir="ltr" rows="8" value={recoveryCodes.join('\n')} onClick={event => event.target.select()} />
          <button type="button" className="btn" style={{ marginTop: 8 }} onClick={() => { navigator.clipboard.writeText(recoveryCodes.join('\n')); }}>{t('recoveryCodesCopy', 'کپی همه کدها')}</button>
          <button type="button" className="btn btn-secondary" style={{ marginTop: 8 }} onClick={() => setRecoveryCodes(null)}>{t('close', 'بستن')}</button>
        </div>
      )}
    </section>

    <section className="monitor-form">
      <h3 id="api-token-heading">{t('ui.731c458c5b55')}</h3>
      <input maxLength={128} aria-label={t('ui.6e84ac10f830')} value={name} placeholder={t('ui.6e84ac10f830')} onChange={event => setName(event.target.value)}/>
      <label>{t('api.duration')}
        <select value={validDays} onChange={event => setValidDays(Number(event.target.value))}>
          {[1, 7, 30, 90, 365, 0].map(days => <option key={days} value={days}>
            {days ? t('api.days', { days }) : t('api.indefinite')}
          </option>)}
        </select>
      </label>
      <button type="button" className="btn" disabled={Boolean(busy)} onClick={() => setSelectedScopes(['users:read'])}>{t('api.onlyRead')}</button>
      {scopes.map(scope => <label key={scope}><input type="checkbox" checked={selectedScopes.includes(scope)} onChange={event => setSelectedScopes(current => event.target.checked ? [...current, scope] : current.filter(value => value !== scope))}/>{scope}</label>)}
      <button type="button" className="btn" disabled={Boolean(busy) || !name || !selectedScopes.length} onClick={createToken}>{t('ui.2d2f4541d99c')}</button>
      {issuedKey?.token && <><textarea aria-label={t('api.once')} dir="ltr" readOnly value={issuedKey.token} onFocus={event => event.target.select()}/>
        <button type="button" className="btn" onClick={() => setIssuedKey(null)}>{t('api.hide')}</button></>}
      <div className="table-container" role="region" aria-labelledby="api-token-heading" tabIndex={0}><table>
        <thead><tr>{['ui.6e84ac10f830', 'api.permissions', 'api.until', 'api.last', 'api.state'].map(key =>
          <th key={key} scope="col">{t(key)}</th>)}</tr></thead>
        <tbody>{data.tokens.map(item => {
          const left = item.expires_at ? item.expires_at * 1000 - Date.now() : Infinity;
          const state = item.revoked_at ? 'api.revoked' : left <= 0 ? 'api.expired'
            : left < 7 * 86400000 ? 'api.soon' : 'ui.a733b809d2f1';
          return <tr key={item.id}>
            <td>{item.name}<br/><bdi>{item.prefix}</bdi></td>
            <td><bdi>{(item.scopes || []).join(', ')}</bdi></td>
            <td>{item.expires_at ? new Date(item.expires_at * 1000).toLocaleString() : t('api.indefinite')}</td>
            <td>{item.last_used_at ? new Date(item.last_used_at * 1000).toLocaleString() : t('api.never')}</td>
            <td>{t(state)} <button type="button" disabled={Boolean(busy) || Boolean(item.revoked_at)}
              onClick={() => revokeToken(item)}>{t('api.revoke')} <bdi>{item.prefix}</bdi></button></td>
          </tr>;
        })}</tbody>
      </table></div>
    </section>
  </div>;
}
