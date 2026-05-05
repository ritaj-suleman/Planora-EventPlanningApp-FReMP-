import "../../styles/NavigationBar.css";

export default function Logo({ onClick }) {
  return (
    <div className="planora-logo" onClick={onClick} aria-label="Planora Studio">
      <span className="planora-year">2026</span>
      <span className="planora-main">PLANORA</span>
      <span className="planora-sub">Studio</span>
    </div>
  );
}
