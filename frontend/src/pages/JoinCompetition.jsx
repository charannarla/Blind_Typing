
import '../App.css'

function JoinCompetition() {
  return (
    <div className="app">
      <nav className="navbar">
        <div className="logo">
          ⌨ BLIND<span>TYPE</span>
        </div>

        <a href="/" className="nav-links">
          Back to Home
        </a>
      </nav>

      <main className="hero">
        <div className="hero-content">
          <div className="status">PARTICIPANT REGISTRATION</div>

          <h1>
            ENTER THE
            <br />
            <span>CHALLENGE.</span>
          </h1>

          <p className="description">
            Enter your participant details and competition code
            to join the Blind Typing Challenge.
          </p>

          <form className="join-form">
            <label>Participant ID</label>
            <input type="text" placeholder="Enter your participant ID" />

            <label>Full Name</label>
            <input type="text" placeholder="Enter your full name" />

            <label>Competition Code</label>
            <input type="text" placeholder="Enter joining code" />

            <button type="button" className="join-btn">
              Continue →
            </button>
          </form>
        </div>
      </main>
    </div>
  )
}

export default JoinCompetition
