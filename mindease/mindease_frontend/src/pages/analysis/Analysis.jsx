import { useState, useEffect, useRef } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, Legend, ResponsiveContainer } from 'recharts'
import { S } from '../../components'
import { analysisAPI } from '../../api'

const EMOTION_COLORS = {
  anxiety: '#f6ad55', sadness: '#667eea', joy: '#68d391', anger: '#fc8181',
  fear: '#b794f4', grief: '#4a5568', happiness: '#fbd38d', neutral: '#a0aec0',
}

// ── Layout with unobtrusive tab nav ──────────────────────────────────────────
export function AnalysisLayout() {
  const tabs = [
    { to: '/analysis/input',    label: 'Analyze' },
    { to: '/analysis/graph',    label: 'Graph' },
    { to: '/analysis/calendar', label: 'Calendar' },
  ]
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ display: 'flex', gap: '15px', paddingTop: '20px' }}>
        {tabs.map(t => (
          <NavLink key={t.to} to={t.to} style={({ isActive }) => ({
            padding: '8px 16px', fontSize: '13px', fontWeight: 600, textDecoration: 'none', background: isActive ? 'rgba(255,255,255,0.5)' : 'transparent',
            color: '#4A3D54', borderRadius: '20px', border: '1px solid rgba(255,255,255,0.4)'
          })}>{t.label}</NavLink>
        ))}
      </div>
      <div style={{ width: '100%' }}>
        <Outlet />
      </div>
    </div>
  )
}

