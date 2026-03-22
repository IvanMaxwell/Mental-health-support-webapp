import { useState, useEffect } from 'react'

export default function Tasks() {
  const [tasks, setTasks] = useState([
    { id: 1, text: 'Morning workout 1 hr', done: true },
    { id: 2, text: 'Sleep 8hr', done: false },
    { id: 3, text: 'Read 10 pages', done: false },
    { id: 4, text: 'Work 8 hrs', done: false },
  ])

  // Simple static calendar logic for visual effect
  const days = ['S', 'M', 'T', 'W', 'T', 'F', 'S']
  const dates = Array.from({ length: 31 }, (_, i) => i + 1)
  
  const [randomPic, setRandomPic] = useState(null);
  
  useEffect(() => {
    import('../api').then(({ mediaAPI }) => {
      mediaAPI.list().then(res => {
        if (res.data && res.data.length > 0) {
          setRandomPic(res.data[Math.floor(Math.random() * res.data.length)].image);
        }
      });
    });
  }, []);

  return (
    <div style={{ minHeight: '100vh', padding: '40px 20px', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ width: '100%', maxWidth: '1100px', display: 'flex', flexDirection: 'row', gap: '20px', flexWrap: 'wrap', alignItems: 'stretch' }}>
        
        {/* Random User Uploaded Cover Photo */}
        {randomPic ? (
          <div style={{ 
            flex: '1 1 100%', height: '180px', borderRadius: '30px',
            background: `url(${randomPic}) center/cover`,
            backgroundBlendMode: 'overlay', backgroundColor: 'rgba(155, 126, 178, 0.4)',
            boxShadow: '0 8px 32px 0 rgba(31, 38, 135, 0.2)'
          }} />
        ) : (
          <div style={{ flex: '1 1 100%', height: '180px', borderRadius: '30px', background: 'var(--glass-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff' }}>
             No pictures uploaded yet
          </div>
        )}

        {/* Calendar Widget */}
        <div className="glass-panel" style={{ flex: '1 1 320px', minWidth: '300px', padding: '24px', display: 'flex', flexDirection: 'column', gap: '15px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '18px', fontWeight: '500' }}>August</span>
            <div style={{ display: 'flex', gap: '10px' }}>
              <button style={{ background: 'none', border: 'none', color: 'white', cursor: 'pointer' }}>{'<'}</button>
              <button style={{ background: 'none', border: 'none', color: 'white', cursor: 'pointer' }}>{'>'}</button>
            </div>
          </div>
          
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: '8px', textAlign: 'center', fontSize: '13px', opacity: 0.8 }}>
            {days.map((d, i) => <div key={i}>{d}</div>)}
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: '8px', textAlign: 'center', fontSize: '14px' }}>
            {/* Empty slots for start of month mock */}
            <div/><div/><div/>
            {dates.map(d => (
              <div key={d} style={{ 
                padding: '8px 0', 
                background: d === 15 ? 'rgba(255,255,255,0.3)' : 'transparent',
                borderRadius: '50%',
                fontWeight: d === 15 ? '600' : '400'
              }}>
                {d}
              </div>
            ))}
          </div>
        </div>

        {/* Task List Widget */}
        <div className="glass-panel" style={{ flex: '1 1 520px', minWidth: '300px', padding: '24px', display: 'flex', flexDirection: 'column', gap: '15px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '18px', fontWeight: '500' }}>todays task</span>
            <button style={{ background: 'rgba(255,255,255,0.2)', border: 'none', color: 'white', padding: '6px 12px', borderRadius: '12px', fontSize: '12px', cursor: 'pointer' }}>+ add task</button>
          </div>
          
          <div style={{ display: 'flex', flexDirection: 'row', gap: '10px', flexWrap: 'wrap' }}>
            {tasks.map(t => (
              <div key={t.id} style={{ display: 'flex', alignItems: 'center', gap: '10px', background: 'rgba(0,0,0,0.1)', padding: '12px 16px', borderRadius: '16px', whiteSpace: 'nowrap' }}>
                <div style={{
                  width: '20px', height: '20px', borderRadius: '50%', border: '2px solid rgba(255,255,255,0.6)',
                  background: t.done ? 'var(--text-light)' : 'transparent',
                  display: 'flex', alignItems: 'center', justifyContent: 'center'
                }}>
                  {t.done && <span style={{ color: 'var(--accent-purple)', fontSize: '12px', fontWeight: 'bold' }}>✓</span>}
                </div>
                <span style={{ fontSize: '15px', textDecoration: t.done ? 'line-through' : 'none', opacity: t.done ? 0.6 : 1 }}>{t.text}</span>
              </div>
            ))}
          </div>
        </div>

      </div>


    </div>
  )
}
