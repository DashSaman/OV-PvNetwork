import { lazy, useEffect } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import LoginPage from './pages/LoginPage';
import DashboardLayout from './pages/DashboardLayout';
const DashboardHome = lazy(() => import('./pages/DashboardHome'));
const UserManagement = lazy(() => import('./pages/UserManagement'));
const NodeManagement = lazy(() => import('./pages/NodeManagement'));
const AdminManagement = lazy(() => import('./pages/AdminManagement'));
const ResellerNodes = lazy(() => import('./pages/ResellerNodes'));
const MonitoringSettings = lazy(() => import('./pages/MonitoringSettings'));
const FleetManagement = lazy(() => import('./pages/FleetManagement'));
const SecuritySettings = lazy(() => import('./pages/SecuritySettings'));
const OperationsCenter = lazy(() => import('./pages/OperationsCenter'));
const BandwidthControl = lazy(() => import('./pages/BandwidthControl'));
import favicon from '../sub_clients/private-network.webp';
function App() {
  const {
    isAuthenticated,
    userRole
  } = useAuth();
  useEffect(() => {
    const link = document.createElement('link');
    link.rel = 'icon';
    link.type = 'image/webp';
    link.href = favicon;
    document.head.appendChild(link);
    return () => {
      document.head.removeChild(link);
    };
  }, []);
  return <Routes>
      <Route path="/login" element={isAuthenticated ? <Navigate to="/" /> : <LoginPage />} />
      <Route path="/" element={isAuthenticated ? <DashboardLayout /> : <Navigate to="/login" />}>
        <Route index element={<DashboardHome />} />
        <Route path="users" element={<UserManagement />} />
        {userRole !== 'admin' && <Route path="nodes" element={<NodeManagement />} />}
        {userRole === 'admin' && <Route path="nodes" element={<ResellerNodes />} />}
        {userRole === 'main_admin' && <Route path="admins" element={<AdminManagement />} />}
        {userRole === 'main_admin' && <Route path="monitoring" element={<MonitoringSettings />} />}
        {userRole === 'main_admin' && <Route path="fleet" element={<FleetManagement />} />}
        {userRole === 'main_admin' && <Route path="security" element={<SecuritySettings />} />}
        {userRole === 'main_admin' && <Route path="operations" element={<OperationsCenter />} />}
        {userRole === 'main_admin' && <Route path="bandwidth" element={<BandwidthControl />} />}
      </Route>
      <Route path="*" element={<Navigate to={isAuthenticated ? "/" : "/login"} />} />
    </Routes>;
}
export default App;
