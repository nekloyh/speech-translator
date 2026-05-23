import type { components } from "contracts/openapi-types";
import openApiSpec from "contracts/openapi.json";

type SupportedLanguage =
  components["schemas"]["Body_translate_audio_api_v1_translate_audio_post"]["source_language"];
export type { SupportedLanguage };

type OpenApiWithLanguageEnum = {
  components: {
    schemas: {
      Body_translate_audio_api_v1_translate_audio_post: {
        properties: {
          source_language: { enum: SupportedLanguage[] };
        };
      };
    };
  };
};

const languageCodes = (openApiSpec as OpenApiWithLanguageEnum).components.schemas
  .Body_translate_audio_api_v1_translate_audio_post.properties.source_language.enum;
const languageNames = new Intl.DisplayNames(["en"], { type: "language" });

const LANGUAGES = languageCodes.map((code) => ({
  code,
  label: languageNames.of(code) ?? code.toUpperCase(),
}));

interface Props {
  source: SupportedLanguage;
  target: SupportedLanguage;
  onSourceChange: (lang: SupportedLanguage) => void;
  onTargetChange: (lang: SupportedLanguage) => void;
  disabled?: boolean;
}

export function LanguageControls({ source, target, onSourceChange, onTargetChange, disabled }: Props) {
  return (
    <div style={{ display: "flex", gap: "1rem", alignItems: "center" }}>
      <label>
        From:{" "}
        <select
          aria-label="source language"
          value={source}
          onChange={(e) => onSourceChange(e.target.value as SupportedLanguage)}
          disabled={disabled}
        >
          {LANGUAGES.map(({ code, label }) => (
            <option key={code} value={code}>
              {label}
            </option>
          ))}
        </select>
      </label>
      <span>→</span>
      <label>
        To:{" "}
        <select
          aria-label="target language"
          value={target}
          onChange={(e) => onTargetChange(e.target.value as SupportedLanguage)}
          disabled={disabled}
        >
          {LANGUAGES.map(({ code, label }) => (
            <option key={code} value={code}>
              {label}
            </option>
          ))}
        </select>
      </label>
    </div>
  );
}
