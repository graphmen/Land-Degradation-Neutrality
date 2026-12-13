import fs from "fs/promises";
import path from "path";

type ModFile = {
  additions: Record<string, unknown>[];
  deletions: string[];
  edits: Record<string, Record<string, unknown>>;
};

const IS_VERCEL = Boolean(process.env.VERCEL);
const VERCEL_MOD_DIR = path.join("/tmp", "ema-local-mods");

function getModPath(kind: "ldn" | "soil" | "drylands") {
  const filename = `${kind}-modifications.json`;
  return IS_VERCEL
    ? path.join(VERCEL_MOD_DIR, filename)
    : path.join(process.cwd(), "public", filename);
}

function getDataPath(kind: "ldn" | "soil" | "drylands") {
  return path.join(process.cwd(), "public", `${kind}-data.json`);
}

async function loadMod(modPath: string): Promise<ModFile> {
  try {
    const data = await fs.readFile(modPath, "utf-8");
    return JSON.parse(data) as ModFile;
  } catch {
    return { additions: [], deletions: [], edits: {} };
  }
}

async function saveMod(modPath: string, mod: ModFile) {
  await fs.mkdir(path.dirname(modPath), { recursive: true });
  await fs.writeFile(modPath, JSON.stringify(mod, null, 2), "utf-8");
}

async function syncDataFile(dataPath: string, mod: ModFile) {
  // Never attempt to write into Vercel's read-only public/ directory
  if (IS_VERCEL) return;
  try {
    const rawData = await fs.readFile(dataPath, "utf-8");
    const json = JSON.parse(rawData);
    const records = json.records || [];

    const filtered = records.filter(
      (r: { _id?: unknown; id?: unknown }) => !mod.deletions.includes(String(r._id ?? r.id))
    );

    const edited = filtered.map((r: { _id?: unknown; id?: unknown }) => {
      const rid = String(r._id ?? r.id);
      if (mod.edits[rid]) return { ...r, ...mod.edits[rid] };
      return r;
    });

    const seen = new Set(edited.map((r: { _id?: unknown; id?: unknown }) => String(r._id ?? r.id)));
    for (const add of mod.additions) {
      const aid = String((add as { _id?: unknown })._id);
      if (!seen.has(aid)) {
        edited.push(add);
        seen.add(aid);
      }
    }

    json.records = edited;
    json.count = edited.length;
    await fs.writeFile(dataPath, JSON.stringify(json, null, 2), "utf-8");
  } catch (err) {
    console.warn(
      `Deferred sync of ${dataPath} (file may be locked — mod ledger is source of truth until next API read):`,
      err instanceof Error ? err.message : err
    );
  }
}

export async function appendLocalRecords(
  kind: "ldn" | "soil" | "drylands",
  records: Record<string, unknown> | Record<string, unknown>[]
) {
  const list = Array.isArray(records) ? records : [records];
  const modPath = getModPath(kind);
  const dataPath = getDataPath(kind);
  try {
    const mod = await loadMod(modPath);
    mod.additions.push(...list);
    await saveMod(modPath, mod);
    await syncDataFile(dataPath, mod);
  } catch (err) {
    console.warn(`appendLocalRecords(${kind}) warning:`, err instanceof Error ? err.message : err);
  }
}

/** Patch a record in the local modification ledger (Supabase sync is Phase 2). */
export async function patchLocalRecord(
  kind: "ldn" | "soil" | "drylands",
  recordId: string,
  fields: Record<string, unknown>
) {
  const modPath = getModPath(kind);
  const dataPath = getDataPath(kind);
  const mod = await loadMod(modPath);
  const id = String(recordId);

  const addedIndex = mod.additions.findIndex(
    (r: Record<string, unknown>) => String(r._id ?? r.id) === id
  );
  if (addedIndex !== -1) {
    mod.additions[addedIndex] = { ...mod.additions[addedIndex], ...fields };
  } else {
    mod.edits[id] = { ...(mod.edits[id] || {}), ...fields };
  }
  await saveMod(modPath, mod);
  await syncDataFile(dataPath, mod);
}
