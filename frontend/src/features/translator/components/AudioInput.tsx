import { useRef } from "react";

interface Props {
  onFile: (file: File) => void;
  disabled?: boolean;
}

const ACCEPT = ".flac,.mp3,.mp4,.mpeg,.mpga,.m4a,.ogg,.wav,.webm";

export function AudioInput({ onFile, disabled }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const MAX_BYTES = 25 * 1024 * 1024;
    if (file.size > MAX_BYTES) {
      alert(`File too large (${(file.size / 1024 / 1024).toFixed(1)} MB). Max 25 MB.`);
      e.target.value = "";
      return;
    }
    onFile(file);
  };

  return (
    <div>
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPT}
        onChange={handleChange}
        disabled={disabled}
        aria-label="Audio file"
      />
      <small style={{ display: "block", color: "#666" }}>
        Accepted: {ACCEPT}
      </small>
    </div>
  );
}
