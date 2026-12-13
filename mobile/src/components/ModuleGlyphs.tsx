import type { ModuleId } from "../lib/submission-envelope";

interface GlyphProps {
  id: ModuleId | "queue";
  size?: number;
}

/**
 * Bespoke Technical GIS & Environmental Survey SVG Emblems
 * Purpose-drawn for EMA Zimbabwe LDN field modules (replaces generic stock icons).
 */
export default function ModuleGlyph({ id, size = 38 }: GlyphProps) {
  switch (id) {
    case "so1_land_cover":
      // Cartographic land-parcel polygon + grid vertices
      return (
        <svg width={size} height={size} viewBox="0 0 40 40" fill="none" aria-hidden="true">
          <rect x="3" y="3" width="34" height="34" rx="4" fill="#f3f6f4" stroke="#cbd6d0" strokeWidth="1.2" />
          <path d="M10 27L14 13L26 11L31 23L21 30L10 27Z" fill="#dce7e1" stroke="#133a27" strokeWidth="1.8" strokeLinejoin="round" />
          <circle cx="14" cy="13" r="2.2" fill="#133a27" />
          <circle cx="26" cy="11" r="2.2" fill="#133a27" />
          <circle cx="31" cy="23" r="2.2" fill="#133a27" />
          <circle cx="21" cy="30" r="2.2" fill="#133a27" />
          <circle cx="10" cy="27" r="2.2" fill="#133a27" />
        </svg>
      );

    case "so1_soil_soc":
      // Soil horizon profile (0-10, 10-20, 20-30 cm strata + core cylinder)
      return (
        <svg width={size} height={size} viewBox="0 0 40 40" fill="none" aria-hidden="true">
          <rect x="3" y="3" width="34" height="34" rx="4" fill="#f3f6f4" stroke="#cbd6d0" strokeWidth="1.2" />
          <rect x="9" y="10" width="22" height="5" fill="#133a27" />
          <rect x="9" y="16.5" width="22" height="6" fill="#2f6f55" />
          <rect x="9" y="24" width="22" height="6" fill="#8faea0" />
          <line x1="20" y1="7" x2="20" y2="33" stroke="#ffffff" strokeWidth="1.8" strokeDasharray="2 2" />
        </svg>
      );

    case "pressures":
      // Topographic contour lines with disturbance marker
      return (
        <svg width={size} height={size} viewBox="0 0 40 40" fill="none" aria-hidden="true">
          <rect x="3" y="3" width="34" height="34" rx="4" fill="#f3f6f4" stroke="#cbd6d0" strokeWidth="1.2" />
          <path d="M8 28C12 22 18 22 22 18C26 14 29 12 32 11" stroke="#5a6e62" strokeWidth="1.6" strokeLinecap="round" />
          <path d="M8 22C13 17 17 16 21 12" stroke="#8faea0" strokeWidth="1.5" strokeLinecap="round" />
          <path d="M14 30C19 26 24 25 32 19" stroke="#8faea0" strokeWidth="1.5" strokeLinecap="round" />
          <circle cx="24" cy="20" r="4.5" fill="#991b1b" />
          <line x1="24" y1="17.8" x2="24" y2="20.6" stroke="#ffffff" strokeWidth="1.6" strokeLinecap="round" />
          <circle cx="24" cy="22.4" r="0.9" fill="#ffffff" />
        </svg>
      );

    case "so4_interventions":
      // Terraced contour reclamation bands
      return (
        <svg width={size} height={size} viewBox="0 0 40 40" fill="none" aria-hidden="true">
          <rect x="3" y="3" width="34" height="34" rx="4" fill="#f3f6f4" stroke="#cbd6d0" strokeWidth="1.2" />
          <path d="M8 28C13 23 27 23 32 28" stroke="#133a27" strokeWidth="2.2" strokeLinecap="round" />
          <path d="M9 22C14 17 26 17 31 22" stroke="#2f6f55" strokeWidth="2" strokeLinecap="round" />
          <path d="M12 16C16 12 24 12 28 16" stroke="#6f9484" strokeWidth="1.8" strokeLinecap="round" />
          <path d="M20 11V29" stroke="#133a27" strokeWidth="1.4" strokeDasharray="2 2" />
        </svg>
      );

    case "drylands_ilup":
      // Arid-zone survey reticle & quadrant axes
      return (
        <svg width={size} height={size} viewBox="0 0 40 40" fill="none" aria-hidden="true">
          <rect x="3" y="3" width="34" height="34" rx="4" fill="#f3f6f4" stroke="#cbd6d0" strokeWidth="1.2" />
          <circle cx="20" cy="20" r="9.5" stroke="#133a27" strokeWidth="1.8" fill="#dce7e1" />
          <line x1="20" y1="7" x2="20" y2="33" stroke="#133a27" strokeWidth="1.5" />
          <line x1="7" y1="20" x2="33" y2="20" stroke="#133a27" strokeWidth="1.5" />
          <circle cx="20" cy="20" r="2.6" fill="#133a27" />
        </svg>
      );

    case "queue":
    default:
      // Field ledger & batch upload lines
      return (
        <svg width={size} height={size} viewBox="0 0 40 40" fill="none" aria-hidden="true">
          <rect x="3" y="3" width="34" height="34" rx="4" fill="#f3f6f4" stroke="#cbd6d0" strokeWidth="1.2" />
          <line x1="10" y1="14" x2="22" y2="14" stroke="#133a27" strokeWidth="2" strokeLinecap="round" />
          <line x1="10" y1="20" x2="20" y2="20" stroke="#2f6f55" strokeWidth="2" strokeLinecap="round" />
          <line x1="10" y1="26" x2="22" y2="26" stroke="#6f9484" strokeWidth="2" strokeLinecap="round" />
          <path d="M28 27V14M28 14L24.5 17.5M28 14L31.5 17.5" stroke="#133a27" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      );
  }
}
