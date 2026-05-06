import './ModeCard.css';

function IconGraduate() {
  return (
    <svg width="28" height="28" viewBox="0 0 24 24"
      fill="none" stroke="#00e876" strokeWidth="1.8">
      <path d="M22 10v6M2 10l10-5 10 5-10 5z" />
      <path d="M6 12v5c3.33 1.67 8.67 1.67 12 0v-5" />
    </svg>
  );
}

function IconBriefcase() {
  return (
    <svg width="28" height="28" viewBox="0 0 24 24"
      fill="none" stroke="#00e876" strokeWidth="1.8">
      <rect x="2" y="7" width="20" height="14" rx="2" />
      <path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2" />
    </svg>
  );
}

function IconArrow() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24"
      fill="none" stroke="currentColor" strokeWidth="2">
      <line x1="5" y1="12" x2="19" y2="12" />
      <polyline points="12 5 19 12 12 19" />
    </svg>
  );
}

function ModeCard({ badge, type, title, subtitle, description, glowColor, onBegin }) {

  return (
    <div className="card" onClick={onBegin}>

      <div
        className="card__glow"
        style={{
          background: `radial-gradient(circle, ${glowColor}44 0%, transparent 70%)`
        }}
      />

      <div className="card__badge">{badge}</div>

      <div className="card__icon-box">
        {type === 'practice' ? <IconGraduate /> : <IconBriefcase />}
      </div>

      <h2 className="card__title">{title}</h2>
      <p className="card__subtitle">{subtitle}</p>
      <p className="card__description">{description}</p>

      <button className="card__btn">
        Begin <IconArrow />
      </button>

    </div>
  );
}

export default ModeCard;
