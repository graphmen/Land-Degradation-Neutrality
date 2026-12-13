/**
 * USDA / FAO Standard Munsell Soil Color Reference Database & CIE L*a*b* Matcher
 * Covers standard Southern African / Zimbabwe soil hues (10R, 2.5YR, 5YR, 7.5YR, 10YR, 2.5Y, 5Y, GLEY).
 */

export interface MunsellChip {
  code: string;
  hue: string;
  name: string;
  hex: string;
  socHint: string;
}

export interface MunsellMatch extends MunsellChip {
  deltaE: number;
  confidencePct: number;
}

export const MUNSELL_CHIPS: MunsellChip[] = [
  // 10R (Red ferralitic / iron-rich Zimbabwe soils)
  { code: "10R 3/6", hue: "10R", name: "Dark Red", hex: "#762E25", socHint: "Ferralitic / iron-oxide rich" },
  { code: "10R 4/6", hue: "10R", name: "Red", hex: "#943E32", socHint: "Well-drained oxidized clay" },
  { code: "10R 4/8", hue: "10R", name: "Red", hex: "#A3392A", socHint: "Highly oxidized red clay" },
  { code: "10R 5/6", hue: "10R", name: "Red", hex: "#AE5748", socHint: "Low SOC, well-drained" },

  // 2.5YR (Reddish-brown clay loams — Harare / Mashonaland red soils)
  { code: "2.5YR 2.5/4", hue: "2.5YR", name: "Dark Reddish Brown", hex: "#542C22", socHint: "Moderate–High SOC" },
  { code: "2.5YR 3/4", hue: "2.5YR", name: "Dark Reddish Brown", hex: "#683B2E", socHint: "Moderate SOC, well-drained" },
  { code: "2.5YR 3/6", hue: "2.5YR", name: "Dark Red", hex: "#7A3625", socHint: "Iron-rich red clay loam" },
  { code: "2.5YR 4/4", hue: "2.5YR", name: "Reddish Brown", hex: "#825242", socHint: "Moderate–Low SOC" },
  { code: "2.5YR 4/6", hue: "2.5YR", name: "Red", hex: "#984A34", socHint: "Well-drained red clay" },
  { code: "2.5YR 5/6", hue: "2.5YR", name: "Red", hex: "#B06249", socHint: "Low SOC, leached" },

  // 5YR (Reddish-brown to yellowish-red savannah soils)
  { code: "5YR 2.5/2", hue: "5YR", name: "Dark Reddish Brown", hex: "#47332A", socHint: "High SOC topsoil" },
  { code: "5YR 3/2", hue: "5YR", name: "Dark Reddish Brown", hex: "#574137", socHint: "Moderate–High SOC" },
  { code: "5YR 3/4", hue: "5YR", name: "Dark Reddish Brown", hex: "#6B432F", socHint: "Moderate SOC" },
  { code: "5YR 4/4", hue: "5YR", name: "Reddish Brown", hex: "#855942", socHint: "Moderate–Low SOC" },
  { code: "5YR 4/6", hue: "5YR", name: "Yellowish Red", hex: "#995732", socHint: "Well-drained, low SOC" },
  { code: "5YR 5/4", hue: "5YR", name: "Reddish Brown", hex: "#9E725A", socHint: "Low SOC sandy loam" },
  { code: "5YR 5/6", hue: "5YR", name: "Yellowish Red", hex: "#B37048", socHint: "Low SOC, oxidized" },
  { code: "5YR 6/6", hue: "5YR", name: "Reddish Yellow", hex: "#CA8B62", socHint: "Very low SOC sandy soil" },

  // 7.5YR (Brown & strong brown granite sandveld soils)
  { code: "7.5YR 2.5/1", hue: "7.5YR", name: "Black", hex: "#383431", socHint: "Very High SOC / humic" },
  { code: "7.5YR 2.5/2", hue: "7.5YR", name: "Very Dark Brown", hex: "#43362C", socHint: "High SOC topsoil" },
  { code: "7.5YR 3/2", hue: "7.5YR", name: "Dark Brown", hex: "#54453A", socHint: "Moderate–High SOC" },
  { code: "7.5YR 3/4", hue: "7.5YR", name: "Dark Brown", hex: "#684C35", socHint: "Moderate SOC" },
  { code: "7.5YR 4/4", hue: "7.5YR", name: "Brown", hex: "#836348", socHint: "Moderate–Low SOC" },
  { code: "7.5YR 4/6", hue: "7.5YR", name: "Strong Brown", hex: "#956235", socHint: "Well-drained subsoil" },
  { code: "7.5YR 5/4", hue: "7.5YR", name: "Brown", hex: "#9D7C60", socHint: "Low SOC sandveld" },
  { code: "7.5YR 5/6", hue: "7.5YR", name: "Strong Brown", hex: "#AE7B4B", socHint: "Low SOC, oxidized" },
  { code: "7.5YR 6/4", hue: "7.5YR", name: "Light Brown", hex: "#B7977B", socHint: "Very low SOC sandy" },

  // 10YR (Most common Zimbabwe topsoil, vlei, & granite sandveld hues)
  { code: "10YR 2/1", hue: "10YR", name: "Black", hex: "#33312E", socHint: "Very High SOC / vlei humic" },
  { code: "10YR 2/2", hue: "10YR", name: "Very Dark Brown", hex: "#41372C", socHint: "High SOC topsoil" },
  { code: "10YR 3/1", hue: "10YR", name: "Very Dark Gray", hex: "#4A4743", socHint: "High SOC / vertisol" },
  { code: "10YR 3/2", hue: "10YR", name: "Very Dark Grayish Brown", hex: "#52493E", socHint: "High–Moderate SOC" },
  { code: "10YR 3/3", hue: "10YR", name: "Dark Brown", hex: "#5D4E3B", socHint: "Moderate SOC" },
  { code: "10YR 4/2", hue: "10YR", name: "Dark Grayish Brown", hex: "#6C6356", socHint: "Moderate–Low SOC" },
  { code: "10YR 4/3", hue: "10YR", name: "Brown", hex: "#786650", socHint: "Moderate–Low SOC" },
  { code: "10YR 4/4", hue: "10YR", name: "Dark Yellowish Brown", hex: "#826946", socHint: "Low SOC" },
  { code: "10YR 5/2", hue: "10YR", name: "Grayish Brown", hex: "#867D6F", socHint: "Low SOC, leached sand" },
  { code: "10YR 5/4", hue: "10YR", name: "Yellowish Brown", hex: "#9B825D", socHint: "Low SOC sandveld" },
  { code: "10YR 6/3", hue: "10YR", name: "Pale Brown", hex: "#AD9A7F", socHint: "Very low SOC, depleted" },
  { code: "10YR 6/4", hue: "10YR", name: "Light Yellowish Brown", hex: "#B69C75", socHint: "Very low SOC, sandy" },
  { code: "10YR 7/3", hue: "10YR", name: "Very Pale Brown", hex: "#C8B69B", socHint: "Severely depleted sand" },

  // 2.5Y & 5Y (Alluvial, calcareous & imperfectly drained soils)
  { code: "2.5Y 3/2", hue: "2.5Y", name: "Very Dark Grayish Brown", hex: "#524C3F", socHint: "High–Moderate SOC" },
  { code: "2.5Y 4/2", hue: "2.5Y", name: "Dark Grayish Brown", hex: "#6B6556", socHint: "Imperfect drainage" },
  { code: "2.5Y 5/4", hue: "2.5Y", name: "Light Olive Brown", hex: "#958660", socHint: "Low SOC, seasonal wetness" },
  { code: "2.5Y 6/2", hue: "2.5Y", name: "Light Brownish Gray", hex: "#9E9888", socHint: "Leached / calcareous" },
  { code: "5Y 4/2", hue: "5Y", name: "Olive Gray", hex: "#686959", socHint: "Wetland / vlei margin" },
  { code: "5Y 5/2", hue: "5Y", name: "Olive Gray", hex: "#818271", socHint: "Poor drainage / gleying" },

  // GLEY (Waterlogged wetland / dambos / vlei soils)
  { code: "GLEY1 4/N", hue: "GLEY", name: "Dark Gray (Gleyed)", hex: "#616466", socHint: "Waterlogged / anaerobic vlei" },
  { code: "GLEY1 5/10Y", hue: "GLEY", name: "Greenish Gray (Gleyed)", hex: "#767E77", socHint: "Hydromorphic wetland soil" },
  { code: "GLEY2 5/5BG", hue: "GLEY", name: "Bluish Gray (Gleyed)", hex: "#6F7C7E", socHint: "Permanently saturated vlei" },
];

