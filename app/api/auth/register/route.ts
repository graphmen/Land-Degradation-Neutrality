import crypto from "crypto";
import { NextResponse } from "next/server";
import {
  appendAccessLog,
  hashPassword,
  loadUsers,
  saveUsers,
  toPublicUser,
  type EmaRole,
  type StoredUser,
} from "@/lib/auth";

export const dynamic = "force-dynamic";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
};

// Self-registrants may request operational roles; ICT/DBA is provisioned by an existing Admin only
const SELF_REGISTER_ROLES: EmaRole[] = [
  "district_verifier",
  "national_reporting_officer",
  "gis_lead",
  "public_donor",
];

export async function OPTIONS() {
  return new NextResponse(null, { status: 204, headers: CORS_HEADERS });
}

export async function POST(req: Request) {
  try {
    const body = (await req.json()) as Record<string, unknown>;
    const fullName = String(body.full_name ?? "").trim();
    const email = String(body.email ?? "").trim().toLowerCase();
    const password = String(body.password ?? "");
    const requestedRole = String(body.role ?? "district_verifier") as EmaRole;
    const province = String(body.province ?? "Harare").trim();
    const district = String(body.district ?? "").trim();
    const station = String(body.station ?? "EMA Provincial / District Office").trim();
    const teamId = String(body.team_id ?? "").trim();
    const phone = String(body.phone ?? "").trim();
    const notes = String(body.registration_notes ?? "").trim();

    if (!fullName || fullName.length < 3) {
      return NextResponse.json(
        { error: "Please enter your full name (at least 3 characters)." },
        { status: 400, headers: CORS_HEADERS }
      );
    }

    if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      return NextResponse.json(
        { error: "Please enter a valid official email address." },
        { status: 400, headers: CORS_HEADERS }
      );
    }

    if (password.length < 8) {
      return NextResponse.json(
        { error: "Password must be at least 8 characters long." },
        { status: 400, headers: CORS_HEADERS }
      );
    }

    const role: EmaRole = SELF_REGISTER_ROLES.includes(requestedRole)
      ? requestedRole
      : "district_verifier";

    const users = await loadUsers();
    const existing = users.find((u) => u.email.toLowerCase() === email);
    if (existing) {
      const statusMsg =
        existing.status === "pending"
          ? "An account request for this email is already pending ICT Administrator approval."
          : "An account with this email already exists. Please sign in or contact ICT Administration.";
      return NextResponse.json(
        { error: statusMsg },
        { status: 409, headers: CORS_HEADERS }
      );
    }

    const created: StoredUser = {
      id: `usr-${crypto.randomBytes(4).toString("hex")}`,
      email,
      full_name: fullName,
      role,
      status: "pending",
      active: false,
      station,
      province,
      district,
      team_id: teamId,
      phone,
      password_hash: hashPassword(password),
      registration_notes: notes,
      approved_by: null,
      approved_at: null,
      created_at: new Date().toISOString(),
      last_login_at: null,
    };

    users.unshift(created);
    await saveUsers(users);
    await appendAccessLog({
      action: "user_registered",
      actor_email: email,
      actor_role: role,
      target: email,
      detail: `Self-registration requested by ${fullName} (${province}${district ? ` / ${district}` : ""}) for ${role}`,
    });

    return NextResponse.json(
      {
        success: true,
        status: "pending",
        message:
          "Registration submitted. Your account is pending approval by the EMA ICT Administrator.",
        user: toPublicUser(created),
      },
      { status: 201, headers: CORS_HEADERS }
    );
  } catch (e: unknown) {
    return NextResponse.json(
      { error: e instanceof Error ? e.message : "Registration failed." },
      { status: 500, headers: CORS_HEADERS }
    );
  }
}
