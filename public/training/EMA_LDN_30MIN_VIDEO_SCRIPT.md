# EMA Zimbabwe National LDN Platform & Mobile Field Suite — 30-Minute Walkthrough Video Script & Production Runbook

**Programme:** Republic of Zimbabwe — National Land Degradation Neutrality (LDN) Programme (GEF 7 / UNCCD / FAO)  
**Custodian:** Environmental Management Agency (EMA), Zimbabwe  
**Target Duration:** 30 minutes (10 structured chapters)  
**Target Audience:** EMA Executive Management, Provincial/District Officers, GIS & Remote Sensing Unit, UNCCD Focal Point, and Development Partners  
**Demo URLs:** Web Platform (`http://localhost:3001/` or live Vercel URL) · Mobile Field Suite (`http://localhost:5173/` or Android APK `EMA_Zimbabwe_LDN_Mobile.apk`)

---

## Pre-Recording Preparation Checklist (2 Minutes Before Recording)

1. Confirm both servers are running (`http://localhost:3001/` and `http://localhost:5173/`) or use the live Vercel production URL.
2. Open Chrome at `1920×1080` (100% zoom, bookmarks bar hidden, clean profile).
3. Start **signed out** (Public View) so you can demonstrate real RBAC sign-in live during Chapter 9.
4. Keep one sample PDF report (e.g., `EMA_Sample_Report.pdf`) on your desktop for Chapter 3 (**Submit Data & Supporting Reports**).
5. Have test credentials ready:
   - ICT Administrator: `admin@ema.co.zw` / `EmaAdmin@2026`
   - National Reporting Officer: `reporting@ema.co.zw` / `EmaReport@2026`

---

## Master Chapter Timeline (30:00 Total)

| Chapter | Timecode | Duration | Screen / URL | Focus |
| :--- | :---: | :---: | :--- | :--- |
| **1. Introduction & Mandate** | `00:00 – 02:30` | 2m 30s | Title Slide → `/national-overview` | Programme purpose, UNCCD SDG 15.3.1, Web + Mobile architecture |
| **2. Country Profile (Zimbabwe)** | `02:30 – 05:30` | 3m 00s | `/national-overview` | National indicators, spatial corpus health, PRAIS 4 priorities |
| **3. Submitting Data, Metadata & Reports** | `05:30 – 09:00` | 3m 30s | `/submit-data` | Register dataset + Annex II metadata, attach PDF reports, web field record |
| **4. Evidence Registry & Verification QA** | `09:00 – 12:30` | 3m 30s | `/evidence/registry` → `/verification` | Unified search, Annex E workflow, photo/GPS drawer, batch locking |
| **5. National Spatial Layers & Boundaries** | `12:30 – 16:00` | 3m 30s | `/layers` | Provinces/Districts/Wards, 6 live overlays, mobile polygons, CSV/GeoJSON export |
| **6. SDG 15.3.1 Analytics & Soil Lab SOC** | `16:00 – 19:00` | 3m 00s | `/analytics` | 7×7 Land Cover transition matrix, LPD, Tier-2 Lab SOC (0–30 cm), 1OAO |
| **7. UNCCD PRAIS 4 Reporting Desk** | `19:00 – 21:30` | 2m 30s | `/reporting-desk` | Reporting packages, GPG A–G readiness checklist, officer sign-off |
| **8. Field Datasets & Explorers** | `21:30 – 24:00` | 2m 30s | `/ldn`, `/soil`, `/interventions`, `/drylands`, `/gallery`, `/database` | Interactive maps, 596 soil cores, Zoom to Zimbabwe, photo gallery |
| **9. Mobile Field Suite & APK Download** | `24:00 – 27:30` | 3m 30s | `/mobile-app` → `localhost:5173` | Android APK download, offline SO1–SO5 forms, Polygon Walk (ha), sync |
| **10. Access Control, Admin & Support** | `27:30 – 30:00` | 2m 30s | `/settings`, `/admin`, `/support` | Real Officer Sign-In, User Directory, RBAC, Security Audit Log, Contact Admin |

---

## Chapter-by-Chapter Narration Script & On-Screen Actions

