import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Home() {
  const { user } = useAuth()
  const nav = useNavigate()
  const [time, setTime] = useState(new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}))
  
  useEffect(() => { 
    const i = setInterval(() => setTime(new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})), 60000)
    return () => clearInterval(i) 
  }, [])

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', paddingBottom: '100px' }}>
      <h1 style={{ color: '#3A2E44', fontSize: '32px', fontWeight: '500', marginBottom: '10px', fontFamily: 'serif' }}>{time}</h1>
      <h2 style={{ color: '#4A3D54', fontSize: '24px', fontWeight: '400', marginBottom: '40px', fontFamily: 'serif' }}>Welcome back, {user?.username || 'friend'}</h2>
      
      <button onClick={() => nav('/mood/log')} style={{
        background: 'rgba(255, 255, 255, 0.4)', backdropFilter: 'blur(10px)',
        border: '1px solid rgba(255,255,255,0.6)', borderRadius: '30px',
        padding: '20px 60px', fontSize: '20px', color: '#4A3D54', fontFamily: 'serif',
        cursor: 'pointer', boxShadow: '0 8px 32px 0 rgba(31, 38, 135, 0.1)',
        transition: 'transform 0.2s ease',
      }}
      onMouseEnter={(e) => e.currentTarget.style.transform = 'scale(1.05)'}
      onMouseLeave={(e) => e.currentTarget.style.transform = 'scale(1)'}
      >
        Log Mood
      </button>
    </div>
  )
}
