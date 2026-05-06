import './Hero.css';
import ModeCard from '../ModeCard/ModeCard';
import WireframeDiamond from '../WireframeDiamond/WireframeDiamond';

const MODES = [
  {
    id: 'practice',
    badge: 'PRACTICE',
    type: 'practice',
    title: 'Skill Improvement',
    subtitle: 'Practice Mode',
    description:
      'Get instant feedback after every answer. Ask for hints. Build mastery question-by-question with explanations and better approaches.',
    glowColor: '#00e876',
  },
  {
    id: 'simulation',
    badge: 'SIMULATION',
    type: 'simulation',
    title: 'Real-Time Interview',
    subtitle: 'Simulation Mode',
    description:
      'Continuous questions with no interruptions. Mimics a real recruiter session. Receive a complete report at the end.',
    glowColor: '#00aaff',
  },
];
function Hero({ onModeSelect }) {
  return (
    <section className="hero">

      <WireframeDiamond />

      <p className="hero__step-label">/ STEP 01 // SELECT MODE</p>

      <h1 className="hero__title-white">TRAIN. SIMULATE.</h1>
      <h1 className="hero__title-yellow">LAND THE OFFER.</h1>

      <p className="hero__subheading">
        A multi-agent AI prep stack with five specialised bots.
        Pick a mode below to begin.
      </p>

      <div className="hero__cards">
        {MODES.map((mode) => (
          <ModeCard
            key={mode.id}
            {...mode}
            onBegin={() => onModeSelect(mode.id)}
          />
        ))}
      </div>

      <div className="hero__bottom-line" />

    </section>
  );
}

export default Hero;
