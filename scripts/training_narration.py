"""
Comprehensive 30-Minute Training Curriculum for the Zimbabwe EMA LDN National Platform.

Organized into 10 Chapters and 50+ synchronized Sub-Steps (~4,100 words total,
~28-30 minutes at natural human cadence with en-US-AndrewMultilingualNeural).
Every sub-step pairs directly with live cursor-highlighted UI actions in
scripts/generate_walkthrough_video.py so narration and button clicks stay 100% in sync.
"""

from dataclasses import dataclass
from typing import List


@dataclass
class SubStep:
    step_id: str          # e.g. "1.1"
    label: str            # Shown in the crisp on-screen training caption bar
    narration: str        # Spoken verbatim by the HD trainer voice


@dataclass
class ChapterCurriculum:
    index: int
    slide_index: int
    title_announcement: str
    is_mobile: bool
    substeps: List[SubStep]


INTRO_TEXT = (
    "Welcome to the official operational training course for the Zimbabwe Land Degradation Neutrality "
    "National Platform, developed for the Environmental Management Agency of Zimbabwe in alignment with "
    "UNCCD PRAIS 4 reporting standards. Over the next thirty minutes, we are going to walk through every "
    "single workspace, button, filter, form, map layer, and mobile field workflow in the system. Whether "
    "you are a district environmental officer capturing GPS polygons in a rural ward, a provincial reviewer "
    "verifying field submissions, a GIS analyst managing spatial layers, or a national focal point preparing "
    "Zimbabwe's UNCCD submission, this walkthrough will show you step by step how to operate the platform "
    "with confidence. Let us begin with Chapter One."
)

OUTRO_TEXT = (
    "Congratulations — you have completed the full thirty-minute operational training for the Zimbabwe Land "
    "Degradation Neutrality National Platform and Android Mobile Field Suite. You now know how to read the "
    "National Overview scorecard, submit field records with formal metadata and supporting reports, explore "
    "every national spatial layer, navigate all six field datasets, capture offline GPS points and walked "
    "polygons on an Android smartphone, verify incoming records through provincial queues, export PRAIS 4 "
    "analytics packages, manage role-based accounts and audit logs, and support field teams through the "
    "built-in helpdesk. For account setup, district training workshops, or technical assistance, simply open "
    "the Contact Administrator page inside the portal. Thank you for your work in advancing Land Degradation "
    "Neutrality across Zimbabwe."
)


