# OfficeSpace - Detailed Requirements: Hiring Flow

**Version:** 1.0
**Status:** Draft
**Last Updated:** 2026-01-13
**Module:** Hiring Flow

---

## HIRE-001: Access Hiring

**Description:** Users can initiate hiring from multiple entry points.

**Acceptance Criteria:**
- [ ] Hiring accessible from:
  - Empty desk in a pod ("Hire" prompt)
  - Pod view "Add Team Member" button
  - Office view "Hire" button in header/menu
- [ ] If accessed from specific pod, that pod pre-selected as destination
- [ ] If accessed from general menu, user selects destination pod
- [ ] Cannot initiate hire if all pods at capacity (3 Engrams each)

---

## HIRE-002: Hiring Landing

**Description:** Users choose between creating a custom Engram or browsing the existing library.

**User Flow:**
1. User enters hiring flow
2. User sees two options: Create Custom or Browse Library
3. User selects path

**Acceptance Criteria:**
- [ ] Hiring landing at `/office/hire`
- [ ] Two clear options presented:
  - **"Create a Role"** - Define requirements, generate custom candidate
  - **"Browse Candidates"** - View pre-existing library of hireable Engrams
- [ ] Brief description under each option explaining the difference
- [ ] Destination pod shown (can be changed)
- [ ] Visual: Pixel art "reception" or "HR office" aesthetic

---

## HIRE-003: Create Role - Structured Form

**Description:** Users can define a role using a structured form to generate a custom Engram.

**User Flow:**
1. User selects "Create a Role"
2. User chooses structured form input
3. User fills in role requirements
4. System generates candidate
5. User proceeds to interview

**Acceptance Criteria:**
- [ ] Structured form option available on role creation screen
- [ ] Form fields (from existing Engram creation process - interface to be provided):
  - Role title (required)
  - Seniority level: Senior / Mid / Junior (required)
  - Key responsibilities (multi-line text)
  - Required skills/expertise (tags or checklist)
  - Personality preferences (optional - e.g., communication style)
  - Any specific requirements (free text)
- [ ] Form validates required fields before submission
- [ ] On submit, request sent to Engram generation API
- [ ] Loading state while candidate is generated
- [ ] On success, candidate profile displayed
- [ ] On failure, error message with retry option

---

## HIRE-004: Create Role - HR Consultant Chat

**Description:** Users can discuss their hiring needs with an HR Consultant Engram who guides them through role definition.

**User Flow:**
1. User selects "Create a Role"
2. User chooses chat-based input
3. User chats with HR Consultant about what they need
4. HR Consultant gathers requirements through conversation
5. HR Consultant generates candidate based on discussion
6. User proceeds to interview

**Acceptance Criteria:**
- [ ] Chat option available on role creation screen
- [ ] Chat interface opens with HR Consultant Engram
- [ ] HR Consultant:
  - Greets user and asks what role they're looking to fill
  - Asks clarifying questions about responsibilities
  - Asks about seniority and experience level
  - Asks about preferred working style/personality
  - Summarises requirements back to user for confirmation
- [ ] User can confirm or adjust requirements
- [ ] On confirmation, HR Consultant triggers candidate generation
- [ ] Candidate profile displayed when ready
- [ ] Chat transcript saved for reference
- [ ] User can switch to structured form if preferred

---

## HIRE-005: Browse Candidate Library

**Description:** Users can browse pre-existing Engrams available for hire.

**User Flow:**
1. User selects "Browse Candidates"
2. User sees library of available Engrams
3. User filters/searches for suitable candidates
4. User selects candidate to view profile
5. User proceeds to interview

**Acceptance Criteria:**
- [ ] Library view at `/office/hire/library`
- [ ] Shows all pre-built Engrams available for hire
- [ ] Each candidate card shows:
  - Name
  - Role/title
  - Seniority (Senior/Mid/Junior)
  - Brief tagline or specialty
  - Avatar/pixel art representation
- [ ] Filter by:
  - Seniority level
  - Department/function (Finance, Marketing, etc.)
  - Skills/expertise tags
- [ ] Search by name or keyword
- [ ] Sort by: Relevance, Name (A-Z), Newest
- [ ] Clicking candidate opens full profile
- [ ] "Interview" button on profile to proceed
- [ ] Library includes both:
  - System-provided Engrams (always available)
  - User's rejected candidates from last 30 days

---

## HIRE-006: Candidate Profile

**Description:** Full profile view showing candidate details before interview.

**Acceptance Criteria:**
- [ ] Profile view shows comprehensive candidate information:
  - Name and avatar
  - Role/title
  - Seniority level
  - Professional summary/bio (2-3 paragraphs)
  - Key expertise areas
  - Working style description
  - Strengths
  - Potential limitations/growth areas
- [ ] Source indicator:
  - "Custom" - generated for this role
  - "Library" - pre-existing candidate
  - "Previously Interviewed" - from past hiring round
- [ ] Two action buttons:
  - "Interview" - proceed to interview
  - "Back" - return to library/creation
- [ ] If custom candidate, option to "Generate Another" (creates new candidate for same role)

---

## HIRE-007: Interview Candidate

**Description:** Freeform chat interview with the candidate Engram.

**User Flow:**
1. User clicks "Interview" on candidate profile
2. Chat interface opens with candidate
3. User conducts freeform interview
4. User decides to hire or pass
5. User confirms decision

**Acceptance Criteria:**
- [ ] Interview at `/office/hire/interview/[candidate-id]`
- [ ] Chat interface with candidate Engram
- [ ] Candidate profile summary visible in sidebar/panel
- [ ] Candidate responds in character, demonstrating:
  - Their expertise and knowledge
  - Their communication style
  - Their personality
