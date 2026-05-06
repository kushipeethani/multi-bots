import { useState } from 'react';
import './PracticeMode.css';

const API_BASE = process.env.REACT_APP_API_BASE || 'http://127.0.0.1:8000';

const AGENTS = [
  {
    id: 'aptitude',
    title: 'Aptitude Bot',
    description: 'Quantitative aptitude. 10 medium MCQs.',
    tags: ['Time & Work', 'Speed & Distance', 'P&L', 'Ratios', 'Averages', 'Probability'],
    icon: 'brain',
  },
  {
    id: 'reasoning',
    title: 'Reasoning Bot',
    description: 'Logical puzzles, series & patterns.',
    tags: ['Puzzles', 'Number Series', 'Letter Series', 'Patterns'],
    icon: 'puzzle',
  },
  {
    id: 'communication',
    title: 'Communication Bot',
    description: 'Open-ended soft-skill prompts. Voice enabled.',
    tags: ['Clarity', 'Confidence', 'Structure'],
    icon: 'voice',
    voice: true,
  },
  {
    id: 'dsa',
    title: 'DSA Bot',
    description: '10 MCQs + 1 easy + 1 medium coding problem.',
    tags: ['Arrays', 'Strings', 'Recursion', 'Trees', 'Graphs', 'Sorting'],
    icon: 'code',
  },
  {
    id: 'hr',
    title: 'HR Round Bot',
    description: 'Behavioral & HR questions. Voice enabled.',
    tags: ['Self-Intro', 'Strengths/Weaknesses', 'Conflict', 'Goals'],
    icon: 'hr',
    voice: true,
  },
];

function AgentIcon({ type }) {
  const common = {
    width: '28',
    height: '28',
    viewBox: '0 0 24 24',
    fill: 'none',
    stroke: 'currentColor',
    strokeWidth: '1.8',
    strokeLinecap: 'round',
    strokeLinejoin: 'round',
  };

  if (type === 'brain') {
    return (
      <svg {...common}>
        <path d="M9.5 4.5a3 3 0 0 0-5 2.2 3.4 3.4 0 0 0-1.1 5.9 3.7 3.7 0 0 0 4.8 5.2" />
        <path d="M14.5 4.5a3 3 0 0 1 5 2.2 3.4 3.4 0 0 1 1.1 5.9 3.7 3.7 0 0 1-4.8 5.2" />
        <path d="M9.5 4.5v14" />
        <path d="M14.5 4.5v14" />
        <path d="M7.2 10h4.1" />
        <path d="M12.7 14h4.1" />
      </svg>
    );
  }

  if (type === 'puzzle') {
    return (
      <svg {...common}>
        <path d="M8 3h5v4h2a2 2 0 1 1 0 4h-2v3h-4v2a2 2 0 1 1-4 0v-2H3V9h5V7a2 2 0 1 1 0-4Z" />
        <path d="M13 14h3v2a2 2 0 1 0 4 0v-2h1v7h-8Z" />
      </svg>
    );
  }

  if (type === 'voice') {
    return (
      <svg {...common}>
        <path d="M4 10v4" />
        <path d="M8 7v10" />
        <path d="M12 5v14" />
        <path d="M16 8v8" />
        <path d="M20 11v2" />
      </svg>
    );
  }

  if (type === 'code') {
    return (
      <svg {...common}>
        <path d="m8 9-4 3 4 3" />
        <path d="m16 9 4 3-4 3" />
        <path d="M14 4h4v4" />
        <path d="M10 20H6v-4" />
        <path d="M18 4 6 20" />
      </svg>
    );
  }

  return (
    <svg {...common}>
      <path d="M12 12a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z" />
      <path d="M5 20a7 7 0 0 1 14 0" />
      <path d="M4 9H2V5h4v2" />
      <path d="M20 9h2V5h-4v2" />
      <path d="M4 15H2v4h4v-2" />
      <path d="M20 15h2v4h-4v-2" />
    </svg>
  );
}

