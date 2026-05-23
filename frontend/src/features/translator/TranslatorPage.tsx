import { useState } from "react";
import type { ApiError, TranslateAudioResponse } from "./api";
import { submitTranslateAudio, submitTranslateText } from "./api";
import { AudioInput } from "./components/AudioInput";
import { LanguageControls, type SupportedLanguage } from "./components/LanguageControls";
import { ResultPanel } from "./components/ResultPanel";
import { StyleHint, STYLE_MAX } from "./components/StyleHint";
import { VoiceSelect, type VoiceChoice } from "./components/VoiceSelect";

type PageState = "idle" | "submitting" | "success" | "error";
type InputMode = "text" | "audio";

const ERROR_MESSAGES: Record<string, string> = {
  STYLE_TOO_LONG: `Style hint must be ${STYLE_MAX} characters or fewer.`,
};

export function TranslatorPage() {
  const [mode, setMode] = useState<InputMode>("text");
  const [source, setSource] = useState<SupportedLanguage>("en");
  const [target, setTarget] = useState<SupportedLanguage>("es");
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [style, setStyle] = useState("");
  const [voice, setVoice] = useState<VoiceChoice>("default");
  const [pageState, setPageState] = useState<PageState>("idle");
  const [result, setResult] = useState<TranslateAudioResponse | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  const submitting = pageState === "submitting";
  const canSubmit = mode === "text" ? text.trim().length > 0 : file !== null;

  const switchMode = (nextMode: InputMode) => {
    setMode(nextMode);
    setText("");
    setFile(null);
    setPageState("idle");
    setError(null);
    setResult(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!canSubmit) return;

    setPageState("submitting");
    setError(null);
    setResult(null);

    try {
      const res =
        mode === "text"
          ? await submitTranslateText({
              text: text.trim(),
              source_language: source,
              target_language: target,
              style,
              voice,
            })
          : await submitTranslateAudio({
              file: file!,
              source_language: source,
              target_language: target,
              style,
              voice,
            });
      setResult(res);
      setPageState("success");
    } catch (err) {
      setError(err as ApiError);
      setPageState("error");
    }
  };

  return (
    <div style={{ maxWidth: 640, margin: "0 auto", padding: "2rem" }}>
      <h1>Speech Translator</h1>

      <form onSubmit={handleSubmit}>
        <div role="tablist" aria-label="Input mode" style={{ display: "flex", gap: "0.5rem", marginBottom: "1rem" }}>
          <button
            type="button"
            role="tab"
            aria-selected={mode === "text"}
            onClick={() => switchMode("text")}
            disabled={submitting}
          >
            Text
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={mode === "audio"}
            onClick={() => switchMode("audio")}
            disabled={submitting}
          >
            Audio
          </button>
        </div>

        <LanguageControls
          source={source}
          target={target}
          onSourceChange={setSource}
          onTargetChange={setTarget}
          disabled={submitting}
        />

        <div style={{ marginTop: "1rem" }}>
          <VoiceSelect value={voice} onChange={setVoice} disabled={submitting} />
        </div>

        <div style={{ marginTop: "1rem" }}>
          <StyleHint value={style} onChange={setStyle} disabled={submitting} />
        </div>

        <div style={{ marginTop: "1rem" }}>
          {mode === "text" ? (
            <textarea
              aria-label="Text to translate"
              value={text}
              onChange={(e) => setText(e.target.value)}
              disabled={submitting}
              rows={6}
              style={{ width: "100%", resize: "vertical" }}
            />
          ) : (
            <>
              <AudioInput onFile={setFile} disabled={submitting} />
              {file && <p>Selected: {file.name}</p>}
            </>
          )}
        </div>

        <div style={{ marginTop: "1rem" }}>
          <button type="submit" disabled={submitting || !canSubmit}>
            {submitting ? "Translating…" : "Translate"}
          </button>
        </div>

        {submitting && <p role="status">Processing…</p>}
      </form>

      {pageState === "error" && error && (
        <div role="alert" style={{ marginTop: "1rem", color: "red" }}>
          {ERROR_MESSAGES[error.code] ? (
            ERROR_MESSAGES[error.code]
          ) : (
            <>
              <strong>{error.code}</strong>: {error.message}
            </>
          )}
          <br />
          <small>Request ID: {error.request_id}</small>
          <br />
          <button onClick={() => { setPageState("idle"); setError(null); }}>Dismiss</button>
        </div>
      )}

      {pageState === "success" && result && (
        <div style={{ marginTop: "2rem" }}>
          <ResultPanel result={result} />
        </div>
      )}
    </div>
  );
}
