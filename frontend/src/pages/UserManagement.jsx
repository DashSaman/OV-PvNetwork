import { mergePresence, startVisiblePolling } from '../utils/visiblePolling.mjs';
import { nodeRequestError } from '../utils/nodeRequestError.mjs';
import { useState, useEffect, useMemo, useRef } from 'react';
import apiClient from '../services/api';
import UserTable from '../components/UserTable';
import AddUserModal from '../components/AddUserModal';
import EditUserModal from '../components/EditUserModal';
import RenewUserModal from '../components/RenewUserModal';
import AnyConnectUserModal from '../components/AnyConnectUserModal';
import RouterOpenVpnUserModal from '../components/RouterOpenVpnUserModal';
import SelectNodeForDownloadModal from '../components/SelectNodeForDownloadModal';
import DomainHistoryModal from '../components/DomainHistoryModal';
import RenameUserModal from '../components/RenameUserModal';
import UserStatCard from '../components/UserStatCard';
import Pagination from '../components/Pagination';
import { FiSearch } from 'react-icons/fi';
import { BsPersonFill, BsPersonCheckFill, BsPersonXFill } from 'react-icons/bs';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
const ITEMS_PER_PAGE = 10;
const byName = new Intl.Collator(undefined, { numeric: true, sensitivity: 'base' });
const UserManagement = () => {
  const [users, setUsers] = useState([]);
  const [presenceOnline, setPresenceOnline] = useState(null);
  const [presenceRates, setPresenceRates] = useState({});
  const [nodes, setNodes] = useState([]);
  const [subscriptionSettings, setSubscriptionSettings] = useState(null);
  const [anyConnectSettings, setAnyConnectSettings] = useState({
    default_enabled: false
  });
  const [anyConnectBusy, setAnyConnectBusy] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [hasLoadedUsers, setHasLoadedUsers] = useState(false);
  const [error, setError] = useState('');

  const errorText = exception => nodeRequestError(exception, {}, t('feature.loadFailed'));
  const [listError, setListError] = useState('');
  const listRequest = useRef(null);
  const latestPresence = useRef(null);
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isRenewModalOpen, setIsRenewModalOpen] = useState(false);
  const [isDownloadModalOpen, setIsDownloadModalOpen] = useState(false);
  const [isDomainHistoryOpen, setIsDomainHistoryOpen] = useState(false);
  const [isAnyConnectModalOpen, setIsAnyConnectModalOpen] = useState(false);
  const [isRouterOpenVpnModalOpen, setIsRouterOpenVpnModalOpen] = useState(false);
  const [isRenameModalOpen, setIsRenameModalOpen] = useState(false);
  const [busyRenameJobs, setBusyRenameJobs] = useState({});
  const [routerHealthyNodeIds, setRouterHealthyNodeIds] = useState([]);
  const [selectedUser, setSelectedUser] = useState(null);
  const {
    t
  } = useTranslation();
  const {
    userRole
  } = useAuth();
  const [reseller, setReseller] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const [remotePage, setRemotePage] = useState(null);
  const [query, setQuery] = useState('');
  useEffect(() => {
    const timer = window.setTimeout(() => setQuery(searchTerm), 250);
    return () => window.clearTimeout(timer);
  }, [searchTerm]);

  // PVNETWORK_USER_SORTING_V2
  const [sortMode, setSortMode] = useState(() =>
    localStorage.getItem('ov-users-sort-mode') || 'newest'
  );
  const listParams = useRef({});
  const legacyList = useRef(false);
  const refreshResellerProfile = async () => {
    if (userRole !== 'admin') return;
    try {
      const response = await apiClient.get('/admin/me');
      setReseller(response.data.data || null);
    } catch {
      setReseller(null);
    }
  };
  const fetchUsers = async (showLoading = true, periodic = false) => {
    if (periodic && listRequest.current) return;
    listRequest.current?.abort();
    const request = new AbortController();
    listRequest.current = request;
    if (showLoading) setIsLoading(true);
    const previousPresence = latestPresence.current;
    try {
      const response = await apiClient.get('/users/', { signal: request.signal, params: listParams.current });
      if (request.signal.aborted) return;
      const payload = response.data.data;
      const received = Array.isArray(payload) ? payload : payload?.items;
      if (!response.data.success || !Array.isArray(received)) {
        throw new Error(t('feature.loadFailed'));
      }
      legacyList.current = Array.isArray(payload);
      setRemotePage(Array.isArray(payload) ? null : { page: payload.page, matches: payload.matches, stats: payload.stats });
      if (payload?.page && payload.page !== listParams.current.page) setCurrentPage(payload.page);
      setUsers(previousPresence !== latestPresence.current
        ? mergePresence(received, latestPresence.current) : received);
      setHasLoadedUsers(true);
      setListError('');
    } catch (exception) {
      if (!request.signal.aborted) setListError(errorText(exception));
    } finally {
      if (listRequest.current === request) {
        listRequest.current = null;
        setIsLoading(false);
      }
    }
  };
  const fetchPresence = async signal => {
    try {
      const response = await apiClient.get('/users/presence', { signal });
      if (signal.aborted || !response.data?.success) return;
      const payload = response.data.data || {};
      const counts = payload.counts_by_uuid;
      if (!counts || typeof counts !== 'object' || Array.isArray(counts)) return;
      latestPresence.current = counts;
      setPresenceOnline(Number(payload.online_users || 0));
      setPresenceRates(payload.rates_bps_by_uuid || {});
      setUsers(previous => mergePresence(previous, counts));
    } catch {
      // Keep the last good presence snapshot on transient polling failures.
    }
  };
  const fetchNodes = async () => {
    try {
      const response = await apiClient.get('/nodes/');
      if (!response.data?.success || !Array.isArray(response.data?.data)) {
        throw new Error(response.data?.msg || 'Unable to load nodes.');
      }
      setNodes(response.data.data);
    } catch (exception) {
      setError(errorText(exception));
      setNodes([]);
    }
  };

  useEffect(() => {
    let cancelled = false;
    const loadRouterHealth = async () => {
      if (!nodes.length) {
        if (!cancelled) setRouterHealthyNodeIds([]);
        return;
      }
      const results = await Promise.all(nodes.map(async node => {
        try {
          const response = await apiClient.get(`/router-openvpn/nodes/${node.id}`);
          const data = response.data?.data || {};
          return data.enabled && data.healthy ? Number(node.id) : null;
        } catch {
          return null;
        }
      }));
      if (!cancelled) setRouterHealthyNodeIds(results.filter(value => value !== null));
    };
    loadRouterHealth();
    return () => { cancelled = true; };
  }, [nodes]);

  const fetchSubscriptionSettings = async () => {
    try {
      const response = await apiClient.get('/server/settings/');
      if (response.data.success && response.data.data) {
        setSubscriptionSettings(response.data.data);
      }
    } catch (exception) {
      setError(errorText(exception));
    }
  };
  const fetchAnyConnectSettings = async () => {
    try {
      const response = await apiClient.get('/anyconnect/settings');
      if (response.data?.success && response.data?.data) {
        setAnyConnectSettings(response.data.data);
      }
    } catch (exception) {
      setError(errorText(exception));
    }
  };
  const fetchActiveRenameJobs = async () => {
    try {
      const response = await apiClient.get('/users/rename/active');
      const jobs = response.data?.success && Array.isArray(response.data?.data)
        ? response.data.data
        : [];
      setBusyRenameJobs(Object.fromEntries(jobs.map(job => [job.user_uuid, job])));
    } catch {
      // Rename jobs continue durably on the server; keep the last good busy map.
    }
  };

  useEffect(() => {
    fetchNodes();
    fetchSubscriptionSettings();
    fetchAnyConnectSettings();
    refreshResellerProfile();
    fetchActiveRenameJobs();

    const stopPresence = startVisiblePolling(fetchPresence, 1000);
    return () => {
      stopPresence();
    };
    // Polling callbacks intentionally use the mount-time function set; state updates are functional/server-derived.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => {
    listParams.current = { page: currentPage, page_size: ITEMS_PER_PAGE, search: query, sort: sortMode };
    let localChange = legacyList.current;
    const stopUsers = startVisiblePolling(() => {
      if (localChange) {
        localChange = false;
        return undefined;
      }
      return fetchUsers(false, true);
    }, 30000);
    return () => {
      stopUsers();
      listRequest.current?.abort();
      listRequest.current = null;
    };
    // fetchUsers uses the latest request parameters, including after a write.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentPage, query, sortMode]);
  const userStats = useMemo(() => {
    const activeUsersCount = users.filter(user => user.is_active).length;
    const inactiveUsersCount = users.length - activeUsersCount;
    const rowOnlineUsersCount = users.filter(user => user.is_online).length;
    const onlineUsersCount = Number.isFinite(presenceOnline) ? presenceOnline : rowOnlineUsersCount;
    if (remotePage) return { ...remotePage.stats, online: onlineUsersCount };
    return {
      total: users.length,
      online: onlineUsersCount,
      active: activeUsersCount,
      inactive: inactiveUsersCount
    };
  }, [users, presenceOnline, remotePage]);

  // Filter, sort and then paginate users.
  const filteredUsers = useMemo(() => {
    if (remotePage) return users;
    const needle = searchTerm.toLowerCase();
    const filtered = users.filter(user =>
      String(user.name || '')
        .toLowerCase()
        .includes(needle)
    );

    const creationId = user => {
      const value = Number(user.id);
      return Number.isFinite(value) ? value : 0;
    };

    const onlineCount = user => {
      const value = Number(user.online_count);
      return Number.isFinite(value) ? value : 0;
    };

    const usedTraffic = user => {
      const value = Number(user.used);
      return Number.isFinite(value) ? value : 0;
    };

    const remainingTraffic = user => {
      const total = Number(user.total || 0);
      const used = Number(user.used || 0);

      if (total === 0) {
        return Number.POSITIVE_INFINITY;
      }

      return Math.max(total - used, 0);
    };

    const expiryValue = user => {
      const value = Date.parse(
        `${user.expiry_date || ''}T00:00:00Z`
      );

      return Number.isFinite(value) ? value : 0;
    };

    const compareNames = (left, right) => byName.compare(left.name || '', right.name || '');

    const newestFallback = (left, right) =>
      creationId(right) - creationId(left) ||
      compareNames(left, right);

    return filtered.sort((left, right) => {
      switch (sortMode) {
        case 'oldest':
          return (
            creationId(left) - creationId(right) ||
            compareNames(left, right)
          );

        case 'online_first':
          return (
            Number(Boolean(right.is_online)) -
              Number(Boolean(left.is_online)) ||
            onlineCount(right) -
              onlineCount(left) ||
            newestFallback(left, right)
          );

        case 'name_asc':
          return (
            compareNames(left, right) ||
            newestFallback(left, right)
          );

        case 'name_desc':
          return (
            compareNames(right, left) ||
            newestFallback(left, right)
          );

        case 'traffic_desc':
          return (
            usedTraffic(right) -
              usedTraffic(left) ||
            newestFallback(left, right)
          );

        case 'remaining_desc': {
          const leftRemaining =
            remainingTraffic(left);

          const rightRemaining =
            remainingTraffic(right);

          if (
            leftRemaining ===
            rightRemaining
          ) {
            return newestFallback(
              left,
              right
            );
          }

          if (
            rightRemaining ===
            Number.POSITIVE_INFINITY
          ) {
            return 1;
          }

          if (
            leftRemaining ===
            Number.POSITIVE_INFINITY
          ) {
            return -1;
          }

          return (
            rightRemaining -
            leftRemaining
          );
        }

        case 'expiry_soon':
          return (
            expiryValue(left) -
              expiryValue(right) ||
            newestFallback(left, right)
          );

        case 'expiry_late':
          return (
            expiryValue(right) -
              expiryValue(left) ||
            newestFallback(left, right)
          );

        case 'newest':
        default:
          return newestFallback(
            left,
            right
          );
      }
    });
  }, [users, searchTerm, sortMode, remotePage]);

  const totalPages = Math.ceil(
    (remotePage?.matches ?? filteredUsers.length) /
    ITEMS_PER_PAGE
  );

  const page = remotePage?.page ?? Math.min(currentPage, totalPages || 1);
  const paginatedUsers = useMemo(() => {
    if (remotePage) return filteredUsers;
    const startIndex =
      (page - 1) *
      ITEMS_PER_PAGE;

    return filteredUsers.slice(
      startIndex,
      startIndex + ITEMS_PER_PAGE
    );
  }, [filteredUsers, page, remotePage]);

  const handleSearchChange = event => {
    setSearchTerm(event.target.value);
    setCurrentPage(1);
  };

  const handleSortChange = event => {
    const value = event.target.value;

    setSortMode(value);

    localStorage.setItem(
      'ov-users-sort-mode',
      value
    );

    setCurrentPage(1);
  };
  const handleDelete = async (uuid, name) => {
    // PVNETWORK_USERNAME_REUSE_V7
    if (!window.confirm(`Are you sure you want to delete user ${name}?`)) return;
    try {
      const response = await apiClient.delete(`/users/${uuid}`);
      if (!response.data?.success) {
        throw new Error(response.data?.msg || 'Unable to delete user.');
      }
      alert(response.data.msg || `User ${name} deleted successfully.`);
      fetchUsers();
      refreshResellerProfile();
    } catch (exception) {
      alert(errorText(exception));
    }
  };
  const handleToggleStatus = async user => {
    const newStatus = !user.is_active;
    const statusLabel = newStatus ? 'activate' : 'deactivate';
    if (!window.confirm(`Are you sure you want to ${statusLabel} user ${user.name}?`)) return;
    try {
      const response = await apiClient.put(`/users/${user.uuid}/status`, {
        name: user.name,
        status: !user.is_active,
        expiry_date: null
      });
      if (response.data.success) {
        alert(`User ${statusLabel}d successfully.`);
        fetchUsers();
      } else {
        alert(`Failed to ${statusLabel} user.`);
      }
    } catch {
      alert(`Error ${statusLabel}ing user.`);
    }
  };
  const handleResetUsage = async user => {
    if (!window.confirm(`Are you sure you want to reset usage for user ${user.name}?`)) return;
    try {
      const response = await apiClient.post(`/users/${user.uuid}/reset`);
      if (response.data.success) {
        alert(`Usage for ${user.name} has been reset.`);
        fetchUsers();
      } else {
        alert(`Failed to reset usage for ${user.name}.`);
      }
    } catch {
      alert(t("ui.82be20060add"));
    }
  };
  const handleOpenDownloadModal = user => {
    setSelectedUser(user);
    setIsDownloadModalOpen(true);
  };
  const handleOpenDomainHistory = user => {
    setSelectedUser(user);
    setIsDomainHistoryOpen(true);
  };

  const handleToggleAnyConnect = async user => {
    const enabled = !user.anyconnect_enabled;
    setAnyConnectBusy(user.uuid);
    setError('');
    try {
      const response = await apiClient.put(
        `/anyconnect/users/${user.uuid}/status`,
        { enabled }
      );
      const data = response.data?.data || {};
      setUsers(previous => previous.map(item =>
        item.uuid === user.uuid
          ? {
              ...item,
              anyconnect_configured: Boolean(data.configured),
              anyconnect_enabled: enabled,
              anyconnect_password_available: Boolean(data.password_available)
            }
          : item
      ));
      if (data.password_generated) {
        window.alert(
          t('anyConnectEnabledGenerated', 'AnyConnect was enabled for {{name}}. The generated password is available in the subscription page and AnyConnect management.', { name: user.name })
        );
      }
    } catch (exception) {
      setError(errorText(exception));
      await fetchUsers();
    } finally {
      setAnyConnectBusy('');
    }
  };

  const handleAnyConnectDefaultChange = async event => {
    const defaultEnabled = Boolean(event.target.checked);
    setAnyConnectSettings(previous => ({
      ...previous,
      default_enabled: defaultEnabled
    }));
    try {
      const response = await apiClient.put('/anyconnect/settings', {
        default_enabled: defaultEnabled
      });
      setAnyConnectSettings(response.data?.data || {
        default_enabled: defaultEnabled
      });
    } catch (exception) {
      setAnyConnectSettings(previous => ({
        ...previous,
        default_enabled: !defaultEnabled
      }));
      setError(errorText(exception));
    }
  };

  const handleOpenAnyConnect = user => {
    setSelectedUser(user);
    setIsAnyConnectModalOpen(true);
  };
  const handleOpenRouterOpenVpn = user => {
    setSelectedUser(user);
    setIsRouterOpenVpnModalOpen(true);
  };
  const handleOpenRename = user => {
    setSelectedUser(user);
    setIsRenameModalOpen(true);
  };
  const handleRenameQueued = job => {
    if (!job?.user_uuid) return;
    setBusyRenameJobs(previous => ({ ...previous, [job.user_uuid]: job }));
  };
  const handleRenameCompleted = async job => {
    if (job?.user_uuid) {
      setBusyRenameJobs(previous => {
        const next = { ...previous };
        delete next[job.user_uuid];
        return next;
      });
    }
    await fetchUsers(false);
  };
  const handleUserAdded = () => {
    setIsAddModalOpen(false);
    fetchUsers();
    refreshResellerProfile();
  };
  const handleEdit = user => {
    setSelectedUser(user);
    setIsEditModalOpen(true);
  };
  const handleRenew = user => {
    setSelectedUser(user);
    setIsRenewModalOpen(true);
  };
  const handleUserRenewed = () => {
    setIsRenewModalOpen(false);
    setSelectedUser(null);
    fetchUsers();
    refreshResellerProfile();
  };
  const handleUserUpdated = () => {
    setIsEditModalOpen(false);
    setSelectedUser(null);
    fetchUsers();
    refreshResellerProfile();
  };

  const handleQuickSave = async (user, draft) => {
    const GB = 1024 * 1024 * 1024;
    const total = Math.round(Number(draft.totalTrafficGb) * GB);
    const desiredNodeIds = [...draft.nodeIds].map(Number).sort((a, b) => a - b);
    const currentNodeIds = [...(user.node_ids || [])].map(Number).sort((a, b) => a - b);
    const assignmentsChanged =
      desiredNodeIds.length !== currentNodeIds.length ||
      desiredNodeIds.some((value, index) => value !== currentNodeIds[index]);

    try {
      // Reset first. For unlimited users this starts the existing fresh 30-day
      // cycle; the normal update below preserves that new unlimited expiry.
      if (draft.resetUsage) {
        const resetResponse = await apiClient.post(`/users/${user.uuid}/reset`);
        if (!resetResponse.data?.success) {
          throw new Error(resetResponse.data?.msg || 'Usage reset failed.');
        }
      }

      const updateResponse = await apiClient.put(`/users/${user.uuid}/`, {
        name: user.name,
        expiry_date: draft.expiryDate || user.expiry_date,
        total,
        device_limit: Number(draft.deviceLimit),
        status: Boolean(draft.isActive)
      });
      if (!updateResponse.data?.success) {
        throw new Error(updateResponse.data?.msg || 'User update failed.');
      }

      // Explicit deactivation comes after the edit because the normal update
      // recalculates active state from expiry/quota. Activation is left to that
      // server-side validity rule so expired/exhausted users are not forced on.
      if (!draft.isActive) {
        const statusResponse = await apiClient.put(`/users/${user.uuid}/status`, {
          name: user.name,
          status: false,
          expiry_date: null
        });
        if (!statusResponse.data?.success) {
          throw new Error(statusResponse.data?.msg || 'Unable to deactivate user.');
        }
      }

      let assignmentData = null;
      if (assignmentsChanged) {
        const assignmentResponse = await apiClient.put(`/users/${user.uuid}/nodes`, {
          node_ids: desiredNodeIds
        });
        if (!assignmentResponse.data?.success) {
          throw new Error(assignmentResponse.data?.msg || 'Node assignment failed.');
        }
        assignmentData = assignmentResponse.data?.data || null;
      }

      await fetchUsers();
      await refreshResellerProfile();
      if (assignmentData?.pending_node_ids?.length) {
        window.alert(
          t('quickEditSavedPendingNodes', 'Changes saved. Some newly assigned nodes are pending reconciliation.')
        );
      }
      return assignmentData;
    } catch (exception) {
      const message = errorText(exception);
      setError(message);
      await fetchUsers();
      throw new Error(message);
    }
  };

  // Generate subscription link for each user
  const getSubscriptionLink = user => {
    if (!subscriptionSettings || !user || !user.uuid) return '';
    let prefix = subscriptionSettings.subscription_url_prefix;
    let path = subscriptionSettings.subscription_path || '';
    if (!prefix.endsWith('/')) prefix += '/';
    if (path.startsWith('/')) path = path.slice(1);
    if (path && !path.endsWith('/')) path += '/';
    return `${prefix}${path}${user.uuid}`;
  };
  return <div id="users-view" className="view">
      <div className="view-header">
        <h2>{t('userManagement')}</h2>
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '14px',
          flexWrap: 'wrap'
        }}>
          {userRole === 'main_admin' && <label style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '8px',
            cursor: 'pointer',
            fontSize: '13px'
          }}>
            <input
              type="checkbox"
              checked={Boolean(anyConnectSettings.default_enabled)}
              onChange={handleAnyConnectDefaultChange}
            />
            <span>{t('anyConnectDefaultNewUsers', 'AnyConnect default for new users')}</span>
          </label>}
          <button onClick={() => setIsAddModalOpen(true)} className="btn">{t('addNewUser')}</button>
        </div>
      </div>

      {listError && <div className="monitor-form">
        <p className="error-message" role="alert">{hasLoadedUsers ? t('usersStale') : listError}</p>
        <button className="btn" disabled={isLoading} onClick={() => fetchUsers()}>{t('retry')}</button>
      </div>}
      {error && <div className="monitor-form">
        <p className="error-message" role="alert">{error}</p>
        <button className="btn" disabled={isLoading} onClick={() => {
          setError('');
          fetchUsers();
          fetchNodes();
          fetchSubscriptionSettings();
          fetchAnyConnectSettings();
        }}>
          {t('retry', 'Retry')}
        </button>
      </div>}

      {!hasLoadedUsers && isLoading && <div className="ov-page-loader" role="status">{t('loading')}</div>}
      {hasLoadedUsers && <>
      <div className="stats-grid" style={{
      marginBottom: '30px',
      display: 'flex',
      gap: '18px',
      flexWrap: 'wrap'
    }}>
        {reseller && <UserStatCard icon={<BsPersonFill style={{
        fontSize: 28
      }} />} label={t('reseller.remainingCredit')} value={`${(Number(reseller.quota_remaining) / 1024 / 1024 / 1024).toFixed(2)} GB`} color="#f59e0b" className="card-dark" />}
        {reseller && <UserStatCard icon={<BsPersonFill style={{
        fontSize: 28
      }} />} label={t('resellerUnlimitedRemaining', 'اکانت نامحدود باقی‌مانده')} value={Number(reseller.unlimited_quota_remaining || 0)} color="#a78bfa" className="card-dark" />}
        <UserStatCard icon={<BsPersonFill style={{
        fontSize: 28
      }} />} label={t('totalUsers')} value={userStats.total} color="#90caf9" className="card-dark" />
        <UserStatCard icon={<BsPersonCheckFill style={{
        fontSize: 28
      }} />} label={t('onlineUsers', 'Online Users')} value={userStats.online} color="#00e5ff" className="card-dark" />
        <UserStatCard icon={<BsPersonCheckFill style={{
        fontSize: 28
      }} />} label={t('activeUsers')} value={userStats.active} color="#43a047" className="card-dark" />
        <UserStatCard icon={<BsPersonXFill style={{
        fontSize: 28
      }} />} label={t('inactiveUsers')} value={userStats.inactive} color="#e53935" className="card-dark" />
      </div>

      <div className="search-pagination-controls">
        <div className="search-container">
          <FiSearch className="search-icon" />
          <input type="text" maxLength={128} aria-label={t("ui.5fffed8775b0")} placeholder={t("ui.5fffed8775b0")} value={searchTerm} onChange={handleSearchChange} className="search-input" />
        </div>

        <div style={{
          minWidth: '230px',
          flex: '0 1 260px'
        }}>
          {/* PVNETWORK_USER_SORT_I18N_V1 */}
          <select
            value={sortMode}
            onChange={handleSortChange}
            aria-label={t('userSort.label', 'Sort users')}
            title={t('userSort.label', 'Sort users')}
            dir="rtl"
            style={{
              width: '100%',
              height: '46px',
              padding: '0 14px',
              borderRadius: '12px',
              border: '1px solid rgba(0, 229, 255, 0.60)',
              background: '#09182a',
              color: '#e7f4ff',
              outline: 'none',
              cursor: 'pointer',
              fontFamily: 'inherit',
              fontSize: '14px'
            }}
          >
            <option value="newest">{t('userSort.newest', 'Newest accounts')}</option>

            <option value="oldest">{t('userSort.oldest', 'Oldest accounts')}</option>

            <option value="online_first">{t('userSort.onlineFirst', 'Online users first')}</option>

            <option value="name_asc">{t('userSort.nameAsc', 'Username A to Z')}</option>

            <option value="name_desc">{t('userSort.nameDesc', 'Username Z to A')}</option>

            <option value="traffic_desc">{t('userSort.trafficDesc', 'Highest traffic usage')}</option>

            <option value="remaining_desc">{t('userSort.remainingDesc', 'Highest remaining traffic')}</option>

            <option value="expiry_soon">{t('userSort.expirySoon', 'Nearest expiry date')}</option>

            <option value="expiry_late">{t('userSort.expiryLate', 'Latest expiry date')}</option>
          </select>
        </div>

        <Pagination currentPage={page} totalPages={totalPages} onPageChange={setCurrentPage} />
      </div>

      <UserTable users={paginatedUsers} ratesByUuid={presenceRates} isLoading={isLoading} onDelete={handleDelete} onDownload={handleOpenDownloadModal} onAnyConnect={handleOpenAnyConnect} onRouterOpenVpn={handleOpenRouterOpenVpn} routerOpenVpnNodeIds={routerHealthyNodeIds} onToggleAnyConnect={handleToggleAnyConnect} anyConnectBusy={anyConnectBusy} onEdit={handleEdit} onRenew={handleRenew} onToggleStatus={handleToggleStatus} onResetUsage={handleResetUsage} onViewDomainHistory={handleOpenDomainHistory} canViewDomainHistory={userRole === 'main_admin'} canDeleteUnlimited={userRole === 'main_admin'} getSubscriptionLink={getSubscriptionLink} availableNodes={nodes} userRole={userRole} onQuickSave={handleQuickSave} onRename={handleOpenRename} busyUserUuids={Object.keys(busyRenameJobs)} />
      </>}
      {isAddModalOpen && <AddUserModal onClose={() => setIsAddModalOpen(false)} onUserAdded={handleUserAdded} userRole={userRole} anyConnectDefaultEnabled={Boolean(anyConnectSettings.default_enabled)} nodes={nodes} />}
      {isEditModalOpen && <EditUserModal user={selectedUser} onClose={() => setIsEditModalOpen(false)} onUserUpdated={handleUserUpdated} userRole={userRole} />}
      {isRenewModalOpen && <RenewUserModal user={selectedUser} onClose={() => setIsRenewModalOpen(false)} onRenewed={handleUserRenewed} />}
      {isDownloadModalOpen && <SelectNodeForDownloadModal user={selectedUser} onClose={() => setIsDownloadModalOpen(false)} />}
      {isAnyConnectModalOpen && selectedUser && <AnyConnectUserModal user={selectedUser} onChanged={fetchUsers} onClose={() => {
        setIsAnyConnectModalOpen(false);
        setSelectedUser(null);
      }} />}
      {isRouterOpenVpnModalOpen && selectedUser && <RouterOpenVpnUserModal user={selectedUser} nodes={nodes} healthyNodeIds={routerHealthyNodeIds} onClose={() => {
        setIsRouterOpenVpnModalOpen(false);
        setSelectedUser(null);
      }} />}
      {isRenameModalOpen && selectedUser && <RenameUserModal
        user={selectedUser}
        nodes={nodes}
        open={isRenameModalOpen}
        initialJob={busyRenameJobs[selectedUser.uuid] || null}
        onQueued={handleRenameQueued}
        onCompleted={handleRenameCompleted}
        onClose={() => {
          setIsRenameModalOpen(false);
          setSelectedUser(null);
        }}
      />}
      {isDomainHistoryOpen && selectedUser && <DomainHistoryModal user={selectedUser} onClose={() => {
      setIsDomainHistoryOpen(false);
      setSelectedUser(null);
    }} />}
    </div>;
};
export default UserManagement;
