# OfficeSpace - Detailed Requirements: Document Management

**Version:** 1.0
**Status:** Draft
**Last Updated:** 2026-01-13
**Module:** Document Management

---

## DOC-001: Document Storage Locations

**Description:** Documents exist at three levels with distinct access controls.

**Acceptance Criteria:**
- [ ] Three document storage levels:
  - **Company (Office):** Accessible to all Engrams
  - **Pod (Whiteboard):** Accessible to Engrams in that pod only
  - **Individual (Desk):** Accessible to single Engram only
- [ ] Each location supports folders and tags
- [ ] All documents stored as markdown in database
- [ ] UI renders markdown as formatted text (no raw syntax visible)
- [ ] Access control enforced at API/RLS level

---

## DOC-002: Upload Document (PDF)

**Description:** Users can upload PDF files which are converted to markdown via AI parsing.

**User Flow:**
1. User clicks "Upload" in any document location
2. User selects PDF file
3. System uploads file and sends to AI for parsing
4. AI returns markdown content
5. Document created with extracted content
6. User can review and edit before saving

**Acceptance Criteria:**
- [ ] Upload available at company, whiteboard, and desk levels
- [ ] Accepts `.pdf` files only (for this requirement)
- [ ] Maximum file size: 25MB
- [ ] Upload shows progress indicator
- [ ] File sent to AI service for content extraction
- [ ] AI returns structured markdown with:
  - Headings preserved
  - Tables converted to markdown tables
  - Lists preserved
  - Images extracted as descriptions (or stored separately - TBC)
- [ ] Preview screen shows converted markdown (rendered)
- [ ] User can edit title (defaults to filename)
- [ ] User can select folder or create new
- [ ] User can add tags
- [ ] User confirms to save, or cancels
- [ ] Original PDF not retained after conversion (markdown only)
- [ ] Error handling for:
  - File too large
  - Unsupported format
  - AI parsing failure (retry option)
  - Corrupted/password-protected PDF

---

## DOC-003: Upload Document (CSV)

**Description:** Users can upload CSV files which are converted to markdown tables via AI parsing.

**User Flow:**
1. User clicks "Upload" in any document location
2. User selects CSV file
3. System uploads and sends to AI for parsing
4. AI returns markdown table(s)
5. User reviews and saves

**Acceptance Criteria:**
- [ ] Accepts `.csv` files
- [ ] Maximum file size: 10MB
- [ ] AI parses CSV and converts to markdown table format
- [ ] Large CSVs may be split into multiple tables with headers repeated
- [ ] Column headers become table headers
- [ ] Preview shows rendered table
- [ ] User can edit title
- [ ] User can select folder and add tags
- [ ] Error handling for malformed CSV

---

## DOC-004: Create Document In-App

**Description:** Users can create new markdown documents directly in the application.

**User Flow:**
1. User clicks "New Document" in any location
2. User enters title
3. Rich text editor opens
4. User writes content
5. User saves document

**Acceptance Criteria:**
- [ ] "New Document" button at company, whiteboard, and desk levels
- [ ] Create form collects:
  - Title (required)
  - Folder (optional, can create new)
  - Tags (optional)
- [ ] Rich text editor opens for content
- [ ] Editor supports:
  - Headings (H1-H6)
  - Bold, italic, strikethrough
  - Bullet lists and numbered lists
  - Tables
  - Code blocks (inline and fenced)
  - Links
  - Blockquotes
  - Horizontal rules
- [ ] Editor saves content as markdown
- [ ] Auto-save draft every 30 seconds
- [ ] Manual save button
- [ ] Cancel with unsaved changes shows confirmation
- [ ] AI integration hook available (for future: AI assist, summarise, etc.)

---

## DOC-005: View Document

**Description:** Users can view documents with markdown rendered as formatted text.

**Acceptance Criteria:**
- [ ] Document view at `/office/[location]/document/[doc-id]`
- [ ] Markdown rendered as formatted text
- [ ] Document header shows:
  - Title
  - Location (Company / Pod name / Engram name)
  - Folder path
  - Tags
  - Last updated date
  - Created date
- [ ] "Edit" button for authorised users
- [ ] "Move" button to relocate document
- [ ] "Delete" button with confirmation
- [ ] Breadcrumb navigation back to location
- [ ] Print-friendly view option

---

## DOC-006: Edit Document

**Description:** Users can edit existing documents.

**Acceptance Criteria:**
- [ ] Edit opens same rich text editor as create
- [ ] Existing content loaded into editor
- [ ] Title, folder, and tags editable
- [ ] Auto-save draft during editing
- [ ] Save updates `updated_at` timestamp
- [ ] Cancel discards unsaved changes (with confirmation if dirty)
- [ ] Version history not required for MVP (future scope)

---

## DOC-007: Folder Management

**Description:** Documents can be organised into folders within each location.

**Acceptance Criteria:**
- [ ] Each location (company, whiteboard, desk) has independent folder structure
- [ ] Default: Root level (no folder)
- [ ] Users can create folders:
  - Folder name (required, max 50 chars)
  - Nested folders supported (max 3 levels deep)
