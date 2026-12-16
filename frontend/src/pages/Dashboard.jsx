
import { Link } from 'react-router-dom'
import './Dashboard.css'

function Dashboard() {
  return (
    <div className="dashboard-page">

      {/* SIDEBAR */}
      <aside className="dashboard-sidebar">

        <Link to="/" className="dashboard-logo">
          ⌨ BLIND<span>TYPE</span>
        </Link>

        <p className="sidebar-label">MAIN MENU</p>

        <Link to="/dashboard" className="sidebar-link active">
          📊 Dashboard
        </Link>

        <Link to="/official-competition" className="sidebar-link">
          🏆 Official Competition
        </Link>

        <Link to="/practice-room" className="sidebar-link">
          ⌨ Create Practice
        </Link>

        <Link to="/join-practice" className="sidebar-link">
          👥 Join Practice
        </Link>

        <p className="sidebar-label">ACCOUNT</p>
        <Link to="/profile" className="sidebar-link">
         👤 My Profile
        </Link>

      <Link to="/performance" className="sidebar-link">
         📈 My Performance
      </Link>

        <Link to="/" className="sidebar-link">
          🏠 Home
        </Link>

        <Link to="/login" className="sidebar-link">
          ↪ Logout
        </Link>

      </aside>

      {/* MAIN CONTENT */}
      <main className="dashboard-main">

        <header className="dashboard-header">
          <div>
            <p className="dashboard-greeting">PARTICIPANT ZONE</p>
            <h1>My Dashboard</h1>
            <p>Manage your competitions and improve your typing skills.</p>
          </div>

          <Link to="/official-competition" className="dashboard-primary-btn">
            Join Competition →
          </Link>
        </header>

        {/* ACCOUNT INFORMATION */}
        <section className="dashboard-welcome">
          <div>
            <span>WELCOME TO BLIND TYPE</span>
            <h2>Your typing journey starts here.</h2>
            <p>
              Practice consistently, participate in competitions
              and track your progress.
            </p>
          </div>

          <div className="welcome-icon">⌨</div>
        </section>

        {/* ACTIVITIES */}
        <section className="dashboard-section">

          <div className="dashboard-section-heading">
            <h2>Your Activities</h2>
            <p>Choose what you want to do today.</p>
          </div>

          <div className="dashboard-grid">

            <Link to="/official-competition" className="dashboard-card">
              <span className="dashboard-card-icon">🏆</span>
              <h3>Official Competition</h3>
              <p>
                Join an organized competition and compete
                with other participants.
              </p>
              <strong>Join Now →</strong>
            </Link>

            <Link to="/practice-room" className="dashboard-card">
              <span className="dashboard-card-icon">⌨</span>
              <h3>Create Practice Room</h3>
              <p>
                Create your own typing practice session
                with custom content and duration.
              </p>
              <strong>Create Room →</strong>
            </Link>

            <Link to="/join-practice" className="dashboard-card">
              <span className="dashboard-card-icon">👥</span>
              <h3>Join Practice Room</h3>
              <p>
                Join your friends and practice typing
                together using room credentials.
              </p>
              <strong>Join Room →</strong>
            </Link>

          </div>

        </section>

        {/* PERFORMANCE */}
        <section className="dashboard-section">

          <div className="dashboard-section-heading">
            <h2>My Performance</h2>
            <p>Your competition statistics and achievements.</p>
          </div>
<div className="performance-panel">
  <div className="performance-empty">
    <span>📈</span>
    <h3>Your typing performance centre</h3>
    <p>
      View your typing speed, accuracy, competition
      history, rankings and achievements.
    </p>

    <Link to="/performance" className="dashboard-primary-btn">
      View My Performance →
    </Link>
  </div>
</div>

        </section>

        {/* ORGANIZER */}
        <section className="dashboard-section">

          <div className="dashboard-section-heading">
            <h2>Organizer Zone</h2>
            <p>Competition management and administration.</p>
          </div>

          <div className="organizer-card">
            <div>
              <span>🎯</span>
              <h3>Conduct a Competition</h3>
              <p>
                Create official competitions, configure
                rules and manage typing rounds.
              </p>
            </div>

            <Link
              to="/create-official-competition"
              className="dashboard-primary-btn"
            >
              Create Competition →
            </Link>
          </div>

        </section>

        <footer className="dashboard-footer">
          BLIND TYPE © 2026 · BUILT FOR PRECISION.
        </footer>

      </main>

    </div>
  )
}

export default Dashboard
