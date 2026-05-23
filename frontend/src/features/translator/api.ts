import type { components } from "contracts/openapi-types";

export type TranslateAudioResponse = components["schemas"]["TranslateAudioResponse"];
export type TranslateTextRequest = components["schemas"]["TranslateTextIn"];

export interface ApiError {
  code: string;
  message: string;
  request_id: string;
}

export interface TranslateAudioParams {
  file: File;
  source_language: string;
  target_language: string;
  style?: string;
  voice?: string;
}

export async function submitTranslateAudio(params: TranslateAudioParams): Promise<TranslateAudioResponse> {
  const form = new FormData();
  form.append("file", params.file);
  form.append("source_language", params.source_language);
  form.append("target_language", params.target_language);
  form.append("style", params.style ?? "");
  form.append("voice", params.voice ?? "default");

  const res = await fetch("/api/v1/translate-audio", { method: "POST", body: form });

  await throwIfError(res);

  return res.json() as Promise<TranslateAudioResponse>;
}

export async function submitTranslateText(
  params: TranslateTextRequest,
): Promise<TranslateAudioResponse> {
  const res = await fetch("/api/v1/translate-text", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });

  await throwIfError(res);

  return res.json() as Promise<TranslateAudioResponse>;
}

export const submitTranslate = submitTranslateAudio;

async function throwIfError(res: Response) {
  if (res.ok) return;
  const body = await res.json();
  const err: ApiError = body.error ?? {
    code: "INTERNAL_ERROR",
    message: "Unknown error",
    request_id: "",
  };
  throw err;
}
