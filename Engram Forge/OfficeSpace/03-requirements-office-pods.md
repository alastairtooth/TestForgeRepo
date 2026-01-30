# OfficeSpace - Detailed Requirements: Office Setup & Pod Management

**Version:** 1.0
**Status:** Draft
**Last Updated:** 2026-01-13
**Module:** Office Setup & Pod Management

---

## OFFICE-001: First-Time Office Creation

**Description:** New users land on an empty office and are prompted to set up their company and first pods.

**User Flow:**
1. User signs in for first time
2. User sees empty pixel art office with prompt to get started
3. User enters company name and optional details
4. User is guided to create their first pod(s)

**Acceptance Criteria:**
- [ ] First-time users land on `/office` showing empty pixel art office space
- [ ] Welcome modal/overlay prompts: "Welcome to your office! Let's get set up."
- [ ] Company setup form collects:
  - Company name (required)
  - Industry (optional, dropdown or free text)
  - Brief description/mission (optional, max 500 chars)
- [ ] After company setup, user prompted to create first pod
- [ ] Company info stored at office level, accessible to all Engrams
- [ ] Company info editable later from Office Settings
- [ ] Empty office shows placeholder pod areas with "+" or "Add Team" indicators

---

## OFFICE-002: Office View & Navigation

**Description:** The main office view is a pixel art representation of a tech startup office that users navigate by clicking.

**User Flow:**
1. User views their office as a pixel art scene
2. User clicks on pods, meeting rooms, or other areas to navigate
3. Clicking a pod opens that pod's view
4. Clicking meeting room opens meeting room interface

**Acceptance Criteria:**
- [ ] Office rendered as pixel art tech startup scene (style per brand guidelines)
- [ ] Each pod displayed as a distinct area/zone within the office (e.g., cluster of desks, labelled section)
- [ ] Pod areas show:
  - Pod name label
  - Visual representation of Engrams at desks (up to 3)
  - Empty desk indicators if pod has capacity
- [ ] Clicking a pod navigates to `/office/pod/[pod-id]`
- [ ] Meeting room area visible in office layout
- [ ] Clicking meeting room navigates to `/office/meeting-room`
- [ ] User's "office" area (for company-wide docs) clickable, navigates to `/office/company`
- [ ] Hover states on clickable areas (subtle highlight or cursor change)
- [ ] Office layout accommodates up to 5 pods (MVP limit)
- [ ] "Add Pod" button or empty pod zone for creating new pods (if under limit)
- [ ] Smooth transitions/animations when navigating (pixel art style)

---

## OFFICE-003: Create Pod

**Description:** Users can create new pods (teams) within their office.

**User Flow:**
1. User clicks "Add Pod" or empty pod area
2. User enters pod name (with optional suggested list)
3. Pod created and appears in office view
4. User can immediately start hiring for the pod

**Acceptance Criteria:**
- [ ] Create pod accessible from office view when under 5 pod limit
- [ ] Create pod modal/form includes:
  - Pod name (required, max 50 chars)
  - Suggested names dropdown:
    - Board of Directors
    - Sales & Marketing
    - Finance
    - Operations
    - Product
    - Engineering/Development
    - Human Resources
    - Customer Support
    - Legal
    - Custom (free text)
  - Pod description (optional, max 200 chars)
- [ ] Pod created with unique ID
- [ ] Pod appears in office view at next available position
- [ ] New pod starts with 0 Engrams, capacity of 3
- [ ] Whiteboard (pod-level data storage) created automatically for pod
- [ ] User shown option to "Hire for this team" after creation
- [ ] If at 5 pod limit, "Add Pod" disabled with message: "Office at capacity. Upgrade to add more teams."

---

## OFFICE-004: Pod View

**Description:** Individual pod view showing team members (Engrams), whiteboard, and pod actions.

**User Flow:**
1. User clicks on pod in office view
2. User sees pod detail view with Engrams at desks
3. User can click individual Engrams to chat
4. User can access pod whiteboard (shared documents)

**Acceptance Criteria:**
- [ ] Pod view at `/office/pod/[pod-id]`
- [ ] Visual: Pixel art close-up of pod area showing desks
- [ ] Each Engram displayed at their desk with:
  - Name
  - Role/title
  - Seniority indicator (Senior/Mid/Junior)
  - Avatar/representation
- [ ] Clicking Engram navigates to their desk/chat (`/office/pod/[pod-id]/engram/[engram-id]`)
- [ ] Empty desks shown if pod has fewer than 3 Engrams
- [ ] Empty desk clickable with "Hire" prompt
- [ ] Whiteboard area visible and clickable, navigates to `/office/pod/[pod-id]/whiteboard`
- [ ] Pod settings accessible (rename, delete)
- [ ] Back button/breadcrumb to return to office view

---

## OFFICE-005: Edit Pod

**Description:** Users can rename pods or update their description.

