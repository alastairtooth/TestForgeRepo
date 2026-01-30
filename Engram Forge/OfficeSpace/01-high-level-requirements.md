# OfficeSpace - High-Level Requirements

**Version:** 1.1
**Status:** Draft
**Last Updated:** 2026-01-13

---

## 1. Problem Statement

Small business owners and entrepreneurs need expertise across multiple domains (finance, marketing, product, operations, legal) but cannot afford to hire specialists. They operate with knowledge gaps, make decisions without expert input, and spend time on tasks that would be delegated in a larger organisation. Existing AI tools are generic assistants that lack persistent context, defined expertise boundaries, and the ability to collaborate on complex problems.

---

## 2. Target Users

**Primary:** Solo founders and small business owners (1-10 employees) who:
- Need expert guidance across multiple business functions
- Cannot afford specialist hires or consultants
- Are comfortable with technology and AI tools
- Want persistent, contextual support rather than one-off interactions

**Secondary:** Entrepreneurs in ideation/early stages building their first business

---

## 3. Core Value Proposition

A virtual office where you build your own AI team. Hire specialists that understand your business, organise them into functional pods, and bring them together in meetings to tackle complex decisions. Your team remembers everything, costs a fraction of real hires, and is available 24/7.

---

## 4. High-Level Capabilities

| Capability | Description |
|------------|-------------|
| **Office Setup** | Create and configure a virtual office with named pods (teams) based on business functions |
| **Hiring Flow** | Define role requirements, system generates Engram candidates, interview via chat, select and onboard to a pod |
| **Engram Tiers** | Three seniority levels: **Seniors** (strategy, roadmaps, long-term planning), **Mids** (information, analysis, reporting), **Juniors** (agentic tasks - future; chat-based for MVP) |
| **Pod Management** | Organise Engrams into functional pods (max 3 Engrams per pod) with team-specific data access |
| **Document Management** | Upload files (PDF, CSV) converted to markdown, or create documents in-app. All stored as markdown, rendered as plain text in UI |
| **Data Access Control** | Company-wide data accessible to all; team-specific data restricted to pod members |
| **Meeting Rooms** | Multi-Engram collaboration spaces where user chairs discussion, Engrams debate and contribute based on agenda/inputs provided |
| **Chat Interface** | One-on-one conversations with any Engram at their "desk", with context from their pod's data |
| **Conversation Outputs** | After any conversation (1:1 or meeting): request summary, select information to retain for Engram memory, generate to-do lists from actions |

---

## 5. System Context

### Existing Systems (interface only - do not build)

- Engram generation and persona system
- Engram chat/conversation engine
- Multi-Engram discussion/meeting engine

### New Build (this project)

- Web application frontend (React or similar)
- Supabase backend (database + authentication)
- Office/pod/Engram data model and persistence
- Document storage and management (markdown-based)
- Access control layer (company vs team data)
- Integration APIs to existing Engram systems
- Conversation output handling (summaries, memory selection, to-do extraction)

---

## 6. Technical Constraints

| Constraint | Detail |
|------------|--------|
| **Database** | Supabase (Postgres) with built-in authentication |
| **Document Format** | All documents stored as markdown. UI renders as formatted text |
| **Day 1 Uploads** | PDF and CSV converted to markdown on upload |
| **In-App Documents** | Rich text editor that saves as markdown |
| **Data Isolation** | Pod-level data enforced at API/RLS level |
| **Engram Limit** | Maximum 3 Engrams per pod |
| **Data Retention** | 12 months from last activity (created/updated/viewed), then auto-deleted |
| **User Model** | Single user per office (multi-user architecture planned for future) |

---

## 7. Out of Scope (Day 1)

- Onboarding wizard / guided office setup
- Junior agentic integrations (Xero, Google Sheets, etc.) - Juniors are chat-only for MVP
- Real-time collaboration between human users
- Multi-user offices
- Mobile application
- Engram-to-Engram autonomous work (without user initiation)
- Advanced document types beyond PDF/CSV import
- Billing and subscription management
- Engram customisation post-hire
- Analytics dashboard on Engram usage

---

## 8. Resolved Decisions

| Decision | Resolution |
|----------|------------|
| Authentication | Supabase built-in auth |
| Engram API contract | TBC - will need spec from existing system |
| Junior integrations | None for MVP - chat-based only |
| Conversation outputs | Summary on request, selective memory retention, to-do list generation |
| Engram limits | 3 per pod |
| Data retention | 12 months from last activity |
| User model | Single user Day 1 |

---

## 9. Open Questions

1. **Engram API contract:** What is the interface spec for existing Engram generation, chat, and meeting systems?
2. **PDF/CSV conversion:** Build in-house or use existing service (e.g. document parsing API)?
3. **To-do list destination:** Where do generated to-dos live? Separate task system, or just another document?
4. **Engram memory model:** How is "retained information" structured and passed to Engram system?
5. **Hosting:** Supabase cloud, or self-hosted? (Affects architecture)
