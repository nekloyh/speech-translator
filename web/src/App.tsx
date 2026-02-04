import { useState } from 'react'
import { createSession, uploadAudio } from './api/client'
import type { Session } from './api/client'
import { Mic, Upload, Play, Globe } from 'lucide-react'
import './App.css'

function App() {
  const [session, setSession] = useState<Session | null>(null);
  const [loading, setLoading] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [useMyVoice, setUseMyVoice] = useState(false);

  const handleStartSession = async () => {
    setLoading(true);
    try {
      const tone = useMyVoice ? "cloned" : "casual";
      const newSession = await createSession(tone);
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
    <main className="app" role="main">
      <header className="app-header">
        <Globe className="logo-icon" aria-hidden="true" />
        <h1>V2V Translator</h1>
        <p className="tagline">Voice-to-Voice Translation powered by AI</p>
      </header>

      <section className="translator-section" aria-label="Translation Interface">
        {!session ? (
          <article className="start-screen" aria-labelledby="start-heading">
            <h2 id="start-heading" className="sr-only">Start Translation Session</h2>

            <div className="options-group">
              <label className="voice-toggle" htmlFor="use-my-voice">
                <input
                  type="checkbox"
                  id="use-my-voice"
                  checked={useMyVoice}
                  onChange={(e) => setUseMyVoice(e.target.checked)}
                  aria-describedby="voice-clone-desc"
                />
                <span>Use My Voice (Clone)</span>
              </label>
              <p id="voice-clone-desc" className="helper-text">
                Enable to hear translations in your own voice
              </p>
            </div>

            <button
              onClick={handleStartSession}
              disabled={loading}
              className="btn-primary"
              aria-busy={loading}
            >
              <Mic className="icon" aria-hidden="true" />
              {loading ? 'Starting...' : 'Start New Session'}
            </button>
          </article>
        ) : (
          <article className="session-card" aria-labelledby="session-heading">
            <header className="session-header">
              <h2 id="session-heading" className="sr-only">Active Translation Session</h2>
              <span className="session-id">Session: {session.id.slice(0, 8)}...</span>
              <span className="badge" role="status" aria-label="Session is active">Active</span>
            </header>

            <section className="upload-section" aria-label="Audio Upload">
              <label htmlFor="audio-file" className="sr-only">Upload audio file</label>
              <input
                type="file"
                id="audio-file"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                accept="audio/*"
                aria-describedby="file-help"
              />
              <p id="file-help" className="helper-text">Supported: MP3, WAV, M4A, WebM</p>

              <button
                onClick={handleUpload}
                disabled={!file || loading}
                className="btn-upload"
                aria-busy={loading}
              >
                <Upload className="icon" aria-hidden="true" />
                {loading ? 'Processing...' : 'Upload & Translate'}
              </button>
            </section>

            {session.transcript && (
              <section className="result-section" aria-label="Translation Results">
                <div className="result-block">
                  <h3>Original Transcript</h3>
                  <p className="text-box" role="region" aria-label="Original text">
                    {session.transcript}
                  </p>
                </div>

                <div className="result-block">
                  <h3>Translation</h3>
                  <p className="text-box highlight" role="region" aria-label="Translated text">
                    {session.translation}
                  </p>
                </div>

                <nav className="actions" aria-label="Playback controls">
                  <button className="btn-play" aria-label="Play original audio">
                    <Play className="icon" aria-hidden="true" />
                    <span>Play Original</span>
                  </button>
                  {session.audio_output_ref && (
                    <button
                      className="btn-play btn-primary"
                      onClick={() => {
                        const audio = new Audio(import.meta.env.VITE_API_URL + session.audio_output_ref);
                        audio.play();
                      }}
                      aria-label="Play translated audio"
                    >
                      <Play className="icon" aria-hidden="true" />
                      <span>Play Translation</span>
                    </button>
                  )}
                </nav>
              </section>
            )}
          </article>
        )}
      </section>

      <footer className="app-footer">
        <p>&copy; 2026 V2V Translator. All rights reserved.</p>
      </footer>
    </main>
  )
}

export default App
