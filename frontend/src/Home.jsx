
import './App.css'
import { Link } from 'react-router-dom'


function Home() {
  return (
    <div className="app">

      {/* NAVIGATION */}
      <nav className="navbar">
        <div className="logo">
          <span className="logo-icon">⌨</span>
          BLIND<span>TYPE</span>
        </div>

        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#activities">Activities</a>
          <a href="#about">About</a>
         <Link to="/how-to-play" className="how-to-play-nav-btn">
   How to Play
</Link>

        </div>
         
        <Link to="/login" className="organizer-btn">
          Login →
        </Link>
      </nav>

      {/* HERO SECTION */}
      <main id="home" className="hero">

        <div className="hero-content">

          <div className="status">
            <span className="status-dot"></span>
            TECH CLUB COMPETITION
          </div>

          <h1>
            THINK FAST.
            <br />
            TYPE <span>FASTER.</span>
          </h1>

          <p className="description">
            Test your typing speed, accuracy and concentration.
            Can you master the art of blind typing?
          </p>

          <div className="hero-buttons">
            <Link to="/official-competition" className="join-btn">
              Join Official Competition →
            </Link>

            <Link to="/register" className="learn-btn">
              Create Account
            </Link>
          </div>

          <div className="features">
            <div>
              <strong>01</strong>
              <span>Speed</span>
            </div>
            <div>
              <strong>02</strong>
              <span>Accuracy</span>
            </div>
            <div>
              <strong>03</strong>
              <span>Precision</span>
            </div>
          </div>

        </div>

        <div className="hero-visual">
          <div className="keyboard-icon">⌨</div>

          <div className="visual-text">
            <span>THE ULTIMATE CHALLENGE</span>
            <h2>NO LOOKING.</h2>
            <h2>JUST TYPING.</h2>
          </div>

          <div className="visual-number">02</div>
        </div>

      </main>

      {/* PARTICIPANT ACTIVITIES */}
      <section id="activities" className="home-activities">

        <div className="section-heading">
          <span>PARTICIPANT ZONE</span>
          <h2>Choose Your Challenge</h2>
          <p>Practice, compete and improve your typing skills.</p>
        </div>

        <div className="activity-grid">

          <Link to="/official-competition" className="activity-card">
            <span>🏆</span>
            <h3>Official Competition</h3>
            <p>Join an organized typing competition using your room credentials.</p>
            <strong>Join Competition →</strong>
          </Link>

          <Link to="/practice-room" className="activity-card">
            <span>⌨️</span>
            <h3>Create Practice Room</h3>
            <p>Create your own solo or group typing practice session.</p>
            <strong>Create Room →</strong>
          </Link>

          <Link to="/join-practice" className="activity-card">
            <span>👥</span>
            <h3>Join Practice Room</h3>
            <p>Join friends and practise together using a room ID.</p>
            <strong>Join Room →</strong>
          </Link>

          <Link to="/dashboard" className="activity-card">
            <span>📊</span>
            <h3>My Dashboard</h3>
            <p>Access your account, competition history and performance.</p>
            <strong>Open Dashboard →</strong>
          </Link>

        </div>
      </section>

      {/* ORGANIZER SECTION */}
      <section className="organizer-section">

        <div>
          <span>ORGANIZER ZONE</span>
          <h2>Conduct Your Competition</h2>
          <p>
            Organize official typing competitions, manage participants
            and control competition sessions.
          </p>
        </div>

        <Link to="/create-official-competition" className="join-btn">
          Create Official Competition →
        </Link>

      </section>

      {/* ABOUT */}
      <section id="about" className="about-section">
        <h2>About BLIND TYPE</h2>
        <p>
          BLIND TYPE is a typing competition platform designed
          to evaluate typing speed, accuracy and precision.
          Compete individually or with others and improve
          your performance through consistent practice.
        </p>
      </section>

      {/* FOOTER */}
      <footer>
        <span>BLIND TYPE © 2026</span>
        <span>COLLEGE TECH CLUB</span>
        <span>BUILT FOR PRECISION.</span>
      </footer>

    </div>
  )
}

export default Home
