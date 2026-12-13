import { useEffect, useRef, useState } from "react";
import { Camera, CameraResultType, CameraSource } from "@capacitor/camera";
import { Camera as CameraIcon, Check, Crosshair, RotateCcw } from "lucide-react";
import {
  MUNSELL_CHIPS,
  MUNSELL_HUES,
  findMunsellByCode,
  matchMunsellColor,
  rgbToHex,
  type MunsellMatch,
} from "../lib/munsell";
import MobilePickList from "./MobilePickList";

interface MunsellColorSelectorProps {
  value: string;
  onChange: (munsellValue: string) => void;
  onError?: (msg: string) => void;
}

type MunsellMode = "physical" | "camera";

/**
 * Dual-Mode Soil Color Recorder:
 *  1. Physical Munsell Chart (Hue filter + traditional picklist + manual entry)
 *  2. Electronic Camera Munsell (Phone camera capture + tap-to-sample reticle + CIE L*a*b* matching)
 */
export default function MunsellColorSelector({
  value,
  onChange,
  onError,
}: MunsellColorSelectorProps) {
  const [mode, setMode] = useState<MunsellMode>("physical");
  const [hueFilter, setHueFilter] = useState<string>("All");

  // Electronic camera state
  const [photoDataUrl, setPhotoDataUrl] = useState<string | null>(null);
  const [samplePoint, setSamplePoint] = useState<{ x: number; y: number }>({ x: 0.5, y: 0.5 });
  const [sampledHex, setSampledHex] = useState<string | null>(null);
  const [matches, setMatches] = useState<MunsellMatch[]>([]);
  const [selectedMatchCode, setSelectedMatchCode] = useState<string>("");

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const matchedChip = findMunsellByCode(value);

  const filteredChips =
    hueFilter === "All"
      ? MUNSELL_CHIPS
      : MUNSELL_CHIPS.filter((c) => c.hue === hueFilter);

  // Analyze pixels around samplePoint whenever photoDataUrl or samplePoint changes
  useEffect(() => {
    if (!photoDataUrl || !canvasRef.current) return;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d", { willReadFrequently: true });
    if (!ctx) return;

    const img = new Image();
    img.onload = () => {
      const targetW = 360;
      const targetH = Math.max(200, Math.min(280, Math.round((img.height / img.width) * targetW)));
      canvas.width = targetW;
      canvas.height = targetH;
      ctx.drawImage(img, 0, 0, targetW, targetH);

      const cx = Math.round(samplePoint.x * targetW);
      const cy = Math.round(samplePoint.y * targetH);
      const radius = 14;
      const sx = Math.max(0, cx - radius);
      const sy = Math.max(0, cy - radius);
      const sw = Math.min(targetW - sx, radius * 2);
      const sh = Math.min(targetH - sy, radius * 2);

      const data = ctx.getImageData(sx, sy, sw, sh).data;
      let rSum = 0;
      let gSum = 0;
      let bSum = 0;
      const pixels = data.length / 4;
      for (let i = 0; i < data.length; i += 4) {
        rSum += data[i];
        gSum += data[i + 1];
        bSum += data[i + 2];
      }
      const rAvg = rSum / Math.max(1, pixels);
      const gAvg = gSum / Math.max(1, pixels);
      const bAvg = bSum / Math.max(1, pixels);

      const hex = rgbToHex(rAvg, gAvg, bAvg);
      setSampledHex(hex);
      const top = matchMunsellColor(rAvg, gAvg, bAvg, 3);
      setMatches(top);
      if (top[0]) {
        setSelectedMatchCode(top[0].code);
      }

      // Draw crisp sampling reticle overlay on canvas
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(cx, cy, radius + 2, 0, Math.PI * 2);
      ctx.stroke();

      ctx.strokeStyle = "#133a27";
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.arc(cx, cy, radius + 2, 0, Math.PI * 2);
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(cx - 6, cy);
      ctx.lineTo(cx + 6, cy);
      ctx.moveTo(cx, cy - 6);
      ctx.lineTo(cx, cy + 6);
      ctx.stroke();
    };
    img.src = photoDataUrl;
  }, [photoDataUrl, samplePoint]);

  const handleCaptureCamera = async () => {
    try {
      const photo = await Camera.getPhoto({
        quality: 80,
        width: 1024,
        allowEditing: false,
        resultType: CameraResultType.DataUrl,
        source: CameraSource.Camera,
      });
      if (photo.dataUrl) {
        setSamplePoint({ x: 0.5, y: 0.5 });
        setPhotoDataUrl(photo.dataUrl);
      }
    } catch {
      // Fallback to native file/camera input (web preview or if prompt needed)
      fileInputRef.current?.click();
    }
  };

  const handleFileSelected = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      if (typeof reader.result === "string") {
        setSamplePoint({ x: 0.5, y: 0.5 });
        setPhotoDataUrl(reader.result);
      }
    };
    reader.onerror = () => onError?.("Could not read selected soil image.");
    reader.readAsDataURL(file);
    e.target.value = "";
  };

  const handleCanvasTap = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = Math.max(0.08, Math.min(0.92, (e.clientX - rect.left) / rect.width));
    const y = Math.max(0.08, Math.min(0.92, (e.clientY - rect.top) / rect.height));
    setSamplePoint({ x, y });
  };

  const applyCameraReading = (chip: MunsellMatch) => {
    setSelectedMatchCode(chip.code);
    onChange(`${chip.code} ${chip.name} [Camera]`);
  };

  return (
    <div
      style={{
        border: "1px solid #cbd6d0",
        borderRadius: 8,
        padding: 12,
        background: "#f8faf9",
        display: "flex",
        flexDirection: "column",
        gap: 10,
      }}
    >
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8 }}>
        <label className="form-label" style={{ margin: 0 }}>
          Soil Color (Munsell Notation)
        </label>
        {matchedChip && (
          <span
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 6,
              fontSize: 11.5,
              fontWeight: 700,
              color: "#133a27",
            }}
          >
            <span
              style={{
                width: 16,
                height: 16,
                borderRadius: 3,
                background: matchedChip.hex,
                border: "1px solid #94a3b8",
                display: "inline-block",
              }}
            />
            {matchedChip.code}
          </span>
        )}
      </div>

      {/* Mode Switcher: Physical Chart vs Electronic Camera */}
      <div className="choice-grid" style={{ gridTemplateColumns: "repeat(2, minmax(0, 1fr))" }}>
        <button
          type="button"
          className={`choice-card ${mode === "physical" ? "is-selected" : ""}`}
          style={{ minHeight: 40, padding: "8px 10px", fontSize: 12.5 }}
          onClick={() => setMode("physical")}
        >
          <span className={`choice-indicator is-radio ${mode === "physical" ? "is-selected" : ""}`}>
            {mode === "physical" && <Check size={11} strokeWidth={3} />}
          </span>
          <span>Physical Chart</span>
        </button>

        <button
          type="button"
          className={`choice-card ${mode === "camera" ? "is-selected" : ""}`}
          style={{ minHeight: 40, padding: "8px 10px", fontSize: 12.5 }}
          onClick={() => setMode("camera")}
        >
          <span className={`choice-indicator is-radio ${mode === "camera" ? "is-selected" : ""}`}>
            {mode === "camera" && <Check size={11} strokeWidth={3} />}
          </span>
          <span>Electronic Camera</span>
        </button>
      </div>

      {/* MODE 1: Physical Munsell Chart */}
      {mode === "physical" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 5 }}>
            {MUNSELL_HUES.map((h) => {
              const active = hueFilter === h;
              return (
                <button
                  key={h}
                  type="button"
                  onClick={() => setHueFilter(h)}
                  style={{
                    padding: "4px 9px",
                    borderRadius: 4,
                    fontSize: 11.5,
                    fontWeight: active ? 700 : 500,
                    border: active ? "1px solid #133a27" : "1px solid #cbd6d0",
                    background: active ? "#133a27" : "#ffffff",
                    color: active ? "#ffffff" : "#34473c",
                    cursor: "pointer",
                  }}
                >
                  {h}
                </button>
              );
            })}
          </div>

          <MobilePickList
            label="Select from Munsell Chart"
            value={matchedChip?.code || ""}
            placeholder="Choose Munsell chip..."
            options={filteredChips.map((c) => ({
              value: c.code,
              label: `${c.code} — ${c.name}`,
              sublabel: c.socHint,
            }))}
            onChange={(code) => {
              const found = MUNSELL_CHIPS.find((c) => c.code === code);
              onChange(found ? `${found.code} ${found.name} [Chart]` : code);
            }}
          />

          <input
            type="text"
            className="form-input"
            placeholder="Or type custom Munsell code (e.g. 10YR 3/2)"
            value={value}
            onChange={(e) => onChange(e.target.value)}
          />
        </div>
      )}

      {/* MODE 2: Electronic Munsell Camera Analyzer */}
      {mode === "camera" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            capture="environment"
            style={{ display: "none" }}
            onChange={handleFileSelected}
          />

          <div style={{ display: "flex", gap: 8 }}>
            <button
              type="button"
              className="btn-primary"
              style={{ flex: 1, minHeight: 44 }}
              onClick={handleCaptureCamera}
            >
              <CameraIcon size={16} />
              <span>{photoDataUrl ? "Retake Soil Photo" : "Open Munsell Camera"}</span>
            </button>
            {photoDataUrl && (
              <button
                type="button"
                className="btn-secondary"
                style={{ width: "auto", padding: "0 12px" }}
                onClick={() => {
                  setPhotoDataUrl(null);
                  setMatches([]);
                  setSampledHex(null);
                }}
                title="Clear photo"
              >
                <RotateCcw size={15} />
              </button>
            )}
          </div>

          {!photoDataUrl && (
            <div style={{ fontSize: 12, color: "#526358", lineHeight: 1.45 }}>
              Hold the camera 15–20 cm above a freshly exposed soil core in even shade (avoid direct glare),
              then tap the soil surface to match the closest Munsell color chip.
            </div>
          )}

          {photoDataUrl && (
            <>
              <div style={{ position: "relative" }}>
                <canvas
                  ref={canvasRef}
                  onClick={handleCanvasTap}
                  style={{
                    width: "100%",
                    borderRadius: 6,
                    border: "1.5px solid #133a27",
                    display: "block",
                    cursor: "crosshair",
                  }}
                />
                <div
                  style={{
                    marginTop: 5,
                    fontSize: 11.5,
                    color: "#526358",
                    display: "flex",
                    alignItems: "center",
                    gap: 5,
                  }}
                >
                  <Crosshair size={13} color="#133a27" />
                  <span>Tap anywhere on the soil core photo to move the sampling point.</span>
                </div>
              </div>

              {sampledHex && matches.length > 0 && (
                <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                  <div
                    style={{
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "space-between",
                      fontSize: 11.5,
                      color: "#34473c",
                      fontWeight: 600,
                    }}
                  >
                    <span>Closest Munsell Matches (Tap to Apply)</span>
                    <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
                      Sampled:
                      <span
                        style={{
                          width: 14,
                          height: 14,
                          borderRadius: 3,
                          background: sampledHex,
                          border: "1px solid #64748b",
                          display: "inline-block",
                        }}
                      />
                    </span>
                  </div>

                  {matches.map((m) => {
                    const isApplied = value.startsWith(m.code) || selectedMatchCode === m.code;
                    return (
                      <button
                        key={m.code}
                        type="button"
                        onClick={() => applyCameraReading(m)}
                        style={{
                          width: "100%",
                          padding: "9px 11px",
                          borderRadius: 6,
                          border: isApplied ? "1.5px solid #133a27" : "1px solid #cbd6d0",
                          background: isApplied ? "#133a27" : "#ffffff",
                          color: isApplied ? "#ffffff" : "#111d16",
                          display: "flex",
                          alignItems: "center",
                          gap: 10,
                          textAlign: "left",
                          cursor: "pointer",
                        }}
                      >
                        <span
                          style={{
                            width: 28,
                            height: 28,
                            borderRadius: 4,
                            background: m.hex,
                            border: "1.5px solid rgba(255,255,255,0.65)",
                            flexShrink: 0,
                          }}
                        />
                        <span style={{ flex: 1, minWidth: 0 }}>
                          <span style={{ display: "block", fontSize: 13, fontWeight: 700 }}>
                            {m.code} — {m.name}
                          </span>
                          <span
                            style={{
                              display: "block",
                              fontSize: 11,
                              color: isApplied ? "#d6e4da" : "#5a6e62",
                            }}
                          >
                            {m.socHint} · Match {m.confidencePct}% (ΔE {m.deltaE})
                          </span>
                        </span>
                        {isApplied && <Check size={16} strokeWidth={3} />}
                      </button>
                    );
                  })}
                </div>
              )}
            </>
          )}
        </div>
      )}
    </div>
  );
}
