import { NextResponse } from "next/server";
import {
  appendAccessLog,
  getSessionUser,
  loadUsers,
  saveUsers,
  toPublicUser,
} from "@/lib/auth";

export const dynamic = "force-dynamic";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "PATCH, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
};

export async function OPTIONS() {
  return new NextResponse(null, { status: 204, headers: CORS_HEADERS });
}

export async function PATCH(req: Request) {
  const session = await getSessionUser(req);
  if (!session) {
    return NextResponse.json(
      { error: "Authentication required." },
      { status: 401, headers: CORS_HEADERS }
    );
  }

  try {
    const body = (await req.json()) as Record<string, unknown>;
    const users = await loadUsers();
    const target = users.find((u) => u.id === session.id);
    if (!target) {
      return NextResponse.json(
        { error: "Account not found." },
        { status: 404, headers: CORS_HEADERS }
      );
    }

    if (typeof body.full_name === "string" && body.full_name.trim().length >= 3) {
      target.full_name = body.full_name.trim();
    }
    if (typeof body.phone === "string") target.phone = body.phone.trim();
    if (typeof body.station === "string" && body.station.trim()) {
      target.station = body.station.trim();
    }
    if (typeof body.province === "string" && body.province.trim()) {
      target.province = body.province.trim();
    }
    if (typeof body.district === "string") target.district = body.district.trim();
    if (typeof body.team_id === "string") target.team_id = body.team_id.trim();

    await saveUsers(users);
    await appendAccessLog({
      action: "profile_updated",
      actor_email: target.email,
      actor_role: target.role,
      target: target.email,
      detail: `Updated officer profile (${target.province}${target.district ? ` / ${target.district}` : ""})`,
    });

    return NextResponse.json(
      { success: true, user: toPublicUser(target) },
      { headers: CORS_HEADERS }
    );
  } catch (e: unknown) {
    return NextResponse.json(
      { error: e instanceof Error ? e.message : "Failed to update profile." },
      { status: 500, headers: CORS_HEADERS }
    );
  }
}
