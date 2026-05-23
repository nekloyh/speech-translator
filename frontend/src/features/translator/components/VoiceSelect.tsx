import type { components } from "contracts/openapi-types";
import openApiSpec from "contracts/openapi.json";

type VoiceChoice = components["schemas"]["TranslateTextIn"]["voice"];
export type { VoiceChoice };

type OpenApiWithVoiceEnum = {
  components: {
    schemas: {
      TranslateTextIn: {
        properties: {
          voice: { enum: VoiceChoice[] };
        };
      };
    };
  };
};

const voices = (openApiSpec as OpenApiWithVoiceEnum).components.schemas.TranslateTextIn.properties
  .voice.enum;

const labelFor = (v: VoiceChoice): string =>
  v === "default" ? "Default voice" : (v.charAt(0).toUpperCase() + v.slice(1));

interface Props {
  value: VoiceChoice;
  onChange: (next: VoiceChoice) => void;
  disabled?: boolean;
}

export function VoiceSelect({ value, onChange, disabled }: Props) {
  return (
    <label>
      Voice:{" "}
      <select
        aria-label="voice"
        value={value}
        onChange={(e) => onChange(e.target.value as VoiceChoice)}
        disabled={disabled}
        title="Default uses a sensible voice per language."
      >
        {voices.map((v) => (
          <option key={v} value={v}>
            {labelFor(v)}
          </option>
        ))}
      </select>
    </label>
  );
}
