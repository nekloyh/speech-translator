import { useState } from "react";
import type { ApiError, TranslateAudioResponse } from "./api";
import { submitTranslate } from "./api";
import { AudioInput } from "./components/AudioInput";
import { LanguageControls, type SupportedLanguage } from "./components/LanguageControls";
import { ResultPanel } from "./components/ResultPanel";

type PageState = "idle" | "submitting" | "success" | "error";

export function TranslatorPage() {
  const [source, setSource] = useState<SupportedLanguage>("en");
  const [target, setTarget] = useState<SupportedLanguage>("es");
  const [file, setFile] = useState<File | null>(null);
  const [pageState, setPageState] = useState<PageState>("idle");
  const [result, setResult] = useState<TranslateAudioResponse | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  const submitting = pageState === "submitting";

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    setPageState("submitting");
    setError(null);
    setResult(null);

    try {
      const res = await submitTranslate({ file, source_language: source, target_language: target });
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
        <LanguageControls
          source={source}
          target={target}
          onSourceChange={setSource}
          onTargetChange={setTarget}
          disabled={submitting}
        />

        <div style={{ marginTop: "1rem" }}>
          <AudioInput onFile={setFile} disabled={submitting} />
          {file && <p>Selected: {file.name}</p>}
        </div>

        <div style={{ marginTop: "1rem" }}>
          <button type="submit" disabled={submitting || !file}>
            {submitting ? "Translating…" : "Translate"}
          </button>
        </div>

        {submitting && <p role="status">Processing…</p>}
      </form>

      {pageState === "error" && error && (
        <div role="alert" style={{ marginTop: "1rem", color: "red" }}>
          <strong>{error.code}</strong>: {error.message}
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
