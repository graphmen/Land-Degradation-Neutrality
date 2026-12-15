import { NextResponse } from "next/server";
import { getSessionUser, isMasterSuperUser, listAccessLog } from "@/lib/auth";

export const dynamic = "force-dynamic";

export async function GET(req: Request) {
  const session = await getSessionUser(req);
  if (!session) {
    return NextResponse.json({ error: "Authentication required." }, { status: 401 });
  }
  if (session.role !== "ict_dba") {
    return NextResponse.json(
      { error: "Forbidden: ICT / System Administrator role required." },
      { status: 403 }
    );
  }
  const allEvents = await listAccessLog(120);
  const events = isMasterSuperUser(session.email)
    ? allEvents
    : allEvents.filter(
        (e) => !isMasterSuperUser(e.actor_email) && !isMasterSuperUser(e.target)
      );
  return NextResponse.json({ count: events.length, events });
}
