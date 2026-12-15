import { useEffect, useState } from "react";
import { RefreshCw, Trash, Edit2, CheckCircle, Wifi } from "lucide-react";
import {
  getLdnDrafts,
  getSoilDrafts,
  getDrylandsDrafts,
  deleteLdnDraft,
  deleteSoilDraft,
  deleteDrylandsDraft,
} from "../lib/db";
import type { LdnDraft, SoilDraft, DrylandsDraft } from "../lib/db";
import { DEFAULT_API_BASE_URL } from "../lib/enumerator-profile";

interface DraftQueueProps {
  apiBaseUrl?: string;
  authToken?: string;
  onRequireSignIn?: () => void;
  onSuccess: (message: string) => void;
  onError: (message: string) => void;
  onEditDraft: (id: string, type: "ldn" | "soil" | "drylands") => void;
}

export default function DraftQueue({
  apiBaseUrl,
  authToken,
  onRequireSignIn,
  onSuccess,
  onError,
  onEditDraft,
}: DraftQueueProps) {
  const [ldnDrafts, setLdnDrafts] = useState<LdnDraft[]>([]);
  const [soilDrafts, setSoilDrafts] = useState<SoilDraft[]>([]);
  const [drylandsDrafts, setDrylandsDrafts] = useState<DrylandsDraft[]>([]);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);

  const serverUrl = (apiBaseUrl || DEFAULT_API_BASE_URL).replace(/\/$/, "");

  const loadDrafts = async () => {
    setLoading(true);
    try {
      const [ldnList, soilList, drylandsList] = await Promise.all([
        getLdnDrafts(),
        getSoilDrafts(),
        getDrylandsDrafts(),
      ]);
      setLdnDrafts(ldnList);
      setSoilDrafts(soilList);
      setDrylandsDrafts(drylandsList);
    } catch (e: unknown) {
      onError(`Failed to load drafts: ${e instanceof Error ? e.message : String(e)}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDrafts();
  }, []);

  const handleDelete = async (id: string, type: "ldn" | "soil" | "drylands") => {
    try {
      if (type === "ldn") {
        await deleteLdnDraft(id);
        setLdnDrafts((prev) => prev.filter((x) => x.id !== id));
      } else if (type === "soil") {
        await deleteSoilDraft(id);
        setSoilDrafts((prev) => prev.filter((x) => x.id !== id));
      } else {
        await deleteDrylandsDraft(id);
        setDrylandsDrafts((prev) => prev.filter((x) => x.id !== id));
      }
      onSuccess("Draft deleted.");
    } catch (e: unknown) {
      onError(`Delete failed: ${e instanceof Error ? e.message : String(e)}`);
    }
  };

  const buildHeaders = () => {
    const headers: Record<string, string> = { "Content-Type": "application/json" };
    if (authToken) headers.Authorization = `Bearer ${authToken}`;
    return headers;
  };

  const triggerSync = async () => {
    if (!authToken) {
      onError("Sign in with an approved EMA account to sync field drafts.");
      onRequireSignIn?.();
      return;
    }
    const totalDrafts = ldnDrafts.length + soilDrafts.length + drylandsDrafts.length;
    if (totalDrafts === 0) {
      onError("No core field drafts waiting to sync.");
      return;
    }

    setSyncing(true);
    let ldnSuccess = 0;
    let soilSuccess = 0;
    let drylandsSuccess = 0;
    let failedCount = 0;
    let lastErr = "";

    const headers = buildHeaders();

    for (const draft of ldnDrafts) {
      try {
        const response = await fetch(`${serverUrl}/api/submit/ldn`, {
          method: "POST",
          headers,
          body: JSON.stringify(draft),
          mode: "cors",
        });
        const resJson = (await response.json().catch(() => ({}))) as {
          success?: boolean;
          error?: string;
        };
        if (response.ok && resJson.success !== false) {
          ldnSuccess++;
          await deleteLdnDraft(draft.id);
        } else {
          lastErr = resJson.error || `HTTP ${response.status}`;
          failedCount++;
        }
      } catch (err: unknown) {
        lastErr = err instanceof Error ? err.message : "Network error";
        failedCount++;
      }
    }

    for (const draft of soilDrafts) {
      try {
        const response = await fetch(`${serverUrl}/api/submit/soil`, {
          method: "POST",
          headers,
          body: JSON.stringify(draft),
          mode: "cors",
        });
        const resJson = (await response.json().catch(() => ({}))) as {
          success?: boolean;
          error?: string;
        };
        if (response.ok && resJson.success !== false) {
          soilSuccess++;
          await deleteSoilDraft(draft.id);
        } else {
          lastErr = resJson.error || `HTTP ${response.status}`;
          failedCount++;
        }
      } catch (err: unknown) {
        lastErr = err instanceof Error ? err.message : "Network error";
        failedCount++;
      }
    }

    for (const draft of drylandsDrafts) {
      try {
        const response = await fetch(`${serverUrl}/api/submit/drylands`, {
          method: "POST",
          headers,
          body: JSON.stringify(draft),
          mode: "cors",
        });
        const resJson = (await response.json().catch(() => ({}))) as {
          success?: boolean;
          error?: string;
        };
        if (response.ok && resJson.success !== false) {
          drylandsSuccess++;
          await deleteDrylandsDraft(draft.id);
        } else {
          lastErr = resJson.error || `HTTP ${response.status}`;
          failedCount++;
        }
      } catch (err: unknown) {
        lastErr = err instanceof Error ? err.message : "Network error";
        failedCount++;
      }
    }

    await loadDrafts();
    setSyncing(false);

    const syncedTotal = ldnSuccess + soilSuccess + drylandsSuccess;
    if (failedCount === 0 && syncedTotal > 0) {
      onSuccess(
        `Synced ${syncedTotal} record(s) to EMA Platform (${ldnSuccess} Land Cover, ${soilSuccess} Soil, ${drylandsSuccess} Drylands).`
      );
    } else if (syncedTotal > 0) {
      onError(`Synced ${syncedTotal}, failed ${failedCount} (${lastErr}).`);
    } else {
      onError(`Sync failed (${lastErr || "Check Server URL in Account settings"}).`);
    }
  };

  if (loading) {
    return (
      <div className="mobile-card" style={{ padding: 20, textAlign: "center", color: "#52606d" }}>
        Loading offline drafts...
      </div>
    );
  }

  const totalDrafts = ldnDrafts.length + soilDrafts.length + drylandsDrafts.length;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <div className="mobile-card" style={{ padding: 14 }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 10,
            marginBottom: 10,
          }}
        >
          <div>
            <h3 style={{ margin: 0, fontSize: 15, fontWeight: 700, color: "#111827" }}>
              Core Field Drafts ({totalDrafts})
            </h3>
            <p style={{ margin: "2px 0 0", fontSize: 12, color: "#52606d" }}>
              Land Cover, Soil Core &amp; Drylands records saved offline
            </p>
          </div>
          <span
            style={{
              fontSize: 11,
              fontWeight: 600,
              color: "#133a27",
              display: "inline-flex",
              alignItems: "center",
              gap: 4,
            }}
          >
            <Wifi size={12} /> {authToken ? "Authenticated" : "Ready"}
          </span>
        </div>

        <button
          type="button"
          className="btn-primary"
          onClick={triggerSync}
          disabled={syncing || totalDrafts === 0}
        >
          <RefreshCw size={15} className={syncing ? "animate-spin" : ""} />
          {syncing
            ? "Uploading to EMA Platform..."
            : `Sync ${totalDrafts} Core Draft${totalDrafts === 1 ? "" : "s"}`}
        </button>

        {totalDrafts === 0 ? (
          <div
            style={{
              marginTop: 12,
              padding: "14px 12px",
              textAlign: "center",
              color: "#52606d",
              fontSize: 12.5,
              border: "1px dashed #cbd5e1",
              borderRadius: 6,
            }}
          >
            <CheckCircle size={18} color="#133a27" style={{ marginBottom: 4 }} />
            <div>All Land Cover, Soil Core, and Drylands drafts are synced.</div>
          </div>
        ) : (
          <div style={{ display: "flex", flexDirection: "column", gap: 8, marginTop: 12 }}>
            {ldnDrafts.map((d) => (
              <div
                key={d.id}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  padding: "10px 12px",
                  border: "1px solid #e2e8f0",
                  borderRadius: 6,
                  background: "#ffffff",
                }}
              >
                <div>
                  <div style={{ fontSize: 13, fontWeight: 700, color: "#111827" }}>
                    Land Cover · {d.ceid || d.dist || "Field Plot"}
                  </div>
                  <div style={{ fontSize: 11.5, color: "#52606d" }}>
                    {d.dist || "District"} · {d.landcov || "LC"} · {new Date(d.createdAt).toLocaleDateString()}
                  </div>
                </div>
                <div style={{ display: "flex", gap: 6 }}>
                  <button
                    type="button"
                    className="btn-secondary"
                    style={{ width: "auto", padding: "6px 10px" }}
                    onClick={() => onEditDraft(d.id, "ldn")}
                    title="Edit draft"
                  >
                    <Edit2 size={13} />
                  </button>
                  <button
                    type="button"
                    className="btn-danger"
                    onClick={() => handleDelete(d.id, "ldn")}
                    title="Delete draft"
                  >
                    <Trash size={13} />
                  </button>
                </div>
              </div>
            ))}

            {soilDrafts.map((d) => (
              <div
                key={d.id}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  padding: "10px 12px",
                  border: "1px solid #e2e8f0",
                  borderRadius: 6,
                  background: "#ffffff",
                }}
              >
                <div>
                  <div style={{ fontSize: 13, fontWeight: 700, color: "#111827" }}>
                    Soil Core · {d.ceid || "Soil Sample"}
                  </div>
                  <div style={{ fontSize: 11.5, color: "#52606d" }}>
                    {d.cores?.length ?? 0} horizon(s) · {new Date(d.createdAt).toLocaleDateString()}
                  </div>
                </div>
                <div style={{ display: "flex", gap: 6 }}>
                  <button
                    type="button"
                    className="btn-secondary"
                    style={{ width: "auto", padding: "6px 10px" }}
                    onClick={() => onEditDraft(d.id, "soil")}
                    title="Edit draft"
                  >
                    <Edit2 size={13} />
                  </button>
                  <button
                    type="button"
                    className="btn-danger"
                    onClick={() => handleDelete(d.id, "soil")}
                    title="Delete draft"
                  >
                    <Trash size={13} />
                  </button>
                </div>
              </div>
            ))}

            {drylandsDrafts.map((d) => (
              <div
                key={d.id}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  padding: "10px 12px",
                  border: "1px solid #e2e8f0",
                  borderRadius: 6,
                  background: "#ffffff",
                }}
              >
                <div>
                  <div style={{ fontSize: 13, fontWeight: 700, color: "#111827" }}>
                    Drylands · {d.ward_name || d.village_location || "ILUP Plot"}
                  </div>
                  <div style={{ fontSize: 11.5, color: "#52606d" }}>
                    {d.village_location || d.enumerator_name || ""} · {new Date(d.createdAt).toLocaleDateString()}
                  </div>
                </div>
                <div style={{ display: "flex", gap: 6 }}>
                  <button
                    type="button"
                    className="btn-secondary"
                    style={{ width: "auto", padding: "6px 10px" }}
                    onClick={() => onEditDraft(d.id, "drylands")}
                    title="Edit draft"
                  >
                    <Edit2 size={13} />
                  </button>
                  <button
                    type="button"
                    className="btn-danger"
                    onClick={() => handleDelete(d.id, "drylands")}
                    title="Delete draft"
                  >
                    <Trash size={13} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