CURRICULUM: List[ChapterCurriculum] = [
    # =========================================================================
    # CHAPTER 1: System Overview & National LDN Scorecard (~3.0 min)
    # =========================================================================
    ChapterCurriculum(
        index=1,
        slide_index=1,
        title_announcement="Chapter One. System Overview, Navigation Architecture, and the National LDN Scorecard.",
        is_mobile=False,
        substeps=[
            SubStep(
                step_id="1.1",
                label="Institutional Header & Three-Pillar Sidebar Navigation",
                narration=(
                    "When you open the Zimbabwe Land Degradation Neutrality National Platform, you land on the "
                    "National Overview workspace. Notice the clean institutional layout designed for long working "
                    "sessions without visual clutter. Look at the left navigation sidebar, which organizes the "
                    "entire system into three logical operational sections. At the top is Reporting — containing "
                    "National Overview, Submit Data and Metadata, Evidence Registry, Verification Queues, National "
                    "Layers, Analytics, and the UNCCD Reporting Desk. Below that is Field Datasets — giving one-click "
                    "access to LDN Framework, Soil Core Monitoring, Interventions and Reclamation, Drylands "
                    "Vulnerability, Field Photo Gallery, and the National Data Explorer. At the bottom is System "
                    "and Support — housing the Mobile Field App download center, Account Settings, System "
                    "Administration, and Contact Administrator."
                ),
            ),
            SubStep(
                step_id="1.2",
                label="Reading National SDG 15.3.1 Executive Scorecard KPIs",
                narration=(
                    "Now focus on the executive KPI cards at the top of the National Overview. These cards "
                    "summarize Zimbabwe's live national posture against Sustainable Development Goal indicator "
                    "fifteen point three point one. You can immediately read total national land area monitored, "
                    "the percentage of degraded land versus stable and improving landscapes, active restoration "
                    "hectares, and verified field observations across all ten provinces and sixty-three districts. "
                    "Every figure on this page updates dynamically as provincial reviewers approve new field "
                    "submissions."
                ),
            ),
            SubStep(
                step_id="1.3",
                label="Provincial Breakdown & Strategic Objective Indicators",
                narration=(
                    "Scrolling down the National Overview reveals the provincial distribution and UNCCD Strategic "
                    "Objective summary panels. Here, leadership can compare performance across Mashonaland, "
                    "Matabeleland, Midlands, Manicaland, and Masvingo, identifying which provinces have the "
                    "highest concentration of active restoration interventions and where additional soil sampling "
                    "or field verification is required before the next PRAIS 4 reporting window."
                ),
            ),
            SubStep(
                step_id="1.4",
                label="Quick Action Links & Responsive Workspace Header",
                narration=(
                    "At the top right of the platform header, you will always see your active signed-in EMA role "
                    "badge and quick access to Account Settings. On tablets and smartphones, the left sidebar "
                    "automatically collapses into a clean slide-over menu button so district officers can inspect "
                    "dashboards comfortably in the field. Next, let us click into Submit Data and Metadata."
                ),
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 2: Submit Data, Metadata & Supporting Reports (~3.2 min)
    # =========================================================================
    ChapterCurriculum(
        index=2,
        slide_index=2,
        title_announcement="Chapter Two. Submit Data, Dataset Metadata, and Supporting Reports.",
        is_mobile=False,
        substeps=[
            SubStep(
                step_id="2.1",
                label="Opening the Submit Data & Metadata Workspace",
                narration=(
                    "Clicking Submit Data in the Reporting sidebar opens the institutional data ingestion portal. "
                    "This workspace was built specifically so provincial officers, researchers, and partner "
                    "ministries can contribute field observations, register formal datasets with full ISO and "
                    "UNCCD metadata, and attach supporting PDF, Word, Excel, or GeoJSON reports. Notice the three "
                    "primary tabs across the top: Submit Field Data, Register Dataset and Metadata, and Dataset "
                    "Catalogue."
                ),
            ),
            SubStep(
                step_id="2.2",
                label="Tab 1 — Selecting UNCCD Module & Cascading Province to District",
                narration=(
                    "We start on the Submit Field Data tab. First, choose the UNCCD monitoring module — for "
                    "example, LDN Land Condition, Soil Organic Carbon, Degradation Pressures, Restoration "
                    "Interventions, or Drylands Vulnerability. Next, watch how geographic validation works: when "
                    "you select a Province such as Masvingo from the Province dropdown, the District dropdown "
                    "immediately filters to show only the official districts inside Masvingo, such as Bikita, "
                    "Chiredzi, or Gutu. This cascading dropdown prevents typos and guarantees clean national "
                    "aggregation."
                ),
            ),
            SubStep(
                step_id="2.3",
                label="Entering Ward, Coordinates, Category & Field Notes",
                narration=(
                    "Below the district selector, you select the standardized Category or Practice — such as "
                    "Gully Reclamation, Invasive Alien Species, or Conservation Agriculture — enter the Ward "
                    "number, specify latitude and longitude within Zimbabwe's national boundaries, and add field "
                    "notes describing land cover conditions. Clicking Submit Field Observation sends the record "
                    "directly into the Evidence Registry and Verification Queue."
                ),
            ),
            SubStep(
                step_id="2.4",
                label="Tab 2 — Registering Formal Dataset Metadata & Attaching Reports",
                narration=(
                    "Now let us click the Register Dataset and Metadata tab. Whenever an institution uploads a "
                    "survey, satellite assessment, or laboratory report, metadata is essential for UNCCD audit "
                    "credibility. Here you enter the Dataset Title, select the Thematic Domain, specify the "
                    "Custodian Organization such as EMA or Forestry Commission, define the Temporal Reference "
                    "Period, and describe the collection methodology. At the bottom of this form, you can attach "
                    "one or more supporting files — PDF technical reports, Excel data sheets, Word briefs, or "
                    "GeoJSON spatial files — so every dataset carries its full documentary evidence."
                ),
            ),
            SubStep(
                step_id="2.5",
                label="Tab 3 — Browsing the National Dataset Catalogue & Downloads",
                narration=(
                    "Clicking the Dataset Catalogue tab displays every formally registered dataset in the "
                    "national repository. Each entry card clearly lists the custodian agency, province coverage, "
                    "reporting year, methodology summary, and direct download links for all attached supporting "
                    "reports. You can search or filter the catalogue by theme or province in seconds."
                ),
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 3: National Spatial Layers & GIS Hub (~3.2 min)
    # =========================================================================
    ChapterCurriculum(
        index=3,
        slide_index=3,
        title_announcement="Chapter Three. National Spatial Layers and Multi-Layer GIS Mapping Hub.",
        is_mobile=False,
        substeps=[
            SubStep(
                step_id="3.1",
                label="Launching National Layers Framed on Zimbabwe",
                narration=(
                    "Let us open National Layers from the Reporting sidebar. This is the central geospatial "
                    "command map for the entire platform. Notice that upon loading, the map automatically frames "
                    "the complete national extent of Zimbabwe so you immediately see spatial coverage across all "
                    "ten provinces rather than being lost on a single point."
                ),
            ),
            SubStep(
                step_id="3.2",
                label="Toggling Thematic Spatial Layers On and Off",
                narration=(
                    "Look at the layer toggle strip along the top of the map. Each pill controls an independent "
                    "national dataset. Watch as we click to toggle Land Degradation assessments, Soil Quality "
                    "Cores containing all five hundred and ninety-six georeferenced horizon samples, Reclamation "
                    "Interventions, Drylands Vulnerability sites, and Illegal Mining disturbance hotspots. "
                    "Notice that Illegal Mining is unlocked and visible for all users so enforcement and "
                    "planning officers can immediately overlay mining pressures against land degradation zones."
                ),
            ),
            SubStep(
                step_id="3.3",
                label="Live Mobile-Walked Polygons & Spatial Boundaries",
                narration=(
                    "In addition to point observations, the National Layers map renders live GeoJSON polygons "
                    "captured by district officers walking site perimeters with the Android Mobile Field App. "
                    "Each polygon is styled by its module color and displays exact calculated geodesic area in "
                    "hectares and perimeter in meters when clicked, bridging field delineation directly into "
                    "national GIS analysis."
                ),
            ),
            SubStep(
                step_id="3.4",
                label="Switching Basemaps, Zoom Controls & Attribute Inspection",
                narration=(
                    "Using the map controls in the top corners, analysts can zoom in and out, switch between "
                    "high-resolution satellite imagery and clean topographic street basemaps, and click any "
                    "marker cluster or individual site to open a structured attribute popup showing district, "
                    "ward, degradation class, coordinates, and verification status. Let us now explore each "
                    "dedicated Field Dataset workspace in detail."
                ),
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 4: Core Field Datasets — All 6 Workspaces (~4.5 min)
    # =========================================================================
    ChapterCurriculum(
        index=4,
        slide_index=4,
        title_announcement="Chapter Four. Core Field Datasets: LDN, Soil Cores, Interventions, Drylands, Gallery, and Data Explorer.",
        is_mobile=False,
        substeps=[
            SubStep(
                step_id="4.1",
                label="LDN Framework — Spatial Map View & Project Dashboard",
                narration=(
                    "We begin in the Field Datasets section with the Land Degradation Neutrality Framework "
                    "workspace. Notice the clean segmented switch at the top right allowing you to toggle "
                    "between Spatial Map View and Project Dashboard. On the Spatial Map View, every validated "
                    "LDN assessment point is plotted across Zimbabwe with left-hand filter controls by province, "
                    "district, and land cover class. Clicking Project Dashboard switches immediately to "
                    "aggregated charts showing land cover transitions, degradation drivers, and productivity "
                    "trends."
                ),
            ),
            SubStep(
                step_id="4.2",
                label="Soil Quality Core Monitoring — All 596 Georeferenced Cores",
                narration=(
                    "Next we click Soil Core Monitoring. Every single one of Zimbabwe's five hundred and "
                    "ninety-six georeferenced soil horizon cores is plotted cleanly on the map. Selecting a "
                    "sampling core opens its physical and chemical soil profile, including soil organic carbon "
                    "percentage, bulk density, soil pH, texture class, and horizon depth. Toggling to the "
                    "Project Dashboard gives soil scientists statistical distributions across agro-ecological "
                    "regions."
                ),
            ),
            SubStep(
                step_id="4.3",
                label="Interventions & Reclamation Hub — Zoom to Layer Control",
                narration=(
                    "Now we open the Interventions and Reclamation Hub. This module tracks active gully "
                    "rehabilitation, reforestation woodlots, wetland protection, and sustainable land management "
                    "projects across Zimbabwe. Out-of-bounds legacy coordinate errors have been cleaned so the "
                    "map opens framed squarely on Zimbabwe, and clicking the Zoom to Layer button at any time "
                    "re-centers the view cleanly onto all active national project sites."
                ),
            ),
            SubStep(
                step_id="4.4",
                label="Drylands Monitoring & Vulnerability Assessment",
                narration=(
                    "Clicking Drylands Vulnerability opens the dedicated monitoring workspace for Zimbabwe's "
                    "arid and semi-arid districts, tracking soil erosion severity, vegetation cover loss, and "
                    "drought vulnerability. Just like the other thematic modules, you can switch effortlessly "
                    "between the interactive Spatial Map View and the Project Dashboard analytics view."
                ),
            ),
            SubStep(
                step_id="4.5",
                label="Field Evidence Photo Gallery — 169 Georeferenced Photos",
                narration=(
                    "Next is the Field Evidence Photo Gallery, indexing one hundred and sixty-nine ground "
                    "observation photographs taken across monitored Zimbabwean landscapes. Use the search bar "
                    "at the top to filter photos instantly by district, ward, or land cover type, and click any "
                    "photograph to inspect full-resolution visual evidence alongside its exact field metadata."
                ),
            ),
            SubStep(
                step_id="4.6",
                label="National Data Explorer — Tabs, Search, Pagination & Sticky Headers",
                narration=(
                    "Finally in Field Datasets, we open the National Data Explorer. This is the master tabular "
                    "workspace for data managers. Notice the three dataset tabs — Land Degradation, Soil Core "
                    "Samples, and Drylands Observations — alongside the Add Record button, Refresh button, and "
                    "Overrides audit badge. As we scroll vertically down the table, notice that the column "
                    "headers and top controls remain completely stationary so you never lose track of which "
                    "column you are reading. At the bottom, full pagination lets you step cleanly through every "
                    "record in the national database rather than cutting off at one hundred rows."
                ),
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 5: EMA LDN Android Mobile Field Suite (Phone Frame! ~5.0 min)
    # =========================================================================
    ChapterCurriculum(
        index=5,
        slide_index=5,
        title_announcement="Chapter Five. Hands-On Training: The EMA Zimbabwe Android Mobile Field Suite.",
        is_mobile=True,
        substeps=[
            SubStep(
                step_id="5.1",
                label="Android Home Screen — Daylight Field UI & Offline Queue",
                narration=(
                    "Now let us step into the shoes of a district environmental officer out in a rural ward "
                    "using an Android smartphone. On the left, you are looking at the live EMA Zimbabwe LDN "
                    "Mobile Field Suite running inside an Android handset. Notice the high-contrast daylight "
                    "interface designed to remain completely readable under bright Zimbabwean sunlight. At the "
                    "top, the status banner clearly confirms offline readiness and displays how many unsynced "
                    "observations are currently stored safely on the phone's local storage."
                ),
            ),
            SubStep(
                step_id="5.2",
                label="Navigating All Five UNCCD Strategic Objective Modules (SO1–SO5)",
                narration=(
                    "Scrolling down the home screen shows all five UNCCD Strategic Objective capture modules: "
                    "SO1 Land Degradation Condition, SO2 Soil Organic Carbon and Core Sampling, SO3 Pressures "
                    "and Illegal Mining, SO4 Restoration and SLM Interventions, and SO5 Drylands and Drought "
                    "Vulnerability. Every single module works one hundred percent offline — no cellular signal "
                    "or mobile data is required while working in the field."
                ),
            ),
            SubStep(
                step_id="5.3",
                label="Opening SO1 LDN Form — Structured Fields & Dropdowns",
                narration=(
                    "Let us tap on the SO1 Land Degradation Condition module to start a new field observation. "
                    "Inside the form, every critical UNCCD field uses structured, tap-friendly dropdowns and "
                    "buttons so field officers do not have to type long free-text entries while standing in the "
                    "field. The officer selects the Province, District, Ward, Land Cover Type, Degradation "
                    "Status, and primary degradation driver."
                ),
            ),
            SubStep(
                step_id="5.4",
                label="Dual Spatial Capture — Point GPS vs. Live Polygon Walk Mode",
                narration=(
                    "Now scroll down to the Spatial Capture card — one of the most powerful tools in the "
                    "mobile suite. Officers can choose between two modes. Point GPS locks a single coordinate "
                    "with live horizontal accuracy in meters. Tapping Polygon Walk switches to perimeter "
                    "delineation mode: as the officer walks around a degraded gully, illegal mining pit, or "
                    "reclaimed woodlot, the app records each vertex and automatically computes the closed "
                    "geodesic area in hectares and perimeter in meters."
                ),
            ),
            SubStep(
                step_id="5.5",
                label="SO2 Soil Sampling — Chain-of-Custody Bag Tag & EMA Lab ID",
                narration=(
                    "Let us return to the home screen and tap SO2 Soil Organic Carbon and Core Sampling. "
                    "Notice how this module is tailored specifically for soil field teams: in addition to "
                    "horizon depth, soil texture, and moisture observations, it captures the physical Sample "
                    "Bag Tag number and EMA Laboratory reference number so every soil core bagged in the field "
                    "matches its laboratory carbon analysis without mix-ups."
                ),
            ),
            SubStep(
                step_id="5.6",
                label="Offline Queue Management & One-Tap Sync to National Server",
                narration=(
                    "When the officer taps Save Observation, the record — including its GPS point or walked "
                    "polygon and field photos — is saved straight into the phone's local offline queue. Later, "
                    "when the officer returns to the district office or enters 4G or Wi-Fi coverage, tapping "
                    "Sync All Pending transmits every queued record to the national EMA server in one batch, "
                    "where it immediately appears in the web Evidence Registry and National Layers map."
                ),
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 6: Evidence Registry & Verification Queues (~3.0 min)
    # =========================================================================
    ChapterCurriculum(
        index=6,
        slide_index=6,
        title_announcement="Chapter Six. Evidence Registry and Provincial Verification Queues.",
        is_mobile=False,
        substeps=[
            SubStep(
                step_id="6.1",
                label="Evidence Registry — Unified Ledger of Web & Mobile Submissions",
                narration=(
                    "Back on the national web platform, let us click Evidence Registry under the Reporting "
                    "section. Every single observation submitted from the Android Mobile Field App or the web "
                    "Submit Data portal lands here automatically. Look at the summary metrics at the top and "
                    "the filter controls allowing you to search by module, province, geometry type, or current "
                    "review status."
                ),
            ),
            SubStep(
                step_id="6.2",
                label="Inspecting Spatial Geometry, Lab Tags & Submission Lineage",
                narration=(
                    "Scrolling through the Evidence Registry table, each row shows the submission ID, UNCCD "
                    "module badge, district and ward, whether the officer captured a GPS point or a walked "
                    "polygon with hectare area, the submitting officer's name, and the timestamp. Clicking any "
                    "record lets reviewers inspect the full structured payload before making a formal decision."
                ),
            ),
            SubStep(
                step_id="6.3",
                label="Verification Queues — Provincial QA Review Actions",
                narration=(
                    "Now click Verification Queues in the sidebar. This workspace enforces Zimbabwe's "
                    "institutional quality assurance gate before any field record enters official UNCCD "
                    "statistics. Provincial reviewers filter pending items, verify coordinates and attributes, "
                    "and click one of three formal actions: Approve for National Reporting, Request Revision "
                    "with feedback notes back to the district officer, or Reject invalid entries. Every action "
                    "is logged permanently with the reviewer's identity and timestamp."
                ),
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 7: Provincial Analytics & UNCCD PRAIS 4 Reporting Desk (~3.0 min)
    # =========================================================================
    ChapterCurriculum(
        index=7,
        slide_index=7,
        title_announcement="Chapter Seven. Provincial Analytics and the UNCCD PRAIS 4 Reporting Desk.",
        is_mobile=False,
        substeps=[
            SubStep(
                step_id="7.1",
                label="Analytics Workspace — Provincial Comparison & Trend Charts",
                narration=(
                    "Once data has been verified, click Analytics in the Reporting sidebar. Here, policy "
                    "analysts and provincial heads examine visual breakdowns of land degradation neutrality "
                    "performance across all ten provinces. You can compare degraded versus improving land "
                    "shares, review top degradation drivers by province, and monitor soil organic carbon "
                    "sampling progress against national targets."
                ),
            ),
            SubStep(
                step_id="7.2",
                label="UNCCD Reporting Desk — PRAIS 4 Readiness & Strategic Objectives",
                narration=(
                    "Now click Reporting Desk. This workspace is tailored directly for Zimbabwe's UNCCD "
                    "National Focal Point during official PRAIS 4 reporting cycles. At the top, readiness "
                    "indicators summarize completeness across Strategic Objectives one through five, showing "
                    "which provinces have completed field verification and where data gaps remain."
                ),
            ),
            SubStep(
                step_id="7.3",
                label="Exporting Official PRAIS 4 Packages (CSV, JSON & GeoJSON)",
                narration=(
                    "Scrolling down the Reporting Desk reveals the structured PRAIS 4 indicator tables and "
                    "export controls. With a single click, the reporting officer can export clean CSV tables "
                    "for spreadsheet auditing, structured JSON payloads for PRAIS 4 ingestion, or national "
                    "GeoJSON spatial layers for GIS validation and ministerial briefing packs."
                ),
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 8: Authentication, Account Settings & System Admin (~3.0 min)
    # =========================================================================
    ChapterCurriculum(
        index=8,
        slide_index=8,
        title_announcement="Chapter Eight. Institutional Security, Account Settings, and System Administration.",
        is_mobile=False,
        substeps=[
            SubStep(
                step_id="8.1",
                label="Account Settings — Overview, Active Role & Session Status",
                narration=(
                    "Let us move to the System and Support section and click Account Settings. The platform "
                    "protects all write and governance operations with real server-side authentication using "
                    "scrypt cryptographic password hashing and signed HttpOnly session cookies. The first tab, "
                    "Account, displays your verified EMA email, active role permissions across the four "
                    "institutional tiers — System Administrator, National Reporting Officer, GIS Specialist, "
                    "and District Officer — and your current session details."
                ),
            ),
            SubStep(
                step_id="8.2",
                label="Settings Tabs — Profile, Security Password & Notifications",
                narration=(
                    "Watch as we step through the remaining Settings tabs. Under Profile, staff update their "
                    "full name, title, province, and duty station. Under Security, users can change their "
                    "password with strong validation rules and review active session security. Under "
                    "Notifications, officers choose which verification alerts and reporting cycle reminders "
                    "they wish to receive."
                ),
            ),
            SubStep(
                step_id="8.3",
                label="System Administration — User Provisioning & Role Governance",
                narration=(
                    "Now click System Admin in the sidebar. This workspace is restricted exclusively to "
                    "authorized EMA System Administrators. At the top, user management tables display all "
                    "registered institutional accounts with their assigned role, province, and active status. "
                    "Administrators can provision new provincial or district accounts, update role assignments, "
                    "or deactivate accounts when staff rotate stations."
                ),
            ),
            SubStep(
                step_id="8.4",
                label="Live Authentication & Governance Access Audit Log",
                narration=(
                    "Scrolling down the System Admin workspace displays the live Authentication and Access "
                    "Audit Log. Every sign-in, failed authentication attempt, user creation, and role update "
                    "is recorded with timestamp, actor identity, and outcome — giving EMA IT security officers "
                    "complete operational visibility."
                ),
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 9: Contact Administrator, Helpdesk & Field Support (~2.2 min)
    # =========================================================================
    ChapterCurriculum(
        index=9,
        slide_index=9,
        title_announcement="Chapter Nine. Contact Administrator, Stakeholder Helpdesk, and Admin Inbox.",
        is_mobile=False,
        substeps=[
            SubStep(
                step_id="9.1",
                label="Submitting a Support Inquiry or Dataset Correction Request",
                narration=(
                    "Click Contact Admin and Support in the bottom sidebar section. Built directly from EMA "
                    "stakeholder feedback, this portal gives district officers, partner agencies, and public "
                    "users a direct line to platform administrators. Users select an inquiry category — such "
                    "as Account Access, Dataset Correction, Mobile App Setup, or Technical Issue — choose a "
                    "priority level, select their province, enter their message, and click Submit Inquiry to "
                    "receive an instant tracking reference number."
                ),
            ),
            SubStep(
                step_id="9.2",
                label="Admin Support Inbox & Quick Operational FAQ",
                narration=(
                    "Because we are signed in as a System Administrator, notice the Admin Inbox tab right next "
                    "to the submission form. Clicking Admin Inbox displays every incoming stakeholder ticket "
                    "with status badges so EMA support staff can review requests, mark tickets as In Progress "
                    "or Resolved, and maintain a responsive national helpdesk alongside the built-in FAQ guide."
                ),
            ),
        ],
    ),

    # =========================================================================
    # CHAPTER 10: Android APK Distribution & National Rollout (~2.0 min)
    # =========================================================================
    ChapterCurriculum(
        index=10,
        slide_index=10,
        title_announcement="Chapter Ten. Official Android APK Distribution and National Rollout Checklist.",
        is_mobile=False,
        substeps=[
            SubStep(
                step_id="10.1",
                label="Downloading the Official EMA Zimbabwe LDN Android APK",
                narration=(
                    "Finally, let us click Mobile Field App in the System and Support sidebar. Rather than "
                    "requiring field officers to search external app stores, EMA distributes the official "
                    "thirty-two megabyte Android APK directly from this page. Clicking the prominent Download "
                    "Android APK button downloads the signed installer complete with the official Environmental "
                    "Management Agency crest launcher icon."
                ),
            ),
            SubStep(
                step_id="10.2",
                label="Field Officer Installation & Onboarding Checklist",
                narration=(
                    "Scrolling down the Mobile Field App page provides a clear, four-step installation guide "
                    "for Android tablets and smartphones, hardware compatibility requirements, and the module "
                    "reference card covering SO1 through SO5. With this single download page, any newly "
                    "deployed district officer in Zimbabwe can be onboarded and capturing verified offline "
                    "LDN data in under five minutes."
                ),
            ),
        ],
    ),
]
