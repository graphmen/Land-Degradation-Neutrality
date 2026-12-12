import { NextResponse } from "next/server";
import fs from "fs/promises";
import path from "path";
import { getSessionUser } from "@/lib/auth";

export const dynamic = "force-dynamic";

const FEEDBACK_PATH = process.env.VERCEL
  ? path.join("/tmp", "support-feedback.json")
  : path.join(process.cwd(), "public", "support-feedback.json");

export type FeedbackEntry = {
  id: string;
  created_at: string;
  category: string;
  module: string;
  subject: string;
  officer_name: string;
  email: string;
  phone?: string;
  station: string;
  message: string;
  status: "open" | "reviewed" | "resolved";
};

async function readEntries(): Promise<FeedbackEntry[]> {
  try {
    const raw = await fs.readFile(FEEDBACK_PATH, "utf-8");
    const parsed = JSON.parse(raw) as { entries?: FeedbackEntry[] };
    return Array.isArray(parsed.entries) ? parsed.entries : [];
  } catch {
    return [];
  }
}

async function writeEntries(entries: FeedbackEntry[]) {
  await fs.writeFile(
    FEEDBACK_PATH,
    JSON.stringify({ updated_at: new Date().toISOString(), entries }, null, 2),
    "utf-8"
  );
}

export async function GET() {
  const entries = await readEntries();
  return NextResponse.json({ count: entries.length, entries });
}

export async function POST(req: Request) {
  try {
    const body = (await req.json()) as Record<string, unknown>;
    const message = String(body.message ?? "").trim();
    if (!message) {
      return NextResponse.json({ error: "Message is required." }, { status: 400 });
    }

    const entries = await readEntries();
    const entry: FeedbackEntry = {
      id: `MSG-${Date.now().toString().slice(-6)}`,
      created_at: new Date().toISOString(),
      category: String(body.category ?? "Contact Administrator"),
      module: String(body.module ?? "National Platform"),
      subject: String(body.subject ?? "General Enquiry").trim() || "General Enquiry",
      officer_name: String(body.officer_name ?? "EMA Portal User").trim() || "EMA Portal User",
      email: String(body.email ?? "").trim(),
      phone: String(body.phone ?? "").trim() || undefined,
      station: String(body.station ?? "Zimbabwe").trim() || "Zimbabwe",
      message,
      status: "open",
    };

    entries.unshift(entry);
    await writeEntries(entries);
    return NextResponse.json({ success: true, entry }, { status: 201 });
  } catch (e: unknown) {
    return NextResponse.json(
      { error: e instanceof Error ? e.message : "Failed to save message" },
      { status: 500 }
    );
  }
}

export async function PATCH(req: Request) {
  const session = await getSessionUser();
  if (!session || session.role !== "ict_dba") {
    return NextResponse.json(
      { error: "ICT Administrator sign-in required to update message status." },
      { status: 403 }
    );
  }
  try {
    const body = (await req.json()) as { id?: string; status?: "open" | "reviewed" | "resolved" };
    if (!body.id || !body.status) {
      return NextResponse.json({ error: "id and status are required." }, { status: 400 });
    }
    const entries = await readEntries();
    const target = entries.find((e) => e.id === body.id);
    if (!target) {
      return NextResponse.json({ error: "Message not found." }, { status: 404 });
    }
    target.status = body.status;
    await writeEntries(entries);
    return NextResponse.json({ success: true, entry: target });
  } catch (e: unknown) {
    return NextResponse.json(
      { error: e instanceof Error ? e.message : "Failed to update message" },
      { status: 500 }
    );
  }
}
