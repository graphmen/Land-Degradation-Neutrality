import { NextResponse } from "next/server";
import { getAuthStorageMode, getSessionUser } from "@/lib/auth";

export const dynamic = "force-dynamic";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
};

export async function OPTIONS() {
  return new NextResponse(null, { status: 204, headers: CORS_HEADERS });
}

export async function GET(req: Request) {
  const user = await getSessionUser(req);
  if (!user) {
    return NextResponse.json(
      { authenticated: false, user: null, storage_mode: getAuthStorageMode() },
      { headers: CORS_HEADERS }
    );
  }
  return NextResponse.json(
    { authenticated: true, user, storage_mode: getAuthStorageMode() },
    { headers: CORS_HEADERS }
  );
}
