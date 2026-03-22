import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { authAPI } from '../api'
import { setAuthToken } from '../api/axios'

export function Login() {
  const [form, setForm] = useState({ username: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { login } = useAuth()
  const nav = useNavigate()

  const handleSubmit = async () => {
    setLoading(true); setError('')
    try {
      const { data } = await authAPI.login(form)
      setAuthToken(data.access)
      const profile = await authAPI.profile()
      login(data.access, profile.data)
      nav('/home') 
    } catch {
      setError('Invalid username or password.')
    } finally { setLoading(false) }
  }

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '20px' }}>
      <div className="glass-panel" style={{ width: '100%', maxWidth: '360px', padding: '40px 30px', display: 'flex', flexDirection: 'column', gap: '20px', alignItems: 'center' }}>
        <h1 style={{ fontSize: '24px', fontWeight: '500', marginBottom: '10px' }}>welcome</h1>
        
        <div style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: '15px' }}>
          <input 
            className="glass-input" 
            value={form.username} 
            onChange={e => setForm({...form, username: e.target.value})} 
            placeholder="username" 
          />
          <input 
            className="glass-input" 
            type="password" 
            value={form.password} 
            onChange={e => setForm({...form, password: e.target.value})}
            onKeyDown={e => e.key === 'Enter' && handleSubmit()} 
            placeholder="password" 
          />
        </div>
        
        {error && <p style={{ color: '#ffb3b3', fontSize: '14px', width: '100%', textAlign: 'center' }}>{error}</p>}
        
        <button className="glass-button" onClick={handleSubmit} disabled={loading} style={{ marginTop: '10px' }}>
          {loading ? 'loading...' : 'login'}
        </button>
        
        <div style={{ display: 'flex', justifyContent: 'space-between', width: '100%', fontSize: '14px', marginTop: '10px' }}>
          <span style={{ cursor: 'pointer', opacity: 0.8 }}>forgot password ?</span>
          <Link to="/register" style={{ color: 'var(--text-light)', textDecoration: 'none', fontWeight: '500' }}>sign up →</Link>
        </div>
      </div>
    </div>
  )
}

export function Register() {
  const [form, setForm] = useState({ username: '', email: '', password: '', password2: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const nav = useNavigate()

  const handleSubmit = async () => {
    setLoading(true); setError('')
    try {
      await authAPI.register(form)
      nav('/login')
    } catch (e) {
      const msg = e.response?.data
      setError(JSON.stringify(msg) || 'Registration failed.')
    } finally { setLoading(false) }
  }

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '20px' }}>
      <div className="glass-panel" style={{ width: '100%', maxWidth: '360px', padding: '40px 30px', display: 'flex', flexDirection: 'column', gap: '20px', alignItems: 'center' }}>
        <h1 style={{ fontSize: '24px', fontWeight: '500', marginBottom: '10px' }}>welcome</h1>
        
        <div style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: '15px' }}>
          <input 
            className="glass-input" 
            value={form.username} 
            onChange={e => setForm({...form, username: e.target.value})} 
            placeholder="username" 
          />
          <input 
            className="glass-input" 
            type="email" 
            value={form.email} 
            onChange={e => setForm({...form, email: e.target.value})} 
            placeholder="email" 
          />
          <input 
            className="glass-input" 
            type="password" 
            value={form.password} 
            onChange={e => setForm({...form, password: e.target.value})} 
            placeholder="password" 
          />
          <input 
            className="glass-input" 
            type="password" 
            value={form.password2} 
            onChange={e => setForm({...form, password2: e.target.value})} 
            placeholder="confirm password" 
          />
        </div>
        
        {error && <p style={{ color: '#ffb3b3', fontSize: '14px', width: '100%', textAlign: 'center' }}>{error}</p>}
        
        <button className="glass-button" onClick={handleSubmit} disabled={loading} style={{ marginTop: '10px' }}>
          {loading ? 'creating...' : 'sign up'}
        </button>
        
        <div style={{ display: 'flex', justifyContent: 'center', width: '100%', fontSize: '14px', marginTop: '10px' }}>
          <span style={{ opacity: 0.8, marginRight: '8px' }}>or login with</span>
          <Link to="/login" style={{ color: 'var(--text-light)', textDecoration: 'none', fontWeight: '500' }}>Login</Link>
        </div>
      </div>
    </div>
  )
}
