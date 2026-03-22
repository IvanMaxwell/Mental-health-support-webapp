import { useState, useRef, useEffect } from 'react'
import { chatAPI } from '../api'

export default function Chat() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  const bottomRef = useRef(null)

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages])

  const send = async () => {
    const text = input.trim()
    if (!text || loading) return
    setInput('')
    setMessages(prev => [...prev, { role: 'user', content: text }])
    setLoading(true)
    try {
      const { data } = await chatAPI.send({ message: text, session_id: sessionId, analyze_emotion: true })
      setSessionId(data.session_id)
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.response,
        crisis: data.crisis_flagged,
        emotion: data.emotion?.emotions?.[0] || null,
      }])
    } catch {
      setMessages(prev => [...prev, { role: 'assistant', content: "I'm having trouble connecting right now. Try again in a moment 💙" }])
    } finally { setLoading(false) }
  }

  return (
    <div style={{ minHeight: '100vh', padding: '40px 20px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
      
      {/* Outer White Container representing the app's inner UI window */}
      <div style={{ 
        width: '100%', maxWidth: '900px', height: '80vh', 
        background: '#FFFFFF', borderRadius: '40px', 
        border: '10px solid rgba(255,255,255,0.4)', backgroundClip: 'padding-box',
        boxShadow: '0 10px 40px rgba(0,0,0,0.1)', display: 'flex', flexDirection: 'column',
        padding: '30px', position: 'relative'
      }}>
        
        {/* Chat History Area */}
        <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '30px', paddingBottom: '20px', paddingRight: '10px' }}>
          
          {messages.map((m, i) => {
            const isUser = m.role === 'user';
            return (
              <div key={i} style={{ display: 'flex', width: '100%', justifyContent: isUser ? 'flex-start' : 'flex-end' }}>
                <div style={{
                  maxWidth: '55%', 
                  padding: '24px', 
                  background: isUser ? '#C3AACE' : '#9E86A8',
                  color: isUser ? '#333' : '#FFF',
                  borderRadius: '20px',
                  fontSize: '14px', 
                  lineHeight: '1.6',
                  whiteSpace: 'pre-wrap',
                }}>
                  {m.content}
                  {m.emotion && <div style={{ marginTop: '8px', fontSize: '12px', opacity: 0.7, fontStyle: 'italic' }}>feeling {m.emotion}</div>}
                </div>
              </div>
            )
          })}

          {loading && (
             <div style={{ display: 'flex', justifyContent: 'flex-start' }}>
               <div style={{ padding: '8px 24px', borderRadius: '20px', background: '#D3C5DF', color: '#333', fontSize: '24px', fontWeight: 'bold', letterSpacing: '4px' }}>
                 .....
               </div>
             </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Input Area */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '15px', marginTop: '20px' }}>
          <input 
            value={input} 
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && send()}
            placeholder="how you doing today?"
            style={{ 
              flex: 1, border: 'none', background: '#D3C5DF', 
              borderRadius: '30px', padding: '15px 30px', fontSize: '18px',
              fontFamily: 'inherit', color: '#555', outline: 'none',
              textAlign: 'right' 
            }} 
          />
          <button 
            onClick={send} 
            disabled={loading} 
            style={{
              width: '50px', height: '50px', borderRadius: '50%', 
              background: '#D3C5DF', color: '#555', border: 'none', 
              cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: '24px', flexShrink: 0
            }}
          >
            +
          </button>
        </div>

      </div>

    </div>
  )
}
