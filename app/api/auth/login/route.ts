import { NextResponse } from "next/server";
import {
  appendAccessLog,
  buildSessionCookieHeader,
  createSessionToken,
  loadUsers,
  saveUsers,
  toPublicUser,
  verifyPassword,
} from "@/lib/auth";

export const dynamic = "force-dynamic";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
};

export async function OPTIONS() {
  return new NextResponse(null, { status: 204, headers: CORS_HEADERS });
}

export async function POST(req: Request) {
  try {
    const body = (await req.json()) as { email?: string; password?: string; client?: string };
    const email = String(body.email ?? "").trim().toLowerCase();
    const password = String(body.password ?? "");
    const clientSource = body.client === "mobile" ? "Mobile Field App" : "Web Portal";

    if (!email || !password) {
      return NextResponse.json(
        { error: "Email and password are required." },
        { status: 400, headers: CORS_HEADERS }
      );
    }

    const users = await loadUsers();
    const user = users.find((u) => u.email.toLowerCase() === email);

    if (!user || !verifyPassword(password, user.password_hash)) {
      await appendAccessLog({
        action: "login_failed",
        actor_email: email,
        actor_role: user?.role ?? "unknown",
        detail: `Invalid credentials (${clientSource})`,
      });
      return NextResponse.json(
        { error: "Invalid email or password." },
        { status: 401, headers: CORS_HEADERS }
      );
    }

    if (user.status === "pending") {
      await appendAccessLog({
        action: "login_failed",
        actor_email: email,
        actor_role: user.role,
        detail: `Sign-in blocked: account awaiting ICT approval (${clientSource})`,
      });
      return NextResponse.json(
        {
          error:
            "Your account registration is awaiting approval by the EMA ICT Administrator.",
          status: "pending",
        },
        { status: 403, headers: CORS_HEADERS }
      );
    }

    if (user.status === "rejected") {
      return NextResponse.json(
        {
          error:
            "This account request was declined. Please contact EMA ICT Administration.",
          status: "rejected",
        },
        { status: 403, headers: CORS_HEADERS }
      );
    }

    if (!user.active || user.status === "suspended") {
      await appendAccessLog({
        action: "login_failed",
        actor_email: email,
        actor_role: user.role,
        detail: `Account is suspended (${clientSource})`,
      });
      return NextResponse.json(
        {
          error:
            "This officer account is suspended. Contact EMA ICT Administration.",
          status: "suspended",
        },
        { status: 403, headers: CORS_HEADERS }
      );
    }

    user.last_login_at = new Date().toISOString();
    await saveUsers(users);

    const token = createSessionToken(user);
    await appendAccessLog({
      action: "login_success",
      actor_email: user.email,
      actor_role: user.role,
      detail: `Signed in via ${clientSource} (${user.station})`,
    });

    const res = NextResponse.json(
      {
        authenticated: true,
        token,
        user: toPublicUser(user),
      },
      { headers: CORS_HEADERS }
    );
    res.cookies.set(buildSessionCookieHeader(token));
    return res;
  } catch (e: unknown) {
    return NextResponse.json(
      { error: e instanceof Error ? e.message : "Authentication failed" },
      { status: 500, headers: CORS_HEADERS }
    );
  }
}
