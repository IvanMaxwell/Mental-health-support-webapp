import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import { ProtectedRoute } from './components'
import { Login, Register } from './pages/Auth'
import Home from './pages/Home'
import MoodLog from './pages/mood/MoodLog'
import MoodGraph from './pages/mood/MoodGraph'
import Chat from './pages/Chat'
import Journal from './pages/Journal'
import PhotoDump from './pages/PhotoDump'
import Tasks from './pages/Tasks'
import { AnalysisLayout, AnalysisInput, AnalysisGraph, AnalysisCalendar } from './pages/analysis/Analysis'

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public */}
          <Route path="/login"    element={<Login />} />
          <Route path="/register" element={<Register />} />

          {/* Protected */}
          <Route path="/home" element={<ProtectedRoute><Home /></ProtectedRoute>} />
          <Route path="/mood/log"   element={<ProtectedRoute><MoodLog /></ProtectedRoute>} />
          <Route path="/mood/graph" element={<ProtectedRoute><MoodGraph /></ProtectedRoute>} />
          <Route path="/chat"    element={<ProtectedRoute><Chat /></ProtectedRoute>} />
          <Route path="/journal" element={<ProtectedRoute><Journal /></ProtectedRoute>} />
          <Route path="/tasks"   element={<ProtectedRoute><Tasks /></ProtectedRoute>} />
          <Route path="/photos"  element={<ProtectedRoute><PhotoDump /></ProtectedRoute>} />

          {/* Analysis nested routes */}
          <Route path="/analysis" element={<ProtectedRoute><AnalysisLayout /></ProtectedRoute>}>
            <Route index element={<Navigate to="input" replace />} />
            <Route path="input"    element={<AnalysisInput />} />
            <Route path="graph"    element={<AnalysisGraph />} />
            <Route path="calendar" element={<AnalysisCalendar />} />
          </Route>

          {/* Default */}
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