**Acceptance Criteria:**
- [ ] Edit pod accessible from pod view (settings/gear icon)
- [ ] Editable fields:
  - Pod name
  - Pod description
- [ ] Changes saved immediately
- [ ] Pod name change reflected in office view

---

## OFFICE-006: Delete Pod

**Description:** Users can delete a pod, triggering archive process for associated data.

**User Flow:**
1. User selects delete from pod settings
2. Warning shown explaining consequences
3. User confirms deletion
4. Pod removed from office, data archived

**Acceptance Criteria:**
- [ ] Delete option in pod settings
- [ ] Confirmation modal shows:
  - "Delete [Pod Name]?"
  - "This will archive all documents on this team's whiteboard for 30 days before permanent deletion."
  - "Engrams will move to the hiring pool for 30 days. You can re-hire them or let them go."
  - List of affected Engrams (if any)
- [ ] On confirm:
  - Pod marked as deleted (soft delete)
  - Pod-level documents moved to archive (30-day retention)
  - Associated Engrams moved to "Hiring Pool" with 30-day expiry
  - Pod removed from office view
- [ ] Deletion logged for audit
- [ ] User cannot delete pod if it's their only pod (edge case - or can they?)

---

## OFFICE-007: Hiring Pool

**Description:** Temporary holding area for Engrams removed from pods, allowing re-hire before permanent deletion.

**User Flow:**
1. Engram removed from pod (pod deleted or Engram fired)
2. Engram appears in Hiring Pool
3. User has 30 days to re-assign to another pod
4. After 30 days, Engram permanently deleted

**Acceptance Criteria:**
- [ ] Hiring Pool accessible from office view (icon/area in office layout)
- [ ] Hiring Pool view at `/office/hiring-pool`
- [ ] Shows all Engrams pending deletion with:
  - Name and former role
  - Former pod
  - Days remaining before deletion
  - "Re-hire" button
  - "Delete now" button
- [ ] Re-hire flow allows assigning to any pod with capacity
- [ ] "Delete now" requires confirmation
- [ ] Automated job runs daily to hard-delete expired Engrams
- [ ] Hiring Pool shows empty state if no pending Engrams

---

## OFFICE-008: Company Office Area

**Description:** Central area for company-wide information accessible to all Engrams.

**User Flow:**
1. User clicks office/company area in main view
2. User sees company profile and company-wide documents
3. User can edit company info and manage shared documents

**Acceptance Criteria:**
- [ ] Company area at `/office/company`
- [ ] Displays:
  - Company name
  - Industry
  - Description/mission
  - Company-wide documents (list/grid)
- [ ] "Edit Company" button for profile changes
- [ ] "Add Document" button for company-wide docs
- [ ] Documents stored here accessible to ALL Engrams
- [ ] Visual: Pixel art "executive office" or central area style

---

## OFFICE-009: Office Settings

**Description:** Global settings for the office/account.

**Acceptance Criteria:**
- [ ] Settings accessible from office view header/menu
- [ ] Settings page at `/office/settings`
- [ ] Sections:
  - Company Profile (edit company details)
  - Account (link to account settings from AUTH-008)
  - Data Management (view archived items, storage usage)
- [ ] Data Management shows:
  - Documents pending deletion (30-day archive)
  - Engrams in hiring pool
  - Option to restore or permanently delete

---

## OFFICE-010: Office Capacity & Limits

**Description:** MVP enforces limits on pods and Engrams per pod.

**Acceptance Criteria:**
- [ ] Maximum 5 pods per office (MVP)
- [ ] Maximum 3 Engrams per pod (MVP)
- [ ] UI clearly shows current usage vs limits
- [ ] Attempting to exceed limit shows upgrade prompt (non-functional for MVP, just message)
- [ ] Limits enforced at API level, not just UI

---

## Data Model Summary

| Level | Location | Access | Examples |
|-------|----------|--------|----------|
| **Company** | Office / Company Area | All Engrams | Company strategy, mission, brand guidelines |
| **Pod** | Whiteboard | Pod members only | Team OKRs, department processes, project briefs |
| **Individual** | Desk | Single Engram only | Personal notes, conversation history, role-specific docs |

---

## UI/Brand Requirements (Office Views)

| Element | Specification |
|---------|---------------|
| **Office background** | Pixel art tech startup interior |
| **Pod areas** | Distinct desk clusters with labels |
| **Engram representations** | Pixel art characters at desks |
| **Empty desks** | Greyed/outlined desk with "+" indicator |
| **Navigation** | Click-to-navigate, cursor changes on hover |
| **Transitions** | Smooth pixel-style fade or slide |
| **Meeting room** | Distinct area with table/chairs |
| **Hiring pool** | Bench/waiting area visual |

---

## Future Scope (Not MVP)

- Expandable office (more than 5 pods)
- More than 3 Engrams per pod
- Office customisation (layouts, themes)
- Multiple meeting rooms
