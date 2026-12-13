import { Check } from "lucide-react";

export interface ChoiceOption {
  value: string;
  label: string;
}

interface SingleChoiceProps {
  label: string;
  value: string;
  options: (string | ChoiceOption)[];
  columns?: 1 | 2 | 3;
  required?: boolean;
  onChange: (value: string) => void;
}

/**
 * Unmistakable Single-Select Category Cards:
 * - Unselected: Crisp white card, 1.5px neutral border, hollow radio ring.
 * - Selected: Solid EMA Forest Green (#043016) fill, bold white text, crisp checkmark.
 */
export function MobileSingleChoice({
  label,
  value,
  options,
  columns = 2,
  required = false,
  onChange,
}: SingleChoiceProps) {
  const normalized: ChoiceOption[] = options.map((o) =>
    typeof o === "string" ? { value: o, label: o } : o
  );

  return (
    <div className="form-group">
      <label className="form-label">
        {label}
        {required ? " *" : ""}
      </label>
      <div
        className="choice-grid"
        style={{ gridTemplateColumns: `repeat(${columns}, minmax(0, 1fr))` }}
      >
        {normalized.map((opt) => {
          const selected = opt.value === value;
          return (
            <button
              key={opt.value}
              type="button"
              className={`choice-card ${selected ? "is-selected" : ""}`}
              aria-pressed={selected}
              onClick={() => onChange(opt.value)}
            >
              <span className={`choice-indicator is-radio ${selected ? "is-selected" : ""}`}>
                {selected && <Check size={12} strokeWidth={3} />}
              </span>
              <span className="choice-card-label">{opt.label}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}

interface MultiChoiceProps {
  label: string;
  values: string[];
  options: (string | ChoiceOption)[];
  columns?: 1 | 2 | 3;
  onChange: (values: string[]) => void;
}

/**
 * Unmistakable Multi-Select Category Cards (Checkboxes):
 * - Selected items turn solid EMA Forest Green (#043016) with white bold text and checkmark.
 */
export function MobileMultiChoice({
  label,
  values,
  options,
  columns = 2,
  onChange,
}: MultiChoiceProps) {
  const normalized: ChoiceOption[] = options.map((o) =>
    typeof o === "string" ? { value: o, label: o } : o
  );

  const toggle = (val: string) => {
    if (values.includes(val)) {
      onChange(values.filter((v) => v !== val));
    } else {
      onChange([...values, val]);
    }
  };

  return (
    <div className="form-group">
      <label className="form-label">{label}</label>
      <div
        className="choice-grid"
        style={{ gridTemplateColumns: `repeat(${columns}, minmax(0, 1fr))` }}
      >
        {normalized.map((opt) => {
          const selected = values.includes(opt.value);
          return (
            <button
              key={opt.value}
              type="button"
              className={`choice-card ${selected ? "is-selected" : ""}`}
              aria-pressed={selected}
              onClick={() => toggle(opt.value)}
            >
              <span className={`choice-indicator ${selected ? "is-selected" : ""}`}>
                {selected && <Check size={12} strokeWidth={3} />}
              </span>
              <span className="choice-card-label">{opt.label}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