- [ ] No time limit on interview
- [ ] Interview can be paused and resumed within session
- [ ] Two action buttons always visible:
  - "Hire [Name]" - proceed to hiring confirmation
  - "Pass" - decline this candidate
- [ ] Chat transcript retained for reference

---

## HIRE-008: Hire Candidate

**Description:** Confirm hiring and assign candidate to a pod.

**User Flow:**
1. User clicks "Hire" after interview
2. Confirmation modal shows
3. User confirms pod assignment
4. Engram added to pod
5. User redirected to pod view

**Acceptance Criteria:**
- [ ] Hire confirmation modal shows:
  - Candidate name and role
  - Destination pod (can change if other pods have capacity)
  - "Welcome [Name] to [Pod Name]?"
- [ ] On confirm:
  - Engram created/assigned to pod
  - Engram appears at desk in pod view
  - Desk (individual document storage) created for Engram
  - Engram gains access to pod whiteboard documents
  - Engram gains access to company documents
- [ ] Success message: "[Name] has joined [Pod Name]!"
- [ ] User redirected to pod view showing new team member
- [ ] If candidate was from library, marked as "hired" (no longer in library for this user)

---

## HIRE-009: Pass on Candidate

**Description:** Decline a candidate, moving them to holding pool.

**User Flow:**
1. User clicks "Pass" after interview
2. Confirmation shown
3. Candidate moved to holding pool
4. User can generate another or browse library

**Acceptance Criteria:**
- [ ] Pass confirmation: "Pass on [Name]? They'll be available in your candidate pool for 30 days."
- [ ] On confirm:
  - Custom candidates: Added to user's candidate pool with 30-day expiry
  - Library candidates: Return to library (always available)
- [ ] User returned to hiring options:
  - "Generate Another" (if was custom)
  - "Browse Library"
  - "Start Over"
- [ ] Interview transcript retained with candidate record

---

## HIRE-010: Candidate Holding Pool

**Description:** Rejected custom candidates remain available for 30 days.

**Acceptance Criteria:**
- [ ] Passed custom candidates appear in library with "Previously Interviewed" badge
- [ ] Shows days remaining before expiry
- [ ] User can re-interview and hire before expiry
- [ ] After 30 days, candidate permanently deleted
- [ ] Automated job runs daily to clean expired candidates

---

## HIRE-011: Fire Engram

**Description:** Users can remove an Engram from their team.

**User Flow:**
1. User accesses Engram settings
2. User selects "Let Go" / "Fire"
3. Confirmation with consequences explained
4. Engram moved to Hiring Pool

**Acceptance Criteria:**
- [ ] "Let Go" option in Engram settings (from desk view)
- [ ] Confirmation modal:
  - "Let [Name] go?"
  - "Their desk documents will be archived for 30 days."
  - "You can re-hire them from the Hiring Pool within 30 days."
- [ ] On confirm:
  - Engram removed from pod
  - Desk documents archived (30-day retention)
  - Engram moved to Hiring Pool (see OFFICE-007)
  - Engram loses access to pod/company documents
- [ ] Engram can be re-hired to any pod from Hiring Pool

---

## HIRE-012: Coach Engram

**Description:** Limited post-hire customisation through "coaching" - adjusting traits without changing core identity.

**User Flow:**
1. User accesses Engram settings
2. User selects "Coach"
3. User adjusts available parameters
4. Changes applied to Engram

**Acceptance Criteria:**
- [ ] "Coach" option in Engram settings
- [ ] Coaching modal/screen shows adjustable traits:
  - Communication style (e.g., more/less formal)
  - Detail level (e.g., more concise / more thorough)
  - Proactivity (e.g., offer suggestions vs wait for questions)
  - Focus areas (emphasise certain skills)
- [ ] Non-adjustable (greyed out with explanation):
  - Core expertise domain
  - Fundamental personality
  - Seniority level
  - Name and identity
- [ ] Changes saved and applied to future conversations
- [ ] "Reset to Default" option to undo coaching
- [ ] Coaching history logged

---

## Hiring Flow Summary

```
┌─────────────────┐
│  Start Hiring   │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌───────┐ ┌───────────┐
│Create │ │  Browse   │
│ Role  │ │  Library  │
└───┬───┘ └─────┬─────┘
    │           │
┌───┴───┐       │
▼       ▼       │
Form   Chat     │
│       │       │
└───┬───┘       │
    │           │
    ▼           │
Generate       │
Candidate ◄────┘
    │
    ▼
┌─────────┐
│ Profile │
└────┬────┘
     │
     ▼
┌───────────┐
│ Interview │
└─────┬─────┘
      │
  ┌───┴───┐
  ▼       ▼
Hire    Pass
  │       │
  ▼       ▼
Pod    Pool/Library
```

---

## AI Integration Points

| Feature | AI Interaction |
|---------|----------------|
| Structured form | Send role definition to Engram generation API |
| HR Consultant chat | Existing Engram chat system |
| Candidate generation | Engram generation API (existing) |
| Interview | Engram chat system (existing) |
| Coaching | Update Engram parameters via API |

---

## UI/Brand Requirements (Hiring Views)

| Element | Specification |
|---------|---------------|
| **Hiring landing** | Pixel art HR office / reception area |
| **Candidate cards** | Portrait frame with pixel art avatar |
| **Interview view** | Chat interface with profile sidebar |
| **Library** | Grid of candidate cards, filterable |
| **HR Consultant** | Distinct Engram with HR persona |

---

## Future Scope (Not MVP)

- Bulk hiring (multiple candidates at once)
- Role templates (save and reuse role definitions)
- Team fit analysis (how candidate complements existing team)
- Candidate comparison view
- Reference checks (simulated)