### Chapter 1 — Introduction & National Mandate (`00:00 – 02:30`)
- **On-Screen:** Show Chapter 1 Title Slide → transition to `http://localhost:3001/national-overview`.
- **Narration:**
  > "Welcome to the official walkthrough of the **Environmental Management Agency (EMA) Zimbabwe National Land Degradation Neutrality Platform** and **Mobile Field Reporting Suite**.
  >
  > Under the United Nations Convention to Combat Desertification (UNCCD), Zimbabwe reports regularly on **Sustainable Development Goal Indicator 15.3.1** — the proportion of land that is degraded over total land area — through the **PRAIS 4** reporting system.
  >
  > Historically, national LDN data was fragmented across spreadsheets, desktop shapefiles, and disconnected field campaigns. Today, we will walk through an end-to-end digital platform engineered specifically for EMA that connects **offline field data collection on Android devices** directly into a **centralized national verification, spatial analytics, and PRAIS 4 reporting system**.
  >
  > Over the next 30 minutes, we will tour every module: starting from the executive Country Profile, moving through data submission, metadata and supporting reports, verification governance, national spatial layers, SDG 15.3.1 analytics, PRAIS 4 export packages, the 6 field dataset explorers, the Android mobile application, and finally EMA's role-based access control and administrator support desk."

---

### Chapter 2 — Zimbabwe Country Profile (`02:30 – 05:30`)
- **On-Screen:** `/national-overview`. Slowly pan across the top utility bar (Cycle selector, Contact Admin, Sign In), left navigation rail (3 sections: *Reporting*, *Field Datasets*, *System & Support*), the 4-column national indicator strip, the National Spatial Corpus table, and the PRAIS 4 Submission Priorities table.
- **Narration:**
  > "We land directly on **Zimbabwe's Country Profile**, structured to mirror international UNCCD PRAIS 4 and FAO institutional reporting portals.
  >
  > At the very top, the utility bar lets officers switch between UNCCD reporting cycles — **2020–2023 (PRAIS 4 Active)**, **2000–2015 (UNCCD Baseline)**, and **2022–2025 (Next Cycle)** — as well as access **Contact Admin** and **Officer Sign In**.
  >
  > Directly beneath the masthead is our four-column national indicator summary:
  > 1. **SDG 15.3.1 Degraded Land** — currently showing Zimbabwe's interim zonal estimate, linked directly to the full transition matrix.
  > 2. **Field Evidence Records** — consolidating LDN validations, Soil Core profiles, and Drylands ILUP observations.
  > 3. **Verified & Locked** — tracking how many field records have completed EMA's multi-stage quality assurance and are locked for official PRAIS 4 reporting.
  > 4. **PRAIS 4 Readiness** — showing live readiness across our 8 national submission gates ahead of the reporting deadline.
  >
  > Below the indicator strip, the **National Spatial Corpus** table summarizes our 13 registered national datasets — including 254,873 validation polygons, 28 EMA monitoring sites, 47 restoration projects, 1,367 community interventions, and 2,804 mapped degradation drivers. Beside it, **PRAIS 4 Submission Priorities** highlights exactly what is ready and what requires action from EMA teams."

---

### Chapter 3 — Submitting Data, Metadata & Supporting Reports (`05:30 – 09:00`)
- **On-Screen:** Click **Submit Data** (`/submit-data`). Walk through all 3 tabs:
  1. **Tab 1 — Register New Dataset:** Fill in sample title (e.g., *Midlands 2026 Gully Reclamation Survey*), Custodian, Vintage, CRS, SO uses, Abstract, and point to the Dataset File & Supporting Report file upload inputs.
  2. **Tab 2 — Metadata & Supporting Reports:** Select an existing dataset (e.g., `FIELD-SOIL`), show editing Annex II metadata, attach a sample PDF report, and click **Open / Download** in the Attached Supporting Reports table.
  3. **Tab 3 — Add Field Record (Web):** Select *Restoration Intervention (SO4)*, choose Province (`Masvingo`) → cascading District (`Bikita`), Category (`Gabions / Gully Reclamation`), coordinates (`-20.083, 31.617`), and area (`12.5 ha`), then click **Submit Field Record**.
- **Narration:**
  > "A key requirement from EMA teams is the ability not only to view data, but to **contribute new datasets, maintain ISO 19115 / UNCCD Annex II metadata, and attach supporting technical reports** directly on the web platform.
  >
  > Under **Submit Data**, Tab 1 allows provincial offices and partner agencies to register a new dataset with full metadata — custodian, vintage, coordinate reference system, UNCCD Strategic Objective alignment, confidence level, and methodology abstract — while attaching both the data package and a supporting PDF or Word report in one step.
  >
  > In Tab 2, **Metadata & Supporting Reports**, officers can select any of the 13 built-in national layers or newly registered datasets, update its metadata, and upload supporting documentation such as laboratory assay reports, QA protocols, or provincial field summaries. Every uploaded report is immediately listed and downloadable directly from the dataset record.
  >
  > Finally, Tab 3 — **Add Field Record (Web)** — provides a quick standardized form with cascading Zimbabwe Province-to-District selectors and UNCCD practice categories. Records submitted here flow into the exact same pipeline as mobile field submissions."

---

