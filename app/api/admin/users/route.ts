import crypto from "crypto";
import { NextResponse } from "next/server";
import {
  appendAccessLog,
  deleteUserById,
  getAuthStorageMode,
  getSessionUser,
  hashPassword,
  isMasterSuperUser,
  loadUsers,
  MAX_SUPER_USERS,
  saveUsers,
  toPublicUser,
  type AccountStatus,
  type EmaRole,
  type StoredUser,
} from "@/lib/auth";

export const dynamic = "force-dynamic";

const VALID_ROLES: EmaRole[] = [
  "national_reporting_officer",
  "district_verifier",
  "gis_lead",
  "ict_dba",
  "public_donor",
];

const VALID_STATUSES: AccountStatus[] = ["active", "pending", "suspended", "rejected"];

async function requireAdmin(req: Request) {
  const session = await getSessionUser(req);
  if (!session) {
    return { error: NextResponse.json({ error: "Authentication required." }, { status: 401 }) };
  }
  if (session.role !== "ict_dba") {
    return {
      error: NextResponse.json(
        { error: "Forbidden: ICT / System Administrator role required." },
        { status: 403 }
      ),
    };
  }
  return { session };
}

export async function GET(req: Request) {
  const gate = await requireAdmin(req);
  if (gate.error) return gate.error;
  const allUsers = await loadUsers();
  const actorIsMaster = isMasterSuperUser(gate.session.email);
  // Keep Master Super User hidden from Secondary Super User's directory view
  const visibleUsers = actorIsMaster
    ? allUsers
    : allUsers.filter((u) => !isMasterSuperUser(u.email));
  const pendingCount = visibleUsers.filter((u) => u.status === "pending").length;
  return NextResponse.json({
    count: visibleUsers.length,
    pending_count: pendingCount,
    storage_mode: getAuthStorageMode(),
    users: visibleUsers.map(toPublicUser),
  });
}

export async function POST(req: Request) {
  const gate = await requireAdmin(req);
  if (gate.error) return gate.error;

  try {
    const body = (await req.json()) as Record<string, unknown>;
    const email = String(body.email ?? "").trim().toLowerCase();
    const fullName = String(body.full_name ?? "").trim();
    const role = String(body.role ?? "district_verifier") as EmaRole;
    const station = String(body.station ?? "EMA Zimbabwe").trim();
    const province = String(body.province ?? "Harare").trim();
    const district = String(body.district ?? "").trim();
    const teamId = String(body.team_id ?? "").trim();
    const phone = String(body.phone ?? "").trim();
    const password = String(body.password ?? "");

    if (!email || !fullName || password.length < 8) {
      return NextResponse.json(
        { error: "Full name, valid email, and password (min 8 chars) are required." },
        { status: 400 }
      );
    }
    if (!VALID_ROLES.includes(role)) {
      return NextResponse.json({ error: "Invalid EMA role." }, { status: 400 });
    }

    const users = await loadUsers();
    if (users.some((u) => u.email.toLowerCase() === email)) {
      return NextResponse.json(
        { error: "An account with this email already exists." },
        { status: 409 }
      );
    }

    // Enforce Dual Super-User Governance (Max 2 Super Users; only Master Super User can assign Super User role)
    if (role === "ict_dba") {
      if (!isMasterSuperUser(gate.session.email) && email !== "manuza3993@gmail.com") {
        return NextResponse.json(
          { error: "Only the Master Super User can assign the Super User role." },
          { status: 403 }
        );
      }
      const activeSupers = users.filter((u) => u.role === "ict_dba" && u.status === "active");
      if (activeSupers.length >= MAX_SUPER_USERS && email !== "manuza3993@gmail.com") {
        return NextResponse.json(
          {
            error: `Maximum of ${MAX_SUPER_USERS} Super Users reached. Revoke the Secondary Super User before assigning another.`,
          },
          { status: 400 }
        );
      }
    }

    const now = new Date().toISOString();
    const created: StoredUser = {
      id: `usr-${crypto.randomBytes(4).toString("hex")}`,
      email,
      full_name: fullName,
      role,
      status: "active",
      station,
      province,
      district,
      team_id: teamId,
      phone,
      active: true,
      password_hash: hashPassword(password),
      registration_notes: "Provisioned directly by ICT Administrator",
      approved_by: gate.session.email,
      approved_at: now,
      created_at: now,
      last_login_at: null,
    };

    users.unshift(created);
    await saveUsers(users);
    await appendAccessLog({
      action: "user_created",
      actor_email: gate.session.email,
      actor_role: gate.session.role,
      target: email,
      detail: `Provisioned ${fullName} (${role}) at ${station} (${province})`,
    });

    return NextResponse.json({ success: true, user: toPublicUser(created) }, { status: 201 });
  } catch (e: unknown) {
    return NextResponse.json(
      { error: e instanceof Error ? e.message : "Failed to create user" },
      { status: 500 }
    );
  }
}

