import { Component, Suspense, useState } from 'react';
import { changePanelLanguage } from '../i18n';
import { Outlet, useLocation } from 'react-router-dom';
import panelLogo from '../../sub_clients/private-network.webp';
import Sidebar from '../components/Sidebar';
import MobileNav from '../components/MobileNav';
import { useAuth } from '../context/AuthContext';
import { useTranslation } from 'react-i18next';
import { FiLogOut, FiRefreshCw, FiSend, FiGlobe } from 'react-icons/fi';
const languages = [['ar', '🇸🇦'], ['en', '🇬🇧'], ['fa', '🇮🇷'], ['zh_TW', '🇹🇼'], ['zh_CN', '🇨🇳'], ['ja', '🇯🇵'], ['ru', '🇷🇺'], ['vi', '🇻🇳'], ['es', '🇪🇸'], ['id', '🇮🇩'], ['uk', '🇺🇦'], ['tr', '🇹🇷'], ['pt_BR', '🇧🇷']];
class RouteBoundary extends Component {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() {
    return this.state.failed ? this.props.fallback : this.props.children;
  }
}

const DashboardLayout = () => {
  const [languageFailed, setLanguageFailed] = useState(false);
  const selectLanguage = async event => {
    setLanguageFailed(false);
    try {
      await changePanelLanguage(event.target.value);
    } catch {
      setLanguageFailed(true);
    }
  };
  const { pathname } = useLocation();
  const {
    logout
  } = useAuth();
  const {
    t,
    i18n
  } = useTranslation();
  return <div id="main-container">
      <a className="skip-to-content" href="#main-content">{t('a11y.skipToContent')}</a>
      <Sidebar />

      <div className="content-wrapper">
        <header className="main-header">
          <div className="header-logo-container">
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
          </div>

          <div className="header-actions">
            <a href="https://t.me/pvnetwork_bot" target="_blank" rel="noopener noreferrer" className="action-btn" aria-label={t("ui.edbea9ff1a78")}>
              <FiSend size={18} />
            </a>

            <label className="language-picker" title={t('selectLanguage')}>
              <FiGlobe size={18} />
              <select value={i18n.language} onChange={selectLanguage} aria-label={t('selectLanguage')}>
                {languages.map(([code, flag]) => <option key={code} value={code}>
                    {flag} {t(`language.${code}`)}
                  </option>)}
              </select>
            </label>

            <button onClick={() => window.location.reload()} className="action-btn" aria-label={t('refreshPanel')} title={t('refreshPanel')}>
              <FiRefreshCw size={18} />
            </button>

            <button onClick={logout} className="btn btn-danger logout-button" aria-label={t('logout')} title={t('logout')}>
              <FiLogOut />
              <span className="logout-text">
                {t('logout')}
              </span>
            </button>
          </div>
        </header>

        <main id="main-content" tabIndex={-1}>
          <h1 className="visually-hidden">{t({ '/': 'dashboard', '/users': 'userManagement', '/nodes': 'nodeManagement', '/admins': 'adminManagement', '/operations': 'ui.b1cb39bcd857', '/security': 'ui.dbb6d4f17351', '/fleet': 'feature.fleetTitle', '/monitoring': 'feature.monitoringTitle', '/bandwidth': 'bandwidth.title' }[pathname] || 'dashboard')}</h1>
          {languageFailed && <p role="alert">{t('feature.loadFailed')}</p>}
          <RouteBoundary key={pathname} fallback={<div className="view" role="alert">
            <p>{t('feature.loadFailed')}</p>
            <button type="button" className="btn" onClick={() => window.location.reload()}>{t('refreshPanel')}</button>
          </div>}>
            <Suspense fallback={<div role="status" className="ov-page-loader">{t('loading')}</div>}>
              <Outlet />
            </Suspense>
          </RouteBoundary>
        </main>
      </div>

      <MobileNav />
    </div>;
};
export default DashboardLayout;