### Chapter 4 — Evidence Registry & Verification Queue (`09:00 – 12:30`)
- **On-Screen:** Open **Evidence Registry** (`/evidence/registry`) → filter by Type (`LDN`, `Soil Cores`, `Drylands`, `Pressures`, `Restoration SO4`), search by District, paginate (`25 / 50 / 100`), click **Inspect** to show GPS pin drawer. Then open **Verification Queue** (`/verification`) → show the 6 Annex E queue tabs (`Submitted`, `District`, `National`, `Approved`, `Locked`, `Rejected`), open a record drawer showing GPS pin + field photo + audit history, and highlight Batch Verification.
- **Narration:**
  > "Every field record — whether captured offline on Android or submitted via the web — lands in the **Evidence Registry**. Officers can search across all modules by District, Ward, UUID, or Reference ID, filter by verification status or PRAIS eligibility, and inspect individual GPS locations.
  >
  > To protect national reporting integrity, raw field records cannot be silently edited or pushed straight into UNCCD tables. Instead, they move through our **Verification Queue** implementing Annex E governance: **Submitted → District Review → National Review → Approved → Locked**.
  >
  > Opening any record displays its coordinates on an interactive map, attached field photographs, and a complete immutable audit log of every reviewer action. Verifiers can also select multiple records for **batch verification** once signed in with District or National authority."

---

### Chapter 5 — National Spatial Layers & Administrative Boundaries (`12:30 – 16:00`)
- **On-Screen:** Open **Spatial Layers** (`/layers`).
  - Toggle **Provinces (10)**, **Districts (91)**, and **Wards (1,961)** administrative boundaries.
  - Toggle **LDN Field Validations**, **EMA Monitoring Sites**, **Restoration Projects**, **Invasive Species**, **Illegal Mining**, and **Mobile Field Sync** (showing walked polygons + points).
  - Switch basemaps (Google Hybrid, Satellite, Terrain, Streets).
  - Click **Switch to Tabular View** and open **Export Data…** to demonstrate filtered CSV / GeoJSON export.
- **Narration:**
  > "**Spatial Layers** brings all national geospatial evidence together on a single interactive map of Zimbabwe.
  >
  > Across the top chip bar, users can overlay official **Zimbabwe administrative boundaries** — all 10 Provinces, 91 Districts, and 1,961 Wards — alongside six live operational layers: LDN field validations, EMA monitoring sites, restoration projects, invasive alien species, illegal mining hotspots, and newly synced mobile field polygons.
  >
  > Users can switch between satellite, hybrid, terrain, and street basemaps, toggle seamlessly to **Tabular View** to inspect the complete dataset register, or open **Export Data** to download filtered spatial layers directly in **CSV** or **GeoJSON** format for QGIS and ArcGIS."

---

### Chapter 6 — SDG 15.3.1 Analytics & Tier-2 Soil Lab SOC (`16:00 – 19:00`)
- **On-Screen:** Open **SDG 15.3.1 Analytics** (`/analytics`). Walk through the **7×7 UNCCD Land Cover Transition Matrix** (hover/click a cell to show the inspector), **Land Productivity Dynamics (LPD)** breakdown, **Tier-2 Soil Organic Carbon (0–30 cm)** lab assay summary, and **SO1-4 Integrated Status (One-Out-All-Out)**.
- **Narration:**
  > "Inside **SDG 15.3.1 Analytics**, the platform computes Zimbabwe's three UNCCD sub-indicators in accordance with Good Practice Guidance version 2.
  >
  > First is the **7×7 Land Cover Transition Matrix**, comparing baseline (`t₀`) against current (`t₁`) land cover classes with color-coded degradation (`−`), stable (`0`), and improvement (`+`) rules. Clicking any cell reveals the exact transition rule and area statistics.
  >
  > Next is **Land Productivity Dynamics (LPD)**, followed by **Tier-2 Soil Organic Carbon**, which integrates EMA's physical 0–30 cm soil core profiles with laboratory SOC percentage assays. Finally, the platform applies the UNCCD **One-Out-All-Out (1OAO)** rule to produce the integrated national land degradation status."

---

### Chapter 7 — UNCCD PRAIS 4 Reporting Desk (`19:00 – 21:30`)
- **On-Screen:** Open **PRAIS 4 Reporting** (`/reporting-desk`). Show the readiness progress bar, click through the 3 tabs: **PRAIS 4 Packages** (direct CSV/JSON export downloads), **UNCCD GPG A–G Checklist**, and **Officer Sign-Off**.
- **Narration:**
  > "When Zimbabwe prepares its official national report, the **PRAIS 4 Reporting Desk** serves as the submission control center.
  >
  > The progress bar tracks automated validation across all eight reporting gates. In **PRAIS 4 Packages**, the National Reporting Officer can download structured export tables for SO1-1 Land Cover, SO1-2 Productivity, SO1-3 Soil Organic Carbon, SO1-4 Status, Metadata, and Field Photo Manifests. The **UNCCD GPG Checklist** verifies compliance against Sections A through G, and **Officer Sign-Off** records formal institutional approval."

