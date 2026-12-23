export default function MetricCard({
  label,
  value,
  description,
  icon
}) {
  return (
    <div className="metric-card">
      <div className="metric-card-top">
        <span className="metric-label">{label}</span>
        <span className="metric-icon">{icon}</span>
      </div>

      <div className="metric-value">{value}</div>

      <div className="metric-description">
        {description}
      </div>
    </div>
  );
}