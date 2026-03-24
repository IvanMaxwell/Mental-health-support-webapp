import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { Mic, Video, Send, Loader2, Brain, Activity, Settings2, PlayCircle } from 'lucide-react'

// Centralized styles for the premium dark mode
const cardClass = "bg-slate-800/80 backdrop-blur-md border border-slate-700 p-6 rounded-2xl shadow-xl transition-all duration-300 hover:shadow-cyan-900/20"
const textInputClass = "w-full bg-slate-900/50 border border-slate-700 focus:border-cyan-500 rounded-xl px-4 py-3 text-slate-200 outline-none transition-all placeholder:text-slate-500"
const buttonBase = "px-6 py-3 rounded-xl font-medium transition-all duration-200 flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"

export default function App() {
  const [activeTab, setActiveTab] = useState('text')
  const [inputText, setInputText] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  
  const [audioFile, setAudioFile] = useState(null)
  
  // Webcam states
  const videoRef = useRef(null)
  const canvasRef = useRef(null)
  const [isCameraOn, setIsCameraOn] = useState(false)
  const streamRef = useRef(null)
  const intervalRef = useRef(null)

  const handleTextAnalyze = async () => {
    if (!inputText.trim()) return
    setLoading(true)
    try {
      const res = await axios.post('http://localhost:8100/analyze/text', { text: inputText })
      setResult(res.data)
    } catch (e) {
      console.error(e)
      alert("Failed to connect to EmoSense API")
    }
    setLoading(false)
  }

  const handleAudioAnalysis = async (e) => {
    e.preventDefault()
    if (!audioFile) return
    setLoading(true)
    const formData = new FormData()
    formData.append('file', audioFile)
    formData.append('transcript', inputText)
    
    try {
      const res = await axios.post('http://localhost:8100/analyze/audio', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      setResult(res.data)
    } catch (err) {
      console.error(err)
      alert("Failed audio upload")
    }
    setLoading(false)
  }

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true })
      streamRef.current = stream
      if (videoRef.current) {
        videoRef.current.srcObject = stream
      }
      setIsCameraOn(true)
      
      // Start capturing frames every 2 seconds
      intervalRef.current = setInterval(captureAndAnalyzeFrame, 2000)
    } catch (err) {
      console.error(err)
      alert("Failed to access webcam")
    }
  }

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop())
    }
    if (intervalRef.current) clearInterval(intervalRef.current)
    setIsCameraOn(false)
    setLoading(false)
  }

  const captureAndAnalyzeFrame = async () => {
    if (!videoRef.current || !canvasRef.current) return
    const video = videoRef.current
    const canvas = canvasRef.current
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    const ctx = canvas.getContext('2d')
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height)
    
    // Get base64 JPEG
    const base64Frame = canvas.toDataURL('image/jpeg', 0.7)
    
    try {
      setLoading(true)
      const res = await axios.post('http://localhost:8100/analyze/frame', {
        frame: base64Frame,
        transcript: inputText
      })
      setResult(res.data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      stopCamera()
    }
  }, [])

  // Pre-configured premium gradients
  const premiumGradients = {
    positive: 'bg-gradient-to-br from-emerald-500/20 to-teal-900/40 border-emerald-500/30 text-emerald-300',
    negative: 'bg-gradient-to-br from-rose-500/20 to-pink-900/40 border-rose-500/30 text-rose-300',
    fear: 'bg-gradient-to-br from-purple-500/20 to-indigo-900/40 border-purple-500/30 text-purple-300',
    cognitive: 'bg-gradient-to-br from-amber-500/20 to-orange-900/40 border-amber-500/30 text-amber-300',
    neutral: 'bg-gradient-to-br from-slate-600/20 to-slate-800/40 border-slate-600/30 text-slate-300',
  }

  return (
    <div className="min-h-screen bg-[#0a0f1c] text-slate-200 p-8 font-sans selection:bg-cyan-500/30">
      
      {/* Header */}
      <header className="max-w-6xl mx-auto mb-12 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="p-3 bg-gradient-to-br from-cyan-500 to-blue-600 rounded-xl shadow-lg shadow-cyan-500/20">
            <Brain className="w-8 h-8 text-white" />
          </div>
          <div>
            <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-cyan-400 to-blue-500">
              EmoSense
            </h1>
            <p className="text-slate-400 text-sm font-medium tracking-wide">Developer Sandbox</p>
          </div>
        </div>
        <div className="flex items-center gap-2 px-4 py-2 bg-slate-800/50 rounded-full border border-slate-700/50">
          <Activity className="w-4 h-4 text-emerald-400" />
          <span className="text-sm font-medium text-slate-300">API Status: Connected</span>
        </div>
      </header>

      <main className="max-w-6xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Left Col: Controls */}
        <div className="lg:col-span-7 space-y-6">
          
          {/* Tabs */}
          <div className="flex gap-2 p-1.5 bg-slate-800/50 rounded-2xl w-max border border-slate-700/50">
            {['text', 'audio', 'video'].map(tab => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-6 py-2.5 rounded-xl font-medium capitalize transition-all duration-300 ${
                  activeTab === tab 
                  ? 'bg-slate-700 text-cyan-400 shadow-md' 
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-700/50'
                }`}
              >
                {tab}
              </button>
            ))}
          </div>

          {/* Input Area */}
          <div className={cardClass}>
            
            {activeTab === 'text' && (
              <div className="space-y-4">
                <textarea
                  value={inputText}
                  onChange={e => setInputText(e.target.value)}
                  placeholder="Type a message to analyze its emotional tone..."
                  className={`${textInputClass} min-h-[160px] resize-none`}
                />
                <button 
                  onClick={handleTextAnalyze}
                  disabled={loading || !inputText}
                  className={`${buttonBase} w-full bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white shadow-lg shadow-cyan-900/20`}
                >
                  {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
                  Analyze Text Emotion
                </button>
              </div>
            )}

            {activeTab === 'audio' && (
              <form onSubmit={handleAudioAnalysis} className="space-y-4">
                <div className="relative border-2 border-dashed border-slate-600 rounded-2xl p-8 text-center hover:border-cyan-500/50 transition-colors bg-slate-900/30">
                  <input
                    type="file"
                    accept="audio/*"
                    onChange={(e) => setAudioFile(e.target.files[0])}
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                  />
                  <Mic className="w-12 h-12 text-cyan-500/60 mx-auto mb-4" />
                  <p className="text-slate-300 font-medium">Click or drag an audio file</p>
                  <p className="text-slate-500 text-sm mt-1">{audioFile ? audioFile.name : 'WAV, MP3 supported'}</p>
                </div>
                <input
                  type="text"
                  placeholder="Optional transcript..."
                  value={inputText}
                  onChange={e => setInputText(e.target.value)}
                  className={textInputClass}
                />
                <button 
                  type="submit"
                  disabled={loading || !audioFile}
                  className={`${buttonBase} w-full bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white shadow-lg shadow-cyan-900/20`}
                >
                  {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <PlayCircle className="w-5 h-5" />}
                  Analyze Audio
                </button>
              </form>
            )}

            {activeTab === 'video' && (
              <div className="space-y-4 text-center py-6 bg-slate-900/30 rounded-2xl border border-slate-700/50">
                {!isCameraOn ? (
                  <div className="py-6">
                    <Video className="w-16 h-16 text-slate-600 mx-auto mb-4" />
                    <h3 className="text-xl font-semibold text-slate-300">Live Camera Analysis</h3>
                    <p className="text-slate-500 max-w-sm mx-auto">
                      Requires webcam access. Captures frames every 2 seconds and sends them to EmoSense.
                    </p>
                    <button 
                      onClick={startCamera}
                      className={`${buttonBase} mx-auto mt-6 bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white shadow-lg shadow-cyan-900/20`}
                    >
                      Start Camera
                    </button>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <div className="relative rounded-xl overflow-hidden border-2 border-slate-700 bg-black aspect-video custom-scrollbar max-w-lg mx-auto">
                      <video 
                        ref={videoRef} 
                        autoPlay 
                        playsInline 
                        muted 
                        className="w-full h-full object-cover transform -scale-x-100"
                      />
                      <canvas ref={canvasRef} className="hidden" />
                      <div className="absolute top-3 left-3 flex items-center gap-2 bg-black/60 px-3 py-1.5 rounded-full backdrop-blur-md">
                        <div className="w-2 h-2 rounded-full bg-red-500 animate-pulse" />
                        <span className="text-xs font-medium text-white">Live Analysis</span>
                      </div>
                    </div>
                    
                    <input
                      type="text"
                      placeholder="Optional live transcript..."
                      value={inputText}
                      onChange={e => setInputText(e.target.value)}
                      className={textInputClass}
                    />
                    
                    <button 
                      onClick={stopCamera}
                      className={`${buttonBase} mx-auto bg-slate-800 text-slate-300 hover:bg-slate-700 hover:text-white border border-slate-700`}
                    >
                      Stop Camera
                    </button>
                  </div>
                )}
              </div>
            )}
            
          </div>
        </div>

        {/* Right Col: Results */}
        <div className="lg:col-span-5 h-full">
          <div className={`${cardClass} h-full flex flex-col bg-slate-800/40 border-slate-700/50 shadow-none`}>
            <div className="flex items-center justify-between mb-6 pb-4 border-b border-slate-700/50">
              <h2 className="text-lg font-semibold flex items-center gap-2">
                <Settings2 className="w-5 h-5 text-cyan-400" />
                Analysis Output
              </h2>
              {result && (
                <span className="text-xs font-mono text-slate-400 bg-slate-900/50 px-2.5 py-1 rounded-md border border-slate-800">
                  {result.processing_ms}ms CPU
                </span>
              )}
            </div>

            {loading ? (
              <div className="flex-1 flex flex-col items-center justify-center text-slate-500 space-y-4">
                <div className="relative">
                  <div className="w-16 h-16 rounded-full border-4 border-slate-800"></div>
                  <div className="w-16 h-16 rounded-full border-4 border-cyan-500 border-t-transparent animate-spin absolute inset-0"></div>
                </div>
                <p className="animate-pulse">Processing intent...</p>
              </div>
            ) : result ? (
              <div className="space-y-6 flex-1 overflow-y-auto pr-2 custom-scrollbar">
                
                {/* Crisis Alert */}
                {result.crisis && (
                  <div className="bg-red-500/10 border border-red-500/50 rounded-xl p-4 flex gap-3 animate-in fade-in slide-in-from-top-2">
                    <div className="text-red-400 mt-0.5">⚠️</div>
                    <div>
                      <h4 className="text-red-400 font-semibold text-sm mb-1">Crisis Condition Detected</h4>
                      <p className="text-red-300/80 text-xs">High-distress emotional markers trigger immediate fallback to safety handlers.</p>
                    </div>
                  </div>
                )}

                {/* Primary Metric Grid */}
                <div className="grid grid-cols-2 gap-3">
                  <div className={`p-4 rounded-xl border ${premiumGradients[result.dominant] || premiumGradients.neutral}`}>
                    <p className="text-xs font-medium uppercase tracking-wider opacity-80 mb-1">Dominant Frame</p>
                    <p className="text-xl font-semibold capitalize tracking-tight">{result.dominant}</p>
                  </div>
                  
                  <div className="bg-slate-900/40 p-4 rounded-xl border border-slate-700/50">
                    <p className="text-xs font-medium uppercase tracking-wider text-slate-500 mb-1">Tone Mapping</p>
                    <p className="text-sm font-semibold text-slate-300 font-mono tracking-tight group relative cursor-help">
                      {result.tone}
                    </p>
                  </div>
                </div>

                {/* Emotion Distribution */}
                <div>
                  <h4 className="text-sm font-medium text-slate-400 mb-4 px-1">Top Classifications</h4>
                  <div className="space-y-3">
                    {result.top?.map((em, i) => (
                      <div key={i} className="relative group">
                        <div className="flex justify-between text-sm mb-1.5 px-1">
                          <span className="capitalize font-medium text-slate-300">{em.emotion}</span>
                          <span className="font-mono text-cyan-400/80">{(em.score * 100).toFixed(0)}%</span>
                        </div>
                        <div className="h-2 bg-slate-900 rounded-full overflow-hidden border border-slate-800">
                          <div 
                            className="h-full bg-gradient-to-r from-cyan-500 to-blue-500 transition-all duration-1000 ease-out"
                            style={{ width: `${em.score * 100}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
                
                {/* Modality fusion if provided */}
                {Object.keys(result.gate_weights || {}).length > 0 && (
                  <div className="mt-8 pt-6 border-t border-slate-800">
                    <h4 className="text-xs font-medium uppercase tracking-wider text-slate-500 mb-3 px-1">Cross-Attention Gates</h4>
                    <div className="flex gap-2 text-xs font-mono">
                      {Object.entries(result.gate_weights).map(([mod, weight]) => (
                        <div key={mod} className="flex-1 bg-slate-900/50 rounded-lg p-2 text-center border border-slate-800">
                          <div className="text-slate-400 mb-1 capitalize">{mod}</div>
                          <div className="text-cyan-400">{(weight * 100).toFixed(1)}%</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

              </div>
            ) : (
              <div className="flex-1 flex flex-col items-center justify-center text-slate-600/50 space-y-4">
                <Brain className="w-20 h-20 opacity-20" />
                <p>Waiting for sensory inputs...</p>
              </div>
            )}
          </div>
        </div>

      </main>
    </div>
  )
}
