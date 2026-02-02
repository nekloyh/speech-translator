import { useState } from 'react'
import { createSession, uploadAudio } from './api/client'
import type { Session } from './api/client'
import { Mic, Upload, Play } from 'lucide-react'
import './App.css'

function App() {
  const [session, setSession] = useState<Session | null>(null);
  const [loading, setLoading] = useState(false);
  const [file, setFile] = useState<File | null>(null);

  const handleStartSession = async () => {
    setLoading(true);
    try {
      const newSession = await createSession();
      setSession(newSession);
    } catch (error) {
      console.error(error);
      alert('Failed to start session');
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async () => {
    if (!session || !file) return;
    setLoading(true);
    try {
      const res = await uploadAudio(session.id, file);
      setSession(res.session);
    } catch (error) {
      console.error(error);
      alert('Upload failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container" style={{ border: '5px solid green' }}>
      <h1>V2V Translator (NEW STRUCTURE)</h1>
      <p>If you see the GREEN BORDER, the new structure is working.</p>

      {!session ? (
        <button onClick={handleStartSession} disabled={loading} className="btn-primary">
          <Mic className="icon" /> Start New Session
        </button>
      ) : (
        <div className="session-card">
          <div className="header">
            <span>Session ID: {session.id.slice(0, 8)}...</span>
            <span className="badge">Active</span>
          </div>

          <div className="upload-section">
            <input
              type="file"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              accept="audio/*"
            />
            <button
              onClick={handleUpload}
              disabled={!file || loading}
              className="btn-upload"
            >
              <Upload className="icon" />
              {loading ? 'Processing...' : 'Upload & Translate'}
            </button>
          </div>

          {session.transcript && (
            <div className="result-section">
              <h3>Transcript (Source)</h3>
              <p className="text-box">{session.transcript}</p>

              <h3>Translation (Target)</h3>
              <p className="text-box highlight">{session.translation}</p>

              <div className="actions">
                <button className="btn-play">
                  <Play className="icon" /> Play Original
                </button>
                <button className="btn-play">
                  <Play className="icon" /> Play Translation
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default App