// ── Image Layout Match Input Page ──────────────────────────────────────────────
export function AnalysisInput() {
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [recording, setRecording] = useState(false)
  const [audioBlob, setAudioBlob] = useState(null)
  const mediaRef = useRef(null)
  const chunksRef = useRef([])
  const recognitionRef = useRef(null)
  const [transcript, setTranscript] = useState('')

  const audioBufferToWavBlob = (buffer) => {
    const numOfChan = buffer.numberOfChannels, length = buffer.length * numOfChan * 2 + 44
    const out = new ArrayBuffer(length), view = new DataView(out)
    let offset = 0
    const writeString = s => { for (let i = 0; i < s.length; i++, offset++) view.setUint8(offset, s.charCodeAt(i)) }
    writeString('RIFF'); view.setUint32(offset, length - 8, true); offset += 4
    writeString('WAVE'); writeString('fmt '); view.setUint32(offset, 16, true); offset += 4
    view.setUint16(offset, 1, true); offset += 2; view.setUint16(offset, numOfChan, true); offset += 2
    view.setUint32(offset, buffer.sampleRate, true); offset += 4
    view.setUint32(offset, buffer.sampleRate * 2 * numOfChan, true); offset += 4
    view.setUint16(offset, numOfChan * 2, true); offset += 2; view.setUint16(offset, 16, true); offset += 2
    writeString('data'); view.setUint32(offset, length - offset - 4, true); offset += 4
    for (let i = 0; i < buffer.numberOfChannels; i++) {
        let channel = buffer.getChannelData(i), sampleOffset = offset + (i * 2)
        for (let j = 0; j < channel.length; j++) {
            let sample = Math.max(-1, Math.min(1, channel[j]))
            view.setInt16(sampleOffset, sample < 0 ? sample * 0x8000 : sample * 0x7FFF, true)
            sampleOffset += numOfChan * 2
        }
    }
    return new Blob([out], { type: 'audio/wav' })
  }

  const startRecording = async () => {
    setTranscript('')
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    mediaRef.current = new MediaRecorder(stream)
    chunksRef.current = []
    mediaRef.current.ondataavailable = e => chunksRef.current.push(e.data)
    mediaRef.current.onstop = async () => {
      const webmBlob = new Blob(chunksRef.current, { type: 'audio/webm' })
      try {
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)()
        const arrayBuffer = await webmBlob.arrayBuffer()
        const audioBuffer = await audioCtx.decodeAudioData(arrayBuffer)
        const blob = audioBufferToWavBlob(audioBuffer)
        setAudioBlob(blob)
        analyze('audio', blob)
      } catch (e) {
        console.error("WAV conversion failed", e)
      }
    }
    mediaRef.current.start()
    setRecording(true)

    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition
    if (SpeechRec) {
      recognitionRef.current = new SpeechRec()
      recognitionRef.current.continuous = true
      recognitionRef.current.interimResults = true
      recognitionRef.current.onresult = (e) => {
         let finalTranscript = ''
         for (let i = 0; i < e.results.length; i++) finalTranscript += e.results[i][0].transcript
         setTranscript(finalTranscript)
      }
      recognitionRef.current.start()
    }
  }

  const stopRecording = () => {
    mediaRef.current?.stop()
    setRecording(false)
    if (recognitionRef.current) recognitionRef.current.stop()
  }

  const videoRef = useRef(null)
  const imgRef = useRef(null)
  const [videoMode, setVideoMode] = useState('image')
  const [mediaUrl, setMediaUrl] = useState('')

  const handleVideoUpload = (e) => {
    const file = e.target.files[0]
    if (!file) return
    const url = URL.createObjectURL(file)
    setMediaUrl(url)
    const isImage = file.type.startsWith('image/');
    setVideoMode(isImage ? 'image' : 'video')
    
    // Simulate slight delay before analysis
    setTimeout(() => {
      analyze(isImage ? 'image' : 'video', null, url)
    }, 500)
  }

  const analyze = async (type, blobOverride = null, urlOverride = null) => {
    setLoading(true); setResult(null)
    try {
      let res
      if (type === 'text') {
        res = await analysisAPI.text({ text })
      } else if (type === 'audio') {
        const bd = blobOverride || audioBlob;
        if (bd) {
          const fd = new FormData()
          fd.append('file', bd, 'recording.wav')
          fd.append('transcript', transcript)
          res = await analysisAPI.audio(fd)
        }
      } else if (type === 'image' || type === 'video') {
        const video = videoRef.current
        const img = imgRef.current
        const canvas = document.createElement('canvas')
        let frameB64 = null
        
        if (type === 'image' && img) {
            canvas.width = img.naturalWidth
            canvas.height = img.naturalHeight
            canvas.getContext('2d').drawImage(img, 0, 0)
            frameB64 = canvas.toDataURL('image/jpeg', 0.8)
        } else if (video && video.readyState >= 2) {
            canvas.width = video.videoWidth
            canvas.height = video.videoHeight
            canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height)
            frameB64 = canvas.toDataURL('image/jpeg', 0.8)
        }

        if (frameB64) {
            res = await analysisAPI.video({ frame: frameB64 })
        }
      }
      if (res?.data?.result) setResult(res.data.result)
    } catch(e) { console.error(e) } finally { setLoading(false); setText(''); }
  }

  const [time, setTime] = useState(new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}))
  useEffect(() => { const i = setInterval(() => setTime(new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})), 60000); return () => clearInterval(i) }, [])

  return (
    <div style={{ padding: '20px', display: 'flex', flexDirection: 'column', alignItems: 'center', minHeight: '80vh' }}>
       <h1 style={{ color: '#3A2E44', fontSize: '32px', fontWeight: '500', marginBottom: '30px', fontFamily: 'serif' }}>{time}</h1>
       
       <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', width: '100%', maxWidth: '1000px', gap: '30px', paddingBottom: '100px' }}>
          
          {/* Left Column: Text & Audio Interactions */}
          <div style={{ background: '#846D93', borderRadius: '30px', padding: '16px', display: 'flex', flexDirection: 'column', gap: '12px' }}>
             
             {/* Chat History Block */}
             <div style={{ background: '#FFFFFF', borderRadius: '25px', padding: '20px', flex: 1, minHeight: '300px', display: 'flex', flexDirection: 'column', gap: '20px', overflowY: 'auto' }}>
                <div style={{ background: '#BEA8CB', width: '85%', borderRadius: '20px', alignSelf: 'flex-start', padding: '20px', color: '#fff' }}>
                  {loading && <div style={{ fontSize: '18px', fontWeight: 'bold' }}>.....</div>}
                  {result && !loading ? (
                    <div>Analysis Result: {result.emotions?.join(', ')} 
                      <br/> {result.crisis ? "⚠️ Crisis support resources recommended." : ""}
                      {result.top?.map(t => <div key={t.emotion}>{t.emotion}: {(t.score*100).toFixed(0)}%</div>)}
                    </div>
                  ) : (!loading && <span style={{opacity: 0.9}}>Transcripts and text emotions appear here...</span>)}
                </div>
                {transcript && (
                  <div style={{ background: '#846D93', width: '75%', borderRadius: '20px', alignSelf: 'flex-end', padding: '20px', color: '#fff' }}>
                     {transcript}
                  </div>
                )}
             </div>

             {/* Text Input Row */}
             <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
               <input 
                 value={text} onChange={e => setText(e.target.value)}
                 onKeyDown={e => e.key === 'Enter' && analyze('text')}
                 style={{ flex: 1, background: '#D2C4DB', border: 'none', borderRadius: '20px', padding: '12px 20px', fontSize: '15px', outline: 'none', color: '#4A3D54' }}
                 placeholder=""
               />
               <button onClick={() => analyze('text')} style={{ width: '40px', height: '40px', borderRadius: '50%', background: '#D2C4DB', border: 'none', fontSize: '20px', color: '#666', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>+</button>
               <div style={{ width: '25px', height: '25px', borderRadius: '50%', background: '#D2C4DB' }}></div>
             </div>

             {/* Record / Upload Audio Buttons */}
             <div style={{ background: '#FFFFFF', borderRadius: '25px', padding: '10px', display: 'flex', justifyContent: 'center', gap: '15px', marginTop: '4px' }}>
               <button onClick={recording ? stopRecording : startRecording} style={{ flex: 1, maxWidth: '200px', background: '#EDEDED', border: 'none', borderRadius: '20px', padding: '12px 20px', fontSize: '15px', fontWeight: '600', color: recording ? '#fc8181' : '#444', cursor: 'pointer', fontFamily: 'serif' }}>
                 {recording ? 'stop recording' : 'record'}
               </button>
               
               <input type="file" accept="audio/*" id="audio-upload-inline" style={{ display: 'none' }} onChange={(e) => {
                 const file = e.target.files[0]
                 if (file) { setAudioBlob(file); setTranscript(''); setRecording(false); mediaRef.current?.stop(); analyze('audio', file); }
               }} />
               <label htmlFor="audio-upload-inline" style={{ flex: 1, maxWidth: '200px', background: '#EDEDED', borderRadius: '20px', padding: '12px 20px', fontSize: '15px', fontWeight: '600', color: '#444', cursor: 'pointer', fontFamily: 'serif', textAlign: 'center', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                 upload voice
               </label>
             </div>
          </div>

          {/* Right Column: Upload Media */}
          <div style={{ background: '#846D93', borderRadius: '30px', padding: '16px', display: 'flex', flexDirection: 'column' }}>
             <div style={{ background: '#D2C4DB', borderRadius: '25px', padding: '24px', flex: 1, display: 'flex', flexDirection: 'column' }}>
                <div style={{ color: '#444', fontSize: '13px', marginBottom: '10px', fontFamily: 'serif' }}>upload media</div>
                <label style={{ flex: 1, background: '#FFFFFF', borderRadius: '15px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '40px', color: '#888', cursor: 'pointer', position: 'relative', overflow: 'hidden' }}>
                  <input type="file" accept="video/*,image/*" style={{ display: 'none' }} onChange={handleVideoUpload} />
                  {mediaUrl ? (
                     videoMode === 'image' ? <img ref={imgRef} src={mediaUrl} style={{ width: '100%', height: '100%', objectFit: 'contain' }} /> : <video ref={videoRef} src={mediaUrl} autoPlay muted style={{ width: '100%', height: '100%', objectFit: 'contain' }} />
                  ) : '+'}
                </label>
             </div>
          </div>

       </div>
    </div>
  )
}

// ── Emotion Graph ─────────────────────────────────────────────────────────────
export function AnalysisGraph() {
  const [data, setData] = useState({ labels: [], emotions: {} })
  const [days, setDays] = useState(30)
  useEffect(() => { analysisAPI.graph(days).then(r => setData(r.data)).catch(() => {}) }, [days])
  const chartData = data.labels.map((label, i) => {
    const row = { date: label }; Object.entries(data.emotions).forEach(([emotion, values]) => { row[emotion] = values[i] }); return row
  })

  return (
    <div style={S.page}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2 style={{ ...S.title, marginBottom: 0 }}>Emotion Trends</h2>
      </div>
      <div style={{...S.card, maxWidth: '800px', margin: '0 auto'}}>
        {chartData.length === 0
          ? <p style={{ textAlign: 'center', color: '#aaa', padding: '40px' }}>No analysis data yet.</p>
          : <ResponsiveContainer width="100%" height={300}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 10 }} />
                <Tooltip /> <Legend />
                {Object.keys(data.emotions).map(emotion => (
                  <Line key={emotion} type="monotone" dataKey={emotion} stroke={EMOTION_COLORS[emotion] || '#667eea'} strokeWidth={2} dot={false} />
                ))}
              </LineChart>
            </ResponsiveContainer>
        }
      </div>
    </div>
  )
}

// ── Calendar ──────────────────────────────────────────────────────────────────
export function AnalysisCalendar() {
  const [calData, setCalData] = useState({})
  const now = new Date()
  const [year, setYear] = useState(now.getFullYear())
  const [month, setMonth] = useState(now.getMonth() + 1)
  useEffect(() => { analysisAPI.calendar(year, month).then(r => setCalData(r.data)).catch(() => {}) }, [year, month])

  const daysInMonth = new Date(year, month, 0).getDate()
  const firstDay = new Date(year, month - 1, 1).getDay()

  return (
    <div style={S.page}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2 style={{ ...S.title, marginBottom: 0 }}>Emotion Calendar</h2>
      </div>
      <div style={{...S.card, maxWidth: '600px', margin: '0 auto'}}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7,1fr)', gap: '4px', textAlign: 'center' }}>
          {['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].map(d=>(<div key={d} style={{ fontSize: '11px', fontWeight: 700, color: '#aaa', padding: '6px 0' }}>{d}</div>))}
          {Array.from({length: firstDay}, (_,i) => <div key={`e${i}`} />)}
          {Array.from({length: daysInMonth}, (_,i) => {
            const day = i + 1; const dateStr = `${year}-${String(month).padStart(2,'0')}-${String(day).padStart(2,'0')}`
            const emotion = calData[dateStr]; const color = emotion ? (EMOTION_COLORS[emotion] || '#e0e0e0') : '#f8f9fa'
            return (
              <div key={day} title={emotion || ''} style={{ background: color, borderRadius: '8px', padding: '10px 4px', fontSize: '12px', fontWeight: 600, color: emotion ? 'white' : '#ccc', border: '1px solid rgba(0,0,0,0.05)' }}>{day}</div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
