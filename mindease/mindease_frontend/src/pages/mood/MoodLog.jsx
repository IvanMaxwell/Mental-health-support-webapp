import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { moodAPI } from '../../api'

export default function MoodLog() {
  const nav = useNavigate()
  const [time, setTime] = useState(new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}))
  
  useEffect(() => { 
    const i = setInterval(() => setTime(new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})), 60000)
    return () => clearInterval(i) 
  }, [])

  const emotions = [
    { score: 5, emoji: '😊', color: '#DCD4E2', label: 'Great' },
    { score: 4, emoji: '😀', color: '#654B7C', label: 'Good' },
    { score: 3, emoji: '😐', color: '#88688E', label: 'Neutral' },
    { score: 2, emoji: '😟', color: '#56426C', label: 'Low' },
    { score: 1, emoji: '😭', color: '#3A1F52', label: 'Very Low' },
  ]

  const logMood = async (score) => {
    try {
      const fd = new FormData()
      fd.append('mood_score', score)
      await moodAPI.create(fd)
      nav('/mood/graph')
    } catch (e) {
      console.error(e)
    }
  }

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', alignItems: 'center', paddingTop: '15vh' }}>
      <h1 style={{ color: '#3A2E44', fontSize: '32px', fontWeight: '500', marginBottom: '20px', fontFamily: 'serif' }}>{time}</h1>
      <h2 style={{ color: '#4A3D54', fontSize: '24px', fontWeight: '400', marginBottom: '60px', fontFamily: 'serif' }}>how do you feel today</h2>
      
      <div style={{ display: 'flex', gap: '20px', alignItems: 'center' }}>
        <div style={{ display: 'flex', gap: '5px' }}>
          {emotions.map(e => (
            <button key={e.score} onClick={() => logMood(e.score)} style={{
              width: '80px', height: '80px', borderRadius: '50%', border: 'none',
              background: e.color, fontSize: '40px', cursor: 'pointer',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              boxShadow: '0 4px 15px rgba(0,0,0,0.1)', transition: 'transform 0.2s',
              color: e.color === '#DCD4E2' ? '#333' : '#FFF'
            }}
            onMouseEnter={(ev) => ev.currentTarget.style.transform = 'scale(1.1)'}
            onMouseLeave={(ev) => ev.currentTarget.style.transform = 'scale(1)'}
            title={e.label}
            >
              {e.emoji}
            </button>
          ))}
        </div>
        
        <button onClick={() => nav('/mood/graph')} style={{
          width: '50px', height: '50px', marginLeft: '30px', borderRadius: '12px',
          background: 'rgba(255,255,255,0.7)', border: '1px solid rgba(255,255,255,0.9)',
          fontSize: '24px', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center',
          boxShadow: '0 4px 10px rgba(0,0,0,0.05)'
        }}>
          📈
        </button>
      </div>

    </div>
  )
}
