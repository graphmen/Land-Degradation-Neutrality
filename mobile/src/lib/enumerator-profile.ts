import { Preferences } from "@capacitor/preferences";

export interface EnumeratorProfile {
  enumeratorName: string;
  email: string;
  role: string;
  station: string;
  phone: string;
  team: string;
  province: string;
  district: string;
  ward: string;
  apiBaseUrl: string;
  authToken: string;
  authenticated: boolean;
}

const STORAGE_KEY = "ema_ldn_enumerator_profile_v1";

function detectDefaultApiBaseUrl(): string {
  const envUrl =
    import.meta.env.VITE_API_BASE_URL || import.meta.env.VITE_TELEMETRY_URL;
  if (envUrl) return envUrl;
  if (
    typeof window !== "undefined" &&
    (window.location.hostname === "localhost" ||
      window.location.hostname === "127.0.0.1")
  ) {
    return "http://localhost:3000";
  }
  return "https://land-degradation-neutrality.vercel.app";
}

export const DEFAULT_API_BASE_URL = detectDefaultApiBaseUrl();

export const ZIMBABWE_PROVINCE_DISTRICTS: Record<string, string[]> = {
  Bulawayo: ["Bulawayo"],
  Harare: ["Harare", "Chitungwiza", "Epworth"],
  Manicaland: ["Buhera", "Chimanimani", "Chipinge", "Makoni", "Mutare", "Mutasa", "Nyanga"],
  "Mashonaland Central": [
    "Bindura",
    "Mbire",
    "Guruve",
    "Mazowe",
    "Mount Darwin",
    "Rushinga",
    "Shamva",
    "Muzarabani",
  ],
  "Mashonaland East": [
    "Chikomba",
    "Goromonzi",
    "Hwedza",
    "Marondera",
    "Mudzi",
    "Murehwa",
    "Mutoko",
    "Seke",
    "Uzumba-Maramba-Pfungwe",
  ],
  "Mashonaland West": [
    "Chegutu",
    "Hurungwe",
    "Kariba",
    "Makonde",
    "Mhondoro-Ngezi",
    "Sanyati",
    "Zvimba",
  ],
  Masvingo: ["Bikita", "Chiredzi", "Chivi", "Gutu", "Masvingo", "Mwenezi", "Zaka"],
  "Matabeleland North": [
    "Binga",
    "Bubi",
    "Hwange",
    "Lupane",
    "Nkayi",
    "Tsholotsho",
    "Umguza",
  ],
  "Matabeleland South": [
    "Beitbridge",
    "Bulilima",
    "Mangwe",
    "Gwanda",
    "Insiza",
    "Matobo",
    "Umzingwane",
  ],
  Midlands: [
    "Chirumhanzu",
    "Gokwe North",
    "Gokwe South",
    "Gweru",
    "Kwekwe",
    "Mberengwa",
    "Shurugwi",
    "Zvishavane",
  ],
};

export const EMPTY_PROFILE: EnumeratorProfile = {
  enumeratorName: "",
  email: "",
  role: "",
  station: "",
  phone: "",
  team: "",
  province: "",
  district: "",
  ward: "",
  apiBaseUrl: DEFAULT_API_BASE_URL,
  authToken: "",
  authenticated: false,
};

export async function loadEnumeratorProfile(): Promise<EnumeratorProfile> {
  try {
    const { value } = await Preferences.get({ key: STORAGE_KEY });
    if (value) {
      const parsed = JSON.parse(value) as Partial<EnumeratorProfile>;
      return {
        ...EMPTY_PROFILE,
        ...parsed,
        apiBaseUrl: parsed.apiBaseUrl || DEFAULT_API_BASE_URL,
      };
    }
  } catch {
    // Fallback to localStorage on web preview
  }
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as Partial<EnumeratorProfile>;
      return {
        ...EMPTY_PROFILE,
        ...parsed,
        apiBaseUrl: parsed.apiBaseUrl || DEFAULT_API_BASE_URL,
      };
    }
  } catch {
    // ignore
  }
  return { ...EMPTY_PROFILE };
}

export async function saveEnumeratorProfile(profile: EnumeratorProfile): Promise<void> {
  const payload = JSON.stringify(profile);
  try {
    await Preferences.set({ key: STORAGE_KEY, value: payload });
  } catch {
    // ignore
  }
  try {
    window.localStorage.setItem(STORAGE_KEY, payload);
  } catch {
    // ignore
  }
}
