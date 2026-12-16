
import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import './Performance.css'

function Performance() {
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(true)

  const navigate = useNavigate()

  useEffect(() => {
    const userData = localStorage.getItem('blindTypeUser')

    if (!userData) {
      navigate('/login')
      return
    }

    // Temporary: Read locally stored performance records.
    // We will replace this with the Django API later.
    try {
      const storedResults = JSON.parse(
        localStorage.getItem('blindTypeResults') || '[]'
      )

      setResults(
        Array.isArray(storedResults) ? storedResults : []
      )
    } catch {
      setResults([])
    } finally {
      setLoading(false)
    }
  }, [navigate])

  if (loading) {
    return <div className="performance-loading">Loading performance...</div>
  }

  const officialResults = results.filter(
    result => result.competitionType === 'official'
  )

  const practiceResults = results.filter(
    result => result.competitionType === 'practice'
  )

  const bestWpm = results.length
    ? Math.max(...results.map(r => Number(r.wpm) || 0))
    : 0

  const averageAccuracy = results.length
    ? results.reduce(
        (total, r) => total + (Number(r.accuracy) || 0), 0
      ) / results.length
    : 0

  const completedCompetitions = officialResults.filter(
    result => result.status === 'completed'
  ).length

  const stats = [
    { label: 'Best Speed', value: `${bestWpm} WPM`, icon: '⚡' },
    {
      label: 'Average Accuracy',
      value: `${averageAccuracy.toFixed(1)}%`,
      icon: '🎯'
    },
    { label: 'Total Attempts', value: results.length, icon: '⌨' },
    {
      label: 'Competitions Completed',
      value: completedCompetitions,
      icon: '🏆'
    }
  ]

  return (
    <div className="performance-page">

      {/* HEADER */}
      <header className="performance-header">
        <div>
          <Link to="/dashboard">← Back to Dashboard</Link>
          <p>PARTICIPANT ANALYTICS</p>
          <h1>My Performance</h1>
          <span>
            Track your typing journey and achievements.
          </span>
        </div>
      </header>

      {/* STATISTICS */}
      <section className="performance-stats">
        {stats.map((stat, index) => (
          <div className="performance-stat-card" key={index}>
            <span>{stat.icon}</span>
            <p>{stat.label}</p>
            <h2>{stat.value}</h2>
          </div>
        ))}
      </section>

      {/* PERFORMANCE PROGRESS */}
      <section className="performance-section">
        <div className="performance-section-heading">
          <h2>Performance Progress</h2>
          <p>Your typing speed across completed attempts.</p>
        </div>

        <div className="performance-chart">
          {results.length === 0 ? (
            <div className="performance-empty">
              <span>📈</span>
              <h3>No performance records yet</h3>
              <p>
                Complete a typing session to see your progress here.
              </p>
            </div>
          ) : (
            <div className="performance-bars">
              {results.slice(-10).map((result, index) => (
                <div className="performance-bar-item" key={index}>
                  <strong>{Number(result.wpm) || 0}</strong>

                  <div className="performance-bar-track">
                    <div
                      className="performance-bar-fill"
                      style={{
                        height: `${Math.min(
                          100,
                          ((Number(result.wpm) || 0) /
                            Math.max(bestWpm, 1)) * 100
                        )}%`
                      }}
                    />
                  </div>

                  <small>{index + 1}</small>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* OFFICIAL HISTORY */}
      <section className="performance-section">
        <div className="performance-section-heading">
          <h2>Official Competition History</h2>
          <p>Your official competition records and rankings.</p>
        </div>

        <div className="performance-history">
          {officialResults.length === 0 ? (
            <div className="performance-empty">
              <span>🏆</span>
              <h3>No official results yet</h3>
              <p>
                Your official competition results will appear here
                after completing competitions.
              </p>
            </div>
          ) : (
            officialResults.map((result, index) => (
              <div className="performance-history-item" key={index}>
                <div>
                  <h3>{result.competitionName || 'Official Competition'}</h3>
                  <span>{result.date || 'Date unavailable'}</span>
                </div>

                <div className="history-result">
                  <strong>{result.wpm || 0} WPM</strong>
                  <span>{result.accuracy || 0}% Accuracy</span>
                  <span>Rank: {result.rank ?? 'Pending'}</span>
                </div>
              </div>
            ))
          )}
        </div>
      </section>

      {/* PRACTICE HISTORY */}
      <section className="performance-section">
        <div className="performance-section-heading">
          <h2>Practice History</h2>
          <p>Your personal typing practice sessions.</p>
        </div>

        <div className="performance-history">
          {practiceResults.length === 0 ? (
            <div className="performance-empty">
              <span>⌨</span>
              <h3>No practice records yet</h3>
              <p>Your practice sessions will appear here.</p>
            </div>
          ) : (
            practiceResults.map((result, index) => (
              <div className="performance-history-item" key={index}>
                <div>
                  <h3>Practice Session {index + 1}</h3>
                  <span>{result.date || 'Date unavailable'}</span>
                </div>

                <div className="history-result">
                  <strong>{result.wpm || 0} WPM</strong>
                  <span>{result.accuracy || 0}% Accuracy</span>
                </div>
              </div>
            ))
          )}
        </div>
      </section>

      {/* ACTION */}
      <div className="performance-action">
        <h2>Ready to improve?</h2>
        <p>Practice regularly and aim for a new personal best.</p>

        <Link to="/practice-room">
          Start Practicing →
        </Link>
      </div>

      <footer className="performance-footer">
        BLIND TYPE © 2026 · BUILT FOR PRECISION.
      </footer>

    </div>
  )
}

export default Performance
