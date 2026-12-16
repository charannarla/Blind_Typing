
import { Link } from "react-router-dom";
import "./HowToPlay.css";

const sections = [
  ["overview", "Introduction"],
  ["modes", "Game modes"],
  ["participate", "How to participate"],
  ["gameplay", "How to play"],
  ["scoring", "Scoring system"],
  ["eligibility", "Speed eligibility"],
  ["ranking", "Ranking"],
  ["fairplay", "Fair play"],
  ["interruptions", "Interruptions"],
  ["faq", "FAQs"],
];

function Section({ id, number, title, children }) {
  return (
    <section id={id} className="how-section">
      <div className="how-section-number">{number}</div>
      <h2>{title}</h2>
      {children}
    </section>
  );
}

function Formula({ title, formula, children }) {
  return (
    <div className="formula-card">
      <h3>{title}</h3>
      <code>{formula}</code>
      <p>{children}</p>
    </div>
  );
}

export default function HowToPlay() {
  return (
    <main className="how-page">
      <header className="how-hero">
        <span className="how-eyebrow">BLIND TYPE • PLAYER GUIDE</span>
        <h1>Learn. Practice. Compete.</h1>
        <p>
          Everything you need to know about Blind Type:
          game modes, gameplay, scoring, speed eligibility,
          rankings and competition rules.
        </p>
        <div className="how-hero-actions">
          <Link to="/practice-room" className="how-primary-btn">
            Start Playing
          </Link>
          <a href="#scoring" className="how-secondary-btn">
            Understand Scoring
          </a>
        </div>
      </header>

      <div className="how-layout">
        <aside className="how-sidebar">
          <h3>Guide Contents</h3>
          <nav>
            {sections.map(([id, label], index) => (
              <a key={id} href={`#${id}`}>
                {String(index + 1).padStart(2, "0")} {label}
              </a>
            ))}
          </nav>
        </aside>

        <article className="how-content">
          <Section id="overview" number="01" title="What is Blind Type?">
            <p>
              Blind Type is a typing challenge where participants
              reproduce displayed content without seeing the
              characters they type in the typing area.
            </p>
            <p>
              The objective is to demonstrate accuracy, speed,
              concentration and attention to detail.
            </p>
            <div className="how-highlight">
              <strong>Our philosophy</strong>
              <p>
                Speed is an advantage. Accuracy is a strength.
                Perfection makes the difference.
              </p>
            </div>
          </Section>

          <Section id="modes" number="02" title="Game Modes">
            <div className="how-grid">
              <div className="how-card">
                <h3>Solo Practice</h3>
                <p>
                  Practice independently, improve your typing
                  technique and understand your performance.
                </p>
              </div>
              <div className="how-card">
                <h3>Group Practice</h3>
                <p>
                  Create or join a room and practise with
                  other participants.
                </p>
              </div>
              <div className="how-card">
                <h3>Typing Competition</h3>
                <p>
                  Participate in an organized challenge where
                  performance is evaluated using the published
                  competition rules.
                </p>
              </div>
            </div>
          </Section>

          <Section id="participate" number="03" title="How to Participate">
            <ol>
              <li>Open the Blind Type website.</li>
              <li>Select the game mode you want to play.</li>
              <li>Create a room or join an available room.</li>
              <li>Enter the requested room information.</li>
              <li>Wait for the host or organizer to start the game.</li>
            </ol>
            <p>
              For official competitions, follow the organizer's
              registration and verification instructions.
            </p>
          </Section>

          <Section id="gameplay" number="04" title="How to Play">
            <ol>
              <li>Observe the original passage displayed separately.</li>
              <li>Wait for the typing session to become active.</li>
              <li>Type the passage into the typing area.</li>
              <li>Pay attention to spaces, punctuation and capitalization.</li>
              <li>Submit when you finish, or allow automatic submission when time expires.</li>
              <li>Review your results after submission.</li>
            </ol>

            <h3>Starting methods</h3>
            <div className="how-card">
              <h4>Start Together</h4>
              <p>
                All participants begin at the same time after
                the host starts the session.
              </p>
            </div>
            <div className="how-card">
              <h4>Individual Start</h4>
              <p>
                Participants begin their attempts individually
                according to the room's configuration.
              </p>
            </div>

            <h3>Passage selection</h3>
            <p>
              A room may use a randomly selected passage or
              content selected by the host, depending on its settings.
            </p>
          </Section>
          

          <Section id="scoring" number="05" title="Understanding the Scoring System">
            <p>
              The official scoring model in the Round 2 rulebook
              gives 70% weight to accuracy and 30% weight to
              relative speed.
            </p>

            <div className="how-score">
              <div>
                <strong>70%</strong>
                <span>Accuracy</span>
              </div>
              <div>
                <strong>30%</strong>
                <span>Relative speed</span>
              </div>
            </div>

            <Formula
              title="1. Accuracy"
              formula="Accuracy = max(0, 1 - D / N) × 100"
            >
              N is the number of original characters. D is the
              minimum number of character insertions, deletions
              and substitutions needed to transform the submitted
              text into the original text.
            </Formula>

            <div className="how-example">
              <h4>Example: Accuracy calculation</h4>
              <p>Original passage: 500 characters</p>
              <p>Minimum edit distance: 25</p>
              <code>(1 - 25 / 500) × 100 = 95%</code>
              <p>Your accuracy is <strong>95%</strong>.</p>
            </div>

            <Formula
              title="2. Correct-character typing rate"
              formula="R = Correctly matched characters / Time in minutes"
            >
              This measures the number of correctly matched
              characters typed per minute.
            </Formula>

            <div className="how-example">
              <h4>Example: Typing rate</h4>
              <p>Correctly matched characters: 480</p>
              <p>Eligible typing time: 4 minutes</p>
              <code>480 / 4 = 120 characters per minute</code>
            </div>

            <Formula
              title="3. Relative speed points"
              formula="S = (R / Rmax) × 100"
            >
              R is your correct-character typing rate.
              Rmax is the highest valid rate among speed-eligible
              participants. The fastest eligible participant
              receives 100 speed points.
            </Formula>

            <div className="how-example">
              <h4>Example: Relative speed</h4>
              <p>Participant A: 120 correct characters/minute</p>
              <p>Participant B: 100 correct characters/minute</p>
              <p>A has the highest valid rate.</p>
              <code>A: (120 / 120) × 100 = 100 points</code>
              <code>B: (100 / 120) × 100 = 83.33 points</code>
            </div>

            <Formula
              title="4. Final combined score"
              formula="Final Score = (Accuracy × 0.70) + (Speed × 0.30)"
            >
              Both accuracy and speed are measured on a
              0–100 scale.
            </Formula>

            <div className="how-example">
              <h4>Example: Final score</h4>
              <p>Accuracy: 95</p>
              <p>Relative speed: 83.33</p>
              <code>(95 × 0.70) + (83.33 × 0.30)</code>
              <code>66.50 + 25 = 91.50</code>
              <p>Your combined score is <strong>91.50 / 100</strong>.</p>
            </div>

            <p className="how-note">
              Relative speed points are provisional until all
              valid submissions have been finalized. The final
              benchmark is based on eligible participants.
            </p>
          </Section>

          <Section id="eligibility" number="06" title="Speed-Point Eligibility">
            <p>
              Speed points are not automatically awarded to
              everyone who types quickly. A participant must
              satisfy both room eligibility conditions.
            </p>

            <div className="how-highlight">
              <h3>Both conditions are mandatory</h3>
              <ul>
                <li>Complete the entire original content.</li>
                <li>
                  Meet or exceed the minimum accuracy threshold
                  configured for that room.
                </li>
              </ul>
            </div>

            <h3>Example eligibility table</h3>
            <div className="how-table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Participant</th>
                    <th>Completion</th>
                    <th>Accuracy</th>
                    <th>Speed points?</th>
                  </tr>
                </thead>
                <tbody>
                  <tr><td>A</td><td>100%</td><td>95%</td><td>Eligible at 90%</td></tr>
                  <tr><td>B</td><td>100%</td><td>85%</td><td>Not at 90%</td></tr>
                  <tr><td>C</td><td>95%</td><td>99%</td><td>No: incomplete</td></tr>
                  <tr><td>D</td><td>100%</td><td>80%</td><td>Eligible at 80%</td></tr>
                </tbody>
              </table>
            </div>

            <h3>Room-specific accuracy threshold</h3>
            <p>
              The host or organizer sets the minimum accuracy
              threshold before creating the room. For example,
              a room may require 80%, 90% or another permitted
              threshold. The selected value must be visible to
              participants before they begin.
            </p>
            <p>
              The Round 2 rulebook's published threshold is
              90%. A room configured with 90% uses that value;
              a room configured with 80% uses 80%.
            </p>
            <p className="how-note">
              If either eligibility condition fails, the participant
              receives zero speed points. Accuracy still contributes
              to the combined score.
            </p>
          </Section>

          <Section id="ranking" number="07" title="Ranking and Tie-Breaking">
            <ol>
              <li>Highest combined score ranks first.</li>
              <li>If scores are exactly equal, fewer conductor-confirmed manual errors rank higher.</li>
              <li>If still equal, fewer corrected mistakes rank higher.</li>
              <li>If all these are equal, participants share the same position.</li>
            </ol>
            <p>
              The organizer reviews results and makes the final
              selection of participants who advance to the next round.
            </p>
          </Section>

          <Section id="fairplay" number="08" title="Fair-Play Rules">
            <ul>
              <li>Use your own registered account and device.</li>
              <li>Do not communicate answers to other participants.</li>
              <li>Do not copy and paste or use automated text entry.</li>
              <li>Do not refresh or leave the competition page without authorization.</li>
              <li>Do not interfere with another participant's attempt.</li>
              <li>Follow the organizer's instructions.</li>
            </ul>
          </Section>

          <Section id="interruptions" number="09" title="Interruptions and Technical Issues">
            <p>
              Tab switches, navigation away, disconnections and
              other supported incidents may be recorded by the system.
            </p>
            <ol>
              <li>The attempt is paused when a supported interruption is detected.</li>
              <li>The incident and timestamp are recorded.</li>
              <li>The participant contacts the conductor.</li>
              <li>The conductor reviews the reason and authorizes any resume.</li>
              <li>Approved technical downtime is handled according to the event policy.</li>
            </ol>
            <p>
              An interruption by itself is not automatic proof
              of misconduct. Technical and participant-caused
              incidents must be reviewed separately.
            </p>
          </Section>

          <Section id="faq" number="10" title="Frequently Asked Questions">
            <details>
              <summary>What happens if I do not finish the passage?</summary>
              <p>
                Your submission is evaluated, but you do not
                qualify for speed points unless you complete
                the entire original content.
              </p>
            </details>
            <details>
              <summary>Can I receive speed points with low accuracy?</summary>
              <p>
                No. You must meet the room's minimum accuracy
                threshold as well as complete the entire passage.
              </p>
            </details>
            <details>
              <summary>Does correcting a mistake reduce final accuracy?</summary>
              <p>
                A properly corrected mistake does not remain
                as a final-text error. The correction may still
                be recorded separately for tie-breaking.
              </p>
            </details>
            <details>
              <summary>Who decides who advances to the next round?</summary>
              <p>
                The website calculates results and rankings.
                The organizing team makes the final selection.
              </p>
            </details>
            <details>
              <summary>What if my internet disconnects?</summary>
              <p>
                Follow the organizer's interruption and recovery
                procedure. Do not assume that the attempt can
                resume without approval.
              </p>
            </details>
          </Section>

          <footer className="how-footer">
            <h2>Ready to take the challenge?</h2>
            <p>Understand the rules. Focus on accuracy. Improve your speed.</p>
            <Link to="/practice-room" className="how-primary-btn">
              Enter Blind Type
            </Link>
          </footer>
        </article>
      </div>
    </main>
  );
}
