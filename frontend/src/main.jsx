import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
// Preserve the component → global accessibility and theme cascade on lazy routes.
import './components/InlineUserQuickEdit.css'
import './components/UserTable.css'
import './components/DomainHistoryModal.css'
import './components/RenameUserModal.css'
import './components/OpenVpnTunnelControls.css'
import './index.css'
import './ux-hardening.css'
import './page-hardening.css'
// PVN-1015: Vengeance-style professional skin; token-level, remove to roll back.
import './vengeance-skin.css'
import './manual-accessibility.css'
import './light-theme.css'
import '@fontsource-variable/manrope'
import '@fontsource-variable/vazirmatn'
import './pvnetwork.css'
import { BrowserRouter } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext.jsx';
import { languageReady } from './i18n';

// PVNETWORK_THEME_BOOT_V2
try {
  const saved =
    window.localStorage.getItem(
      'ov-dashboard-theme'
    );

  const theme =
    saved === 'light'
      ? 'light'
      : 'dark';

  document.documentElement.setAttribute(
    'data-ov-theme',
    theme
  );

  document.body.setAttribute(
    'data-ov-theme',
    theme
  );
} catch {
  document.documentElement.setAttribute(
    'data-ov-theme',
    'dark'
  );
}

const base = import.meta.env.VITE_URLPATH || '';

languageReady.then(() => ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <BrowserRouter basename={`/${base}`}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </BrowserRouter>
  </React.StrictMode>,
));
