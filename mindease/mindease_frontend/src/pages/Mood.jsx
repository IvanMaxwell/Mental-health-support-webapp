import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from 'recharts'
import { Navbar, S } from '../components'
import { moodAPI } from '../api'

const MOODS = [
  { score: 1, label: 'Very Low', emoji: '😔' },
  { score: 2, label: 'Low',      emoji: '😕' },
  { score: 3, label: 'Neutral',  emoji: '😐' },
  { score: 4, label: 'Good',     emoji: '🙂' },
  { score: 5, label: 'Great',    emoji: '😄' },
]

export function MoodLog() {
  const [score, setScore] = useState(3)
  const [note, setNote] = useState('')
  const [photo, setPhoto] = useState(null)
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState(false)
  const nav = useNavigate()

  const submit = async () => {
    setLoading(true)
    try {
      const fd = new FormData()
      fd.append('mood_score', score)
      fd.append('note', note)
      if (photo) fd.append('photo', photo)
      await moodAPI.create(fd)
      setSuccess(true)
      setTimeout(() => nav('/home'), 1200)
    } catch { setLoading(false) }
  }

  return (
    <div>
      <Navbar />
      <div style={S.page}>
        <h2 style={S.title}>How are you feeling?</h2>
        <div style={S.card}>
          <div style={{ display: 'flex', justifyContent: 'space-around', marginBottom: '20px' }}>
            {MOODS.map(m => (
              <button key={m.score} onClick={() => setScore(m.score)} style={{
                background: score === m.score ? 'var(--gradient)' : '#f0f0f0',
                color: score === m.score ? 'white' : '#555',
                border: 'none', borderRadius: '12px', padding: '12px 10px',
                cursor: 'pointer', textAlign: 'center', minWidth: '55px'
              }}>
                <div style={{ fontSize: '22px' }}>{m.emoji}</div>
                <div style={{ fontSize: '10px', marginTop: '4px' }}>{m.label}</div>
              </button>
            ))}
          </div>
          <label style={S.label}>Add a note (optional)</label>
          <textarea value={note} onChange={e => setNote(e.target.value)}
            placeholder="What's on your mind?"
            style={{ ...S.input, height: '90px', resize: 'vertical' }} />
          <label style={S.label}>Add a photo (optional)</label>
          <input type="file" accept="image/*" onChange={e => setPhoto(e.target.files[0])}
            style={{ marginBottom: '12px', fontSize: '13px' }} />
          {success
            ? <div style={{ textAlign: 'center', color: 'green', padding: '12px' }}>✓ Mood logged!</div>
            : <button style={S.gradientBtn} onClick={submit} disabled={loading}>{loading ? 'Saving...' : 'Log Mood'}</button>
          }
        </div>
      </div>
    </div>
  )
}

export function MoodGraph() {
  const [data, setData] = useState([])
  const [days, setDays] = useState(30)

  useEffect(() => {
    moodAPI.graph(days).then(r => setData(r.data)).catch(() => {})
  }, [days])

  return (
    <div>
      <Navbar />
      <div style={S.page}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <h2 style={{ ...S.title, marginBottom: 0 }}>Mood Over Time</h2>
          <select value={days} onChange={e => setDays(Number(e.target.value))}
            style={{ border: '2px solid #e0e0e0', borderRadius: '8px', padding: '6px 10px', fontSize: '13px' }}>
            {[7,14,30,90].map(d => <option key={d} value={d}>Last {d} days</option>)}
          </select>
        </div>
        <div style={S.card}>
          {data.length === 0
            ? <p style={{ textAlign: 'center', color: '#aaa', padding: '40px' }}>No mood data yet. Log your first mood!</p>
            : <ResponsiveContainer width="100%" height={280}>
                <LineChart data={data}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                  <YAxis domain={[1,5]} ticks={[1,2,3,4,5]} tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v) => [v.toFixed(1), 'Avg Mood']} />
                  <Line type="monotone" dataKey="avg_score" stroke="#667eea" strokeWidth={2} dot={{ r: 4 }} />
                </LineChart>
              </ResponsiveContainer>
          }
        </div>
      </div>
    </div>
  )
}
