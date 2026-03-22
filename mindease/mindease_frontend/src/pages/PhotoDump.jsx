import { useState, useEffect } from 'react'
import { mediaAPI } from '../api'

export default function PhotoDump() {
  const [photos, setPhotos] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    mediaAPI.list().then(res => {
      setPhotos(res.data)
    }).catch(e => {
      console.error(e)
    }).finally(() => {
      setLoading(false)
    })
  }, [])

  const handleUpload = async (e) => {
    const file = e.target.files[0]
    if (file) {
      const fd = new FormData()
      fd.append('image', file)
      try {
        const res = await mediaAPI.upload(fd)
        setPhotos(prev => [res.data, ...prev])
      } catch (err) {
        console.error('Upload failed', err)
      }
    }
  }

  return (
    <div style={{ minHeight: '100vh', padding: '40px 20px', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      
      {/* Upload Button Area */}
      <div style={{ width: '100%', maxWidth: '1000px', display: 'flex', justifyContent: 'flex-end', marginBottom: '20px' }}>
        <input 
          type="file" 
          accept="image/*" 
          id="photo-upload" 
          style={{ display: 'none' }} 
          onChange={handleUpload} 
        />
        <label htmlFor="photo-upload" style={{
          background: '#C8B9D2', border: 'none', color: '#4A3D54', fontWeight: '600',
          padding: '12px 24px', borderRadius: '25px', cursor: 'pointer',
          boxShadow: '0 4px 10px rgba(0,0,0,0.1)'
        }}>
          + Upload Photo
        </label>
      </div>

      {/* Main Glass Container for the Grid */}
      <div className="glass-panel" style={{ 
        width: '100%', maxWidth: '1000px', padding: '30px', minHeight: '60vh',
        background: 'rgba(255, 255, 255, 0.25)', border: '1px solid rgba(255, 255, 255, 0.4)',
        boxShadow: '0 4px 30px rgba(0, 0, 0, 0.1)'
      }}>
        
        {loading ? (
          <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '400px', color: '#4A3D54' }}>Loading gallery...</div>
        ) : photos.length === 0 ? (
          <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '400px', color: '#4A3D54', fontWeight: '500', fontSize: '18px', opacity: 0.7 }}>
            No pictures shared yet. Click upload to start your photo dump!
          </div>
        ) : (
          <div style={{
            display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))', gap: '20px'
          }}>
            {photos.map(p => (
              <div key={p.id} style={{ 
                background: 'rgba(230, 230, 230, 0.7)', 
                padding: '12px',
                display: 'flex', flexDirection: 'column', alignItems: 'center'
              }}>
                <div style={{ 
                  width: '100%', 
                  aspectRatio: '1', /* Perfect rectangle / square layout */
                  background: `url(${p.image}) center/cover`,
                  boxShadow: 'inset 0 0 10px rgba(0,0,0,0.1)'
                }} />
                <div style={{ 
                  marginTop: '12px', 
                  color: '#654b7c', 
                  fontSize: '15px', 
                  fontWeight: '500',
                  letterSpacing: '0.5px'
                }}>
                  {new Date(p.created_at).toLocaleDateString('en-GB').replace(/\//g, '-')}
                </div>
              </div>
            ))}
          </div>
        )}

      </div>

    </div>
  )
}
