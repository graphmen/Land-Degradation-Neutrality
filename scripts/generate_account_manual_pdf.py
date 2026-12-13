#!/usr/bin/env python3
"""
Generate a concise, print-ready institutional PDF manual:
  EMA Zimbabwe LDN — Account Registration, Access Control & Data Sync Manual
Outputs:
  - LDN Database Princeples/EMA_Zimbabwe_LDN_Account_Management_Manual.pdf
  - public/training/EMA_Zimbabwe_LDN_Account_Management_Manual.pdf
"""
import base64
import pathlib
import shutil
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOGO_PATH = ROOT / "public" / "ema-logo.png"
OUT_PRIMARY = ROOT / "LDN Database Princeples" / "EMA_Zimbabwe_LDN_Account_Management_Manual.pdf"
OUT_PUBLIC = ROOT / "public" / "training" / "EMA_Zimbabwe_LDN_Account_Management_Manual.pdf"


def logo_data_uri() -> str:
    if LOGO_PATH.exists():
        b64 = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{b64}"
    return ""


HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>EMA Zimbabwe LDN — Account Registration &amp; Management Manual</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Segoe UI", Arial, Helvetica, sans-serif;
    color: #1a1f24;
    font-size: 10pt;
    line-height: 1.5;
    margin: 0;
  }}
  .cover {{
    border: 1.5px solid #133a27;
    border-top: 8px solid #133a27;
    padding: 26px 28px;
    margin-bottom: 18px;
    background: #ffffff;
  }}
  .cover-top {{
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 16px;
    padding-bottom: 14px;
    border-bottom: 1px solid #d5dce0;
  }}
  .cover-logo {{
    width: 64px;
    height: 64px;
    border-radius: 50%;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    object-fit: contain;
    padding: 4px;
  }}
  .kicker {{
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #133a27;
    margin-bottom: 3px;
  }}
  .cover h1 {{
    font-size: 19pt;
    line-height: 1.2;
    margin: 0 0 6px;
    color: #0f172a;
  }}
  .cover .sub {{
    font-size: 10.5pt;
    color: #475569;
    margin: 0;
  }}
  .meta-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-top: 14px;
    font-size: 8.5pt;
  }}
  .meta-box {{
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    padding: 8px 10px;
  }}
  .meta-box .lbl {{
    color: #64748b;
    font-weight: 700;
    text-transform: uppercase;
    font-size: 7.5pt;
    margin-bottom: 2px;
  }}
  .meta-box .val {{
    color: #0f172a;
    font-weight: 600;
  }}
  h2 {{
    font-size: 13pt;
    color: #133a27;
    border-bottom: 2px solid #133a27;
    padding-bottom: 4px;
    margin: 20px 0 10px;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.5pt;
    color: #0f172a;
    margin: 12px 0 6px;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 8px; }}
  ol, ul {{ margin: 4px 0 10px; padding-left: 20px; }}
  li {{ margin-bottom: 4px; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 14px;
    font-size: 9pt;
  }}
  th {{
    background: #133a27;
    color: #ffffff;
    text-align: left;
    padding: 7px 8px;
    font-weight: 700;
    font-size: 8.5pt;
  }}
  td {{
    border: 1px solid #d5dce0;
    padding: 6px 8px;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{
    background: #f8fafc;
  }}
  .callout {{
    border-left: 3.5px solid #133a27;
    background: #f4f7f5;
    padding: 10px 12px;
    margin: 10px 0 14px;
    font-size: 9.2pt;
  }}
  .callout strong {{ color: #133a27; }}
  code {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 8.8pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
  }}
  .page-break {{ page-break-before: always; }}
  .footer-note {{
    margin-top: 22px;
    padding-top: 10px;
    border-top: 1px solid #cbd5e1;
    font-size: 8.5pt;
    color: #64748b;
    display: flex;
    justify-content: space-between;
  }}
</style>
</head>
<body>

<div class="cover">
  <div class="cover-top">
    <img src="{logo}" class="cover-logo" alt="EMA Zimbabwe" />
    <div>
      <div class="kicker">Environmental Management Agency (EMA) · Republic of Zimbabwe</div>
      <h1>Account Registration, Access Control &amp; Data Sync Manual</h1>
      <p class="sub">Operational guide for EMA Officers, Provincial Verifiers, Mobile Field Teams, and ICT Administrators</p>
    </div>
  </div>
  <div class="meta-grid">
    <div class="meta-box"><div class="lbl">Platform</div><div class="val">Zimbabwe LDN Web &amp; Mobile</div></div>
    <div class="meta-box"><div class="lbl">Version</div><div class="val">Release v3.3 (2026)</div></div>
    <div class="meta-box"><div class="lbl">Audience</div><div class="val">EMA Staff &amp; ICT Admins</div></div>
    <div class="meta-box"><div class="lbl">Portal Path</div><div class="val">System &amp; Support → Access</div></div>
  </div>
</div>

<h2>1. Overview &amp; Unified Account Architecture</h2>
<p>
  The Zimbabwe Land Degradation Neutrality (LDN) National Platform uses a single unified EMA Officer Account across both the
  <strong>National Web Portal</strong> and the <strong>EMA LDN Field Android Application</strong>. Every officer registers once,
  receives role-based approval from the EMA ICT Administrator, and uses the exact same email address and password to sign in on
  the web and on mobile devices in the field.
</p>
<div class="callout">
  <strong>Security Standard:</strong> Passwords are never stored in plain text. All credentials are protected with salted
  <code>scrypt</code> cryptographic hashing. Web sessions use signed <code>HttpOnly</code> cookies, and Android mobile sessions
  use signed 7-day Bearer tokens stored securely in device preferences so officers can work completely offline and sync when network coverage returns.
</div>

<h2>2. EMA Roles &amp; Permission Matrix</h2>
<p>Access across the platform is governed by five institutional roles:</p>
<table>
  <thead>
    <tr>
      <th>EMA Role</th>
      <th>Intended Personnel</th>
      <th>Core Permissions</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>ICT / DBA Administrator</strong><br/><code>ict_dba</code></td>
      <td>EMA Head Office ICT &amp; Database Administrators</td>
      <td>Full system administration: approve/decline registrations, provision accounts, assign roles, suspend/reactivate users, reset passwords, view Security Audit Log, plus all verification and reporting functions.</td>
    </tr>
    <tr>
      <td><strong>National Reporting Officer</strong><br/><code>national_reporting_officer</code></td>
      <td>UNCCD National Focal Point &amp; National LDN Desk</td>
      <td>District &amp; National verification, lock approved records for UNCCD PRAIS 4 submission, access Reporting Desk &amp; exports, view restricted layers.</td>
    </tr>
    <tr>
      <td><strong>GIS Lead</strong><br/><code>gis_lead</code></td>
      <td>EMA Geomatics &amp; Remote Sensing Specialists</td>
      <td>View restricted spatial layers, inspect national GIS overlays, access Reporting Desk analytics and spatial exports.</td>
    </tr>
    <tr>
      <td><strong>District Verifier / Field Officer</strong><br/><code>district_verifier</code></td>
      <td>Provincial &amp; District Environmental Officers, Field Enumerators</td>
      <td>Capture offline field data on Android Mobile (SO1–SO5), sync records to the National Platform, submit web observations, and perform district-level QA verification.</td>
    </tr>
    <tr>
      <td><strong>Public / Donor (Read-only)</strong><br/><code>public_donor</code></td>
      <td>External Partners, Researchers &amp; Donors</td>
      <td>Read-only access to public national dashboards, non-restricted maps, and published summary reports.</td>
    </tr>
  </tbody>
</table>

<h2>3. How Officers Register for an Account (Web or Mobile)</h2>
<h3>Option A — Register on the National Web Portal</h3>
<ol>
  <li>Open the EMA LDN Web Portal and go to <strong>System &amp; Support → Access &amp; Settings</strong> (<code>/settings</code>).</li>
  <li>On the right-hand panel titled <strong>Register New Officer Account</strong>, enter your <strong>Full Name</strong>, <strong>Official Email</strong> (e.g., <code>name@ema.co.zw</code>), <strong>Phone Number</strong>, and <strong>Field Team ID</strong> (e.g., <code>EMA-MAN-02</code>).</li>
  <li>Select your <strong>Province</strong>, <strong>District</strong>, <strong>Office / Station</strong>, and <strong>Requested Role</strong>.</li>
  <li>Create a strong password (minimum 8 characters), confirm it, optionally add a brief justification note, and click <strong>Submit Account Registration</strong>.</li>
  <li>Your account is created in <strong>Pending Approval</strong> status. Once the EMA ICT Administrator approves your request, you may sign in immediately.</li>
</ol>

<h3>Option B — Register Inside the Android Mobile App</h3>
<ol>
  <li>Open <strong>EMA LDN Field</strong> on your Android phone and tap the <strong>Account</strong> button in the top-right corner of the Welcome screen.</li>
  <li>Verify the <strong>EMA National Server URL</strong> at the bottom of the screen (default: live EMA HTTPS portal URL) and tap <strong>Test Server Connection</strong>.</li>
  <li>Tap the <strong>Register</strong> tab, complete your details (Name, Official Email, Phone, Team ID, Province, District, Role, Password), and tap <strong>Submit Account Request</strong>.</li>
  <li>Wait for ICT Administrator approval, then switch to the <strong>Sign In</strong> tab and sign in with your email and password.</li>
</ol>

<div class="page-break"></div>

<h2>4. ICT Administrator Account Management Procedures</h2>
<p>
  Only accounts with the <strong>ICT / DBA Administrator</strong> role can access the <strong>User Directory &amp; Roles</strong>
  and <strong>Security Audit Log</strong> tabs under <strong>Access &amp; Settings</strong>.
</p>

<h3>4.1 Reviewing &amp; Approving Pending Registrations</h3>
<ol>
  <li>Sign in to the Web Portal with your ICT Administrator account and open <strong>Access &amp; Settings → User Directory &amp; Roles</strong>.</li>
  <li>When new self-registrations are waiting, a highlighted <strong>Pending Account Registration Requests</strong> table appears at the top of the page (and the tab badge displays the pending count).</li>
  <li>Verify the applicant's name, official email, province/district, team ID, and requested role.</li>
  <li>Click <strong>Approve</strong> to activate the account immediately, or <strong>Decline</strong> to reject unauthorized requests. Every decision is recorded in the Security Audit Log with your administrator email and timestamp.</li>
</ol>

<h3>4.2 Provisioning an Officer Directly (Instant Activation)</h3>
<ol>
  <li>In <strong>User Directory &amp; Roles</strong>, complete the <strong>Provision New EMA Officer Account</strong> form (Full Name, Email, Temporary Password, Role, Province, District, Team ID, Phone, Station).</li>
  <li>Click <strong>Create &amp; Activate Officer Account</strong>. The account is immediately active.</li>
  <li>Communicate the temporary password securely to the officer and instruct them to update it under <strong>My Account &amp; Profile → Change Password</strong> upon first sign-in.</li>
</ol>

<h3>4.3 Routine Account Maintenance</h3>
<table>
  <thead>
    <tr>
      <th>Task</th>
      <th>Administrator Action</th>
      <th>Effect</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Change Officer Role</strong></td>
      <td>Select the new role from the inline dropdown in the User Directory table.</td>
      <td>Permissions update immediately on next session check; logged in Audit Trail.</td>
    </tr>
    <tr>
      <td><strong>Suspend / Reactivate</strong></td>
      <td>Click <strong>Suspend</strong> (or <strong>Activate</strong>) beside the officer's row.</td>
      <td>Blocks web and mobile sign-in without deleting historical audit records.</td>
    </tr>
    <tr>
      <td><strong>Reset Forgotten Password</strong></td>
      <td>Click <strong>Reset PW</strong> and enter a temporary password (min 8 characters).</td>
      <td>Replaces password hash immediately; officer should change it after signing in.</td>
    </tr>
    <tr>
      <td><strong>Remove Account</strong></td>
      <td>Click <strong>Remove</strong> and confirm the prompt.</td>
      <td>Permanently deletes the account (cannot delete your own active admin session).</td>
    </tr>
  </tbody>
</table>

<h2>5. Mobile Sign-In, Offline Capture &amp; Data Synchronization</h2>
<ol>
  <li><strong>Sign In Once While Online:</strong> Open <strong>Account</strong> in the Android app, confirm the HTTPS Server URL, and sign in with your approved email and password. Your Name, Province, District, Team ID, and Role automatically populate all field forms.</li>
  <li><strong>Collect Data Completely Offline:</strong> In remote wards with zero mobile signal, capture Land Cover &amp; Degradation, Soil Cores (Physical Chart or Camera Munsell), Pressures, Restoration polygons, and Drylands ILUP forms. Every draft is stored safely in local IndexedDB storage on the phone.</li>
  <li><strong>Synchronize When Back in Coverage:</strong> Open the <strong>Queue</strong> tab (bottom bar or Welcome screen). Tap <strong>Sync Pending</strong> for Modular forms (Pressures / Restoration) and <strong>Sync Core Drafts</strong> for Land Cover, Soil Core, and Drylands. The app attaches your authenticated Bearer token so every record is attributed to your officer account in the National Platform and logged in the Audit Trail.</li>
</ol>

<h2>6. Persistent Database Setup &amp; Troubleshooting</h2>
<div class="callout">
  <strong>For ICT / Database Administrators (Supabase Persistent Storage):</strong> Run
  <code>backend/migrations/006_ema_accounts_and_sync.sql</code> once in the Supabase SQL Editor (<code>ldn</code> schema) to
  create <code>ldn.ema_users</code>, <code>ldn.ema_access_log</code>, and <code>ldn.modular_submissions</code>. Once applied,
  the User Directory header automatically displays <strong>Store: Supabase Persistent DB</strong> so all accounts, audit logs,
  and mobile submissions persist permanently across cloud deployments.
</div>

<table>
  <thead>
    <tr>
      <th>Symptom / Message</th>
      <th>Cause</th>
      <th>Resolution</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><em>"Account registration is awaiting approval"</em></td>
      <td>Officer self-registered but ICT Admin has not yet approved.</td>
      <td>ICT Admin opens <strong>User Directory &amp; Roles</strong> and clicks <strong>Approve</strong>.</td>
    </tr>
    <tr>
      <td><em>"Cannot reach server"</em> on Mobile App</td>
      <td>Incorrect Server URL or phone has no internet access.</td>
      <td>Open <strong>Account</strong>, verify the HTTPS URL (no trailing slash), and tap <strong>Test Server Connection</strong>.</td>
    </tr>
    <tr>
      <td><em>"Account is suspended"</em></td>
      <td>Account was deactivated by ICT Administration.</td>
      <td>Contact EMA Head Office ICT to reactivate under User Directory.</td>
    </tr>
    <tr>
      <td>Officer forgot password</td>
      <td>Self-service reset is disabled for government security.</td>
      <td>ICT Admin uses <strong>Reset PW</strong> in User Directory to issue a temporary password.</td>
    </tr>
  </tbody>
</table>

<div class="footer-note">
  <span>Environmental Management Agency (EMA) Zimbabwe · UNCCD PRAIS 4 LDN Platform</span>
  <span>Account Registration &amp; Management Manual · v3.3</span>
</div>

</body>
</html>
"""


def main():
    OUT_PRIMARY.parent.mkdir(parents=True, exist_ok=True)
    OUT_PUBLIC.parent.mkdir(parents=True, exist_ok=True)
    html_rendered = HTML.format(logo=logo_data_uri())

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html_rendered, wait_until="load")
        page.pdf(
            path=str(OUT_PRIMARY),
            format="A4",
            print_background=True,
            margin={"top": "16mm", "right": "14mm", "bottom": "16mm", "left": "14mm"},
        )
        browser.close()

    shutil.copy2(OUT_PRIMARY, OUT_PUBLIC)
    size_kb = OUT_PUBLIC.stat().st_size / 1024
    print(f"Generated Account Management Manual PDF: {OUT_PUBLIC} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
