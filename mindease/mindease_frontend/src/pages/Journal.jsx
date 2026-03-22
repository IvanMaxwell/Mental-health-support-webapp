import { useState, useEffect } from 'react'
import { journalAPI } from '../api'

export default function Journal() {
  const [entries, setEntries] = useState([
    { id: 'mock1', created_at: '2025-01-26T00:00:00Z', content: 'Well-designed UI/UX increases efficiency by guiding users smoothly through tasks, builds trust in the product or brand, and ultimately leads to higher customer loyalty. It is widely used across industries such as e-commerce, education, healthcare, entertainment, and productivity tools, making digital products more user-friendly and impactful in everyday life.' },
    { id: 'mock2', created_at: '2025-01-02T00:00:00Z', content: 'Well-designed UI/UX increases efficiency by guiding users smoothly through tasks, builds trust in the product or brand, and ultimately leads to higher customer loyalty. It is widely used across industries such as e-commerce, education, healthcare, entertainment, and productivity tools, making digital products more user-friendly and impactful in everyday life.' }
  ])
  const [form, setForm] = useState({ title: '', content: '' })
  const [loading, setLoading] = useState(false)

  const load = () => journalAPI.list().then(r => setEntries(r.data)).catch(() => {})
  useEffect(() => { load() }, [])

  const submit = async () => {
    if (!form.content.trim()) return
    setLoading(true)
    try {
      await journalAPI.create(form)
      setForm({ title: '', content: '' })
      load()
    } finally { setLoading(false) }
  }

  const today = "19-02-2025" // new Date().toLocaleDateString('en-GB').replace(/\//g, '-')

  return (
    <div style={{ minHeight: '100vh', padding: '40px 20px', display: 'flex', justifyContent: 'center', boxSizing: 'border-box' }}>
      
      <div style={{ width: '100%', maxWidth: '1100px', display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '30px', margin: '0 auto', paddingBottom: '100px' }}>
        
        {/* Left column: New Entry */}
        <div style={{ 
          background: '#FFFFFF', borderRadius: '40px', padding: '30px',
          border: '15px solid rgba(200, 185, 210, 0.9)', 
          backgroundClip: 'padding-box', display: 'flex', flexDirection: 'column'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
            <h2 style={{ fontSize: '28px', fontWeight: '500', color: '#4A3D54', margin: 0, paddingLeft: '10px' }}>{today}</h2>
            <button onClick={submit} disabled={loading} style={{
              background: '#C8B9D2', border: 'none', color: '#4A3D54', fontWeight: '600',
              padding: '8px 20px', borderRadius: '20px', cursor: 'pointer'
            }}>
              {loading ? 'saving...' : 'Save'}
            </button>
          </div>
          
          <div style={{ 
            flex: 1, background: '#CDC1D6', borderRadius: '20px', padding: '10px 20px', position: 'relative'
          }}>
            {/* Lined notepad effect container */}
            <div style={{ 
              position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, 
              background: 'repeating-linear-gradient(transparent, transparent 49px, #9E8CAA 49px, #9E8CAA 50px)',
              pointerEvents: 'none', borderRadius: '20px'
            }} />
            
            <textarea 
              style={{ 
                width: '100%', height: '100%', minHeight: '400px',
                background: 'transparent', border: 'none', resize: 'none', 
                outline: 'none', fontSize: '20px', color: '#4A3D54', 
                lineHeight: '50px', padding: '0 10px', fontFamily: 'inherit'
              }}
              placeholder="hey diary....   start typing" 
              value={form.content}
              onChange={e => setForm({...form, content: e.target.value})} 
            />
          </div>
        </div>

        {/* Right column: Past Entries Wrapper */}
        <div style={{ 
          background: 'rgba(200, 185, 210, 0.9)', borderRadius: '40px', padding: '25px',
          display: 'flex', flexDirection: 'column', gap: '20px', maxHeight: 'calc(100vh - 80px)', overflowY: 'auto'
        }}>
          {entries.map((e, index) => (
            <div key={e.id || index} style={{ 
              background: '#EAE1EE', borderRadius: '20px', padding: '20px',
              display: 'flex', flexDirection: 'column', alignItems: 'center', textCenter: 'center'
            }}>
              <span style={{ fontSize: '16px', fontWeight: '600', color: '#4A3D54', marginBottom: '15px' }}>
                {new Date(e.created_at).toLocaleDateString('en-GB').replace(/\//g, '-')}
              </span>
              <p style={{ fontSize: '12px', lineHeight: '1.6', color: '#564963', textAlign: 'center' }}>
                {e.content}
              </p>
            </div>
          ))}
        </div>
        
      </div>
      
    </div>
  )
}