export const MUNSELL_HUES = ["All", "10YR", "7.5YR", "5YR", "2.5YR", "10R", "2.5Y", "5Y", "GLEY"] as const;

export function hexToRgb(hex: string): [number, number, number] {
  const clean = hex.replace("#", "");
  return [
    parseInt(clean.slice(0, 2), 16),
    parseInt(clean.slice(2, 4), 16),
    parseInt(clean.slice(4, 6), 16),
  ];
}

export function rgbToHex(r: number, g: number, b: number): string {
  const clamp = (n: number) => Math.max(0, Math.min(255, Math.round(n)));
  return (
    "#" +
    [clamp(r), clamp(g), clamp(b)]
      .map((x) => x.toString(16).padStart(2, "0"))
      .join("")
      .toUpperCase()
  );
}

/** Converts sRGB (0-255) to CIE L*a*b* (D65 illuminant) for perceptually uniform soil color matching. */
export function rgbToLab(r: number, g: number, b: number): [number, number, number] {
  const lin = (c: number) => {
    const v = c / 255;
    return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
  };
  const rl = lin(r);
  const gl = lin(g);
  const bl = lin(b);

  const x = (rl * 0.4124564 + gl * 0.3575761 + bl * 0.1804375) / 0.95047;
  const y = (rl * 0.2126729 + gl * 0.7151522 + bl * 0.0721750) / 1.00000;
  const z = (rl * 0.0193339 + gl * 0.1191920 + bl * 0.9503041) / 1.08883;

  const f = (t: number) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
  const fx = f(x);
  const fy = f(y);
  const fz = f(z);

  return [116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)];
}

export function matchMunsellColor(r: number, g: number, b: number, topN = 3): MunsellMatch[] {
  const [L1, a1, b1] = rgbToLab(r, g, b);
  const scored = MUNSELL_CHIPS.map((chip) => {
    const [cr, cg, cb] = hexToRgb(chip.hex);
    const [L2, a2, b2] = rgbToLab(cr, cg, cb);
    const dE = Math.sqrt((L1 - L2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2);
    const confidencePct = Math.max(40, Math.min(99, Math.round(100 - dE * 1.8)));
    return {
      ...chip,
      deltaE: Number(dE.toFixed(1)),
      confidencePct,
    };
  });
  scored.sort((a, b) => a.deltaE - b.deltaE);
  return scored.slice(0, topN);
}

export function findMunsellByCode(text: string): MunsellChip | undefined {
  const norm = text.trim().toUpperCase();
  if (!norm) return undefined;
  return MUNSELL_CHIPS.find((c) => norm.startsWith(c.code.toUpperCase()));
}
