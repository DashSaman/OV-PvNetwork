import { useTranslation } from 'react-i18next';
import { FiAlertCircle, FiCheckCircle } from 'react-icons/fi';

export default function PresenceReport({ presence, stale, partial, sessionsPartial, children }) {
  const { t } = useTranslation();
  const time = Number(presence?.sample_time);
  const total = presence?.enabled_nodes;
  const checked = presence?.checked_nodes;
  const timestamp = time > 0 && Number.isFinite(time) ? new Date(time * 1000) : null;
  const warning = Boolean(stale || partial || sessionsPartial);
  return <div className="pv-presence" data-warning={warning}>
    <div>
      {warning ? <FiAlertCircle aria-hidden="true" /> : timestamp && <FiCheckCircle aria-hidden="true" />}
      {stale && <b>{t('dashboardLastSample')}</b>}
      {partial && <b>{t('presencePartial')}</b>}
      {Number.isInteger(checked) && Number.isInteger(total) &&
        <span>{t('presenceChecked')} <bdi dir="ltr">{checked} / {total}</bdi></span>}
      {timestamp && Number.isFinite(timestamp.getTime()) &&
        <span>{t('presenceTime')} <time dir="ltr" dateTime={timestamp.toISOString()}>{timestamp.toLocaleTimeString()}</time></span>}
      {sessionsPartial && <span>{t('dashboardSessions')} · {t('presencePartial')}</span>}
    </div>
    {children}
  </div>;
}