- [ ] Users can rename folders
- [ ] Users can delete folders:
  - Must be empty, OR
  - Option to move contents to parent/root
- [ ] Folder navigation via breadcrumbs
- [ ] Folder tree view in sidebar/panel
- [ ] Drag-and-drop documents into folders (nice to have)

---

## DOC-008: Tag Management

**Description:** Documents can be tagged for cross-folder organisation.

**Acceptance Criteria:**
- [ ] Tags are office-wide (shared across all locations)
- [ ] Users can create tags when adding to document
- [ ] Tag format: alphanumeric + hyphens, max 30 chars
- [ ] Documents can have multiple tags (max 10)
- [ ] Filter documents by tag within any location
- [ ] Tag management screen shows all tags with document counts
- [ ] Users can rename or delete tags (updates all documents)
- [ ] Suggested tags shown based on existing tags

---

## DOC-009: Move Document

**Description:** Documents can be moved between locations and folders.

**User Flow:**
1. User selects "Move" on a document
2. User selects destination (company/pod/desk) and folder
3. Document moved, access updated accordingly

**Acceptance Criteria:**
- [ ] Move available from document view and document list
- [ ] Move modal shows:
  - Current location
  - Destination picker (tree view):
    - Company (Office)
    - Each Pod (Whiteboard)
    - Each Engram (Desk) grouped by pod
  - Folder selection within destination
- [ ] Moving changes access control:
  - To Company: All Engrams gain access
  - To Whiteboard: Only pod Engrams have access
  - To Desk: Only that Engram has access
- [ ] Confirmation if moving to more restricted location: "This will remove access for some team members"
- [ ] Document retains tags after move
- [ ] Move logged for audit

---

## DOC-010: Delete Document

**Description:** Documents are soft-deleted with 30-day archive before permanent removal.

**User Flow:**
1. User clicks delete on document
2. Confirmation shown
3. Document moved to archive
4. After 30 days, permanently deleted

**Acceptance Criteria:**
- [ ] Delete requires confirmation
- [ ] On delete:
  - Document marked as archived
  - `archived_at` timestamp set
  - Removed from active document lists
  - Remains in database for 30 days
- [ ] Archived documents viewable in Office Settings > Data Management
- [ ] Users can restore archived documents (returns to original location if exists, else root of company)
- [ ] Users can permanently delete from archive (requires confirmation)
- [ ] Automated job hard-deletes documents where `archived_at` > 30 days

---

## DOC-011: Document List View

**Description:** Each location shows a list/grid of documents with filtering and sorting.

**Acceptance Criteria:**
- [ ] Document list shows:
  - Title
  - Folder (if any)
  - Tags
  - Last updated
  - Created date
- [ ] View toggle: List or Grid
- [ ] Sort by: Title (A-Z), Last updated, Created date
- [ ] Filter by:
  - Folder (tree selection)
  - Tag (multi-select)
  - Search (title and content)
- [ ] Empty state: "No documents yet. Upload or create one."
- [ ] Pagination or infinite scroll for large lists

---

## DOC-012: Document Search

**Description:** Users can search documents by title and content.

**Acceptance Criteria:**
- [ ] Search bar in document list views
- [ ] Searches within current location (company/pod/desk)
- [ ] Matches against:
  - Document title
  - Document content (full text)
  - Tags
- [ ] Results show matching snippet with search term highlighted
- [ ] Global search (across all locations) available from header (nice to have MVP)

---

## DOC-013: Data Retention

**Description:** Documents follow 12-month activity-based retention policy.

**Acceptance Criteria:**
- [ ] Track `last_activity_at` for each document:
  - Updated on: create, edit, view, move
- [ ] Documents inactive for 12 months flagged for review
- [ ] Notification shown to user: "X documents haven't been accessed in 12 months"
- [ ] User can:
  - Mark as "Keep" (resets activity clock)
  - Archive (30-day deletion)
- [ ] Automated job runs monthly to flag inactive documents
- [ ] Hard delete only after user action OR 12 months inactive + 30 day grace

---

## File Size Limits Summary

| Format | Max Size | Rationale |
|--------|----------|-----------|
| PDF | 25MB | Covers most business documents |
| CSV | 10MB | Large datasets should use integrations (future) |

---

## AI Integration Points

| Feature | AI Interaction |
|---------|----------------|
| PDF upload | Send binary/text to AI for markdown extraction |
| CSV upload | Send content to AI for table formatting |
| Editor (future) | AI assist: summarise, expand, rewrite, suggest |
| Search (future) | Semantic search via embeddings |

---

## UI/Brand Requirements (Document Views)

| Element | Specification |
|---------|---------------|
| **Document list** | Clean grid/list on cream background |
| **Folder tree** | Pixel art folder icons |
| **Tags** | Pill-shaped badges, accent colours |
| **Editor** | Clean writing area, toolbar with wooden button style |
| **Upload zone** | Drag-and-drop area with pixel art icon |

---

## Future Scope (Not MVP)

- Version history and rollback
- Document comments/annotations
- Real-time collaborative editing
- Additional file formats (DOCX, XLSX)
- Semantic search via embeddings
- AI writing assistant in editor
