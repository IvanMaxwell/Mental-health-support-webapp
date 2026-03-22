import { useState, useEffect } from 'react'
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from 'recharts'
import { moodAPI, chatAPI } from '../../api'

const EMOTION_MAP = {
  5: { label: 'Great', emoji: '😊' },
  4: { label: 'Good', emoji: '😀' },
  3: { label: 'Neutral', emoji: '😐' },
  2: { label: 'Low', emoji: '😟' },
  1: { label: 'Very Low', emoji: '😭' }
}

export default function MoodGraph() {
  const [data, setData] = useState([])
  const [insight, setInsight] = useState('')
  const [loading, setLoading] = useState(true)
  const [peakEmotion, setPeakEmotion] = useState(null)

  useEffect(() => {
    async function load() {
      try {
        const res = await moodAPI.graph(7) // last 7 days
        const formatted = res.data.map(d => ({
          date: new Date(d.date).toLocaleDateString('en-GB', { weekday: 'short' }),
          score: d.avg_score
        }))
        setData(formatted)

        // Determine peak (most frequent or highest volume) from raw list to be accurate
        const listRes = await moodAPI.list()
        const recent = listRes.data.slice(0, 15) // last 15 entries
        if (recent.length > 0) {
           const counts = {}
           recent.forEach(r => counts[r.mood_score] = (counts[r.mood_score] || 0) + 1)
           const peakScore = Object.keys(counts).reduce((a, b) => counts[a] > counts[b] ? a : b)
           const emotion = EMOTION_MAP[peakScore]?.label || 'Neutral'
           setPeakEmotion(emotion)

           // Ask Chatbot for insight
           const prompt = `My most frequent mood recently has been "${emotion}". Can you give me a very short 2-3 sentence insight or tip on how to navigate or embrace this overall emotion?`
           const chatRes = await chatAPI.send({ message: prompt, analyze_emotion: false })
           setInsight(chatRes.data.response)
        } else {
           setInsight("You haven't logged enough moods yet! Keep logging to see insights.")
        }

      } catch (e) {
        console.error(e)
        setInsight("Unable to generate insight at the moment.")
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  return (
    <div style={{ minHeight: '100vh', padding: '40px 20px', display: 'flex', justifyContent: 'center', boxSizing: 'border-box' }}>
      
      <div style={{ width: '100%', maxWidth: '1000px', display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '30px', margin: '0 auto', paddingBottom: '100px', paddingTop: '40px' }}>
        
        {/* Left column: Graph */}
        <div style={{ 
          background: 'rgba(255, 255, 255, 0.5)', borderRadius: '40px', padding: '30px',
          border: '1px solid rgba(255, 255, 255, 0.8)', boxShadow: '0 8px 32px 0 rgba(31, 38, 135, 0.1)',
          display: 'flex', flexDirection: 'column'
        }}>
          <h2 style={{ fontSize: '24px', fontWeight: '500', color: '#4A3D54', marginBottom: '20px', fontFamily: 'serif' }}>Mood Trend (7 Days)</h2>
          
          <div style={{ flex: 1, minHeight: '300px' }}>
            {data.length === 0 ? (
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', color: '#666' }}>No data logged this week.</div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(0,0,0,0.05)" />
                  <XAxis dataKey="date" tick={{ fill: '#666', fontSize: 12 }} axisLine={false} tickLine={false} />
                  <YAxis domain={[1, 5]} ticks={[1,2,3,4,5]} tickFormatter={val => EMOTION_MAP[val]?.emoji || val} tick={{ fontSize: 20 }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={{ borderRadius: '15px', border: 'none', background: 'rgba(255,255,255,0.9)' }} />
                  <Line type="monotone" dataKey="score" stroke="#9E8CAA" strokeWidth={4} dot={{ r: 6, fill: '#654B7C' }} activeDot={{ r: 8 }} />
                </LineChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>

        {/* Right column: Insight Column */}
        <div style={{ 
          background: 'rgba(200, 185, 210, 0.8)', borderRadius: '40px', padding: '30px',
          display: 'flex', flexDirection: 'column', gap: '20px',
          border: '1px solid rgba(255,255,255,0.4)', boxShadow: '0 8px 32px 0 rgba(31, 38, 135, 0.1)'
        }}>
          <h2 style={{ fontSize: '24px', fontWeight: '500', color: '#4A3D54', margin: 0, fontFamily: 'serif' }}>Insights</h2>
          
          <div style={{ background: '#FFFFFF', borderRadius: '25px', padding: '20px', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '10px' }}>
             <span style={{ fontSize: '14px', color: '#666', fontWeight: 600 }}>Peak Emotion</span>
             <span style={{ fontSize: '24px', color: '#4A3D54', fontWeight: 'bold' }}>{peakEmotion || '...'}</span>
          </div>

          <div style={{ background: '#FFFFFF', borderRadius: '25px', padding: '20px', flex: 1 }}>
             <span style={{ fontSize: '14px', color: '#666', fontWeight: 600, display: 'block', marginBottom: '10px' }}>Chatbot Suggestion</span>
             {loading ? (
                <div style={{ color: '#888', fontStyle: 'italic', fontSize: '14px', lineHeight: '1.6' }}>Analyzing your mood patterns and generating an insight...</div>
             ) : (
                <div style={{ color: '#4A3D54', fontSize: '15px', lineHeight: '1.6' }}>{insight}</div>
             )}
          </div>

        </div>
        
      </div>
      
    </div>
  )
}
