import type { TranslateAudioResponse } from "../api";

interface Props {
  result: TranslateAudioResponse;
}

export function ResultPanel({ result }: Props) {
  const audioUrl = result.audio.url;
  const expiresAt = new Date(result.audio.expires_at).toLocaleTimeString();

  return (
    <div>
      <section>
        <h3>Transcript</h3>
        <p>{result.transcript.text}</p>
        <small>
          {result.transcript.source_language.toUpperCase()} ·{" "}
          {result.transcript.duration_seconds.toFixed(1)}s
        </small>
      </section>

      <section>
        <h3>Translation</h3>
        <p>{result.translation.text}</p>
        <small>{result.translation.target_language.toUpperCase()}</small>
      </section>

      <section>
        <h3>Audio</h3>
        {/* eslint-disable-next-line jsx-a11y/media-has-caption */}
        <audio controls preload="auto" src={audioUrl} style={{ width: "100%" }} />
        <small>
          Duration: {result.audio.duration_seconds.toFixed(1)}s · Expires at {expiresAt}
        </small>
      </section>
    </div>
  );
}
