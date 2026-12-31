const UserStatCard = ({ icon, label, value, className }) => {
  return (
    <div className={`user-stat-card ${className || ''}`}>
      <div className="user-stat-icon" aria-hidden="true">{icon}</div>
      <div className="user-stat-info">
        <div className="user-stat-label">{label}</div>
        <div className="user-stat-value"><bdi>{value}</bdi></div>
      </div>
    </div>
  );
};

export default UserStatCard;
