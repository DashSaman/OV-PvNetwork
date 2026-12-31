import logo from '../../sub_clients/private-network.webp';

export default function Brand() {
  return (
    <div className="pn-admin-brand" dir="ltr">
      <img src={logo} className="pn-admin-logo" width="48" height="48" alt="" />
      <div className="pn-admin-brand-copy">
        <span className="pn-admin-brand-title">PVNetwork</span>
        <span className="pn-admin-brand-sub">Private Network</span>
      </div>
    </div>
  );
}
