import type { components } from "contracts/openapi-types";

export type TranslateAudioResponse = components["schemas"]["TranslateAudioResponse"];

export interface ApiError {
  code: string;
  message: string;
  request_id: string;
}

export interface TranslateParams {
  file: File;
  source_language: string;
  target_language: string;
  style?: string;
  voice?: string;
}

export async function submitTranslate(params: TranslateParams): Promise<TranslateAudioResponse> {
  const form = new FormData();
  form.append("file", params.file);
  form.append("source_language", params.source_language);
  form.append("target_language", params.target_language);
  form.append("style", params.style ?? "");
  form.append("voice", params.voice ?? "default");

  const res = await fetch("/api/v1/translate-audio", { method: "POST", body: form });

  if (!res.ok) {
    const body = await res.json();
    const err: ApiError = body.error ?? { code: "INTERNAL_ERROR", message: "Unknown error", request_id: "" };
    throw err;
  }

  return res.json() as Promise<TranslateAudioResponse>;
}
