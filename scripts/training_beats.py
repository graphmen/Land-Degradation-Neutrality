"""
Atomic Beat-Synced Training Curriculum for the Zimbabwe EMA LDN National Platform.

Every Beat is 1-2 short sentences paired with ONE exact, DOM-verified UI action
(click, spotlight, scroll, dropdown select, or phone tap). Because each Beat
generates its own short MP3 and records its own 1080p clip in real time on the
persistent browser session, voice narration and on-screen cursor clicks are
mathematically locked in sync with zero drift.

All button, tab, and link labels below are verified directly against the live
running application DOM (http://localhost:3001 and http://localhost:5173).
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Beat:
    beat_id: str
    caption: str
    speech: str
    op: str                                # goto, click_btn, click_link, spotlight_text, scroll, phone_stage, phone_tap, phone_scroll, select_cascade, map_zoom, hold
    target: str = ""                       # route, exact button/link text, or scroll dy
    extra: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ChapterBeats:
    index: int
    slide_index: int
    title_announcement: str
    beats: List[Beat]


INTRO_SPEECH = (
    "Welcome to the official hands-on training course for the Zimbabwe Land Degradation Neutrality "
    "National Platform, built for the Environmental Management Agency of Zimbabwe for UNCCD PRAIS 4 "
    "reporting. In this step-by-step walkthrough, every single click, tab, filter, map layer, and "
    "mobile phone screen is highlighted in real time as we explain it. Let us begin with Chapter One."
)

OUTRO_SPEECH = (
    "You have now completed the full ten-chapter hands-on training for the Zimbabwe Land Degradation "
    "Neutrality National Platform and Android Mobile Field Suite. Every button, workflow, verification "
    "queue, PRAIS 4 export, and offline mobile module is now at your fingertips. For account requests "
    "or district onboarding support, use Contact Admin and Help inside the portal. Thank you for watching."
)


CHAPTER_BEATS: List[ChapterBeats] = [
    # =========================================================================
    # CHAPTER 1: Country Profile & Three-Pillar Navigation (8 Beats)
    # =========================================================================
    ChapterBeats(
        index=1,
        slide_index=1,
        title_announcement="Chapter One. Country Profile and Navigation Overview.",
        beats=[
            Beat(
                beat_id="1.1",
                caption="Landing on Country Profile (/national-overview)",
                speech="When you open the Zimbabwe LDN Portal, you land on the Country Profile workspace showing Zimbabwe's live SDG fifteen point three point one status.",
                op="goto",
                target="/national-overview",
            ),
            Beat(
                beat_id="1.2",
                caption="Sidebar Section 1 — Reporting Workflows",
                speech="Look at the left sidebar under Reporting: Country Profile, Submit Data, Evidence Registry, Verification Queue, Spatial Layers, SDG 15.3.1 Analytics, and PRAIS 4 Reporting.",
                op="sweep_sidebar",
                target="reporting",
            ),
            Beat(
                beat_id="1.3",
                caption="Sidebar Section 2 — Field Datasets",
                speech="Below Reporting is Field Datasets, giving direct access to LDN Field Map, Soil Core Lab, Restoration Projects, Drylands ILUP, Field Gallery, and Data Explorer.",
                op="sweep_sidebar",
                target="datasets",
            ),
            Beat(
                beat_id="1.4",
                caption="Sidebar Section 3 — System & Support",
                speech="At the bottom of the sidebar is System and Support: Mobile Field App, System Administration, Access and Settings, and Contact Admin and Help.",
                op="sweep_sidebar",
                target="system",
            ),
            Beat(
                beat_id="1.5",
                caption="Top KPI Cards — Degraded Land & Field Evidence",
                speech="Across the top of Country Profile, four live KPI cards display SDG 15.3.1 Degraded Land percentage, total Field Evidence Records, Verified and Locked count, and PRAIS 4 Readiness.",
                op="spotlight_text",
                target="SDG 15.3.1 DEGRADED LAND",
            ),
            Beat(
                beat_id="1.6",
                caption="Action Buttons — Refresh, Submit Data, Spatial Map & PRAIS 4",
                speech="In the top-right action bar, click Refresh anytime to reload live database figures, or jump straight into Submit Data, Spatial Map, or PRAIS 4 Submission.",
                op="click_btn",
                target="Refresh",
            ),
            Beat(
                beat_id="1.7",
                caption="National Spatial Corpus & PRAIS 4 Priorities",
                speech="Below the KPIs, the National Spatial Corpus table tracks all thirteen national datasets alongside PRAIS 4 Submission Priorities so focal points see immediately what is ready and what is pending.",
                op="spotlight_text",
                target="National Spatial Corpus",
            ),
            Beat(
                beat_id="1.8",
                caption="Navigating to Submit Data",
                speech="Now let us click Submit Data in the left sidebar to see how institutions register datasets, metadata, and supporting reports.",
                op="click_link",
                target="Submit Data",
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 2: Submit Data, Metadata & Supporting Reports (8 Beats)
    # =========================================================================
    ChapterBeats(
        index=2,
        slide_index=2,
        title_announcement="Chapter Two. Submit Data, Metadata, and Supporting Reports.",
        beats=[
            Beat(
                beat_id="2.1",
                caption="Submit Data, Metadata & Reports Workspace",
                speech="We are now in Submit Data, Metadata and Reports. Notice the three numbered workflow tabs at the top: 1 Register New Dataset, 2 Metadata and Supporting Reports, and 3 Add Field Record Web.",
                op="goto",
                target="/submit-data",
            ),
            Beat(
                beat_id="2.2",
                caption="Tab 1 — Register New Dataset & Annex II Metadata",
                speech="On Tab 1, Register New Dataset, custodians enter the dataset title, thematic category, responsible agency, reference period, and Annex II metadata before registering it in the national corpus.",
                op="click_btn",
                target="1. Register New Dataset",
            ),
            Beat(
                beat_id="2.3",
                caption="Scrolling Through Annex II Metadata Fields",
                speech="Scrolling down reveals spatial resolution, methodology notes, and the Register Dataset and Save Metadata button to commit the entry directly to the catalogue.",
                op="scroll",
                target="420",
            ),
            Beat(
                beat_id="2.4",
                caption="Tab 2 — Metadata & Supporting Reports",
                speech="Now click Tab 2, Metadata and Supporting Reports. Here officers attach supporting PDF technical reports, Word briefs, Excel annexes, or GeoJSON files to any registered dataset.",
                op="click_btn",
                target="2. Metadata & Supporting Reports",
            ),
            Beat(
                beat_id="2.5",
                caption="Reviewing Attached Supporting Documents",
                speech="Scrolling down shows all existing datasets and their downloadable supporting documentation so reviewers and UNCCD auditors can verify primary sources.",
                op="scroll",
                target="380",
            ),
            Beat(
                beat_id="2.6",
                caption="Tab 3 — Add Field Record (Web)",
                speech="Now click Tab 3, Add Field Record Web. This form lets provincial officers log individual LDN, Soil, Pressure, Restoration, or Drylands observations directly from the browser.",
                op="click_btn",
                target="3. Add Field Record (Web)",
            ),
            Beat(
                beat_id="2.7",
                caption="Cascading Province -> District Validation",
                speech="Watch the geographic dropdowns: when you select Masvingo as the Province, the District dropdown automatically filters to only official Masvingo districts, eliminating spelling errors.",
                op="select_cascade",
                target="Masvingo",
            ),
            Beat(
                beat_id="2.8",
                caption="Completing & Submitting a Web Field Record",
                speech="Below the location fields, officers select the standardized Category or Practice, enter GPS coordinates and field notes, and submit directly into the Verification Queue.",
                op="scroll",
                target="360",
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 3: National Spatial Layers & GIS Hub (8 Beats)
    # =========================================================================
    ChapterBeats(
        index=3,
        slide_index=3,
        title_announcement="Chapter Three. Spatial Layers and National GIS Mapping.",
        beats=[
            Beat(
                beat_id="3.1",
                caption="Opening National Spatial Layers (/layers)",
                speech="Click Spatial Layers in the sidebar to open the National Layers GIS hub. The map opens framed cleanly on Zimbabwe with every national thematic layer listed along the control strip.",
                op="goto",
                target="/layers",
            ),
            Beat(
                beat_id="3.2",
                caption="Toggling Administrative Boundaries — Provinces & Districts",
                speech="Click Provinces and Districts to toggle Zimbabwe's ten provincial boundaries and ninety-one district boundaries directly over the basemap.",
                op="click_btn",
                target="Districts (91)",
            ),
            Beat(
                beat_id="3.3",
                caption="Toggling LDN Field Validations Layer",
                speech="Click LDN Field Validations to display validated SDG 15.3.1 ground assessment points across the country.",
                op="click_btn",
                target="LDN Field Validations",
            ),
            Beat(
                beat_id="3.4",
                caption="Toggling Restoration Projects Layer",
                speech="Click Restoration Projects to overlay active gully reclamation, woodlot, and sustainable land management sites.",
                op="click_btn",
                target="Restoration Projects",
            ),
            Beat(
                beat_id="3.5",
                caption="Toggling Illegal Mining Layer (Unlocked for All Users)",
                speech="Click Illegal Mining. Notice this layer is unlocked and visible to all users so teams can overlay mining pressures directly against degraded land zones.",
                op="click_btn",
                target="Illegal Mining",
            ),
            Beat(
                beat_id="3.6",
                caption="Toggling Mobile Field Sync Layer (Live GPS & Polygons)",
                speech="Click Mobile Field Sync to render live GPS points and walked GeoJSON polygons synced directly from the Android Mobile Field App.",
                op="click_btn",
                target="Mobile Field Sync",
            ),
            Beat(
                beat_id="3.7",
                caption="Using Map Zoom Controls",
                speech="Use the plus and minus zoom buttons on the map canvas to inspect specific wards and click any marker or polygon to view its attribute popup.",
                op="map_zoom",
                target="in",
            ),
            Beat(
                beat_id="3.8",
                caption="Switching to Tabular View & Exporting Spatial Data",
                speech="At the top right, click Switch to Tabular View or Export Data whenever you need to inspect raw layer attributes or download GIS files.",
                op="click_btn",
                target="Switch to Tabular View",
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 4: Core Field Datasets — All 6 Workspaces (11 Beats)
    # =========================================================================
    ChapterBeats(
        index=4,
        slide_index=4,
        title_announcement="Chapter Four. Core Field Datasets: LDN, Soil Lab, Restoration, Drylands, Gallery, and Data Explorer.",
        beats=[
            Beat(
                beat_id="4.1",
                caption="LDN Field Map — Spatial Map View (/ldn)",
                speech="Under Field Datasets, we first open LDN Field Map. Every national LDN assessment point is plotted across Zimbabwe with interactive filters on the left.",
                op="goto",
                target="/ldn",
            ),
            Beat(
                beat_id="4.2",
                caption="LDN Field Map — Switching to Dashboard View",
                speech="Click Dashboard at the top to switch from the map to visual charts summarizing land cover transitions and degradation drivers.",
                op="click_btn",
                target="Dashboard",
            ),
            Beat(
                beat_id="4.3",
                caption="Soil Core Lab — All 596 Georeferenced Cores (/soil)",
                speech="Next we open Soil Core Lab. All five hundred and ninety-six georeferenced soil horizon cores across Zimbabwe are mapped here with soil organic carbon, pH, and bulk density attributes.",
                op="goto",
                target="/soil",
            ),
            Beat(
                beat_id="4.4",
                caption="Restoration Projects — Interventions & Reclamation Hub (/interventions)",
                speech="Now open Restoration Projects. Notice the map opens cleanly framed on Zimbabwe with all fifty-one reclamation projects, plus a Download Data button and Add New button in the header.",
                op="goto",
                target="/interventions",
            ),
            Beat(
                beat_id="4.5",
                caption="Restoration Projects — Switching to Project Dashboard",
                speech="Click Dashboard to review project status breakdowns, rehabilitated hectares, and provincial intervention counts.",
                op="click_btn",
                target="Dashboard",
            ),
            Beat(
                beat_id="4.6",
                caption="Drylands (ILUP) — Vulnerability Monitoring (/drylands)",
                speech="Now open Drylands ILUP to inspect soil erosion, vegetation loss, and drought vulnerability observations across Zimbabwe's arid and semi-arid wards.",
                op="goto",
                target="/drylands",
            ),
            Beat(
                beat_id="4.7",
                caption="Field Gallery — 169 Georeferenced Ground Photos (/gallery)",
                speech="Next click Field Gallery. All one hundred and sixty-nine georeferenced field photographs can be searched by district, ward, or land cover class and clicked for full inspection.",
                op="goto",
                target="/gallery",
            ),
            Beat(
                beat_id="4.8",
                caption="Data Explorer — Land Degradation (LDN) Table (/database)",
                speech="Now open Data Explorer. This is the master tabular workspace for data managers, starting on the Land Degradation LDN tab.",
                op="goto",
                target="/database",
            ),
            Beat(
                beat_id="4.9",
                caption="Data Explorer — Switching to Soil Core Samples Tab",
                speech="Click Soil Core Samples to inspect all soil laboratory records, or click Drylands Observations to switch datasets instantly.",
                op="click_btn",
                target="Soil Core Samples",
            ),
            Beat(
                beat_id="4.10",
                caption="Data Explorer — Stationary Headers While Scrolling",
                speech="Switch back to Land Degradation and scroll down the table. Notice the column headers and controls remain completely stationary while scrolling, and pagination at the bottom lets you browse every row.",
                op="click_btn_then_scroll",
                target="Land Degradation (LDN)",
                extra={"dy": 420},
            ),
            Beat(
                beat_id="4.11",
                caption="Data Explorer — Export Buttons (CSV, JSON, GeoJSON, KML)",
                speech="Finally, notice the toolbar controls: Overrides tracks manual edits, Add Record inserts a new entry, Columns customizes visible fields, and CSV, JSON, GeoJSON, and KML export your filtered table in one click.",
                op="spotlight_text",
                target="GeoJSON",
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 5: EMA Android Mobile Field Suite (Phone Frame! 9 Beats)
    # =========================================================================
    ChapterBeats(
        index=5,
        slide_index=5,
        title_announcement="Chapter Five. Hands-On Training: EMA Zimbabwe Android Mobile Field Suite.",
        beats=[
            Beat(
                beat_id="5.1",
                caption="Android Phone — EMA LDN Field Home Screen",
                speech="Now let us train on the EMA Zimbabwe LDN Mobile App running inside an Android smartphone. Notice the high-contrast daylight interface built for bright outdoor fieldwork, with Set Officer Profile and All Submissions Synced right at the top.",
                op="phone_stage",
                target="",
                extra={
                    "badge": "STEP 5.1 • FIELD HOME SCREEN",
                    "title": "Offline-First Daylight Interface",
                    "desc": "Designed for rural Zimbabwean wards with zero internet connectivity.",
                    "bullets": [
                        "Set Officer Profile configures default province, district & team",
                        "All Submissions Synced shows local offline queue status",
                        "Five structured UNCCD data collection forms below",
                    ],
                    "net": "OFFLINE READY",
                },
            ),
            Beat(
                beat_id="5.2",
                caption="Android Phone — Tapping Land Cover & Degradation (SO1)",
                speech="Tap Land Cover and Degradation on the phone screen to open the SO1 field assessment form.",
                op="phone_tap",
                target="Land Cover & Degradation",
                extra={
                    "badge": "STEP 5.2 • SO1 LAND COVER & DEGRADATION",
                    "title": "UNCCD 7-Class Land Cover Form",
                    "desc": "Structured dropdowns enforce national UNCCD SDG 15.3.1 coding in the field.",
                    "bullets": [
                        "Tap Land Cover & Degradation to start a new assessment",
                        "Captures Province, District, Ward & Land Cover Class",
                        "Zero free-text spelling errors during ward surveys",
                    ],
                    "net": "OFFLINE READY",
                },
            ),
            Beat(
                beat_id="5.3",
                caption="Android Phone — Scrolling Through SO1 Form Fields",
                speech="Scrolling down the form shows structured selectors for land cover, degradation severity, primary drivers, and field photo capture.",
                op="phone_scroll",
                target="360",
            ),
            Beat(
                beat_id="5.4",
                caption="Android Phone — Switching to Polygon Walk Spatial Mode",
                speech="Now scroll to the Spatial Capture card and tap Polygon Walk. Instead of only a single GPS point, the officer can walk the perimeter of a degraded gully or restored woodlot while the app calculates live geodesic area in hectares.",
                op="phone_tap",
                target="Polygon",
                extra={
                    "badge": "STEP 5.4 • POINT GPS & POLYGON WALK",
                    "title": "Live Geodesic Area (ha) & Perimeter (m)",
                    "desc": "Switch between single-point GPS lock and walking a closed site boundary.",
                    "bullets": [
                        "Point GPS locks live coordinates with meter accuracy",
                        "Polygon Walk traces boundaries on foot vertex by vertex",
                        "Synced polygons render live on the National Spatial Layers map",
                    ],
                    "net": "GPS LOCKED",
                },
            ),
            Beat(
                beat_id="5.5",
                caption="Android Phone — Returning to Forms Tab",
                speech="Tap Forms on the bottom navigation bar to return to the five UNCCD capture modules.",
                op="phone_tap",
                target="Forms",
            ),
            Beat(
                beat_id="5.6",
                caption="Android Phone — Tapping Soil Core & Lab SOC (SO2)",
                speech="Now tap Soil Core and Lab SOC. This module is built for soil sampling teams collecting zero to thirty centimeter horizon cores.",
                op="phone_tap",
                target="Soil Core & Lab SOC",
                extra={
                    "badge": "STEP 5.6 • SO2 SOIL CORE & LAB SOC",
                    "title": "Chain-of-Custody Bag Tag & EMA Lab ID",
                    "desc": "Links physical soil sample bags directly to EMA laboratory organic carbon results.",
                    "bullets": [
                        "Captures Sample Bag Tag & EMA Laboratory reference number",
                        "Records 0–30 cm horizon depth, texture & moisture",
                        "Binds every physical core to exact GPS coordinates",
                    ],
                    "net": "OFFLINE READY",
                },
            ),
            Beat(
                beat_id="5.7",
                caption="Android Phone — Inspecting Soil Chain-of-Custody Fields",
                speech="Scrolling down reveals the Sample Bag Tag number, EMA Laboratory ID, horizon depth, and soil texture controls so no sample is ever mismatched at the lab.",
                op="phone_scroll",
                target="380",
            ),
            Beat(
                beat_id="5.8",
                caption="Android Phone — Opening the Restore Tab (SO4/SO5)",
                speech="Tap Restore on the bottom bar to log gully reclamation, reforestation, or sustainable land management bright spots.",
                op="phone_tap",
                target="Restore",
                extra={
                    "badge": "STEP 5.8 • RESTORATION & BRIGHT SPOTS",
                    "title": "Counterbalancing & SLM Interventions",
                    "desc": "Tracks land restoration projects that counterbalance degradation under LDN.",
                    "bullets": [
                        "Logs intervention type, hectares restored & implementing partner",
                        "Supports walked polygon boundaries for restored woodlots",
                        "Feeds directly into the web Restoration Projects Hub",
                    ],
                    "net": "OFFLINE READY",
                },
            ),
            Beat(
                beat_id="5.9",
                caption="Android Phone — Opening the Offline Sync Queue Tab",
                speech="Finally, tap Queue on the bottom bar. Every observation saved offline waits safely here until the officer has 4G or Wi-Fi and taps Sync to upload everything to the national EMA portal.",
                op="phone_tap",
                target="Queue",
                extra={
                    "badge": "STEP 5.9 • OFFLINE QUEUE & ONE-TAP SYNC",
                    "title": "Encrypted On-Device Storage & Batch Upload",
                    "desc": "Review queued submissions and upload them in one tap when back in network coverage.",
                    "bullets": [
                        "Zero data loss in remote rural wards without signal",
                        "One-tap sync pushes records to POST /api/submit/modular",
                        "Uploaded records appear instantly in Evidence Registry",
                    ],
                    "net": "4G SYNC READY",
                },
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 6: Evidence Registry & Verification Queue (6 Beats)
    # =========================================================================
    ChapterBeats(
        index=6,
        slide_index=6,
        title_announcement="Chapter Six. Evidence Registry and Provincial Verification Queue.",
        beats=[
            Beat(
                beat_id="6.1",
                caption="Evidence Registry — Unified Field Ledger (/evidence/registry)",
                speech="Back on the web platform, click Evidence Registry under Reporting. Every observation synced from the Android mobile app or submitted via the web appears in this unified ledger.",
                op="goto",
                target="/evidence/registry",
            ),
            Beat(
                beat_id="6.2",
                caption="Evidence Registry — Opening a Record Detail Drawer",
                speech="Click Detail on any row to inspect the complete submitted attributes, GPS coordinates or walked polygon geometry, and officer metadata.",
                op="click_btn",
                target="Detail",
            ),
            Beat(
                beat_id="6.3",
                caption="Evidence Registry — Navigating Pages with Next",
                speech="Scrolling down to the pagination controls, click Next or Previous to browse smoothly through the entire national evidence archive.",
                op="scroll",
                target="420",
            ),
            Beat(
                beat_id="6.4",
                caption="Verification Queue — Provincial QA Workspace (/verification)",
                speech="Now open Verification Queue from the sidebar. This workspace is where provincial and national reviewers perform quality assurance before field data enters official UNCCD figures.",
                op="goto",
                target="/verification",
            ),
            Beat(
                beat_id="6.5",
                caption="Verification Queue — Refreshing Pending Submissions",
                speech="Click Refresh at the top right to pull the latest mobile field syncs awaiting provincial sign-off.",
                op="click_btn",
                target="Refresh",
            ),
            Beat(
                beat_id="6.6",
                caption="Verification Queue — Inspecting & Approving Records",
                speech="Scrolling down displays pending submissions where authorized reviewers can verify attributes, lock approved records for PRAIS 4 reporting, or flag items for field revision with full audit history.",
                op="scroll",
                target="380",
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 7: SDG 15.3.1 Analytics & PRAIS 4 Reporting Desk (8 Beats)
    # =========================================================================
    ChapterBeats(
        index=7,
        slide_index=7,
        title_announcement="Chapter Seven. SDG 15.3.1 Analytics and the PRAIS 4 Reporting Desk.",
        beats=[
            Beat(
                beat_id="7.1",
                caption="SDG 15.3.1 Analytics — SO1-1 Land Cover 7×7 Matrix (/analytics)",
                speech="Open SDG 15.3.1 Analytics. The first tab, SO1-1 Land Cover seven by seven, displays Zimbabwe's UNCCD land cover transition matrix classifying every transition as degraded, stable, or improving.",
                op="goto",
                target="/analytics",
            ),
            Beat(
                beat_id="7.2",
                caption="Filtering the 7×7 Matrix — Degradation Rules",
                speech="Click Degradation eighteen rules to spotlight only the land cover transitions that trigger degradation under UNCCD guidelines.",
                op="click_btn",
                target="Degradation (18 rules)",
            ),
            Beat(
                beat_id="7.3",
                caption="Filtering the 7×7 Matrix — Improvement Rules",
                speech="Click Improvement twelve rules to highlight positive restoration transitions such as cropland or bare land recovering to forest or grassland.",
                op="click_btn",
                target="Improvement (12 rules)",
            ),
            Beat(
                beat_id="7.4",
                caption="Tab 2 — SO1-2 Land Productivity Dynamics (LPD)",
                speech="Now click SO1-2 Productivity LPD to inspect Zimbabwe's five-class Land Productivity Dynamics indicator.",
                op="click_btn",
                target="SO1-2 Productivity (LPD)",
            ),
            Beat(
                beat_id="7.5",
                caption="Tab 3 — SO1-3 Soil Organic Carbon (Tier-2 SOC)",
                speech="Click SO1-3 Soil Organic Carbon to review Tier-2 soil organic carbon baselines derived from Zimbabwe's five hundred and ninety-six soil core samples.",
                op="click_btn",
                target="SO1-3 Soil Organic Carbon",
            ),
            Beat(
                beat_id="7.6",
                caption="Tab 4 — SO1-4 Combined One-Out All-Out Status",
                speech="Click SO1-4 Combined Status to view the official UNCCD one-out all-out integration combining Land Cover, Productivity, and Soil Organic Carbon.",
                op="click_btn",
                target="SO1-4 Combined Status",
            ),
            Beat(
                beat_id="7.7",
                caption="PRAIS 4 Reporting Desk (/reporting-desk)",
                speech="Now open PRAIS 4 Reporting from the sidebar. This workspace prepares Zimbabwe's official UNCCD PRAIS 4 submission tables and readiness checklists.",
                op="goto",
                target="/reporting-desk",
            ),
            Beat(
                beat_id="7.8",
                caption="Reviewing PRAIS 4 Reporting Tables & Exports",
                speech="Scrolling down shows the structured PRAIS 4 tables, verification sign-off readiness, and one-click CSV and JSON export tools for national focal points.",
                op="scroll",
                target="480",
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 8: Access & Settings + System Administration (8 Beats)
    # =========================================================================
    ChapterBeats(
        index=8,
        slide_index=8,
        title_announcement="Chapter Eight. Access and Settings, Role Governance, and System Administration.",
        beats=[
            Beat(
                beat_id="8.1",
                caption="Access & Settings — My Account Tab (/settings)",
                speech="Under System and Support, open Access and Settings. The first tab, My Account, displays your Authenticated Officer Profile, EMA institutional role, and the Change Password form secured with scrypt hashing.",
                op="goto",
                target="/settings",
            ),
            Beat(
                beat_id="8.2",
                caption="Access & Settings — User Directory & Roles Tab",
                speech="Click User Directory and Roles. Authorized administrators manage all EMA institutional accounts here across the four roles: System Administrator, National Reporting Officer, GIS Specialist, and District Officer.",
                op="click_btn",
                target="User Directory & Roles",
            ),
            Beat(
                beat_id="8.3",
                caption="Access & Settings — Permissions & Platform Settings Tab",
                speech="Click Permissions and Platform Settings to review the role-based permission matrix controlling who can submit data, approve verification queues, and export PRAIS 4 packages.",
                op="click_btn",
                target="Permissions & Platform Settings",
            ),
            Beat(
                beat_id="8.4",
                caption="Access & Settings — Security Audit Log Tab",
                speech="Click Security Audit Log to inspect the live timestamped record of sign-ins, password changes, and user management events.",
                op="click_btn",
                target="Security Audit Log",
            ),
            Beat(
                beat_id="8.5",
                caption="System Administration & Data Governance (/admin)",
                speech="Now open System Administration from the sidebar. This technical governance desk monitors database health, CEID reconciliation, UNCCD code lists, and system readiness.",
                op="goto",
                target="/admin",
            ),
            Beat(
                beat_id="8.6",
                caption="System Admin — CEID Reconciliation Tab",
                speech="Click CEID Reconciliation to check alignment between LDN field plots and soil laboratory core identifiers.",
                op="click_btn",
                target="CEID Reconciliation",
            ),
            Beat(
                beat_id="8.7",
                caption="System Admin — Code Lists (Annex F) Tab",
                speech="Click Code Lists Annex F to inspect the standardized UNCCD land cover, driver, and intervention lookup tables enforced across web and mobile.",
                op="click_btn",
                target="Code Lists (Annex F)",
            ),
            Beat(
                beat_id="8.8",
                caption="System Admin — System Readiness Tab",
                speech="Finally, click System Readiness to verify API connectivity, storage health, and reporting cycle status.",
                op="click_btn",
                target="System Readiness",
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 9: Contact Administrator & Helpdesk (4 Beats)
    # =========================================================================
    ChapterBeats(
        index=9,
        slide_index=9,
        title_announcement="Chapter Nine. Contact Administrator, Helpdesk, and Submitted Messages.",
        beats=[
            Beat(
                beat_id="9.1",
                caption="Contact Administrator & Help (/support)",
                speech="Open Contact Admin and Help in the sidebar. On the Contact Administrator tab, district officers and stakeholders can send technical questions, dataset correction requests, or account inquiries straight to the EMA Administration Desk.",
                op="goto",
                target="/support",
            ),
            Beat(
                beat_id="9.2",
                caption="Reviewing the Inquiry Form & Send Button",
                speech="Scrolling down shows the structured subject, category, province, and message fields leading to the Send Message to Administrator button.",
                op="scroll",
                target="320",
            ),
            Beat(
                beat_id="9.3",
                caption="Help & Q&A Tab — Operational Reference",
                speech="Now click Help and Q and A to view step-by-step answers on offline mobile setup, dataset metadata standards, and PRAIS 4 verification rules.",
                op="click_btn",
                target="Help & Q&A",
            ),
            Beat(
                beat_id="9.4",
                caption="Submitted Messages Tab — Admin Support Inbox",
                speech="Finally, click Submitted Messages. Signed-in EMA administrators use this inbox to track incoming inquiries, update resolution statuses, and support field officers nationwide.",
                op="click_btn",
                target="Submitted Messages",
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 10: Official Android APK Distribution & Rollout (4 Beats)
    # =========================================================================
    ChapterBeats(
        index=10,
        slide_index=10,
        title_announcement="Chapter Ten. Mobile Field App Distribution and National Rollout.",
        beats=[
            Beat(
                beat_id="10.1",
                caption="Mobile Field App Distribution Page (/mobile-app)",
                speech="In our final chapter, click Mobile Field App in the System and Support sidebar. Field officers download the signed EMA Zimbabwe LDN Android APK directly from this page without needing external app stores.",
                op="goto",
                target="/mobile-app",
            ),
            Beat(
                beat_id="10.2",
                caption="Direct Android APK Download Button",
                speech="Click the Download Android APK link to save the thirty-two megabyte installer complete with the official EMA crest launcher icon onto any Android tablet or smartphone.",
                op="spotlight_text",
                target="Download",
            ),
            Beat(
                beat_id="10.3",
                caption="Android Installation & Setup Guide",
                speech="Scrolling down walks officers step by step through enabling installation, opening the app, and verifying their district profile.",
                op="scroll",
                target="460",
            ),
            Beat(
                beat_id="10.4",
                caption="Included Field Modules & Release Specifications",
                speech="At the bottom, Release Specifications and the five included field modules give provincial IT leads everything needed to roll out the platform across all sixty-three districts of Zimbabwe.",
                op="scroll",
                target="460",
            ),
        ],
    ),
]
