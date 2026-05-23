export const STYLE_MAX = 200;

interface Props {
  value: string;
  onChange: (next: string) => void;
  disabled?: boolean;
}

export function StyleHint({ value, onChange, disabled }: Props) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "0.25rem" }}>
      <label htmlFor="style-hint">Style / tone (optional)</label>
      <input
        id="style-hint"
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        disabled={disabled}
        maxLength={STYLE_MAX}
        placeholder="e.g. casual conversational, formal business, excited"
      />
      <small style={{ color: "#666" }}>
        {value.length} / {STYLE_MAX} — e.g. casual conversational, formal business, excited
      </small>
    </div>
  );
}
