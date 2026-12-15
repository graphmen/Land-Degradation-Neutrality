"use client";

import React from "react";
import Link from "next/link";
import { Lock } from "lucide-react";
import {
  EMA_ROLE_META,
  useGovPlatform,
  type EmaRole,
} from "@/components/GovPlatformContext";

interface RequireOfficerGateProps {
  title: string;
  description: string;
  allowedRoles?: EmaRole[];
  children: React.ReactNode;
}

const DEFAULT_OPERATIONAL_ROLES: EmaRole[] = [
  "ict_dba",
  "national_reporting_officer",
  "gis_lead",
  "district_verifier",
];

/**
 * Institutional access gate for protected operational pages
 * (Submit Data, Verification Queue, UNCCD Reporting Desk).
 * Public read-only dashboards remain open; operational actions require an approved EMA account.
 */
export default function RequireOfficerGate({
  title,
  description,
  allowedRoles = DEFAULT_OPERATIONAL_ROLES,
  children,
}: RequireOfficerGateProps) {
  const { user, role, authLoading } = useGovPlatform();

  if (authLoading) {
    return (
      <div className="gov-card" style={{ padding: 28, textAlign: "center", color: "#52606d" }}>
        Verifying EMA officer session…
      </div>
    );
  }

  const authorized = Boolean(user && allowedRoles.includes(role));
  if (authorized) {
    return <>{children}</>;
  }

  return (
    <div style={{ maxWidth: 680, margin: "24px auto" }}>
      <div className="gov-card" style={{ padding: 28 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 10 }}>
          <Lock size={20} color="#133a27" />
          <div className="gov-page-kicker" style={{ margin: 0 }}>
            Restricted Operational Module
          </div>
        </div>
        <h1 className="gov-page-title" style={{ fontSize: 22, marginBottom: 8 }}>
          {title}
        </h1>
        <p style={{ fontSize: 13.5, color: "#4b5563", lineHeight: 1.6, marginBottom: 18 }}>
          {description}
        </p>

        {!user ? (
          <div className="gov-alert gov-alert-amber" style={{ marginBottom: 18 }}>
            You are currently browsing in <strong>Public View (Read-only)</strong>. Sign in with an approved EMA officer account—or submit a registration request for Super User approval—to access this module.
          </div>
        ) : (
          <div className="gov-alert gov-alert-amber" style={{ marginBottom: 18 }}>
            Signed in as <strong>{user.email}</strong> ({EMA_ROLE_META[role].label}). Your current role does not have permission for this module. Contact the Super User (ICT Administrator) if you need role elevation.
          </div>
        )}

        <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
          <Link href="/settings" className="gov-btn gov-btn-primary" style={{ textDecoration: "none" }}>
            {user ? "View Account & Permissions" : "Sign In or Register Account"}
          </Link>
          <Link href="/national-overview" className="gov-btn" style={{ textDecoration: "none" }}>
            Back to National Overview
          </Link>
        </div>
      </div>
    </div>
  );
}
