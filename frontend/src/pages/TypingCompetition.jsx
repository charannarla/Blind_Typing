
import { useState, useEffect } from 'react'
import { Link, useLocation } from 'react-router-dom'
import './TypingCompetition.css'
import { apiRequest } from '../services/api'



 function TypingCompetition() {
    const [results, setResults] = useState(null)
  // 1. Get data passed from PracticeRoom
  const location = useLocation()
  
  const competitionData = location.state || {}

  // 2. Extract passage and duration
  const passage =
    competitionData.passage ||
    'Your typing passage will appear here.'

  const duration = Number(competitionData.duration || 5)

  // 3. Calculate total time
  const TOTAL_TIME = duration * 60

  // 4. Initialize states
  const [status, setStatus] = useState(
  competitionData.status || 'Waiting'
)
  const [typedText, setTypedText] = useState('')
  const [timeLeft, setTimeLeft] = useState(TOTAL_TIME)
  const [submitted, setSubmitted] = useState(false)
  

  const isConductor = competitionData.isConductor === true
const [startTime, setStartTime] = useState(
  competitionData.startedAt
    ? new Date(competitionData.startedAt).getTime()
    : null
)
const [completionTime, setCompletionTime] = useState(0)
const [correctedMistakes, setCorrectedMistakes] = useState(0)
const [finalized, setFinalized] = useState(false)
const [speedReview, setSpeedReview] = useState('Pending')
const [suspiciousReasons, setSuspiciousReasons] = useState([])
const [conductorDecision, setConductorDecision] = useState('Pending')
const [manualErrors, setManualErrors] = useState(0)
const [technicalErrors, setTechnicalErrors] = useState(0)
const [finalRank, setFinalRank] = useState(null)
const [speedDecision, setSpeedDecision] = useState('Pending')
// Final result management
const [rankAdjustments, setRankAdjustments] = useState({})
const [disqualified, setDisqualified] = useState(false)
const [finalResults, setFinalResults] = useState(null)
const [finalisationStatus, setFinalisationStatus] = useState('Pending')
const [conductorNotes, setConductorNotes] = useState('')



useEffect(() => {
  if (!startTime || status !== 'In Progress') return;

  const updateTimer = () => {
    const elapsed = Math.floor(
      (Date.now() - startTime) / 1000
    );

    const remaining = Math.max(0, TOTAL_TIME - elapsed);

    setTimeLeft(remaining);

    if (remaining === 0) {
      submitRound();
    }
  };

  updateTimer();

  const interval = setInterval(updateTimer, 500);

  return () => clearInterval(interval);
}, [startTime, status]);



// Sync the official Together Start signal from Django.
useEffect(() => {
  const roomCode =
    competitionData.roomCode ||
    competitionData.room_code

  if (
    competitionData.competitionType !== 'official' ||
    competitionData.startMode !== 'together' ||
    status !== 'Waiting' ||
    !roomCode
  ) {
    return
  }

  let active = true

  const checkCompetitionStatus = async () => {
    try {
      const data = await apiRequest(
        `/competitions/${roomCode}/participants/`
      )

      if (!active) return

      if (data.status === 'in_progress' && data.started_at) {
        const serverStartTime =
          new Date(data.started_at).getTime()

        setStartTime(serverStartTime)

        setTimeLeft(
          Math.max(
            0,
            TOTAL_TIME -
              Math.floor(
                (Date.now() - serverStartTime) / 1000
              )
          )
        )

        setStatus('In Progress')
      }
    } catch (error) {
      console.error('Competition synchronization error:', error)
    }
  }

  checkCompetitionStatus()

  const interval = setInterval(
    checkCompetitionStatus,
    1500
  )

  return () => {
    active = false
    clearInterval(interval)
  }
}, [
  status,
  competitionData.competitionType,
  competitionData.startMode,
  competitionData.roomCode,
  competitionData.room_code,
  TOTAL_TIME
])


useEffect(() => {
  if (status === 'In Progress' && timeLeft === 0) {
    submitRound()
  }
}, [status, timeLeft])
  

function analyseTypingSpeed(results) {
  const reasons = []

  const completionRatio =
    results.totalCharacters > 0
      ? results.correctCharacters / results.totalCharacters
      : 0

  if (results.speedRate > 300) {
    reasons.push('Unusually high typing speed')
  }

  if (
    results.totalCharacters >= 300 &&
    results.completionTime <= 5
  ) {
    reasons.push('Large passage completed unusually quickly')
  }

  if (
    completionRatio >= 0.95 &&
    results.completionTime <= 3
  ) {
    reasons.push('Near-complete passage submitted exceptionally quickly')
  }

  return {
    suspicious: reasons.length > 0,
    reasons
  }
}

async function startRound() {
  if (status !== 'Waiting') return

  try {
    // Individual Start Mode
    if (competitionData.startMode === 'individual') {
      const roomCode =
  competitionData.roomCode ||
  competitionData.room_code

if (!roomCode) {
  alert('Room code is missing. Please rejoin the competition.')
  return
}
      const data = await apiRequest(
        '/competitions/start-individual/',
        {
          method: 'POST',
          body: JSON.stringify({
  room_code: (
    competitionData.roomCode ||
    competitionData.room_code ||
    ''
  ).trim().toUpperCase()
})
        }
      )

      const serverStartTime = new Date(
        data.started_at
      ).getTime()

      setStartTime(serverStartTime)

      setTimeLeft(
        Math.max(
          0,
          TOTAL_TIME - Math.floor(
            (Date.now() - serverStartTime) / 1000
          )
        )
      )

      setStatus('In Progress')
      return
    }

    // Together Mode: only conductor starts
    if (!isConductor) return

    if (!competitionData.startedAt) return

    const serverStartTime = new Date(
      competitionData.startedAt
    ).getTime()

    setStartTime(serverStartTime)

    setTimeLeft(
      Math.max(
        0,
        TOTAL_TIME - Math.floor(
          (Date.now() - serverStartTime) / 1000
        )
      )
    )

    setStatus('In Progress')

  } catch (error) {
    console.error('Start competition error:', error)
    alert(error.message || 'Unable to start competition.')
  }
}



async function submitRound() {
  if (status !== 'In Progress' || submitted) return;

  const roomCode =
    competitionData.roomCode ||
    competitionData.room_code;

  const participantId =
    competitionData.participantId ||
    competitionData.participant?.id;

  if (!roomCode || !participantId || !startTime) {
    alert('Missing competition or participant information.');
    return;
  }

  const elapsed = Math.min(
    TOTAL_TIME,
    Math.max(0, Math.floor((Date.now() - startTime) / 1000))
  );

  const calculatedResults = calculateResults(
    passage,
    typedText,
    elapsed,
    correctedMistakes
  );

  try {
    const saved = await apiRequest('/competitions/submit-result/', {
      method: 'POST',
      body: JSON.stringify({
        room_code: roomCode,
        participant_id: participantId,
        gross_wpm: calculatedResults.grossWPM,
        net_wpm: calculatedResults.netWPM,
        accuracy: calculatedResults.accuracy,
        correct_chars: calculatedResults.correctCharacters,
        incorrect_chars: calculatedResults.wrongCharacters,
        total_chars: calculatedResults.totalCharacters,
        completion_time: elapsed,
        manual_errors: 0,
        mistake_corrections: correctedMistakes
      })
    });

    setCompletionTime(elapsed);
    setResults(calculatedResults);
    setSubmitted(true);
    setStatus('Submitted');

  } catch (error) {
    console.error('Result submission failed:', error);
    alert(error.message || 'Unable to save your result.');
  }
}




function handleTypingChange(e) {
  const nextText = e.target.value


  // One new character was entered.
  if (
    nextText.length === typedText.length + 1 &&
    nextText.startsWith(typedText)
  ) {
    const newCharacter = nextText[nextText.length - 1]
    const expectedCharacter = passage[typedText.length]

    if (newCharacter !== expectedCharacter) {
      setManualErrors(previous => previous + 1)
    }
  }

  // One previously incorrect character was corrected.
  if (
    nextText.length === typedText.length - 1 &&
    typedText.startsWith(nextText)
  ) {
    const removedIndex = typedText.length - 1

    if (typedText[removedIndex] !== passage[removedIndex]) {
      setCorrectedMistakes(previous => previous + 1)
    }
  }

  setTypedText(nextText)
   
}
 



  const formatTime = (seconds) => {
    const minutes = Math.floor(seconds / 60)
    const remainingSeconds = seconds % 60

    return `${String(minutes).padStart(2, '0')}:${String(
      remainingSeconds
    ).padStart(2, '0')}`
  }

  


function calculateResults(original, typed, elapsedSeconds, corrections = 0) {
    
  const totalCharacters = original.length

  // Longest common subsequence for character alignment
  const rows = original.length + 1
  const cols = typed.length + 1

  const dp = Array.from(
    { length: rows },
    () => Array(cols).fill(0)
  )

  for (let i = 1; i < rows; i++) {
    for (let j = 1; j < cols; j++) {
      if (original[i - 1] === typed[j - 1]) {
        dp[i][j] = dp[i - 1][j - 1] + 1
      } else {
        dp[i][j] = Math.max(
          dp[i - 1][j],
          dp[i][j - 1]
        )
      }
    }
  }

  let correctCharacters = dp[rows - 1][cols - 1]
  const elapsedMinutes = Math.max(elapsedSeconds / 60, 1 / 60);

const speedRate = correctCharacters / elapsedMinutes;

  const wrongCharacters = typed.length - correctCharacters

  const untypedCharacters = Math.max(
    totalCharacters - correctCharacters,
    0
  )

  const accuracy = totalCharacters > 0
    ? (correctCharacters / totalCharacters) * 100
    : 0

  const minutes = Math.max(elapsedSeconds / 60, 1 / 60)

  const grossWPM = (typed.length / 5) / minutes

  const netWPM = (correctCharacters / 5) / minutes

  const completePassage = typed === original

  const accuracyThreshold =
  Number(competitionData.accuracyThreshold || 90)

const speedEligible =
  accuracy >= accuracyThreshold



  return {
    totalCharacters,
    typedCharacters: typed.length,
    correctCharacters,
    wrongCharacters,
    untypedCharacters,
    correctedMistakes: corrections,
    accuracy: Number(accuracy.toFixed(2)),
    grossWPM: Number(grossWPM.toFixed(2)),
    netWPM: Number(netWPM.toFixed(2)),
    speedRate: Number(speedRate.toFixed(2)),
    completionTime: elapsedSeconds,
    completePassage,
    speedEligible
    
  }
}


async function finalizeAndLoadResults() {
  const roomCode =
    competitionData.roomCode ||
    competitionData.room_code

  if (!roomCode) {
    alert('Competition room code is missing.')
    return
  }

  if (!isConductor) {
    alert('Only the conductor can finalise results.')
    return
  }

  try {
    setFinalisationStatus('Processing')

    // First calculate and save final ranks in Django.
    await apiRequest('/competitions/finalize/', {
      method: 'POST',
      body: JSON.stringify({
        room_code: roomCode
      })
    })

    // Then retrieve the complete ranked leaderboard.
    const data = await apiRequest(
      `/competitions/${roomCode}/leaderboard/`
    )

    setFinalResults(data.leaderboard || [])
    setFinalized(true)
    setFinalisationStatus('Completed')

  } catch (error) {
    console.error('Finalisation error:', error)

    setFinalisationStatus('Failed')

    alert(
      error.message ||
      'Unable to finalise competition results.'
    )
  }
}

function formatResultTime(seconds) {
  const minutes = Math.floor(seconds / 60)
  const remaining = Math.floor(seconds % 60)

  return `${String(minutes).padStart(2, '0')}:${String(remaining).padStart(2, '0')}`
}


function renderTypedComparison(original, typed) {
  return original.split('').map((char, index) => {
    const typedChar = typed[index]

    if (typedChar === undefined) {
      return (
        <span className="missing-char" key={index}>
          {char}
        </span>
      )
    }

    if (typedChar !== char) {
      return (
        <span className="wrong-char" key={index}>
          {typedChar}
        </span>
      )
    }

    return (
      <span className="correct-char" key={index}>
        {typedChar}
      </span>
    )
  })
}

useEffect(() => {
  if (
    competitionData.competitionType !== 'official' ||
    !submitted ||
    finalized
  ) {
    return
  }

  const roomCode =
    competitionData.roomCode ||
    competitionData.room_code

  if (!roomCode) return

  let active = true

  const checkFinalResults = async () => {
    try {
      const data = await apiRequest(
        `/competitions/${roomCode}/leaderboard/`
      )

      if (!active) return

      if (data.leaderboard) {
        setFinalResults(data.leaderboard)
        setFinalized(true)
        setFinalisationStatus('Completed')
      }
    } catch (error) {
      // Results are not finalized yet.
      // Keep checking.
    }
  }

  checkFinalResults()

  const interval = setInterval(
    checkFinalResults,
    3000
  )

  return () => {
    active = false
    clearInterval(interval)
  }
}, [
  submitted,
  finalized,
  competitionData.competitionType,
  competitionData.roomCode,
  competitionData.room_code
])


  return (
    <div className="typing-page">

      <header className="typing-header">
        <div>
          <h1>BLIND TYPE</h1>
          <p>Typing Competition</p>
          
        </div>

        <span className={`status-badge ${
          status === 'In Progress' ? 'active' : ''
        }`}>
          {status}
        </span>
      </header>

      <main className="typing-container">

        <section className="typing-info">
          <div className="info-card">
            <span>TIME LEFT</span>
            <h2>{formatTime(timeLeft)}</h2>
          </div>

          <div className="info-card">
            <span>ROUND</span>
            <h2>Round 2</h2>
          </div>
        </section>

        {isConductor && status === 'Waiting' && (
  <section className="conductor-panel">
    <h2>Conductor Control</h2>
    <p>Start the competition when participants are ready.</p>

    <button className="start-button" onClick={startRound}>
      Start Competition
    </button>
  </section>
)}
        


        <section className="typing-card">
          <h2>Blind Typing Area</h2>

          <p className="typing-instruction">
            Type the content provided by the conductor.
            Your characters will remain hidden.
          </p>
          <div className="passage-box">
  <h3>Typing Passage</h3>
  <p>{passage}</p>
</div>
{!isConductor && (
  <>
    <textarea
      className="hidden-typing-input"
      placeholder={
        status === 'Waiting'
          ? 'Waiting for competition...'
          : submitted
            ? 'Submission completed.'
            : 'Start typing here...'
      }
      value={typedText}
      onChange={handleTypingChange}
      disabled={status !== 'In Progress'}
      autoComplete="off"
      autoCorrect="off"
      spellCheck="false"
      aria-label="Hidden typing input"
      onPaste={e => e.preventDefault()}
      onCopy={e => e.preventDefault()}
      onCut={e => e.preventDefault()}
      onDrop={e => e.preventDefault()}
      onContextMenu={e => e.preventDefault()}
    />

    <p className="character-count">
      Characters entered: {typedText.length}
    </p>
  </>
)}
        {results && (
  <div className="review-layout">

    <div className="comparison-panel">
      <h2>Typing Error Review</h2>

      <div className="comparison-text">
        {renderTypedComparison(passage, typedText)}
      </div>

      <div className="comparison-legend">
        <span className="correct-char">Correct</span>
        <span className="wrong-char">Wrong</span>
        <span className="missing-char">Missing</span>
      </div>
    </div>

    <div className="results-panel">
      <h2>Practice Results</h2>
      <p>Total Characters: {results.totalCharacters}</p>
      <p>Typed Characters: {results.typedCharacters}</p>
      <p>Correct Characters: {results.correctCharacters}</p>
      <p>Wrong Characters: {results.wrongCharacters}</p>
      <p>Untyped Characters: {results.untypedCharacters}</p>
      <p>Corrected Mistakes: {results.correctedMistakes}</p>
      <h3>Accuracy: {results.accuracy}%</h3>
      <p>
  Time Taken: {formatTime(results.completionTime)}
</p>

<p>
  Total Allowed Time: {formatTime(TOTAL_TIME)}
</p>

<p>
  Gross WPM: {results.grossWPM}
</p>

<p>
  Net WPM: {results.netWPM}
</p>

  <div className="speed-review-panel">
    <h2>Speed Verification</h2>

    <p>
      Speed Rate: {results.speedRate} CPM
    </p>

    <p>
      Status: {speedReview}
    </p>

    {suspiciousReasons.length > 0 ? (
      <ul>
        {suspiciousReasons.map((reason, index) => (
          <li key={index}>{reason}</li>
        ))}
      </ul>
    ) : (
      <p>No automatic speed warnings.</p>
    )}
  </div>
  

    
<p>
  Speed Eligibility: {
    results.speedEligible ? 'Eligible' : 'Not Eligible'
  }
</p>

<p>
  Speed Rate: {results.speedRate} CPM
</p>

<p>
  Speed Points: {results.speedPoints ?? 'Pending'}
</p>

<p>
  Final Score: {results.finalScore ?? 'Pending'}
</p>
    </div>

  </div>
)}

          {status === 'In Progress' && (
            <button className="submit-button" onClick={submitRound}>
              Stop & Submit
            </button>
          )}

          {submitted && (
            
            <div className="submission-message">
              Competition submitted successfully!
              <p>Your result will be calculated in the next step.</p>
            </div>
          )}

        </section>
        
{isConductor &&
 competitionData.competitionType === 'official' &&
 !finalized && (
  <section className="conductor-panel">
    <h2>Final Competition Results</h2>

    <p>
      Participants can submit their results.
      You do not need to participate in typing.
    </p>

    <button
      className="finalize-button"
      onClick={finalizeAndLoadResults}
      disabled={finalisationStatus === 'Processing'}
    >
      {finalisationStatus === 'Processing'
        ? 'Finalising...'
        : 'Finalize Results'}
    </button>
  </section>
)}

     
{isConductor && finalized && finalResults && (
  <section className="final-results-section">
    <h2>Official Final Leaderboard</h2>

    <p>
      Total Participants: {finalResults.length}
    </p>

    <div className="final-results-table-wrapper">
      <table className="final-results-table">
        <thead>
          <tr>
            <th>Rank</th>
            <th>Name</th>
            <th>Registration No.</th>
            <th>Branch</th>
            <th>Section</th>
            <th>Accuracy</th>
            <th>Net WPM</th>
            <th>Final Score</th>
            <th>Time Taken</th>
            <th>Manual Errors</th>
            <th>Corrections</th>
          </tr>
        </thead>

        <tbody>
          {finalResults.map((person, index) => (
            <tr key={person.participant_id || index}>
              <td>{person.rank}</td>
              <td>{person.participant_name}</td>
              <td>{person.registration_number || '-'}</td>
              <td>{person.branch || '-'}</td>
              <td>{person.section || '-'}</td>
              <td>{person.accuracy}%</td>
              <td>{person.net_wpm}</td>
              <td>{person.final_score ?? '-'}</td>
              <td>
                {formatTime(
                  Math.round(person.completion_time)
                )}
              </td>
              <td>{person.manual_errors}</td>
              <td>{person.mistake_corrections}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  </section>
)}
       {finalized && finalResults && (
  <section className="final-results-panel">

    <h2>
      {isConductor
        ? 'Final Competition Leaderboard'
        : 'Your Final Competition Result'}
    </h2>

    <p>
      Total Participants: {finalResults.length}
    </p>

    <div className="leaderboard-table-wrapper">

      <table className="leaderboard-table">

        <thead>
          <tr>
            <th>Rank</th>
            <th>Participant</th>
            <th>Registration No.</th>
            <th>Branch</th>
            <th>Section</th>
            <th>Accuracy</th>
            <th>Score</th>
            <th>Time Taken</th>
            <th>Corrections</th>
            <th>Speed Points Eligible</th>
          </tr>
        </thead>

        <tbody>
          {finalResults.map((student) => (
            <tr key={student.rank + student.registration_number}>

              <td>{student.rank}</td>

              <td>{student.participant_name}</td>

              <td>{student.registration_number || '-'}</td>

              <td>{student.branch || '-'}</td>

              <td>{student.section || '-'}</td>

              <td>{student.accuracy}%</td>

              <td>{student.final_score}</td>

              <td>
                {formatResultTime(student.completion_time)}
              </td>

              <td>{student.mistake_corrections}</td>

              <td>
                {student.speed_eligible ? 'Yes' : 'No'}
              </td>

            </tr>
          ))}
        </tbody>

      </table>

    </div>

  </section>
)}
        <p className="demo-notice">
          Timer currently runs locally. Backend synchronization
          will be implemented later.
        </p>

        <Link to="/dashboard">← Back to Dashboard</Link>

      </main>
    </div>
  )


}



export default TypingCompetition