export async function PATCH(req: Request) {
  const gate = await requireAdmin(req);
  if (gate.error) return gate.error;

  try {
    const body = (await req.json()) as Record<string, unknown>;
    const id = String(body.id ?? "");
    if (!id) {
      return NextResponse.json({ error: "User id is required." }, { status: 400 });
    }

    const users = await loadUsers();
    const target = users.find((u) => u.id === id);
    if (!target) {
      return NextResponse.json({ error: "User not found." }, { status: 404 });
    }

    const actorIsMaster = isMasterSuperUser(gate.session.email);
    const targetIsMaster = isMasterSuperUser(target.email);

    // Protect Master Super User from being modified by Secondary Super User
    if (targetIsMaster && !actorIsMaster) {
      return NextResponse.json(
        { error: "The Master Super User account cannot be modified by another administrator." },
        { status: 403 }
      );
    }

    const prevStatus = target.status;
    const changes: string[] = [];

    if (typeof body.full_name === "string" && body.full_name.trim()) {
      target.full_name = body.full_name.trim();
      changes.push("name");
    }
    if (typeof body.station === "string" && body.station.trim()) {
      target.station = body.station.trim();
      changes.push("station");
    }
    if (typeof body.province === "string" && body.province.trim()) {
      target.province = body.province.trim();
      changes.push("province");
    }
    if (typeof body.district === "string") {
      target.district = body.district.trim();
      changes.push("district");
    }
    if (typeof body.team_id === "string") {
      target.team_id = body.team_id.trim();
      changes.push("team_id");
    }
    if (typeof body.phone === "string") {
      target.phone = body.phone.trim();
      changes.push("phone");
    }
    if (typeof body.role === "string" && VALID_ROLES.includes(body.role as EmaRole)) {
      const nextRole = body.role as EmaRole;
      if (targetIsMaster && nextRole !== "ict_dba") {
        return NextResponse.json(
          { error: "The Master Super User account cannot be demoted." },
          { status: 400 }
        );
      }
      if (target.id === gate.session.id && nextRole !== "ict_dba") {
        return NextResponse.json(
          { error: "Cannot demote your own active Super User account." },
          { status: 400 }
        );
      }
      // Granting or revoking Super User (ict_dba) is restricted to the Master Super User, max 2 total
      if ((nextRole === "ict_dba" || target.role === "ict_dba") && nextRole !== target.role) {
        if (!actorIsMaster) {
          return NextResponse.json(
            { error: "Only the Master Super User can assign or revoke the Secondary Super User role." },
            { status: 403 }
          );
        }
        if (nextRole === "ict_dba") {
          const activeSupers = users.filter(
            (u) => u.role === "ict_dba" && u.status === "active" && u.id !== target.id
          );
          if (activeSupers.length >= MAX_SUPER_USERS) {
            return NextResponse.json(
              {
                error: `Maximum of ${MAX_SUPER_USERS} Super Users reached. Revoke the current Secondary Super User first.`,
              },
              { status: 400 }
            );
          }
        }
      }
      target.role = nextRole;
      changes.push(`role=${nextRole}`);
    }

    // Handle explicit status transitions (approve / reject / suspend / activate)
    if (typeof body.status === "string" && VALID_STATUSES.includes(body.status as AccountStatus)) {
      const nextStatus = body.status as AccountStatus;
      if (target.id === gate.session.id && nextStatus !== "active") {
        return NextResponse.json(
          { error: "Cannot suspend or deactivate your own active session." },
          { status: 400 }
        );
      }
      target.status = nextStatus;
      target.active = nextStatus === "active";
      if (nextStatus === "active" && prevStatus === "pending") {
        target.approved_by = gate.session.email;
        target.approved_at = new Date().toISOString();
      }
      changes.push(`status=${nextStatus}`);
    } else if (typeof body.active === "boolean") {
      if (target.id === gate.session.id && !body.active) {
        return NextResponse.json(
          { error: "Cannot suspend your own active administrator account." },
          { status: 400 }
        );
      }
      target.active = body.active;
      target.status = body.active ? "active" : "suspended";
      changes.push(body.active ? "activated" : "suspended");
    }

    let isPasswordReset = false;
    if (typeof body.reset_password === "string" && body.reset_password.length >= 8) {
      target.password_hash = hashPassword(body.reset_password);
      changes.push("password_reset");
      isPasswordReset = true;
    }

    await saveUsers(users);

    const auditAction = isPasswordReset
      ? "password_reset"
      : prevStatus === "pending" && target.status === "active"
        ? "user_approved"
        : prevStatus === "pending" && target.status === "rejected"
          ? "user_rejected"
          : "user_updated";

    await appendAccessLog({
      action: auditAction,
      actor_email: gate.session.email,
      actor_role: gate.session.role,
      target: target.email,
      detail: changes.length ? `Updated ${changes.join(", ")}` : "Account updated",
    });

    return NextResponse.json({ success: true, user: toPublicUser(target) });
  } catch (e: unknown) {
    return NextResponse.json(
      { error: e instanceof Error ? e.message : "Failed to update user" },
      { status: 500 }
    );
  }
}

export async function DELETE(req: Request) {
  const gate = await requireAdmin(req);
  if (gate.error) return gate.error;

  const { searchParams } = new URL(req.url);
  const id = searchParams.get("id") ?? "";
  if (!id) {
    return NextResponse.json({ error: "User id is required." }, { status: 400 });
  }
  if (id === gate.session.id) {
    return NextResponse.json(
      { error: "Cannot delete your own active administrator account." },
      { status: 400 }
    );
  }

  const users = await loadUsers();
  const idx = users.findIndex((u) => u.id === id);
  if (idx === -1) {
    return NextResponse.json({ error: "User not found." }, { status: 404 });
  }
  if (isMasterSuperUser(users[idx].email)) {
    return NextResponse.json(
      { error: "The Master Super User account cannot be deleted." },
      { status: 403 }
    );
  }
  if (users[idx].role === "ict_dba" && !isMasterSuperUser(gate.session.email)) {
    return NextResponse.json(
      { error: "Only the Master Super User can remove a Secondary Super User." },
      { status: 403 }
    );
  }

  const [removed] = users.splice(idx, 1);
  await saveUsers(users);
  await deleteUserById(id);
  await appendAccessLog({
    action: "user_deleted",
    actor_email: gate.session.email,
    actor_role: gate.session.role,
    target: removed.email,
    detail: `Removed account ${removed.full_name} (${removed.role})`,
  });

  return NextResponse.json({ success: true });
}
