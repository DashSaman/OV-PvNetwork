import { normalizeAuthCode } from '../utils/authCode.mjs';
import { useState } from 'react';
import { FiUser, FiLock, FiShield, FiArrowRight } from 'react-icons/fi';
import shield from '../assets/shield.svg';
import Brand from '../components/Brand';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import ShieldScene from '../components/ShieldScene';
const LoginPage = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [otp, setOtp] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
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
      if (response?.status === 429) setError(t('loginLimited'));
      else if (response?.status !== 401) setError(t('loginUnavailable'));
      else if (response.data?.detail === 'TOTP code required or invalid') {
        setError(t('loginSecondFactor'));
        document.getElementById('otp')?.focus();
      } else setError(t('loginError'));
    } finally {
      setBusy(false);
    }
  };
  return <main id="login-container">
      <div className="pv-login-frame">
      <div className="login-box">
        <Brand />
        <h1 className="login-title">{t('loginTitle')}</h1>
        <form onSubmit={handleSubmit}>
          <div className="input-group">
            <label htmlFor="username">{t('username')}</label>
            <div className="pv-login-input">
              <FiUser aria-hidden="true" />
              <input type="text" id="username" name="username" spellCheck={false} autoCapitalize="none" dir="auto" autoComplete="username" value={username} onChange={e => setUsername(e.target.value)} required />
            </div>
          </div>
          <div className="input-group">
            <label htmlFor="password">{t('password')}</label>
            <div className="pv-login-input">
              <FiLock aria-hidden="true" />
              <input type="password" id="password" name="password" autoComplete="current-password" value={password} onChange={e => setPassword(e.target.value)} required />
            </div>
          </div>
          <div className="input-group">
            <label htmlFor="otp">{t('otpOrRecovery')}</label>
            <div className="pv-login-input">
              <FiShield aria-hidden="true" />
              <input type="password" dir="ltr" id="otp" name="otp" value={otp} onChange={e => setOtp(e.target.value)}
              autoComplete="one-time-code" autoCapitalize="none" spellCheck={false} />
            </div>
          </div>
          <button type="submit" disabled={busy} className="btn">{busy ? t('loading') : t('loginButton')} <FiArrowRight aria-hidden="true" /></button>
          {error && <p className="error-message" role="alert">{error}</p>}
        </form>
      </div>
      <div className="pv-shield" aria-hidden="true">
        <div className="pv-orbits" />
        <img src={shield} alt="" width="480" height="480" className="pv-shield-still" />
        <ShieldScene />
      </div>
      </div>
    </main>;
};
export default LoginPage;
