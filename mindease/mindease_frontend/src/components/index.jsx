import { Navigate, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import navBg from '../../asset/628b71f7aa0502732aa32c03ac434a39 3.png'

export function BottomNavigation() {
  const location = useLocation();
  const nav = useNavigate();
  
  const pages = [
    { id: 'home', path: '/home', label: 'home' },
    { id: 'journal', path: '/journal', label: 'journal' },
    { id: 'tasks', path: '/tasks', label: 'tasks' },
    { id: 'chat', path: '/chat', label: 'chat' },
    { id: 'dump', path: '/photos', label: 'dump' },
    { id: 'analysis', path: '/analysis/input', label: 'analysis' }
  ];

  const currentIndex = pages.findIndex(p => location.pathname.startsWith(p.path.split('/')[1] === 'analysis' ? '/analysis' : p.path));
  const idx = currentIndex >= 0 ? currentIndex : 0;
  const activePage = pages[idx];

  const goNext = () => nav(pages[(idx + 1) % pages.length].path);
  const goPrev = () => nav(pages[(idx - 1 + pages.length) % pages.length].path);

  const percentage = pages.length > 1 ? (idx / (pages.length - 1)) * 100 : 0;

  return (
    <div style={{
      position: 'fixed', bottom: '20px', left: '50%', transform: 'translateX(-50%)',
      display: 'flex', gap: '15px', alignItems: 'center', zIndex: 1000, width: '95%', maxWidth: '500px'
    }}>
      {/* Main Sliding Navigation Bar */}
      <div style={{
        flex: 1, height: '55px', borderRadius: '30px', 
        background: `url("${navBg}") center/cover, linear-gradient(90deg, #9b7eb2, #c5a4cb)`,
        border: '1px solid rgba(255, 255, 255, 0.4)', boxShadow: '0 8px 32px 0 rgba(31, 38, 135, 0.2)',
        position: 'relative', overflow: 'hidden'
      }}>
        
        {/* Track for sliding */}
        <div style={{ position: 'absolute', top: '4px', bottom: '4px', left: '4px', right: '4px' }}>
          
          {/* The sliding active pill UI representation with inset buttons */}
          <div style={{
            position: 'absolute', left: `${percentage}%`, transform: `translateX(-${percentage}%)`,
            height: '100%',
            background: 'rgba(255, 255, 255, 0.6)', backdropFilter: 'blur(12px)',
            borderRadius: '25px', color: '#444', fontWeight: '500', fontSize: '16px',
            display: 'flex', alignItems: 'center', justifyContent: 'space-between', zIndex: 1, 
            border: '1px solid rgba(255,255,255,0.7)', padding: '4px', minWidth: '160px',
            transition: 'all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1)'
          }}>
            <button onClick={() => nav(-1)} style={{ background: 'rgba(255,255,255,0.4)', border: 'none', borderRadius: '50%', color: '#444', width: '38px', height: '38px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '20px', cursor: 'pointer' }} title="Go Back">‹</button>
            
            <span style={{ padding: '0 12px', userSelect: 'none' }}>{activePage.label}</span>

            <button onClick={goNext} style={{ background: 'rgba(255,255,255,0.4)', border: 'none', borderRadius: '50%', color: '#444', width: '38px', height: '38px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '20px', cursor: 'pointer' }} title="Next Page">›</button>
          </div>

        </div>
      </div>

      {/* Dedicated Home Button */}
      <button onClick={() => nav('/home')} style={{
        width: '50px', height: '50px', borderRadius: '15px', background: 'rgba(255,255,255,0.4)',
        border: '1px solid rgba(255,255,255,0.6)', cursor: 'pointer', backdropFilter: 'blur(10px)', 
        display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0
      }}>
        <svg fill="white" width="24px" height="24px" viewBox="0 0 24 24"><path d="M12 3l9 9h-3v8h-4v-6h-4v6H6v-8H3l9-9z"/></svg>
      </button>
    </div>
  )
}

export function ProtectedRoute({ children }) {
  const { token } = useAuth()
  if (!token) return <Navigate to="/login" replace />
  return (
    <div style={{ paddingBottom: '90px', minHeight: '100vh' }}>
      {children}
      <BottomNavigation />
    </div>
  )
}

// ── Shared styles ─────────────────────────────────────────────────────────────
export const S = {
  page: { minHeight: '100vh', padding: '20px', maxWidth: '800px', margin: '0 auto' },
  card: { background: 'white', borderRadius: 'var(--radius)', padding: '20px', boxShadow: 'var(--card-shadow)', marginBottom: '16px' },
  gradientBtn: {
    background: 'var(--gradient)', color: 'white', border: 'none',
    padding: '12px 24px', borderRadius: '25px', cursor: 'pointer',
    fontWeight: 600, fontSize: '14px', width: '100%', marginTop: '8px'
  },
  input: {
    width: '100%', border: '2px solid #e0e0e0', borderRadius: '8px',
    padding: '10px 14px', fontSize: '14px', marginBottom: '10px', outline: 'none'
  },
  label: { fontSize: '13px', fontWeight: 600, color: '#555', display: 'block', marginBottom: '4px' },
  error: { color: '#e53e3e', fontSize: '13px', marginTop: '8px' },
  title: { fontSize: '22px', fontWeight: 700, color: '#333', marginBottom: '16px' },
}

export function Navbar() {
  const { user, logout } = useAuth()
  return (
    <nav style={{
      background: 'rgba(255,255,255,0.1)', backdropFilter: 'blur(10px)', color: 'white', padding: '14px 20px',
      display: 'flex', justifyContent: 'space-between', alignItems: 'center',
      borderBottom: '1px solid rgba(255,255,255,0.2)'
    }}>
      <span style={{ fontWeight: 700, fontSize: '18px' }}>💬 MindEase</span>
      <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
        <span style={{ fontSize: '13px', opacity: 0.9 }}>{user?.username}</span>
        <button onClick={logout} style={{
          background: 'rgba(255,255,255,0.3)', border: 'none', color: 'white',
          padding: '6px 14px', borderRadius: '20px', cursor: 'pointer', fontSize: '13px'
        }}>Logout</button>
      </div>
    </nav>
  )
}