---

### Chapter 8 — Field Datasets & Explorers (`21:30 – 24:00`)
- **On-Screen:** Briefly tour the 6 **Field Datasets** explorers:
  - `/ldn` (LDN Field Map + Dashboard toggle)
  - `/soil` (596 geolocated soil cores on map + Soil Texture dictionary + Lab SOC %)
  - `/interventions` (49 Zimbabwe restoration sites framed cleanly over Zimbabwe + `Zoom to Layer`)
  - `/drylands` (Drylands ILUP vulnerability sites framed over Zimbabwe)
  - `/gallery` (169 searchable ground observation field photos)
  - `/database` (National Data Explorer tabular view with search, column selector, and CSV export)
- **Narration:**
  > "For technical specialists who want deep-dive exploration of individual field campaigns, the **Field Datasets** section provides six dedicated workspaces: the **LDN Field Map**, **Soil Core Lab** displaying 596 geolocated 0–30 cm cores, **Restoration Projects**, **Drylands ILUP**, the searchable **Field Evidence Photo Gallery**, and the **National Data Explorer** for full tabular querying and CSV/GeoJSON/KML downloads. Every map opens framed cleanly over Zimbabwe with a one-tap **Zoom to Layer** control and full mobile responsiveness."

---

### Chapter 9 — Mobile Field Suite & Android APK Download (`24:00 – 27:30`)
- **On-Screen:** Open **Mobile Field App** (`/mobile-app`) on the web portal (highlight the **Download Android APK (32.1 MB)** button and installation steps). Then switch to the live Mobile Field Suite at `http://localhost:5173/` (resized to a `390×844` mobile frame):
  - Show the daylight EMA field home screen and **Officer Profile** (auto-filling Province, District, Ward, Team, and API Server URL).
  - Open **Restoration & Bright Spots (SO4)** → demonstrate **Walk Polygon (ha)** (`Auto-Walk 5s`, `Add Vertex`, live geodesic hectare & perimeter readout, SVG boundary preview).
  - Show **Degradation Pressures**, **Soil & Lab SOC** (Bag Tag / EMA Lab #), and the **Offline Sync Queue**.
- **Narration:**
  > "Field officers operate in rural districts where internet connectivity is unreliable. From the **Mobile Field App** page on the web portal, officers can download the official **EMA Zimbabwe LDN Android APK** (`gov.zw.ema.ldn`) directly onto their phones.
  >
  > Designed with a high-contrast daylight interface for outdoor legibility, the mobile suite works **100% offline** using on-device IndexedDB storage. Officers set their profile once — Name, Team, Province, District — and it auto-fills across all five reporting modules: **Land Cover**, **Soil & Lab SOC**, **Degradation Pressures**, **Restoration Interventions**, and **Drylands ILUP**.
  >
  > For area-based sites such as gully reclamations, reforestation plots, or invasive species patches, officers can switch from **Point GPS** to **Walk Polygon**, walking the site perimeter while the app calculates exact geodesic hectares and perimeter in real time. Once back in network coverage, tapping **Sync** uploads queued records directly into the web platform."

---

### Chapter 10 — Access Control, System Admin & Contact Support (`27:30 – 30:00`)
- **On-Screen:** Open **Access & Settings** (`/settings`) → Sign in live with `admin@ema.co.zw` / `EmaAdmin@2026` → show **My Account & Change Password**, **User Directory & Roles** (provision new officer, inline role change, suspend/reset password), **Permissions Matrix**, and **Security Audit Log**. Briefly show **System Administration** (`/admin`) and finish on **Contact Administrator & Help** (`/support`) demonstrating how any user can message EMA Administration and how ICT Admins manage the inbox.
- **Narration:**
  > "Finally, under **System & Support**, the platform enforces real institutional security and accountability.
  >
  > Unauthenticated visitors browse safely in **Public Read-Only** mode. In **Access & Settings**, EMA officers sign in with encrypted `scrypt` credentials and signed `HttpOnly` sessions. ICT Administrators manage the full **EMA User Directory** — provisioning provincial officers, assigning roles across five permission tiers, resetting passwords, and inspecting the live **Security Audit Log**.
  >
  > **System Administration** monitors database migrations, CEID alignment, and Annex F code lists. And **Contact Administrator & Help** gives every stakeholder a direct channel to submit data requests, technical questions, or feedback straight into the EMA Administrator Inbox.
  >
  > Together, this web platform and modular Android suite give Zimbabwe an authoritative, sustainable, and extensible national LDN monitoring system ready for UNCCD PRAIS 4 and future EMA environmental modules. Thank you for watching."
