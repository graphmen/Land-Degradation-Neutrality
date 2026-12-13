import { useMemo, useState } from "react";
import { Check, ChevronDown, Search, X } from "lucide-react";

export interface PickListOption {
  value: string;
  label: string;
  sublabel?: string;
}

interface MobilePickListProps {
  label: string;
  value: string;
  options: (string | PickListOption)[];
  placeholder?: string;
  required?: boolean;
  disabled?: boolean;
  onChange: (value: string) => void;
}

/**
 * Custom Traditional Mobile Picklist (Bottom Sheet Dialog)
 * - Uniform 46px field trigger with clear selected value & downward chevron.
 * - Opens a traditional radio-style picklist with large 50px touch rows and
 *   automatic search bar when there are more than 7 choices.
 */
export default function MobilePickList({
  label,
  value,
  options,
  placeholder = "Select an option...",
  required = false,
  disabled = false,
  onChange,
}: MobilePickListProps) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");

  const normalized: PickListOption[] = useMemo(
    () =>
      options.map((opt) =>
        typeof opt === "string" ? { value: opt, label: opt } : opt
      ),
    [options]
  );

  const selectedOption = normalized.find((o) => o.value === value);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return normalized;
    return normalized.filter(
      (o) =>
        o.label.toLowerCase().includes(q) ||
        (o.sublabel && o.sublabel.toLowerCase().includes(q))
    );
  }, [normalized, query]);

  const handleSelect = (val: string) => {
    onChange(val);
    setOpen(false);
    setQuery("");
  };

  return (
    <div className="form-group">
      <label className="form-label">
        {label}
        {required ? " *" : ""}
      </label>

      <button
        type="button"
        disabled={disabled}
        onClick={() => {
          if (!disabled) setOpen(true);
        }}
        className={`picklist-trigger ${selectedOption ? "has-value" : ""} ${disabled ? "is-disabled" : ""}`}
        aria-haspopup="listbox"
        aria-expanded={open}
      >
        <span className="picklist-trigger-text">
          {selectedOption ? selectedOption.label : placeholder}
        </span>
        <ChevronDown size={18} className="picklist-chevron" />
      </button>

      {open && (
        <div
          className="picklist-backdrop"
          onClick={() => {
            setOpen(false);
            setQuery("");
          }}
        >
          <div
            className="picklist-sheet"
            role="dialog"
            aria-label={label}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="picklist-sheet-header">
              <div className="picklist-sheet-title">{label}</div>
              <button
                type="button"
                className="picklist-close-btn"
                onClick={() => {
                  setOpen(false);
                  setQuery("");
                }}
                aria-label="Close"
              >
                <X size={20} />
              </button>
            </div>

            {normalized.length > 7 && (
              <div className="picklist-search-wrap">
                <Search size={16} className="picklist-search-icon" />
                <input
                  type="text"
                  className="picklist-search-input"
                  placeholder={`Search ${label.toLowerCase()}...`}
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  autoFocus
                />
              </div>
            )}

            <div className="picklist-options" role="listbox">
              {filtered.length === 0 ? (
                <div className="picklist-empty">No matching options found.</div>
              ) : (
                filtered.map((opt) => {
                  const isSelected = opt.value === value;
                  return (
                    <button
                      key={opt.value}
                      type="button"
                      role="option"
                      aria-selected={isSelected}
                      className={`picklist-option-row ${isSelected ? "is-selected" : ""}`}
                      onClick={() => handleSelect(opt.value)}
                    >
                      <span className={`picklist-radio ${isSelected ? "is-selected" : ""}`}>
                        {isSelected && <Check size={13} strokeWidth={3} />}
                      </span>
                      <span className="picklist-option-copy">
                        <span className="picklist-option-label">{opt.label}</span>
                        {opt.sublabel && (
                          <span className="picklist-option-sub">{opt.sublabel}</span>
                        )}
                      </span>
                    </button>
                  );
                })
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
