import { normalizeAuthCode } from '../utils/authCode.mjs';
import { useEffect, useRef, useState } from 'react';
import panelLogo from '../../sub_clients/private-network.webp';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
const LoginPage = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [otp, setOtp] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const otpInput = useRef(null);
  const otpInvalid = error === 'loginSecondFactor';
  useEffect(() => {
    if (otpInvalid && !busy) otpInput.current?.focus();
  }, [otpInvalid, busy]);
  const {
    login
  } = useAuth();
  const navigate = useNavigate();
  const {
    t
  } = useTranslation();
  const handleSubmit = async e => {
    e.preventDefault();
    if (busy) return;
    setBusy(true);
    setError('');
    try {
      await login(username, password, normalizeAuthCode(otp));
      navigate('/');
    } catch (exception) {
      const response = exception?.response;
      if (response?.status === 429) setError('loginLimited');
      else if (response?.status !== 401) setError('loginUnavailable');
      else if (response.data?.detail === 'TOTP code required or invalid') {
        setError('loginSecondFactor');
      } else setError('loginError');
    } finally {
      setBusy(false);
    }
  };
  return <main id="login-container">
      <div className="login-box">
        <div className="pn-admin-brand">
  <img
    src={panelLogo}
    className="pn-admin-logo"
    alt="Private Network"
  />
  <div className="pn-admin-brand-copy">
    <span className="pn-admin-brand-title">PRIVATE NETWORK</span>
    <span className="pn-admin-brand-sub">PVNETWORK PANEL</span>
  </div>
</div>
        <h1 className="login-title">{t('loginTitle')}</h1>
        <form onSubmit={handleSubmit}>
          <div className="input-group">
            <label htmlFor="username">{t('username')}</label>
            <input type="text" id="username" autoComplete="username" value={username} onChange={e => setUsername(e.target.value)} required />
          </div>
          <div className="input-group">
            <label htmlFor="password">{t('password')}</label>
            <input type="password" id="password" autoComplete="current-password" value={password} onChange={e => setPassword(e.target.value)} required />
          </div>
          <div className="input-group">
            <label htmlFor="otp">{t('otpOrRecovery')}</label>
            <input type="password" dir="ltr" id="otp" ref={otpInput} value={otp}
              aria-invalid={otpInvalid || undefined} aria-describedby={otpInvalid ? 'login-error' : undefined}
              onChange={e => {
                setOtp(e.target.value);
                if (otpInvalid) setError('');
              }}
              autoComplete="one-time-code" autoCapitalize="none" spellCheck={false} />
          </div>
          <button type="submit" disabled={busy} className="btn">{busy ? t('loading') : t('loginButton')}</button>
          {error && <p className="error-message" role="alert" id="login-error">{t(error)}</p>}
        </form>
      </div>
    </main>;
};
export default LoginPage;