function PracticeMode({ mode = 'practice', onBack }) {
  const isSimulation = mode === 'simulation';
  const [session, setSession] = useState(null);
  const [answer, setAnswer] = useState('');
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');

  async function startAgent(agentId) {
    setStatus('Starting session...');
    setError('');
    setAnswer('');

    try {
      const response = await fetch(`${API_BASE}/sessions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mode, bot: agentId }),
      });

      if (!response.ok) throw new Error('Could not start this bot.');

      const data = await response.json();
      setSession(data);
      setStatus('');
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) {
      setError(`${err.message} Make sure the backend is running at ${API_BASE}.`);
      setStatus('');
    }
  }

  async function submitAnswer(event) {
    event.preventDefault();
    if (!answer.trim() || !session?.session_id) return;

    setStatus('Submitting answer...');
    setError('');

    try {
      const response = await fetch(`${API_BASE}/sessions/${session.session_id}/answers`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ answer }),
      });

      if (!response.ok) throw new Error('Could not submit your answer.');

      const data = await response.json();
      setSession(data);
      setAnswer('');
      setStatus('');
    } catch (err) {
      setError(err.message);
      setStatus('');
    }
  }

  async function getHint() {
    if (!session?.session_id) return;

    setStatus('Getting hint...');
    setError('');

    try {
      const response = await fetch(`${API_BASE}/sessions/${session.session_id}/hint`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question_id: session.question?.id }),
      });

      if (!response.ok) throw new Error('Hints are available only in practice mode.');

      const data = await response.json();
      setSession((current) => ({ ...current, hint: data.hint }));
      setStatus('');
    } catch (err) {
      setError(err.message);
      setStatus('');
    }
  }

  function resetToBots() {
    setSession(null);
    setAnswer('');
    setStatus('');
    setError('');
  }

  function renderQuestion() {
    const question = session?.question;
    if (!question || session?.completed) return null;

    return (
      <section className="interview-panel">
        <div className="interview-panel__meta">
          <span>{session.bot_name}</span>
          <span>Question {question.number} / {session.total_questions}</span>
        </div>

        <h2>{question.text}</h2>

        {question.options && (
          <div className="interview-panel__options">
            {question.options.map((option) => (
              <button key={option} type="button" onClick={() => setAnswer(option.slice(0, 1))}>
                {option}
              </button>
            ))}
          </div>
        )}

        {question.sample_tests && (
          <div className="interview-panel__sample">
            <strong>Sample Test</strong>
            <span>Input: {question.sample_tests[0]?.input}</span>
            <span>Output: {question.sample_tests[0]?.output}</span>
          </div>
        )}

        <form className="interview-panel__form" onSubmit={submitAnswer}>
          <textarea
            value={answer}
            onChange={(event) => setAnswer(event.target.value)}
            placeholder="Type your answer here..."
          />

          <div className="interview-panel__actions">
            {mode === 'practice' && (
              <button type="button" onClick={getHint}>
                Hint
              </button>
            )}
            <button type="submit" disabled={!answer.trim() || Boolean(status)}>
              Submit
            </button>
          </div>
        </form>

        {session.feedback && (
          <div className="interview-panel__feedback">
            <strong>{session.feedback.correct ? 'Correct' : 'Incorrect'}</strong>
            <p>{session.feedback.explanation}</p>
            {session.feedback.better_approach && <p>{session.feedback.better_approach}</p>}
          </div>
        )}

        {session.hint && <p className="interview-panel__hint">{session.hint}</p>}
      </section>
    );
  }

  function renderReport() {
    const report = session?.report;
    if (!report) return null;

    return (
      <section className="interview-panel">
        <div className="interview-panel__meta">
          <span>{report.bot}</span>
          <span>Complete</span>
        </div>

        <h2>Final Report</h2>
        <p className="interview-panel__score">Score: {report.score_out_of_10} / 10</p>

        <div className="interview-panel__report-grid">
          <div>
            <strong>Strengths</strong>
            {report.strengths?.map((item) => <span key={item}>{item}</span>)}
          </div>
          <div>
            <strong>Weaknesses</strong>
            {report.weaknesses?.map((item) => <span key={item}>{item}</span>)}
          </div>
          <div>
            <strong>Suggestions</strong>
            {report.improvement_suggestions?.map((item) => <span key={item}>{item}</span>)}
          </div>
        </div>

        {report.communication_quality && (
          <p className="interview-panel__hint">Communication: {report.communication_quality}</p>
        )}

        <button className="interview-panel__select" type="button" onClick={resetToBots}>
          Select bots again for up skilling
        </button>
      </section>
    );
  }

  return (
    <main className={`practice practice--${mode}`}>
      <header className="practice__topbar">
        <button className="practice__back" type="button" onClick={onBack}>
          <span aria-hidden="true">&larr;</span>
          Back
        </button>

        <p className="practice__mode">
          mode: <strong>{mode}</strong>
        </p>
      </header>

      <section className="practice__content">
        <p className="practice__step">/ Step 02 // Select Bot</p>
        <h1 className="practice__title">
          Choose your<br />{isSimulation ? 'interview agent.' : 'training agent.'}
        </h1>

        {error && <p className="practice__error">{error}</p>}
        {status && <p className="practice__status">{status}</p>}

        {renderQuestion()}
        {renderReport()}

        <div className={`practice__grid ${session && !session.report ? 'practice__grid--hidden' : ''}`} aria-label="Training agents">
          {AGENTS.map((agent) => (
            <article className="practice-card" key={agent.title}>
              <div className="practice-card__head">
                <div className="practice-card__icon">
                  <AgentIcon type={agent.icon} />
                </div>
                {agent.voice && <span className="practice-card__voice">Voice</span>}
              </div>

              <h2>{agent.title}</h2>
              <p>{agent.description}</p>

              <div className="practice-card__tags">
                {agent.tags.map((tag) => (
                  <span key={tag}>{tag}</span>
                ))}
              </div>

              <button className="practice-card__start" type="button" onClick={() => startAgent(agent.id)}>
                Start <span aria-hidden="true">&rarr;</span>
              </button>
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}

export default PracticeMode;
